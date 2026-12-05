using Unity.Collections;
using Unity.Entities;
using Unity.NetCode;

namespace Chopper.Simulation.Match
{
    /// <summary>
    /// Server only. Takes each <see cref="LobbyChatSendRpc"/>, applies <see cref="LobbyChat"/> (length, control
    /// characters, one line per <see cref="LobbyChat.MinInterval"/> per player) and sends it on to everyone as a
    /// <see cref="LobbyChatRpc"/> with the sender's network id. Not Burst: the text clean-up is managed.
    /// </summary>
    [WorldSystemFilter(WorldSystemFilterFlags.ServerSimulation)]
    [UpdateInGroup(typeof(SimulationSystemGroup))]
    public partial struct LobbyChatSystem : ISystem
    {
        public void OnCreate(ref SystemState state)
        {
            state.RequireForUpdate(SystemAPI.QueryBuilder().WithAll<LobbyChatSendRpc, ReceiveRpcCommandRequest>().Build());
        }

        public void OnUpdate(ref SystemState state)
        {
            var now = SystemAPI.Time.ElapsedTime;
            var ecb = new EntityCommandBuffer(Allocator.Temp);
            // The time component is written at playback: several lines in one frame must still count as sent.
            var sentNow = new NativeHashSet<Entity>(4, Allocator.Temp);
            foreach (var (rpc, request, entity) in SystemAPI.Query<RefRO<LobbyChatSendRpc>, RefRO<ReceiveRpcCommandRequest>>()
                         .WithEntityAccess())
            {
                ecb.DestroyEntity(entity);
                var connection = request.ValueRO.SourceConnection;
                if (!SystemAPI.HasComponent<NetworkId>(connection)) continue;

                var last = SystemAPI.HasComponent<LobbyChatTime>(connection)
                    ? SystemAPI.GetComponent<LobbyChatTime>(connection).Last
                    : double.MinValue;
                if (now - last < LobbyChat.MinInterval || sentNow.Contains(connection)) continue;

                var text = LobbyChat.Clean(rpc.ValueRO.Text);
                if (text.IsEmpty) continue;

                sentNow.Add(connection);
                var time = new LobbyChatTime { Last = now };
                if (SystemAPI.HasComponent<LobbyChatTime>(connection)) SystemAPI.SetComponent(connection, time);
                else ecb.AddComponent(connection, time);

                var send = ecb.CreateEntity();
                ecb.AddComponent(send, new LobbyChatRpc { NetworkId = SystemAPI.GetComponent<NetworkId>(connection).Value, Text = text });
                ecb.AddComponent(send, new SendRpcCommandRequest { TargetConnection = Entity.Null });
            }
            ecb.Playback(state.EntityManager);
            ecb.Dispose();
            sentNow.Dispose();
        }
    }
}
