using Chopper.Simulation.Session;
using Unity.Entities;
using Unity.Transforms;

namespace Chopper.Simulation.Match
{
    /// <summary>
    /// Tests only: <c>-testBlast SECONDS</c> on the server sets a nuke off in team 2's base that many seconds into every
    /// round, so a test does not wait for bots to win one. Team 1 then wins the match after two rounds.
    /// </summary>
    [WorldSystemFilter(WorldSystemFilterFlags.ServerSimulation)]
    [UpdateInGroup(typeof(SimulationSystemGroup))]
    [UpdateBefore(typeof(NukeSystem))]
    public partial class NukeTestSystem : SystemBase
    {
        private float _after, _played;

        protected override void OnCreate()
        {
            _after = ServerArgs.Float("-testBlast", 0f);
            Enabled = _after > 0f;
            RequireForUpdate<NukeState>();
            RequireForUpdate<MatchState>();
        }

        protected override void OnUpdate()
        {
            if (SystemAPI.GetSingleton<MatchState>().Phase != MatchPhase.InProgress)
            {
                _played = 0f;
                return;
            }
            var before = _played;
            _played += SystemAPI.Time.DeltaTime;
            if (before >= _after || _played < _after) return;
            foreach (var target in SystemAPI.Query<RefRO<NukeBase>>())
            {
                if (target.ValueRO.Team != 2) continue;
                foreach (var (nuke, carrier, pose) in SystemAPI.Query<RefRW<NukeState>, RefRW<NukeCarrier>, RefRW<LocalTransform>>())
                {
                    carrier.ValueRW = default;
                    nuke.ValueRW = new NukeState { Phase = NukePhase.Planted, DockTeam = 2, ArmedBy = 1, ArmProgress = 1f, Countdown = 0.2f };
                    pose.ValueRW.Position = target.ValueRO.Dock;
                }
            }
        }
    }
}
