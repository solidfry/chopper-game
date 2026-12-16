using System;
using System.Collections.Generic;
using System.Linq;
using System.Net;
using System.Threading.Tasks;
using Microsoft.Extensions.Logging;
using Newtonsoft.Json;
using Unity.Services.CloudCode.Apis;
using Unity.Services.CloudCode.Core;
using Unity.Services.CloudSave.Model;

namespace ChopperAllocator;

/// <summary>
/// The public matches that people can watch (Docs/SpectatorDesign.md, step 3). A match server reports its state every
/// 15 s; the home screen asks for the list. The records are private shared data in Cloud Save, so only this module can
/// read them, and the list does not contain an address: a player gets that from <see cref="Watch"/>, for one match.
/// </summary>
public sealed class LiveMatches(IGameApiClient gameApi, ILogger<LiveMatches> logger)
{
    private const string Store = "live-matches";
    /// <summary>A match with no report for this long is over (or its server died): three missed reports.</summary>
    private const int StaleSeconds = 50;
    private const int MaxText = 40;

    /// <summary>One match. The home screen gets this without <see cref="Address"/>.</summary>
    public sealed class Record
    {
        [JsonProperty("id")] public string Id = "";
        [JsonProperty("map")] public string Map = "";
        [JsonProperty("mode")] public string Mode = "";
        [JsonProperty("scoreA")] public int ScoreA;
        [JsonProperty("scoreB")] public int ScoreB;
        [JsonProperty("secondsLeft")] public int SecondsLeft;
        [JsonProperty("players")] public int Players;
        [JsonProperty("address", NullValueHandling = NullValueHandling.Ignore)] public string? Address;
        [JsonProperty("at")] public long At;
    }

    /// <summary>Game server only: the state of match <paramref name="matchId"/> now.</summary>
    [CloudCodeFunction("Live_Report")]
    public async Task<string> Report(IExecutionContext context, string matchId, string map, string mode, int scoreA, int scoreB,
        int secondsLeft, int players, string address)
    {
        RequireServer(context);
        RequireMatchId(matchId);
        if (!IPEndPoint.TryParse(address ?? "", out var end) || end.Port == 0) throw new ArgumentException("No server address.");
        var record = new Record
        {
            Id = matchId, Map = Short(map), Mode = Short(mode), ScoreA = scoreA, ScoreB = scoreB,
            SecondsLeft = Math.Max(0, secondsLeft), Players = Math.Max(0, players), Address = address,
            At = DateTimeOffset.UtcNow.ToUnixTimeSeconds(),
        };
        await gameApi.CloudSaveData.SetPrivateCustomItemAsync(context, context.ServiceToken, context.ProjectId, Store,
            new SetItemBody(matchId, JsonConvert.SerializeObject(record)));
        return "ok";
    }

    /// <summary>Game server only: the match is over.</summary>
    [CloudCodeFunction("Live_End")]
    public async Task<string> End(IExecutionContext context, string matchId)
    {
        RequireServer(context);
        RequireMatchId(matchId);
        await Remove(context, matchId);
        return "ok";
    }

    /// <summary>A player: the matches to watch as a JSON array, most players first. No addresses.</summary>
    [CloudCodeFunction("Live_List")]
    public async Task<string> List(IExecutionContext context)
    {
        RequirePlayer(context);
        var records = await Load(context);
        var fresh = records.Where(IsFresh).OrderByDescending(r => r.Players).ToList();
        foreach (var old in records.Where(r => !IsFresh(r))) await Remove(context, old.Id);
        foreach (var record in fresh) record.Address = null;
        return JsonConvert.SerializeObject(fresh);
    }

    /// <summary>A player: the "IP:PORT" of a match to watch, or "" when it is over.</summary>
    [CloudCodeFunction("Live_Watch")]
    public async Task<string> Watch(IExecutionContext context, string matchId)
    {
        RequirePlayer(context);
        RequireMatchId(matchId);
        return (await Load(context)).FirstOrDefault(r => r.Id == matchId && IsFresh(r))?.Address ?? "";
    }

    private static bool IsFresh(Record record) => DateTimeOffset.UtcNow.ToUnixTimeSeconds() - record.At <= StaleSeconds;

    private static string Short(string? text) => text == null ? "" : text.Length <= MaxText ? text : text[..MaxText];

    private async Task<List<Record>> Load(IExecutionContext context)
    {
        var reply = await gameApi.CloudSaveData.GetPrivateCustomItemsAsync(context, context.ServiceToken, context.ProjectId, Store);
        var records = new List<Record>();
        foreach (var item in reply.Data.Results)
        {
            try
            {
                var record = JsonConvert.DeserializeObject<Record>(item.Value?.ToString() ?? "") ?? new Record();
                record.Id = item.Key;
                records.Add(record);
            }
            catch (JsonException e)
            {
                logger.LogWarning("Live match {Match} does not parse: {Message}", item.Key, e.Message);
            }
        }
        return records;
    }

    /// <summary>A record that stays by mistake only goes stale, so a failure here does not stop the caller.</summary>
    private async Task Remove(IExecutionContext context, string matchId)
    {
        try
        {
            await gameApi.CloudSaveData.DeletePrivateCustomItemAsync(context, context.ServiceToken, matchId, context.ProjectId, Store);
        }
        catch (Exception e)
        {
            logger.LogWarning("Live match {Match} was not removed: {Message}", matchId, e.Message);
        }
    }

    /// <summary>The id is a Cloud Save key: letters, digits, "-" and "_".</summary>
    private static void RequireMatchId(string matchId)
    {
        if (string.IsNullOrEmpty(matchId) || matchId.Length > 100 || !matchId.All(c => char.IsAsciiLetterOrDigit(c) || c is '-' or '_'))
            throw new ArgumentException("Not a match id.");
    }

    private static void RequireServer(IExecutionContext context)
    {
        if (!string.IsNullOrEmpty(context.PlayerId)) throw new UnauthorizedAccessException("Only the game server can call this.");
    }

    private static void RequirePlayer(IExecutionContext context)
    {
        if (string.IsNullOrEmpty(context.PlayerId)) throw new InvalidOperationException("Only a signed-in player can call this.");
    }
}
