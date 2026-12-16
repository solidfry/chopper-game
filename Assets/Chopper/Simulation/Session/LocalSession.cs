using System;
using Unity.Collections;
using System.Collections.Generic;
using Unity.Entities;
using Unity.NetCode;
using Unity.Networking.Transport;

namespace Chopper.Simulation.Session
{
    /// <summary>
    /// Starts a match from a menu scene (the hangar): <see cref="ChopperBootstrap"/> gives menus only a local world, so
    /// leaving a menu needs a server and a client world. Makes both, has the server listen and the client connect on
    /// the loopback, and removes the menu's local world. Load the gameplay scene after this: its subscene loads into the
    /// new worlds. Same result as starting the editor in a gameplay scene. <see cref="Join"/> makes only a client world
    /// that connects to a hosted server (the address the matchmaker gave).
    /// </summary>
    public static class LocalSession
    {
        /// <summary>
        /// <see cref="Start"/> in two steps for <c>SceneFlow</c> (one per frame under the cover): the server world, then the
        /// client world. Making both in one frame froze the load screen for about 0.5 s (profiled 27 Nov). Returns a step
        /// function: true when done. Does nothing if a server or client world already runs.
        /// </summary>
        public static System.Func<bool> StartInSteps(ushort port = ChopperBootstrap.LocalPort)
        {
            var step = 0;
            World server = null;
            return () =>
            {
                if (step == 0)
                {
                    step = 1;
                    foreach (var world in World.All)
                        if (world.IsServer() || world.IsClient()) return true;
                    ClientServerBootstrap.AutoConnectPort = 0;
                    server = ClientServerBootstrap.CreateServerWorld("ServerWorld");
                    var listen = server.EntityManager.CreateEntity(typeof(NetworkStreamRequestListen));
                    server.EntityManager.SetComponentData(listen, new NetworkStreamRequestListen { Endpoint = NetworkEndpoint.AnyIpv4.WithPort(port) });
                    return false;
                }
                if (step == 1)
                {
                    step = 2;
                    var menuWorlds = new List<World>();
                    foreach (var world in World.All)
                        if ((world.Flags & WorldFlags.Game) == WorldFlags.Game && world != server) menuWorlds.Add(world);
                    var client = ClientServerBootstrap.CreateClientWorld("ClientWorld");
                    foreach (var world in menuWorlds) world.Dispose();
                    var connect = client.EntityManager.CreateEntity(typeof(NetworkStreamRequestConnect));
                    client.EntityManager.SetComponentData(connect, new NetworkStreamRequestConnect { Endpoint = NetworkEndpoint.LoopbackIpv4.WithPort(port) });
                    AddThinClients(port);
                    World.DefaultGameObjectInjectionWorld = server;
                }
                return true;
            };
        }

        /// <summary>False if a server or client world is already running (nothing is changed then).</summary>
        public static bool Start(ushort port = ChopperBootstrap.LocalPort)
        {
            foreach (var world in World.All)
                if (world.IsServer() || world.IsClient()) return false;

            var menuWorlds = new List<World>();
            foreach (var world in World.All)
                if ((world.Flags & WorldFlags.Game) == WorldFlags.Game) menuWorlds.Add(world);

            // Listen and connect only by the requests below. A port left from the start-up bootstrap (the editor started
            // in a gameplay scene) would make the new worlds listen and connect a second time.
            ClientServerBootstrap.AutoConnectPort = 0;
            var server = ClientServerBootstrap.CreateServerWorld("ServerWorld");
            var client = ClientServerBootstrap.CreateClientWorld("ClientWorld");
            foreach (var world in menuWorlds) world.Dispose();

            var listen = server.EntityManager.CreateEntity(typeof(NetworkStreamRequestListen));
            server.EntityManager.SetComponentData(listen, new NetworkStreamRequestListen { Endpoint = NetworkEndpoint.AnyIpv4.WithPort(port) });
            var connect = client.EntityManager.CreateEntity(typeof(NetworkStreamRequestConnect));
            client.EntityManager.SetComponentData(connect, new NetworkStreamRequestConnect { Endpoint = NetworkEndpoint.LoopbackIpv4.WithPort(port) });
            AddThinClients(port);

            World.DefaultGameObjectInjectionWorld = server;
            return true;
        }

