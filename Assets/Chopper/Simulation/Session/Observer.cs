using Unity.Entities;

namespace Chopper.Simulation.Session
{
    /// <summary>Client world singleton: this client watches the match and does not play (Docs/SpectatorDesign.md).</summary>
    public struct ObserveMatch : IComponentData
    {
    }

    /// <summary>
    /// Server: on a connection that only watches. It has no <see cref="PlayerId"/>, so it gets no chopper, team, score
    /// or XP, takes no player slot and does not keep the server running.
    /// </summary>
    public struct Observer : IComponentData
    {
    }

    /// <summary>Server: this observer got the scoreboard (<see cref="Match.MatchScoreSystem"/>).</summary>
    public struct ObserverGreeted : IComponentData
    {
    }

    public static class ObserverRules
    {
        /// <summary>Each observer costs the server one more snapshot stream.</summary>
        public const int MaxObservers = 4;

        public static bool HasRoom(int observers) => observers < MaxObservers;
    }
}
