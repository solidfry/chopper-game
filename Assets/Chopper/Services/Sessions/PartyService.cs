using System;
using System.Collections.Generic;
using System.Globalization;
using System.Threading;
using Cysharp.Threading.Tasks;
using Unity.Services.Authentication;
using Unity.Services.Multiplayer;

namespace Chopper.Services.Sessions
{
    /// <summary>One player in the party, as the social panel and the leader's ticket see them.</summary>
    public readonly struct PartyMember
    {
        /// <summary>Unity player id: the matchmaker ticket lists every member by it.</summary>
        public readonly string PlayerId;
        public readonly string Name;
        public readonly ulong SteamId;
        public readonly bool IsLeader;
        public readonly bool IsLocal;
        /// <summary>The member's public IP (server placement), "" when not known.</summary>
        public readonly string Ip;

        public PartyMember(string playerId, string name, ulong steamId, bool isLeader, bool isLocal, string ip)
        {
            PlayerId = playerId ?? "";
            Name = name ?? "";
            SteamId = steamId;
            IsLeader = isLeader;
            IsLocal = isLocal;
            Ip = ip ?? "";
        }
    }

    /// <summary>
    /// A party: friends who queue together (owner, 9 Dec). Members invite friends (Steam), the leader searches, and one
    /// matchmaker ticket holds every member, so they land on the same server. Members follow the leader's ticket
    /// (<see cref="TicketId"/>). Unity Multiplayer Sessions: a private session with no network, joined by its code.
    /// </summary>
    public interface IPartyService
    {
        bool InParty { get; }
        bool IsLeader { get; }
        /// <summary>The code friends join with (Steam invite and "Join game"); "" without a party.</summary>
        string Code { get; }
        IReadOnlyList<PartyMember> Members { get; }
        /// <summary>The leader's matchmaker ticket while the party searches; "" otherwise.</summary>
        string TicketId { get; }
        /// <summary>Members, ticket or leader changed (also when the party ends).</summary>
        event Action Changed;

        /// <summary>Makes a party with this player as leader, if not in one. Returns its code.</summary>
        UniTask<string> EnsureAsync(string name, ulong steamId, CancellationToken cancellationToken);
        UniTask JoinAsync(string code, string name, ulong steamId, CancellationToken cancellationToken);
        UniTask LeaveAsync();
        /// <summary>Leader: tells the members the search started (or stopped: "").</summary>
        UniTask PublishTicketAsync(string ticketId);
    }

    /// <summary>Unity Multiplayer Sessions for <see cref="IPartyService"/>.</summary>
    public sealed class UnityPartyService : IPartyService
    {
        public const string SessionType = "chopper-party";
        public const int MaxSize = 4;
        private const string NameKey = "name";
        private const string SteamKey = "steam";
        private const string IpKey = "ip";
        private const string TicketKey = "ticket";

        private ISession _session;
        private readonly List<PartyMember> _members = new();

        public bool InParty => _session != null;
        public bool IsLeader => _session != null && _session.IsHost;
        public string Code => _session?.Code ?? "";
        public IReadOnlyList<PartyMember> Members => _members;
        public string TicketId { get; private set; } = "";
        public event Action Changed;

        public async UniTask<string> EnsureAsync(string name, ulong steamId, CancellationToken cancellationToken)
        {
            if (_session != null) return Code;
            RequireSignIn();
            var options = new SessionOptions
            {
                Type = SessionType,
                Name = "PARTY",
                MaxPlayers = MaxSize,
                IsPrivate = true,
                PlayerProperties = Properties(name, steamId),
            };
            Use(await MultiplayerService.Instance.CreateSessionAsync(options, cancellationToken));
            ShareIpAsync().Forget();
            return Code;
        }

        public async UniTask JoinAsync(string code, string name, ulong steamId, CancellationToken cancellationToken)
        {
            RequireSignIn();
            await LeaveAsync();
            var options = new JoinSessionOptions { Type = SessionType, PlayerProperties = Properties(name, steamId) };
            Use(await MultiplayerService.Instance.JoinSessionByCodeAsync(code, options, cancellationToken));
            ShareIpAsync().Forget();
        }

