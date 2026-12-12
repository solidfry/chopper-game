using Unity.Burst;
using Unity.Collections;
using Unity.Entities;
using Unity.NetCode;
using Chopper.Simulation.Loadout;

namespace Chopper.Simulation.Session
{
    /// <summary>Sent by a client when it is ready to play, with the loadout it wants (empty = default).</summary>
    public struct GoInGameRequest : IRpcCommand
    {
        public ushort ChassisId;
        public ulong Modules0;
        public ulong Modules1;
        public ushort SkinId;
        public ushort PilotId;
        /// <summary>The client's own progress claim (not trusted): see <see cref="Progression.PlayerProgress"/>.</summary>
        public int AccountXp;
        public int ChassisXp;
        public int PilotXp;
        /// <summary>The player's Unity account id ("" offline): see <see cref="Progression.PlayerAccount"/>.</summary>
        public FixedString64Bytes AccountId;
        /// <summary>As <see cref="Progression.AccountClaim.DisplayName"/> and <see cref="Progression.AccountClaim.SteamId"/>.</summary>
        public FixedString32Bytes DisplayName;
        public ulong SteamId;
    }

    /// <summary>Client: once connected, mark the connection in game and ask the server for a chopper.</summary>
    [BurstCompile]
    [WorldSystemFilter(WorldSystemFilterFlags.ClientSimulation | WorldSystemFilterFlags.ThinClientSimulation)]
    public partial struct GoInGameClientSystem : ISystem
    {
        [BurstCompile]
        public void OnCreate(ref SystemState state)
        {
            state.RequireForUpdate<ChopperSpawner>();
            state.RequireForUpdate(SystemAPI.QueryBuilder().WithAll<NetworkId>().WithNone<NetworkStreamInGame>().Build());
        }

        [BurstCompile]
        public void OnUpdate(ref SystemState state)
        {
            var hasChoice = SystemAPI.TryGetSingleton<LoadoutChoice>(out var chosen);
            var choice = hasChoice ? chosen.Code : default;
            var skin = hasChoice ? chosen.SkinId : (ushort)0;
            var hasAccount = SystemAPI.TryGetSingleton<Progression.AccountClaim>(out var account);
            var accountId = hasAccount ? account.Id : default;
            var ecb = new EntityCommandBuffer(Allocator.Temp);
            foreach (var (_, connection) in SystemAPI.Query<RefRO<NetworkId>>().WithNone<NetworkStreamInGame>().WithEntityAccess())
            {
                ecb.AddComponent<NetworkStreamInGame>(connection);
                var request = ecb.CreateEntity();
                ecb.AddComponent(request, new GoInGameRequest
                {
                    ChassisId = choice.ChassisId,
                    Modules0 = choice.Modules0,
                    Modules1 = choice.Modules1,
                    SkinId = skin,
                    PilotId = choice.PilotId,
                    AccountXp = hasChoice ? chosen.AccountXp : 0,
                    ChassisXp = hasChoice ? chosen.ChassisXp : 0,
                    PilotXp = hasChoice ? chosen.PilotXp : 0,
                    AccountId = accountId,
                    DisplayName = hasAccount ? account.DisplayName : default,
                    SteamId = hasAccount ? account.SteamId : 0,
                });
                ecb.AddComponent(request, new SendRpcCommandRequest { TargetConnection = connection });
                UnityEngine.Debug.Log("[Client] Connected; asking the server for a chopper.");
            }
            ecb.Playback(state.EntityManager);
        }
    }

    /// <summary>
    /// A dedicated server bakes the bots' navigation grid just after the map loads, which stops it once for 2-4 s. A player
    /// who joins then, or while the server catches up just after it, gets a clock jump ("Large serverTick prediction
    /// error"), so joins wait for the grid and then for <see cref="SettleSeconds"/> of normal running.
    /// </summary>
    public static class JoinHold
    {
        /// <summary>Longest wait, s (server time): a map without a grid must still let players in.</summary>
        public const double MaxSeconds = 10.0;
        /// <summary>Normal running after the grid is ready, s (server time).</summary>
        public const double SettleSeconds = 2.0;

        public static bool Waits(bool dedicated, bool botsAllowed, bool gridReady, double sinceGrid, double waited) =>
            dedicated && botsAllowed && (!gridReady || sinceGrid < SettleSeconds) && waited < MaxSeconds;
    }

