using Chopper.Simulation.Session;
using Unity.Collections;
using Unity.Entities;
using Unity.NetCode;

namespace Chopper.Simulation.Match
{
    /// <summary>
    /// Server singleton: this server is a custom lobby (lobby step 6, Docs/LobbyDesign.md). A player hosts it on their PC
    /// through Relay and lists it in the server browser. No wait limit: the creator presses Start (then the short
    /// countdown). Empty slots stay empty unless the creator adds bots by clicking them. Made by the host right after
    /// the server world (<c>CustomLobbyHost</c>); <see cref="MatchScoreSystem"/> applies it once.
    /// </summary>
    public struct CustomLobby : IComponentData
    {
        public MatchMode Mode;
        /// <summary>The creator (the host's own client): the first player who joins. 0 = no one yet.</summary>
        public int CreatorNetworkId;
        public bool Started;
        /// <summary>The match took the mode and the lobby phase.</summary>
        public bool Applied;
    }

    /// <summary>Server, on a bot the creator added: the team they clicked (<see cref="MatchScoreSystem"/> puts it there).</summary>
    public struct TeamWish : IComponentData
    {
        public byte Value;
    }

    /// <summary>Creator → server: start the custom lobby (the 10 s countdown).</summary>
    public struct LobbyStartRpc : IRpcCommand
    {
    }

    /// <summary>
    /// Creator → server: add a bot to <see cref="Team"/> (an empty slot was clicked; 0 in Free For All), or remove the
    /// bot <see cref="RemoveNetworkId"/> (its card was clicked).
    /// </summary>
    public struct LobbyBotRpc : IRpcCommand
    {
        public byte Team;
        public int RemoveNetworkId;
    }

    /// <summary>Server only: a checked bot change for <see cref="Bots.ServerBotFillSystem"/>.</summary>
    public struct LobbyBotRequest : IComponentData
    {
        public byte Team;
        public int RemoveNetworkId;
    }

    /// <summary>
    /// Server only. Takes the creator's <see cref="LobbyStartRpc"/> and <see cref="LobbyBotRpc"/> in a custom lobby;
    /// drops them from anyone else, and outside the lobby. A bot is added only when its team has a free slot.
    /// </summary>
    [WorldSystemFilter(WorldSystemFilterFlags.ServerSimulation)]
    [UpdateInGroup(typeof(SimulationSystemGroup))]
    [UpdateAfter(typeof(MatchScoreSystem))]
    public partial struct CustomLobbySystem : ISystem
    {
        public void OnCreate(ref SystemState state)
        {
            state.RequireForUpdate<CustomLobby>();
            state.RequireForUpdate<MatchState>();
        }

        public void OnUpdate(ref SystemState state)
        {
            var match = SystemAPI.GetSingleton<MatchState>();
            var custom = SystemAPI.GetSingletonRW<CustomLobby>();
            var open = match.Phase == MatchPhase.Lobby && match.Custom && !custom.ValueRO.Started;
            var ecb = new EntityCommandBuffer(Allocator.Temp);

            foreach (var (request, entity) in SystemAPI.Query<RefRO<ReceiveRpcCommandRequest>>().WithAll<LobbyStartRpc>().WithEntityAccess())
            {
                ecb.DestroyEntity(entity);
                if (!open || !IsCreator(ref state, request.ValueRO.SourceConnection, custom.ValueRO.CreatorNetworkId)) continue;
                custom.ValueRW.Started = true;
                UnityEngine.Debug.Log("[Match] The creator started the custom lobby.");
            }

            var teamCount = match.TeamScores.Length;
            var perTeam = teamCount > 0 ? match.LobbySize / teamCount : match.LobbySize;
            foreach (var (rpc, request, entity) in SystemAPI.Query<RefRO<LobbyBotRpc>, RefRO<ReceiveRpcCommandRequest>>().WithEntityAccess())
            {
                ecb.DestroyEntity(entity);
                if (!open || !IsCreator(ref state, request.ValueRO.SourceConnection, custom.ValueRO.CreatorNetworkId)) continue;
                var change = rpc.ValueRO;
                if (change.RemoveNetworkId == 0)
                {
                    if (teamCount > 0 && (change.Team < 1 || change.Team > teamCount)) continue;
                    if (teamCount == 0) change.Team = TeamRules.None;
                    if (Members(ref state, change.Team) >= perTeam) continue;
                }
                var made = ecb.CreateEntity();
                ecb.AddComponent(made, new LobbyBotRequest { Team = change.Team, RemoveNetworkId = change.RemoveNetworkId });
            }
            ecb.Playback(state.EntityManager);
        }

        private bool IsCreator(ref SystemState state, Entity connection, int creator) =>
            creator != 0 && SystemAPI.HasComponent<NetworkId>(connection) && SystemAPI.GetComponent<NetworkId>(connection).Value == creator;

        /// <summary>Players and bots on <paramref name="team"/> (all of them in Free For All), with the bots still to come.</summary>
        private int Members(ref SystemState state, byte team)
        {
            var count = 0;
            foreach (var member in SystemAPI.Query<RefRO<Team>>().WithAll<PlayerId>())
                if (team == TeamRules.None || member.ValueRO.Value == team) count++;
            foreach (var wish in SystemAPI.Query<RefRO<TeamWish>>().WithNone<Team>())
                if (team == TeamRules.None || wish.ValueRO.Value == team) count++;
            foreach (var pending in SystemAPI.Query<RefRO<LobbyBotRequest>>())
                if (pending.ValueRO.RemoveNetworkId == 0 && (team == TeamRules.None || pending.ValueRO.Team == team)) count++;
            return count;
        }
    }
}
