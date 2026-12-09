using System;
using System.Collections.Generic;
using System.Threading;
using Cysharp.Threading.Tasks;
using Unity.Services.Authentication;
using Unity.Services.Matchmaker;
using Unity.Services.Matchmaker.Models;
using UnityEngine;
using UnityEngine.Networking;

namespace Chopper.Services.Matchmaking
{
    /// <summary>
    /// Unity Matchmaker with the Edgegap allocator (plan section 4; Cloud Code module <c>CloudCode/ChopperAllocator</c>).
    /// Creates a ticket on the request's queue with the player's public IP (Edgegap starts the server near the
    /// players), polls until the matchmaker assigns a server, and returns its IP and game port. Cancelling deletes the
    /// ticket. Needs a signed-in player (<see cref="Auth.IAuthService"/>).
    /// </summary>
    public sealed class UnityMatchmakingService : IMatchmakingService
    {
        /// <summary>Ticket custom data key the allocator reads.</summary>
        public const string PlayerIpKey = "player_ip";
        private const string PublicIpUrl = "https://api.ipify.org";
        /// <summary>Seconds between ticket polls (the matchmaker limits how often a client may ask).</summary>
        private const float PollSeconds = 1.5f;

        public async UniTask<MatchAssignment> FindMatchAsync(MatchRequest request, IProgress<MatchmakingStatus> progress,
            CancellationToken cancellationToken, Action<string> ticketCreated = null)
        {
            if (!AuthenticationService.Instance.IsSignedIn)
                throw new InvalidOperationException("Not signed in to Unity services: online play needs a sign-in.");

            progress?.Report(MatchmakingStatus.Searching);
            var customData = new Dictionary<string, object> { ["chassis"] = request.ChassisId, ["pilot"] = request.PilotId };
            var ip = await PublicIpAsync(cancellationToken);
            if (!string.IsNullOrEmpty(ip)) customData[PlayerIpKey] = ip;

            var players = new List<Player> { new(AuthenticationService.Instance.PlayerId, customData) };
            // Party: every member on this one ticket, so the matchmaker keeps them together (same match and team).
            foreach (var member in request.Party)
            {
                if (string.IsNullOrEmpty(member.PlayerId)) continue;
                var data = new Dictionary<string, object>();
                if (!string.IsNullOrEmpty(member.Ip)) data[PlayerIpKey] = member.Ip;
                players.Add(new Player(member.PlayerId, data));
            }
            var ticket = await MatchmakerService.Instance.CreateTicketAsync(players, new CreateTicketOptions(request.Queue));
            ticketCreated?.Invoke(ticket.Id);
            return await PollAsync(ticket.Id, true, progress, cancellationToken);
        }

        public async UniTask<MatchAssignment> FollowTicketAsync(string ticketId, IProgress<MatchmakingStatus> progress,
            CancellationToken cancellationToken)
        {
            if (!AuthenticationService.Instance.IsSignedIn)
                throw new InvalidOperationException("Not signed in to Unity services: online play needs a sign-in.");
            progress?.Report(MatchmakingStatus.Searching);
            return await PollAsync(ticketId, false, progress, cancellationToken);
        }

        /// <summary>Polls a ticket until a server is assigned. <paramref name="owner"/>: delete it on cancel or error.</summary>
        private static async UniTask<MatchAssignment> PollAsync(string ticketId, bool owner, IProgress<MatchmakingStatus> progress,
            CancellationToken cancellationToken)
        {
            var done = false;
            var lastStatus = "";
            try
            {
                while (true)
                {
                    await UniTask.Delay(TimeSpan.FromSeconds(PollSeconds), cancellationToken: cancellationToken);
                    var status = await MatchmakerService.Instance.GetTicketAsync(ticketId);
                    // Each change once in the log: shows where a search hangs (rules, allocator, hosting type).
                    var text = status == null ? "no status" : $"{status.Type?.Name}: {Describe(status.Value)}";
                    if (text != lastStatus) Debug.Log($"Matchmaking ticket {ticketId}: {lastStatus = text}");
                    if (status?.Value is not IpPortAssignment assignment) continue;

                    switch (assignment.Status)
                    {
                        case IpPortAssignment.StatusOptions.Found:
                            if (string.IsNullOrEmpty(assignment.Ip) || assignment.Port == null)
                                throw new InvalidOperationException("The matchmaker found a match but gave no server address.");
                            done = true;
                            progress?.Report(MatchmakingStatus.Connecting);
                            return new MatchAssignment(assignment.Ip, (ushort)assignment.Port.Value, assignment.MatchId,
                                AuthenticationService.Instance.PlayerId);
                        case IpPortAssignment.StatusOptions.InProgress:
                            // A match id means players are matched and the server is starting.
                            progress?.Report(string.IsNullOrEmpty(assignment.MatchId) ? MatchmakingStatus.Searching : MatchmakingStatus.ServerStarting);
                            break;
                        case IpPortAssignment.StatusOptions.Failed:
                            done = true;
                            throw new InvalidOperationException($"Matchmaking failed: {assignment.Message}");
                        case IpPortAssignment.StatusOptions.Timeout:
                            done = true;
                            throw new TimeoutException("No match found in time.");
                    }
                }
            }
            finally
            {
                // Leaving the queue (cancel or error): the ticket must not stay in it.
                if (!done && owner) DeleteTicket(ticketId);
            }
        }

        private static string Describe(object assignment) => assignment switch
        {
            IpPortAssignment a => $"{a.Status} match={a.MatchId} {a.Ip}:{a.Port} {a.Message}",
            MultiplayAssignment a => $"{a.Status} match={a.MatchId} {a.Message}",
            null => "none",
            _ => assignment.ToString(),
        };

        private static void DeleteTicket(string ticketId)
        {
            MatchmakerService.Instance.DeleteTicketAsync(ticketId).AsUniTask().Forget(
                e => Debug.LogWarning($"Matchmaking: could not delete ticket {ticketId}: {e.Message}"));
        }

        /// <summary>The player's public IP, for server placement; null if it cannot be found (Edgegap then picks a default location).</summary>
        public static async UniTask<string> PublicIpAsync(CancellationToken cancellationToken)
        {
            using var web = UnityWebRequest.Get(PublicIpUrl);
            web.timeout = 5;
            try
            {
                await web.SendWebRequest().WithCancellation(cancellationToken);
                return web.result == UnityWebRequest.Result.Success ? web.downloadHandler.text.Trim() : null;
            }
            catch (UnityWebRequestException e)
            {
                Debug.LogWarning($"Matchmaking: public IP lookup failed ({e.Message}); the server location may be far away.");
                return null;
            }
        }
    }
}
