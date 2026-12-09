using System;
using System.Collections.Generic;
using System.Threading;
using Cysharp.Threading.Tasks;
using Unity.Services.Authentication;
using Unity.Services.Multiplayer;

namespace Chopper.Services.Sessions
{
    /// <summary>One custom game in the server browser.</summary>
    public readonly struct CustomGameListing
    {
        public string Id { get; }
        public string Name { get; }
        /// <summary>The map's scene name.</summary>
        public string Map { get; }
        /// <summary>"ffa", "tdm" or "ctn".</summary>
        public string Mode { get; }
        public int Players { get; }
        public int MaxPlayers { get; }

        public CustomGameListing(string id, string name, string map, string mode, int players, int maxPlayers)
        {
            Id = id ?? "";
            Name = name ?? "";
            Map = map ?? "";
            Mode = mode ?? "";
            Players = players;
            MaxPlayers = maxPlayers;
        }
    }

    /// <summary>What the host picks for a custom game.</summary>
    public readonly struct CustomGameSettings
    {
        public string Name { get; }
        public string Map { get; }
        public string Mode { get; }
        public int MaxPlayers { get; }

        public CustomGameSettings(string name, string map, string mode, int maxPlayers)
        {
            Name = name ?? "";
            Map = map ?? "";
            Mode = mode ?? "";
            MaxPlayers = maxPlayers;
        }
    }

    /// <summary>
    /// Custom games (lobby step 6, Docs/LobbyDesign.md): a player hosts on their PC through Unity Relay and the game is
    /// listed in the server browser; others join it from the list. The netcode worlds must exist first (the caller makes
    /// them): the Multiplayer package's Netcode for Entities handler sets up the Relay drivers on them, the host listens
    /// and connects to itself, a joiner connects to the host.
    /// </summary>
    public interface ICustomGameService
    {
        /// <summary>Lists open public custom games (newest first).</summary>
        UniTask<IReadOnlyList<CustomGameListing>> ListAsync(CancellationToken cancellationToken);
        /// <summary>Creates and lists the game, with Relay on the existing server and client worlds.</summary>
        UniTask HostAsync(CustomGameSettings settings, CancellationToken cancellationToken);
        /// <summary>Joins a listed game with the existing client world.</summary>
        UniTask JoinAsync(string id, CancellationToken cancellationToken);
        /// <summary>Leaves the current game (the host's leave closes it). No-op without one.</summary>
        UniTask LeaveAsync();
        bool InGame { get; }
        /// <summary>The current game's id (friends join it by this); "" without one.</summary>
        string GameId { get; }
        /// <summary>The signed-in player's Unity id (server-side progress); "" when not signed in.</summary>
        string PlayerId { get; }
    }

    /// <summary>Unity Multiplayer Sessions (Lobby + Relay) for <see cref="ICustomGameService"/>.</summary>
    public sealed class UnityCustomGameService : ICustomGameService
    {
        /// <summary>Session type: keeps custom games apart from any other session the project makes.</summary>
        public const string SessionType = "chopper-custom";
        public const string MapKey = "map";
        public const string ModeKey = "mode";
        /// <summary>Public lobbies are queried by an indexed string property.</summary>
        private const PropertyIndex MapIndex = PropertyIndex.String1;
        private const PropertyIndex ModeIndex = PropertyIndex.String2;

        private ISession _session;

        public bool InGame => _session != null;
        public string GameId => _session?.Id ?? "";
        public string PlayerId => AuthenticationService.Instance.IsSignedIn ? AuthenticationService.Instance.PlayerId : "";

        public async UniTask<IReadOnlyList<CustomGameListing>> ListAsync(CancellationToken cancellationToken)
        {
            RequireSignIn();
            var results = await MultiplayerService.Instance.QuerySessionsAsync(new QuerySessionsOptions { Count = 50 }, cancellationToken);
            var list = new List<CustomGameListing>();
            foreach (var info in results.Sessions)
            {
                if (info == null || info.IsLocked) continue;
                list.Add(new CustomGameListing(info.Id, info.Name, Property(info, MapKey), Property(info, ModeKey),
                    info.MaxPlayers - info.AvailableSlots, info.MaxPlayers));
            }
            return list;
        }

        public async UniTask HostAsync(CustomGameSettings settings, CancellationToken cancellationToken)
        {
            RequireSignIn();
            await LeaveAsync();
            var options = new SessionOptions
            {
                Type = SessionType,
                Name = string.IsNullOrWhiteSpace(settings.Name) ? "CUSTOM GAME" : settings.Name.Trim(),
                MaxPlayers = Math.Max(2, settings.MaxPlayers),
                IsPrivate = false,
                SessionProperties = new Dictionary<string, SessionProperty>
                {
                    [MapKey] = new(settings.Map, VisibilityPropertyOptions.Public, MapIndex),
                    [ModeKey] = new(settings.Mode, VisibilityPropertyOptions.Public, ModeIndex),
                },
            }.WithRelayNetwork();
            _session = await MultiplayerService.Instance.CreateSessionAsync(options, cancellationToken);
        }

        public async UniTask JoinAsync(string id, CancellationToken cancellationToken)
        {
            RequireSignIn();
            await LeaveAsync();
            _session = await MultiplayerService.Instance.JoinSessionByIdAsync(id, new JoinSessionOptions { Type = SessionType },
                cancellationToken);
        }

        public async UniTask LeaveAsync()
        {
            var session = _session;
            _session = null;
            if (session == null) return;
            try
            {
                await session.LeaveAsync();
            }
            catch (Exception e)
            {
                UnityEngine.Debug.LogWarning($"[Custom] Leaving the session failed: {e.Message}");
            }
        }

        private static string Property(ISessionInfo info, string key) =>
            info.Properties != null && info.Properties.TryGetValue(key, out var value) && value != null ? value.Value : "";

        private static void RequireSignIn()
        {
            if (!AuthenticationService.Instance.IsSignedIn)
                throw new InvalidOperationException("Not signed in to Unity services: custom games need a sign-in.");
        }
    }
}