        /// <summary>
        /// Editor: the thin clients set in Multiplayer → Play Mode Tools (test players with no rendering). The start-up
        /// bootstrap makes them only when the editor starts in a gameplay scene, so a match started from a menu adds them
        /// here. Made before the gameplay scene loads, so its subscene (with the spawner) loads into them too. NetCode
        /// connects a new thin world by itself only after the main client has an address; here the client has not
        /// connected yet, so each thin world gets one connect request (a second one throws "already initiated").
        /// </summary>
        private static void AddThinClients(ushort port)
        {
#if UNITY_EDITOR
            for (var i = 0; i < ClientServerBootstrap.RequestedNumThinClients; i++)
            {
                var thin = ClientServerBootstrap.CreateThinClientWorld();
                if (HasConnection(thin)) continue;
                var request = thin.EntityManager.CreateEntity(typeof(NetworkStreamRequestConnect));
                thin.EntityManager.SetComponentData(request, new NetworkStreamRequestConnect { Endpoint = NetworkEndpoint.LoopbackIpv4.WithPort(port) });
            }
#endif
        }

#if UNITY_EDITOR
        private static bool HasConnection(World world)
        {
            using var query = world.EntityManager.CreateEntityQuery(ComponentType.ReadOnly<NetworkStreamConnection>());
            return !query.IsEmpty;
        }
#endif

        /// <summary>
        /// Makes and removes one client world, then one server world, one per call; true when done. The first world of
        /// each kind costs far more than the next (Mono compiles every system's set-up: 400 ms against 25 ms in the
        /// editor), and <see cref="Join"/> and <see cref="CreateHost"/> run with a menu in view. Call it once per frame
        /// behind the first loading screen. The worlds never update. Does nothing while netcode worlds run.
        /// </summary>
        public static Func<bool> WarmUpInSteps()
        {
            var step = 0;
            return () =>
            {
                foreach (var world in World.All)
                    if (world.IsServer() || world.IsClient()) return true;

                ClientServerBootstrap.AutoConnectPort = 0;
                var menuWorld = World.DefaultGameObjectInjectionWorld;
                var warm = step++ == 0
                    ? ClientServerBootstrap.CreateClientWorld("WarmUpClient")
                    : ClientServerBootstrap.CreateServerWorld("WarmUpServer");
                warm.Dispose();
                World.DefaultGameObjectInjectionWorld = menuWorld;
                return step > 1;
            };
        }

        /// <summary>
        /// Online match: makes only a client world and connects it to a hosted server (Edgegap, from the matchmaker),
        /// and removes the menu's local world. Load the gameplay scene after this. False if netcode worlds already run or
        /// the address is not valid (nothing is changed then).
        /// </summary>
        /// <param name="accountId">The player's Unity account id, for server-side progress ("" or null = none).</param>
        /// <param name="displayName">Name shown to other players ("" = the pilot call sign).</param>
        /// <param name="steamId">Steam id for the avatar others see (0 = none).</param>
        public static bool Join(string address, ushort port, string accountId = null, string displayName = null, ulong steamId = 0,
            bool observe = false)
        {
            if (!NetworkEndpoint.TryParse(address, port, out var endpoint)) return false;
            if (!CreateClient(accountId, displayName, steamId)) return false;
            var client = ClientServerBootstrap.ClientWorld;
            if (observe && !ServerArgs.Flag("-spectate")) client.EntityManager.CreateSingleton<ObserveMatch>("ObserveMatch");
            var connect = client.EntityManager.CreateEntity(typeof(NetworkStreamRequestConnect));
            client.EntityManager.SetComponentData(connect, new NetworkStreamRequestConnect { Endpoint = endpoint });
            return true;
        }

