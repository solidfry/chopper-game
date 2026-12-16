using Unity.Burst;
using Unity.Collections;
using Unity.Entities;
using Unity.NetCode;
using Unity.Scenes;
using Chopper.Simulation.Loadout;

namespace Chopper.Simulation.Session
{
    /// <summary>Sent by a client when it is ready to play, with the loadout it wants (empty = default).</summary>
    public struct GoInGameRequest : IRpcCommand
    {
        public ushort ChassisId;
        public ulong Modules0;
        public ulong Modules1;
        public ulong Modules2;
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
        /// <summary>Only watch: no chopper, team or score (see <see cref="Observer"/>).</summary>
        public bool Observe;
    }

    /// <summary>
    /// Client: once connected and every subscene of the map is loaded, mark the connection in game and ask the server for a
    /// chopper. All subscenes, because the city scene has a ghost too: netcode cuts the link when a ghost prefab is missing.
    /// </summary>
    [BurstCompile]
    [WorldSystemFilter(WorldSystemFilterFlags.ClientSimulation | WorldSystemFilterFlags.ThinClientSimulation)]
    public partial struct GoInGameClientSystem : ISystem
    {
        /// <summary>A subscene is still on its way. One that failed to load does not hold the player back.</summary>
        private bool MapLoading(ref SystemState state)
        {
            foreach (var (_, scene) in SystemAPI.Query<RefRO<SceneReference>>()
                         .WithAll<RequestSceneLoaded>().WithNone<DisableSceneResolveAndLoad>().WithEntityAccess())
            {
                if (SceneSystem.IsSceneLoaded(state.WorldUnmanaged, scene)) continue;
                var streaming = SceneSystem.GetSceneStreamingState(state.WorldUnmanaged, scene);
                if (streaming != SceneSystem.SceneStreamingState.FailedLoadingSceneHeader &&
                    streaming != SceneSystem.SceneStreamingState.LoadedWithSectionErrors) return true;
            }
            return false;
        }

        [BurstCompile]
        public void OnCreate(ref SystemState state)
        {
            state.RequireForUpdate<ChopperSpawner>();
            state.RequireForUpdate(SystemAPI.QueryBuilder().WithAll<NetworkId>().WithNone<NetworkStreamInGame>().Build());
        }

        [BurstCompile]
        public void OnUpdate(ref SystemState state)
        {
            if (MapLoading(ref state)) return;
            var hasChoice = SystemAPI.TryGetSingleton<LoadoutChoice>(out var chosen);
            var choice = hasChoice ? chosen.Code : default;
            var skin = hasChoice ? chosen.SkinId : (ushort)0;
            var hasAccount = SystemAPI.TryGetSingleton<Progression.AccountClaim>(out var account);
            var accountId = hasAccount ? account.Id : default;
            var observe = SystemAPI.HasSingleton<ObserveMatch>();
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
                    Modules2 = choice.Modules2,
                    SkinId = skin,
                    PilotId = choice.PilotId,
                    AccountXp = hasChoice ? chosen.AccountXp : 0,
                    ChassisXp = hasChoice ? chosen.ChassisXp : 0,
                    PilotXp = hasChoice ? chosen.PilotXp : 0,
                    AccountId = accountId,
                    DisplayName = hasAccount ? account.DisplayName : default,
                    SteamId = hasAccount ? account.SteamId : 0,
                    Observe = observe,
                });
                ecb.AddComponent(request, new SendRpcCommandRequest { TargetConnection = connection });
                if (observe) UnityEngine.Debug.Log("[Client] Connected; asking the server to watch.");
                else UnityEngine.Debug.Log("[Client] Connected; asking the server for a chopper.");
            }
            ecb.Playback(state.EntityManager);
        }
    }

    /// <summary>
    /// Server: accept the request and ask for a chopper for that connection (a <see cref="RespawnTimer"/> of 0 s).
    /// <see cref="ChopperRespawnSystem"/> picks the spawn point and spawns it, the same way as a respawn.
    /// </summary>
    [BurstCompile]
    [WorldSystemFilter(WorldSystemFilterFlags.ServerSimulation)]
    public partial struct GoInGameServerSystem : ISystem
    {
        [BurstCompile]
        public void OnCreate(ref SystemState state)
        {
            state.RequireForUpdate<ChopperSpawner>();
            state.RequireForUpdate(SystemAPI.QueryBuilder().WithAll<GoInGameRequest, ReceiveRpcCommandRequest>().Build());
        }

        [BurstCompile]
        public void OnUpdate(ref SystemState state)
        {
            var ecb = new EntityCommandBuffer(Allocator.Temp);
            var observers = SystemAPI.QueryBuilder().WithAll<Observer, NetworkId>().Build().CalculateEntityCount();
            foreach (var (request, goInGame, requestEntity) in SystemAPI.Query<RefRO<ReceiveRpcCommandRequest>, RefRO<GoInGameRequest>>()
                         .WithEntityAccess())
            {
                var connection = request.ValueRO.SourceConnection;
                var networkId = SystemAPI.GetComponent<NetworkId>(connection).Value;
                if (goInGame.ValueRO.Observe)
                {
                    ecb.DestroyEntity(requestEntity);
                    if (!ObserverRules.HasRoom(observers))
                    {
                        ecb.AddComponent(connection, new NetworkStreamRequestDisconnect { Reason = NetworkStreamDisconnectReason.ConnectionClose });
                        UnityEngine.Debug.Log($"[Server] Observer {networkId} refused: no room.");
                        continue;
                    }
                    observers++;
                    ecb.AddComponent<NetworkStreamInGame>(connection);
                    ecb.AddComponent<Observer>(connection);
                    UnityEngine.Debug.Log($"[Server] Observer {networkId} watches.");
                    continue;
                }
                ecb.AddComponent<NetworkStreamInGame>(connection);

                var loadout = new LoadoutCode
                {
                    ChassisId = goInGame.ValueRO.ChassisId,
                    Modules0 = goInGame.ValueRO.Modules0,
                    Modules1 = goInGame.ValueRO.Modules1,
                    Modules2 = goInGame.ValueRO.Modules2,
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
