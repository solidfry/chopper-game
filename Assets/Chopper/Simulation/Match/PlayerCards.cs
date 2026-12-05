using Chopper.Simulation.Session;
using Unity.Burst;
using Unity.Collections;
using Unity.Entities;
using Unity.NetCode;

namespace Chopper.Simulation.Match
{
    /// <summary>
    /// Server, on a player connection: who the player is, as the client said at join (<see cref="GoInGameRequest"/>).
    /// Not trusted for anything but display: the lobby card and the name in the feed and scoreboard.
    /// </summary>
    public struct PlayerCard : IComponentData
    {
        public FixedString32Bytes Name;
        public ulong SteamId;
    }

    /// <summary>Server, on a player connection: what the last <see cref="PlayerCardRpc"/> said (send again on change).</summary>
    public struct PlayerCardSent : IComponentData
    {
        public ushort PilotId;
        public ushort ChassisId;
        public int AccountXp;
    }

    /// <summary>
    /// Server → all: one player's card for the lobby (name, Steam id for the avatar, pilot, chassis, account XP).
    /// Sent when a player joins or the card changes, and every card to a player who joins.
    /// </summary>
    public struct PlayerCardRpc : IRpcCommand
    {
        public int NetworkId;
        public FixedString32Bytes Name;
        public ulong SteamId;
        public ushort PilotId;
        public ushort ChassisId;
        public int AccountXp;
    }

    /// <summary>
    /// Server only. Sends <see cref="PlayerCardRpc"/>: to everyone when a player's card is new or changed (pilot, chassis,
    /// or the account XP once Cloud Save numbers arrive), all cards to each player who joins, and all cards to
    /// everyone every <see cref="HeartbeatSeconds"/>.
    /// </summary>
    [BurstCompile]
    [WorldSystemFilter(WorldSystemFilterFlags.ServerSimulation)]
    [UpdateInGroup(typeof(SimulationSystemGroup))]
    public partial struct PlayerCardSystem : ISystem
    {
        /// <summary>
        /// Seconds between two resends of every card to everyone: a client still loading its map when a card came missed
        /// it (as the match state heartbeat in <see cref="MatchScoreSystem"/>). A few small RPCs.
        /// </summary>
        private const double HeartbeatSeconds = 5.0;
        private double _nextHeartbeat;

        [BurstCompile]
        public void OnCreate(ref SystemState state)
        {
            state.RequireForUpdate(SystemAPI.QueryBuilder().WithAll<PlayerCard, NetworkId>().Build());
        }

        [BurstCompile]
        public void OnUpdate(ref SystemState state)
        {
            var ecb = new EntityCommandBuffer(Allocator.Temp);
            var now = SystemAPI.Time.ElapsedTime;
            var heartbeat = now >= _nextHeartbeat;
            if (heartbeat) _nextHeartbeat = now + HeartbeatSeconds;
            var joined = new NativeList<Entity>(2, Allocator.Temp);

            foreach (var (card, id, loadout, progress, entity) in SystemAPI
                         .Query<RefRO<PlayerCard>, RefRO<NetworkId>, RefRO<RequestedLoadout>, RefRO<Progression.PlayerProgress>>()
                         .WithEntityAccess())
            {
                var current = new PlayerCardSent
                {
                    PilotId = loadout.ValueRO.Code.PilotId,
                    ChassisId = loadout.ValueRO.Code.ChassisId,
                    AccountXp = progress.ValueRO.AccountXp,
                };
                var isNew = !SystemAPI.HasComponent<PlayerCardSent>(entity);
                if (!isNew)
                {
                    var sent = SystemAPI.GetComponent<PlayerCardSent>(entity);
                    var same = sent.PilotId == current.PilotId && sent.ChassisId == current.ChassisId && sent.AccountXp == current.AccountXp;
                    if (same && !heartbeat) continue;
                    if (!same) SystemAPI.SetComponent(entity, current);
                }
                else
                {
                    ecb.AddComponent(entity, current);
                    joined.Add(entity);
                }
                Send(ecb, Entity.Null, ToRpc(id.ValueRO.Value, card.ValueRO, current));
            }

            // A player who joined gets everyone else's card (the heartbeat already sent them all).
            if (!heartbeat)
            foreach (var newcomer in joined)
                foreach (var (card, id, sent, other) in SystemAPI.Query<RefRO<PlayerCard>, RefRO<NetworkId>, RefRO<PlayerCardSent>>()
                             .WithEntityAccess())
                    if (other != newcomer) Send(ecb, newcomer, ToRpc(id.ValueRO.Value, card.ValueRO, sent.ValueRO));

            ecb.Playback(state.EntityManager);
            joined.Dispose();
        }

        private static PlayerCardRpc ToRpc(int networkId, in PlayerCard card, in PlayerCardSent sent) => new()
        {
            NetworkId = networkId,
            Name = card.Name,
            SteamId = card.SteamId,
            PilotId = sent.PilotId,
            ChassisId = sent.ChassisId,
            AccountXp = sent.AccountXp,
        };

        private static void Send(EntityCommandBuffer ecb, Entity target, in PlayerCardRpc rpc)
        {
            var entity = ecb.CreateEntity();
            ecb.AddComponent(entity, rpc);
            ecb.AddComponent(entity, new SendRpcCommandRequest { TargetConnection = target });
        }
    }
}
