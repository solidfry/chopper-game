using Chopper.Presentation.Bridge;
using Chopper.Simulation.Match;
using Unity.Collections;
using Unity.Entities;
using Unity.NetCode;

namespace Chopper.Presentation.Lobby
{
    /// <summary>
    /// Client only. Sends what the player did in the lobby: chat lines (<see cref="LobbyModel.TakeOutgoing"/>) as
    /// <see cref="LobbyChatSendRpc"/> (the server checks them and sends them to everyone, <see cref="LobbyChatSystem"/>),
    /// and a changed loadout (<see cref="LobbyLoadout.TakeOutgoing"/>) as <see cref="LobbyLoadoutRpc"/>.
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
            // Custom lobby, creator only (the server checks it again): START and the bot slots.
            if (context.Lobby.TakeStart()) Send(new LobbyStartRpc());
            while (context.Lobby.TakeBotChange(out var botChange)) Send(botChange);
            if (context.Lobby.LoadoutOpen && context.LobbyLoadout.TakeOutgoing(out var loadout))
            {
                var rpc = EntityManager.CreateEntity();
                EntityManager.AddComponentData(rpc, loadout);
                EntityManager.AddComponentData(rpc, new SendRpcCommandRequest());
            }
        }

        private void Send<T>(T rpc) where T : unmanaged, IRpcCommand
        {
            var entity = EntityManager.CreateEntity();
            EntityManager.AddComponentData(entity, rpc);
            EntityManager.AddComponentData(entity, new SendRpcCommandRequest());
        }
    }
}
