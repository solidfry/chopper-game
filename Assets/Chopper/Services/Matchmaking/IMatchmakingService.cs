using System;
using System.Collections.Generic;
using System.Threading;
using Cysharp.Threading.Tasks;

namespace Chopper.Services.Matchmaking
{
    /// <summary>Matchmaker queues (Docs/MultiplayerOverhaulPlan.md section 4).</summary>
    public static class MatchQueues
    {
        public const string QuickPlay = "quickplay";
        public const string FreeForAll = "ffa";
        public const string TeamDeathmatch = "tdm";
        public const string CaptureTheNuke = "ctn";
    }

    public enum MatchmakingStatus
    {
        Searching,
        ServerStarting,
        Connecting,
    }

    /// <summary>What the player asks for. The loadout is sent so the server can validate it before spawn.</summary>
    public readonly struct MatchRequest
    {
        public string Queue { get; }
        public ushort ChassisId { get; }
        public IReadOnlyList<ushort> Modules { get; }
        /// <summary>The pilot (0 = none). In the ticket so rules can later balance teams by pilot.</summary>
        public ushort PilotId { get; }

        /// <summary>The other party members (owner, 9 Dec: queue together); empty when alone. One ticket holds them all.</summary>
        public IReadOnlyList<PartyTicketPlayer> Party { get; }

        public MatchRequest(string queue, ushort chassisId, IReadOnlyList<ushort> modules, ushort pilotId = 0,
            IReadOnlyList<PartyTicketPlayer> party = null)
        {
            Party = party ?? Array.Empty<PartyTicketPlayer>();
            PilotId = pilotId;
            Queue = queue;
            ChassisId = chassisId;
            Modules = modules ?? Array.Empty<ushort>();
        }
    }

    /// <summary>Another party member on the leader's ticket: Unity player id and public IP ("" = not known).</summary>
    public readonly struct PartyTicketPlayer
    {
        public string PlayerId { get; }
        public string Ip { get; }

        public PartyTicketPlayer(string playerId, string ip)
        {
            PlayerId = playerId ?? "";
            Ip = ip ?? "";
        }
    }

    /// <summary>Where to connect.</summary>
    public readonly struct MatchAssignment
    {
        public string Address { get; }
        public ushort Port { get; }
        /// <summary>Session id, kept for "Rejoin" after a crash or disconnect.</summary>
        public string SessionId { get; }
        /// <summary>The signed-in player's Unity id (the match server keeps their progress under it); "" for a local match.</summary>
        public string PlayerId { get; }

        public MatchAssignment(string address, ushort port, string sessionId, string playerId = "")
        {
            PlayerId = playerId ?? "";
            Address = address;
            Port = port;
            SessionId = sessionId;
        }
    }

    public interface IMatchmakingService
    {
        /// <summary>
        /// Finds or starts a match. Cancel to leave the queue. <paramref name="ticketCreated"/> gets the ticket id once
        /// it is in the queue (a party leader passes it to the members).
        /// </summary>
        UniTask<MatchAssignment> FindMatchAsync(MatchRequest request, IProgress<MatchmakingStatus> progress,
            CancellationToken cancellationToken, Action<string> ticketCreated = null);

        /// <summary>
        /// A party member: waits on the leader's ticket (this player is on it) for the same server. Cancel stops waiting;
        /// the ticket stays (the leader owns it).
        /// </summary>
        UniTask<MatchAssignment> FollowTicketAsync(string ticketId, IProgress<MatchmakingStatus> progress,
            CancellationToken cancellationToken);
    }

    /// <summary>
    /// Dev only: "finds" the local server. Used until the Unity Matchmaker + Edgegap allocator is set up.
    /// </summary>
    public sealed class LocalMatchmakingService : IMatchmakingService
    {
        public const ushort DefaultPort = 7979;

        public UniTask<MatchAssignment> FollowTicketAsync(string ticketId, IProgress<MatchmakingStatus> progress,
            CancellationToken cancellationToken) => FindMatchAsync(default, progress, cancellationToken);

        public UniTask<MatchAssignment> FindMatchAsync(MatchRequest request, IProgress<MatchmakingStatus> progress,
            CancellationToken cancellationToken, Action<string> ticketCreated = null)
        {
            cancellationToken.ThrowIfCancellationRequested();
            progress?.Report(MatchmakingStatus.Connecting);
            return UniTask.FromResult(new MatchAssignment("127.0.0.1", DefaultPort, sessionId: "local"));
        }
    }
}