        /// <summary>The public IP goes on this member, for the leader's ticket (Edgegap places the server near the players).</summary>
        private async UniTaskVoid ShareIpAsync()
        {
            try
            {
                await SetIpAsync(await Matchmaking.UnityMatchmakingService.PublicIpAsync(CancellationToken.None));
            }
            catch (Exception e)
            {
                UnityEngine.Debug.LogWarning($"[Party] Could not share the IP: {e.Message}");
            }
        }

        public async UniTask LeaveAsync()
        {
            var session = _session;
            if (session == null) return;
            Use(null);
            try
            {
                await session.LeaveAsync();
            }
            catch (Exception e)
            {
                UnityEngine.Debug.LogWarning($"[Party] Leaving failed: {e.Message}");
            }
        }

        private async UniTask SetIpAsync(string ip)
        {
            if (_session == null || string.IsNullOrEmpty(ip)) return;
            _session.CurrentPlayer.SetProperty(IpKey, new PlayerProperty(ip, VisibilityPropertyOptions.Member));
            await _session.SaveCurrentPlayerDataAsync();
        }

        public async UniTask PublishTicketAsync(string ticketId)
        {
            if (_session == null || !_session.IsHost) return;
            TicketId = ticketId ?? "";
            var host = _session.AsHost();
            host.SetProperty(TicketKey, new SessionProperty(TicketId, VisibilityPropertyOptions.Member));
            await host.SavePropertiesAsync();
            Changed?.Invoke();
        }

        private static Dictionary<string, PlayerProperty> Properties(string name, ulong steamId) => new()
        {
            [NameKey] = new PlayerProperty(name ?? "", VisibilityPropertyOptions.Member),
            [SteamKey] = new PlayerProperty(steamId.ToString(CultureInfo.InvariantCulture), VisibilityPropertyOptions.Member),
        };

        private void Use(ISession session)
        {
            if (_session != null)
            {
                _session.Changed -= Read;
                _session.RemovedFromSession -= OnRemoved;
                _session.Deleted -= OnRemoved;
            }
            _session = session;
            if (_session != null)
            {
                _session.Changed += Read;
                _session.RemovedFromSession += OnRemoved;
                _session.Deleted += OnRemoved;
            }
            Read();
        }

        /// <summary>Kicked, or the party closed: no party.</summary>
        private void OnRemoved() => Use(null);

        private void Read()
        {
            _members.Clear();
            if (_session == null)
            {
                TicketId = "";
                Changed?.Invoke();
                return;
            }
            var local = AuthenticationService.Instance.IsSignedIn ? AuthenticationService.Instance.PlayerId : "";
            foreach (var player in _session.Players)
            {
                if (player == null) continue;
                ulong.TryParse(Value(player.Properties, SteamKey), NumberStyles.None, CultureInfo.InvariantCulture, out var steam);
                _members.Add(new PartyMember(player.Id, Value(player.Properties, NameKey), steam, player.Id == _session.Host,
                    player.Id == local, Value(player.Properties, IpKey)));
            }
            // Members read the leader's ticket; the leader keeps the one it published.
            if (!_session.IsHost)
                TicketId = _session.Properties != null && _session.Properties.TryGetValue(TicketKey, out var ticket) && ticket != null
                    ? ticket.Value ?? "" : "";
            Changed?.Invoke();
        }

        private static string Value(IReadOnlyDictionary<string, PlayerProperty> properties, string key) =>
            properties != null && properties.TryGetValue(key, out var value) && value != null ? value.Value ?? "" : "";

        private static void RequireSignIn()
        {
            if (!AuthenticationService.Instance.IsSignedIn)
                throw new InvalidOperationException("Not signed in to Unity services: a party needs a sign-in.");
        }
    }
}