    /// <summary>
    /// Server: accept the request and ask for a chopper for that connection (a <see cref="RespawnTimer"/> of 0 s).
    /// <see cref="ChopperRespawnSystem"/> picks the spawn point and spawns it, the same way as a respawn.
    /// </summary>
    [BurstCompile]
    [WorldSystemFilter(WorldSystemFilterFlags.ServerSimulation)]
    public partial struct GoInGameServerSystem : ISystem
    {
        private bool _dedicated;
        private double _firstRequest;
        private double _gridSince;

        // Not Burst: it reads Application.
        public void OnCreate(ref SystemState state)
        {
            _dedicated = UnityEngine.Application.isBatchMode;
            _firstRequest = -1.0;
            _gridSince = -1.0;
            state.RequireForUpdate<ChopperSpawner>();
        }

        [BurstCompile]
        public void OnUpdate(ref SystemState state)
        {
            var now = SystemAPI.Time.ElapsedTime;
            // Seen every tick, also before anyone asks: the settle time starts when the grid is ready.
            var gridReady = SystemAPI.HasSingleton<Bots.NavGrid>();
            if (!gridReady) _gridSince = -1.0;
            else if (_gridSince < 0.0) _gridSince = now;
            if (SystemAPI.QueryBuilder().WithAll<GoInGameRequest, ReceiveRpcCommandRequest>().Build().IsEmpty) return;

            if (_firstRequest < 0.0) _firstRequest = now;
            var botsAllowed = SystemAPI.TryGetSingleton<Bots.BotFillRules>(out var fill) && fill.MaxBots > 0;
            if (JoinHold.Waits(_dedicated, botsAllowed, gridReady, now - _gridSince, now - _firstRequest))
            {
                // Kept for a later tick: no "RPC not handled" warning.
                foreach (var waiting in SystemAPI.Query<RefRW<ReceiveRpcCommandRequest>>().WithAll<GoInGameRequest>())
                    waiting.ValueRW.Consume();
                return;
            }

            var ecb = new EntityCommandBuffer(Allocator.Temp);

            foreach (var (request, goInGame, requestEntity) in SystemAPI.Query<RefRO<ReceiveRpcCommandRequest>, RefRO<GoInGameRequest>>()
                         .WithEntityAccess())
            {
                var connection = request.ValueRO.SourceConnection;
                var networkId = SystemAPI.GetComponent<NetworkId>(connection).Value;
                ecb.AddComponent<NetworkStreamInGame>(connection);

                var loadout = new LoadoutCode
                {
                    ChassisId = goInGame.ValueRO.ChassisId,
                    Modules0 = goInGame.ValueRO.Modules0,
                    Modules1 = goInGame.ValueRO.Modules1,
                    PilotId = goInGame.ValueRO.PilotId,
                };
                var skinId = goInGame.ValueRO.SkinId;
                ecb.AddComponent(connection, new RequestedLoadout { Code = loadout, SkinId = skinId });
                ecb.AddComponent(connection, new PlayerId { Value = networkId });
                // The client's claim: not trusted. LoadoutGateSystem checks the loadout against it before the spawn.
                ecb.AddComponent(connection, new Progression.PlayerProgress
                {
                    AccountXp = Unity.Mathematics.math.max(0, goInGame.ValueRO.AccountXp),
                    ChassisXp = Unity.Mathematics.math.max(0, goInGame.ValueRO.ChassisXp),
                    PilotXp = Unity.Mathematics.math.max(0, goInGame.ValueRO.PilotXp),
                    Trusted = false,
                    JoinTime = SystemAPI.Time.ElapsedTime,
                });
                ecb.AddComponent(connection, new Progression.PlayerAccount { Id = goInGame.ValueRO.AccountId });
                ecb.AddComponent(connection, new Match.PlayerCard { Name = goInGame.ValueRO.DisplayName, SteamId = goInGame.ValueRO.SteamId });
                // No spawn until LoadoutGateSystem has checked the loadout.
                ecb.AddComponent<Progression.LoadoutPending>(connection);
                ecb.AddComponent(connection, new RespawnTimer { Remaining = 0f });
                UnityEngine.Debug.Log($"[Server] Player {networkId} joined; chopper asked for.");

                ecb.DestroyEntity(requestEntity);
            }
            ecb.Playback(state.EntityManager);
        }
    }
}