        /// <summary>
        /// Custom game, joining (lobby step 6): only a client world, with no connect request; the Multiplayer package's
        /// Relay handler connects it (<c>ICustomGameService.JoinAsync</c>). False if netcode worlds already run.
        /// </summary>
        public static bool CreateClient(string accountId = null, string displayName = null, ulong steamId = 0)
        {
            foreach (var world in World.All)
                if (world.IsServer() || world.IsClient()) return false;
            var menuWorlds = new List<World>();
            foreach (var world in World.All)
                if ((world.Flags & WorldFlags.Game) == WorldFlags.Game) menuWorlds.Add(world);

            ClientServerBootstrap.AutoConnectPort = 0;
            var client = ClientServerBootstrap.CreateClientWorld("ClientWorld");
            foreach (var world in menuWorlds) world.Dispose();
            AddClaim(client, accountId, displayName, steamId);
            World.DefaultGameObjectInjectionWorld = client;
            return true;
        }

        /// <summary>
        /// Custom game, hosting (lobby step 6): a server and a client world with no listen or connect request; the
        /// Multiplayer package's Relay handler makes the drivers, listens and connects the host's client to its server
        /// (<c>ICustomGameService.HostAsync</c>). The server holds a custom lobby in <paramref name="mode"/>.
        /// False if netcode worlds already run.
        /// </summary>
        public static bool CreateHost(Match.MatchMode mode, string accountId = null, string displayName = null, ulong steamId = 0)
        {
            foreach (var world in World.All)
                if (world.IsServer() || world.IsClient()) return false;
            var menuWorlds = new List<World>();
            foreach (var world in World.All)
                if ((world.Flags & WorldFlags.Game) == WorldFlags.Game) menuWorlds.Add(world);

            ClientServerBootstrap.AutoConnectPort = 0;
            var server = ClientServerBootstrap.CreateServerWorld("ServerWorld");
            var client = ClientServerBootstrap.CreateClientWorld("ClientWorld");
            foreach (var world in menuWorlds) world.Dispose();
            server.EntityManager.CreateSingleton(new Match.CustomLobby { Mode = mode }, "CustomLobby");
            AddClaim(client, accountId, displayName, steamId);
            World.DefaultGameObjectInjectionWorld = server;
            return true;
        }

        private static void AddClaim(World client, string accountId, string displayName, ulong steamId)
        {
            // Account ids are 28 characters; anything longer is not one.
            var claim = new Progression.AccountClaim { SteamId = steamId };
            if (!string.IsNullOrEmpty(accountId) && accountId.Length <= 60) claim.Id = accountId;
            if (!string.IsNullOrEmpty(displayName)) claim.DisplayName.CopyFromTruncated(displayName);
            client.EntityManager.CreateSingleton(claim, "AccountClaim");
            // Test windows: "-spectate" with "-join IP:PORT" watches the match.
            if (ServerArgs.Flag("-spectate")) client.EntityManager.CreateSingleton<ObserveMatch>("ObserveMatch");
        }

        /// <summary>
        /// Leaves the match: removes every server, client and thin client world and makes a menu world again (what
        /// <see cref="ChopperBootstrap"/> gives a menu scene). Load the menu scene after this.
        /// </summary>
        public static void Stop()
        {
            var netcodeWorlds = new List<World>();
            foreach (var world in World.All)
                if (world.IsServer() || world.IsClient() || world.IsThinClient()) netcodeWorlds.Add(world);
            foreach (var world in netcodeWorlds) world.Dispose();

            foreach (var world in World.All)
                if ((world.Flags & WorldFlags.Game) == WorldFlags.Game) return;
            World.DefaultGameObjectInjectionWorld = ClientServerBootstrap.CreateLocalWorld("Default World");
        }
    }
}
