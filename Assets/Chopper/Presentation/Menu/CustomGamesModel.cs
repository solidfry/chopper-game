using System;
using System.Collections.Generic;
using System.Threading;
using Chopper.Services.Sessions;
using Chopper.Simulation.Match;
using Chopper.Simulation.Session;
using Cysharp.Threading.Tasks;
using UnityEngine;

namespace Chopper.Presentation.Menu
{
    /// <summary>A map or mode choice for the HOST form.</summary>
    public readonly struct CustomGameChoice
    {
        public readonly string Id;
        public readonly string Label;

        public CustomGameChoice(string id, string label)
        {
            Id = id ?? "";
            Label = label ?? "";
        }
    }

    /// <summary>
    /// The CUSTOM GAMES page (lobby step 6, Docs/LobbyDesign.md): the server browser (open custom games, REFRESH, JOIN)
    /// and the HOST form (name, map, mode). Hosting makes the server and client worlds here, then Relay
    /// (<see cref="ICustomGameService"/>) connects them; the host's server holds a custom lobby (the host presses START
    /// and adds bots). Joining makes a client world and connects through Relay. Either way the map then loads.
    /// No scene code: scene changes go through <see cref="Bridge.PresentationContext"/>.
    /// </summary>
    public sealed class CustomGamesModel
    {
        /// <summary>Most characters in a game name.</summary>
        public const int MaxNameLength = 32;

        private readonly Bridge.PresentationContext _context;
        private readonly List<CustomGameListing> _games = new();
        private readonly List<CustomGameChoice> _maps = new();
        private readonly List<CustomGameChoice> _modes = new();
        private CancellationTokenSource _work;

        public CustomGamesModel(Bridge.PresentationContext context)
        {
            _context = context;
            var config = context.Config;
            if (config != null && config.Maps != null)
                foreach (var map in config.Maps.Maps)
                    if (map != null && !string.IsNullOrEmpty(map.Scene) && map.InMatchPool)
                        _maps.Add(new CustomGameChoice(map.Scene, string.IsNullOrEmpty(map.DisplayName) ? map.Scene : map.DisplayName));
            if (config != null && config.Modes != null)
                foreach (var mode in config.Modes.Modes)
                    if (mode != null && mode.Available && !string.IsNullOrEmpty(mode.Id) && mode.Id != "quickplay")
                        _modes.Add(new CustomGameChoice(mode.Id, mode.DisplayName));
            if (_modes.Count == 0) _modes.Add(new CustomGameChoice("ffa", "Free For All"));
        }

        public IReadOnlyList<CustomGameListing> Games => _games;
        public IReadOnlyList<CustomGameChoice> Maps => _maps;
        public IReadOnlyList<CustomGameChoice> Modes => _modes;
        /// <summary>Custom games need the service and a sign-in (Unity services).</summary>
        public bool Available => _context.CustomGames != null;
        /// <summary>Signed in to Unity services, so the list can be read (the Home panel asks only then: no error toast offline).</summary>
        public bool SignedIn => Available && !string.IsNullOrEmpty(_context.CustomGames.PlayerId);
        public bool Busy { get; private set; }
        /// <summary>One line for the page ("" = nothing to say).</summary>
        public string Status { get; private set; } = "";

        public event Action Changed;

        /// <summary>Map label for a scene name (the scene itself when not in the catalog).</summary>
        public string MapLabel(string scene)
        {
            foreach (var map in _maps)
                if (map.Id == scene) return map.Label;
            return scene;
        }

        public string ModeLabel(string id)
        {
            foreach (var mode in _modes)
                if (mode.Id == id) return mode.Label;
            return string.IsNullOrEmpty(id) ? "" : id.ToUpperInvariant();
        }

        public void Refresh()
        {
            if (!Available || Busy) return;
            RunAsync(RefreshAsync).Forget();
        }

        public void Host(string name, string mapScene, string modeId)
        {
            if (!Available || Busy || string.IsNullOrEmpty(mapScene)) return;
            RunAsync(token => HostAsync(name, mapScene, modeId, token)).Forget();
        }

        public void Join(int index)
        {
            if (!Available || Busy || index < 0 || index >= _games.Count) return;
            var game = _games[index];
            RunAsync(token => JoinAsync(game, token)).Forget();
        }

        /// <summary>
        /// Joins a game by its id (a friend's game from the social panel or Steam's "Join game"): finds it in the open
        /// list for its map and mode, then joins as from the list.
        /// </summary>
        public void JoinById(string id)
        {
            if (!Available || Busy || string.IsNullOrEmpty(id)) return;
            RunAsync(token => JoinByIdAsync(id, token)).Forget();
        }

