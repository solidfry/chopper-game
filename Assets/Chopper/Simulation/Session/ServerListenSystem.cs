using Unity.Entities;
using Unity.NetCode;
using Unity.Networking.Transport;
using UnityEngine;

namespace Chopper.Simulation.Session
{
    /// <summary>
    /// When a dedicated server opens its port. The bots' navigation grid is baked just after the map loads and stops
    /// the server once for 2-4 s. A message that a client sent before or during that stop waits in the queue, so its
    /// delay is measured as seconds; NetCode then starts the client clock far ahead and pulls it back in jumps ("Large
    /// serverTick prediction error", 13 Dec). Holding only the join was too late: the delay was measured already. With
    /// the port closed, clients retry the connection (about once a second) and measure nothing.
    /// </summary>
    public static class ListenHold
    {
        /// <summary>Longest wait, s (server time): a map without a grid must still let players in.</summary>
        public const double MaxSeconds = 15.0;
        /// <summary>Normal running after the grid is ready, s (server time): the server catches up first.</summary>
        public const double SettleSeconds = 0.5;

        public static bool Waits(bool mapReady, bool botsAllowed, bool gridReady, double sinceReady, double waited) =>
            waited < MaxSeconds && (!mapReady || (botsAllowed && !gridReady) || sinceReady < SettleSeconds);
    }

    /// <summary>Dedicated server: listens on <see cref="ServerArgs.Port"/> once <see cref="ListenHold"/> allows it.</summary>
    [WorldSystemFilter(WorldSystemFilterFlags.ServerSimulation)]
    public partial class ServerListenSystem : SystemBase
    {
        private double _started = -1.0;
        private double _readySince = -1.0;

        protected override void OnCreate()
        {
#if !UNITY_SERVER
            // The editor and player-hosted games listen through LocalSession or the bootstrap.
            Enabled = false;
#endif
        }

        protected override void OnUpdate()
        {
            var now = SystemAPI.Time.ElapsedTime;
            if (_started < 0.0) _started = now;
            var mapReady = SystemAPI.HasSingleton<ChopperSpawner>();
            var botsAllowed = SystemAPI.TryGetSingleton<Bots.BotFillRules>(out var fill) && fill.MaxBots > 0;
            var gridReady = SystemAPI.HasSingleton<Bots.NavGrid>();
            var ready = mapReady && (gridReady || !botsAllowed);
            if (!ready) _readySince = -1.0;
            else if (_readySince < 0.0) _readySince = now;
            if (ListenHold.Waits(mapReady, botsAllowed, gridReady, now - _readySince, now - _started)) return;

            var port = ServerArgs.Port(ChopperBootstrap.LocalPort);
            var listen = EntityManager.CreateEntity(typeof(NetworkStreamRequestListen));
            EntityManager.SetComponentData(listen, new NetworkStreamRequestListen { Endpoint = NetworkEndpoint.AnyIpv4.WithPort(port) });
            Debug.Log($"[Server] Port {port} open after {now - _started:0.0} s (map ready: {mapReady}, navigation grid: {gridReady}).");
            Enabled = false;
        }
    }
}
