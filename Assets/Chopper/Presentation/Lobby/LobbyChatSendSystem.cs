using Chopper.Presentation.Bridge;
using Chopper.Simulation.Match;
using Unity.Collections;
using Unity.Entities;
using Unity.NetCode;

namespace Chopper.Presentation.Lobby
{
    /// <summary>
    /// Client only. Sends the chat lines the player typed in the lobby (<see cref="LobbyModel.TakeOutgoing"/>) to the
    /// server as <see cref="LobbyChatSendRpc"/>. The server checks them and sends them to everyone (<see cref="LobbyChatSystem"/>).
    /// </summary>
    [WorldSystemFilter(WorldSystemFilterFlags.ClientSimulation)]
    [UpdateInGroup(typeof(PresentationSystemGroup))]
    public partial class LobbyChatSendSystem : PresentationSystemBase
    {
        protected override void OnCreate()
        {
            base.OnCreate();
            RequireForUpdate<NetworkStreamInGame>();
        }

        protected override void OnUpdate()
        {
            if (!TryGetContext(out var context)) return;
            while (context.Lobby.TakeOutgoing(out var text))
            {
                var message = new FixedString128Bytes();
                message.CopyFromTruncated(text);
                var rpc = EntityManager.CreateEntity();
                EntityManager.AddComponentData(rpc, new LobbyChatSendRpc { Text = message });
                EntityManager.AddComponentData(rpc, new SendRpcCommandRequest());
            }
        }
    }
}
