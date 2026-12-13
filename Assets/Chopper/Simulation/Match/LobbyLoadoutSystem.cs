using Chopper.Simulation.Loadout;
using Chopper.Simulation.Session;
using Unity.Collections;
using Unity.Entities;
using Unity.NetCode;

namespace Chopper.Simulation.Match
{
    /// <summary>Client → server: the player picked another loadout in the lobby (owner, 5 Dec).</summary>
    /// <remarks>Flat fields, as <see cref="GoInGameRequest"/> (RPC code generation and nested structs).</remarks>
    public struct LobbyLoadoutRpc : IRpcCommand
    {
        public ushort ChassisId;
        public ulong Modules0;
        public ulong Modules1;
        public ulong Modules2;
        public ushort PilotId;
        public ushort SkinId;

        public static LobbyLoadoutRpc From(in LoadoutCode code, ushort skinId) => new()
        {
            ChassisId = code.ChassisId,
            Modules0 = code.Modules0,
            Modules1 = code.Modules1,
            Modules2 = code.Modules2,
            PilotId = code.PilotId,
            SkinId = skinId,
        };

        public readonly LoadoutCode Code => new()
        {
            ChassisId = ChassisId,
            Modules0 = Modules0,
            Modules1 = Modules1,
            Modules2 = Modules2,
            PilotId = PilotId,
        };
    }

    /// <summary>
    /// Server only. Takes <see cref="LobbyLoadoutRpc"/> while the lobby is open and before its loadout lock
    /// (<see cref="LobbyClock.LoadoutOpen"/>): the new loadout replaces the requested one and goes through the unlock
    /// gate again (<see cref="Progression.LoadoutPending"/>), so a locked chassis, module or pilot is still refused.
    /// Nobody flies in the lobby, so the first chopper uses it. Any other time the request is dropped.
    /// </summary>
    [WorldSystemFilter(WorldSystemFilterFlags.ServerSimulation)]
    [UpdateInGroup(typeof(SimulationSystemGroup))]
    [UpdateBefore(typeof(Progression.LoadoutGateSystem))]
    public partial struct LobbyLoadoutSystem : ISystem
    {
        public void OnCreate(ref SystemState state)
        {
            state.RequireForUpdate(SystemAPI.QueryBuilder().WithAll<LobbyLoadoutRpc, ReceiveRpcCommandRequest>().Build());
        }

        public void OnUpdate(ref SystemState state)
        {
            var rules = SystemAPI.TryGetSingleton<MatchRules>(out var baked) ? baked : MatchRules.Default;
            var open = SystemAPI.TryGetSingleton<MatchState>(out var match) && match.Phase == MatchPhase.Lobby &&
                       LobbyClock.LoadoutOpen(match.TimeRemaining, rules.Lobby);
            var ecb = new EntityCommandBuffer(Allocator.Temp);
            foreach (var (rpc, request, entity) in SystemAPI.Query<RefRO<LobbyLoadoutRpc>, RefRO<ReceiveRpcCommandRequest>>()
                         .WithEntityAccess())
            {
                ecb.DestroyEntity(entity);
                var connection = request.ValueRO.SourceConnection;
                if (!open || rpc.ValueRO.Code.IsEmpty || !SystemAPI.HasComponent<RequestedLoadout>(connection)) continue;
                SystemAPI.SetComponent(connection, new RequestedLoadout { Code = rpc.ValueRO.Code, SkinId = rpc.ValueRO.SkinId });
                if (!SystemAPI.HasComponent<Progression.LoadoutPending>(connection))
                    ecb.AddComponent<Progression.LoadoutPending>(connection);
            }
            ecb.Playback(state.EntityManager);
            ecb.Dispose();
        }
    }
}