        private async UniTask JoinByIdAsync(string id, CancellationToken token)
        {
            SetStatus("FINDING YOUR FRIEND'S GAME");
            var games = await _context.CustomGames.ListAsync(token);
            _games.Clear();
            _games.AddRange(games);
            foreach (var game in games)
                if (game.Id == id)
                {
                    await JoinAsync(game, token);
                    return;
                }
            SetStatus("THAT GAME IS FULL OR CLOSED");
        }

        /// <summary>The page closed: stop a list request (hosting and joining go on into the match).</summary>
        public void Cancel()
        {
            if (Busy && _work != null && Status == "SCANNING") _work.Cancel();
        }

        private async UniTask RefreshAsync(CancellationToken token)
        {
            SetStatus("SCANNING");
            var games = await _context.CustomGames.ListAsync(token);
            _games.Clear();
            _games.AddRange(games);
            SetStatus(_games.Count == 0 ? "NO OPEN GAMES: HOST ONE" : "");
        }

        private async UniTask HostAsync(string name, string mapScene, string modeId, CancellationToken token)
        {
            SetStatus("OPENING RELAY");
            var identity = _context.Identity;
            if (!LocalSession.CreateHost(TeamRules.ParseMode(modeId), Account(), identity?.DisplayName, identity?.SteamId ?? 0))
                throw new InvalidOperationException("A match is already running.");
            try
            {
                var settings = new CustomGameSettings(Clean(name), mapScene, modeId, MaxPlayers(modeId));
                await _context.CustomGames.HostAsync(settings, token);
            }
            catch
            {
                LocalSession.Stop();
                throw;
            }
            LoadMap(mapScene, modeId);
        }

        private async UniTask JoinAsync(CustomGameListing game, CancellationToken token)
        {
            if (string.IsNullOrEmpty(game.Map)) throw new InvalidOperationException("That game has no map.");
            SetStatus("JOINING " + game.Name.ToUpperInvariant());
            var identity = _context.Identity;
            if (!LocalSession.CreateClient(Account(), identity?.DisplayName, identity?.SteamId ?? 0))
                throw new InvalidOperationException("A match is already running.");
            try
            {
                await _context.CustomGames.JoinAsync(game.Id, token);
            }
            catch
            {
                LocalSession.Stop();
                throw;
            }
            LoadMap(game.Map, game.Mode);
        }

        private void LoadMap(string scene, string modeId)
        {
            // The load screen's briefing shows the saved mode.
            _context.LoadoutChoices.MatchMode = modeId;
            SetStatus("LOADING MAP");
            _context.LoadMatch(scene, false, label: "CUSTOM // " + Flow.SceneFlow.Pretty(scene));
        }

        /// <summary>Players a custom game takes: the lobby size of its mode (8, or 4 per team).</summary>
        private static int MaxPlayers(string modeId)
        {
            var mode = TeamRules.ParseMode(modeId);
            return LobbyClock.Size(mode, 2, MatchRules.Default.Lobby);
        }

        private string Clean(string name)
        {
            name = (name ?? "").Trim();
            if (name.Length == 0)
            {
                var host = _context.Identity?.DisplayName;
                name = string.IsNullOrEmpty(host) ? "CUSTOM GAME" : host + "'S GAME";
            }
            return name.Length > MaxNameLength ? name.Substring(0, MaxNameLength) : name;
        }

        /// <summary>The Unity account id, for server-side progress ("" = none).</summary>
        private string Account() => _context.CustomGames?.PlayerId ?? "";

        private async UniTaskVoid RunAsync(Func<CancellationToken, UniTask> work)
        {
            _work?.Dispose();
            _work = new CancellationTokenSource();
            Busy = true;
            Changed?.Invoke();
            try
            {
                await work(_work.Token);
            }
            catch (OperationCanceledException)
            {
                SetStatus("");
            }
            catch (Exception e)
            {
                Debug.LogWarning($"[Custom] {e}");
                SetStatus("FAILED: " + e.Message.ToUpperInvariant());
                _context.Notify("Custom game failed", e.Message, Flow.NoticeKind.Error, 7f);
            }
            finally
            {
                Busy = false;
                Changed?.Invoke();
            }
        }

        private void SetStatus(string status)
        {
            Status = status ?? "";
            Changed?.Invoke();
        }
    }
}
