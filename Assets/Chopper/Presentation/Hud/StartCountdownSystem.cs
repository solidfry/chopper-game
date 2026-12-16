using Chopper.Presentation.Bridge;
using Chopper.Simulation.Match;
using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;

namespace Chopper.Presentation.Hud
{
    /// <summary>
    /// Client only. The match start countdown on the HUD, read from the local chopper's <see cref="StartHold"/> (so "TAKE
    /// OFF" shows on the tick the controls work), with a tick sound for the last seconds and a tone at zero.
    /// </summary>
    [WorldSystemFilter(WorldSystemFilterFlags.ClientSimulation)]
    [UpdateInGroup(typeof(PresentationSystemGroup))]
    public partial class StartCountdownSystem : PresentationSystemBase
    {
        private const int TickSounds = 3;
        private int _shown;

        protected override void OnCreate()
        {
            base.OnCreate();
            RequireForUpdate<NetworkStreamInGame>();
            RequireForUpdate<NetworkTime>();
        }

        protected override void OnUpdate()
        {
            if (!TryGetContext(out var context)) return;
            var now = SystemAPI.GetSingleton<NetworkTime>().ServerTick;
            var tickSeconds = StartClock.TickSeconds(SystemAPI.TryGetSingleton<ClientServerTickRate>(out var rate) ? rate : default);

            var left = 0f;
            var hasChopper = false;
            foreach (var hold in SystemAPI.Query<RefRO<StartHold>>().WithAll<GhostOwnerIsLocal>())
            {
                hasChopper = true;
                left = hold.ValueRO.SecondsLeft(now, tickSeconds);
            }

            if (!hasChopper && context.Observing) left = context.Match.CountdownLeft;

            var seconds = (int)math.ceil(left);
            if (seconds == _shown) return;
            _shown = seconds;
            if (seconds > 0)
            {
                context.Match.SetStartCountdown(seconds);
                if (seconds <= TickSounds && context.Sounds != null) context.Audio.Play(context.Sounds.ResultsTick);
            }
            else if (hasChopper)
            {
                context.Match.StartTakeOff();
                if (context.Sounds != null) context.Audio.Play(context.Sounds.AbilityReady);
            }
            // The chopper went away in the countdown (left the match).
            else context.Match.SetStartCountdown(0);
        }
    }
}
