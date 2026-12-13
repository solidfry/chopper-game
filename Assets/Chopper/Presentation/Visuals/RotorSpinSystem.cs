using Chopper.Simulation.Match;
using Chopper.Simulation.Visuals;
using Unity.Burst;
using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;
using Unity.Transforms;

namespace Chopper.Presentation.Visuals
{
    /// <summary>
    /// Client only. Turns every chopper's rotors (<see cref="RotorSpin"/>) before transforms are computed. In the match
    /// start countdown they spin up from rest (<see cref="StartHold.RotorSpeed"/>).
    /// </summary>
    [BurstCompile]
    [WorldSystemFilter(WorldSystemFilterFlags.ClientSimulation | WorldSystemFilterFlags.LocalSimulation)]
    [UpdateInGroup(typeof(SimulationSystemGroup))]
    [UpdateBefore(typeof(TransformSystemGroup))]
    public partial struct RotorSpinSystem : ISystem
    {
        private ComponentLookup<LocalTransform> _transforms;

        [BurstCompile]
        public void OnCreate(ref SystemState state)
        {
            _transforms = state.GetComponentLookup<LocalTransform>();
            state.RequireForUpdate<RotorSpin>();
        }

        [BurstCompile]
        public void OnUpdate(ref SystemState state)
        {
            var deltaTime = SystemAPI.Time.DeltaTime;
            _transforms.Update(ref state);

            var now = SystemAPI.TryGetSingleton<NetworkTime>(out var time) ? time.ServerTick : NetworkTick.Invalid;
            var tickSeconds = StartClock.TickSeconds(SystemAPI.TryGetSingleton<ClientServerTickRate>(out var rate) ? rate : default);

            foreach (var (rotors, entity) in SystemAPI.Query<DynamicBuffer<RotorSpin>>().WithEntityAccess())
            {
                var speed = 1f;
                if (SystemAPI.HasComponent<StartHold>(entity))
                {
                    var hold = SystemAPI.GetComponent<StartHold>(entity);
                    speed = hold.RotorSpeed(hold.SecondsLeft(now, tickSeconds));
                }
                foreach (var rotor in rotors)
                {
                    if (!_transforms.HasComponent(rotor.Rotor)) continue;
                    var transform = _transforms[rotor.Rotor];
                    // Same order as Transform.Rotate (local Z, then X, then Y).
                    transform.Rotation = math.mul(transform.Rotation, quaternion.EulerZXY(rotor.RadiansPerSecond * (speed * deltaTime)));
                    _transforms[rotor.Rotor] = transform;
                }
            }
        }
    }
}
