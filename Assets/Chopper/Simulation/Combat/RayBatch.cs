using Unity.Burst;
using Unity.Collections;
using Unity.Entities;
using Unity.Jobs;
using Unity.Physics;

namespace Chopper.Simulation.Combat
{
    /// <summary>Keeps the closest hit that is not on one entity (the shooter). Stops early behind the best hit so far.</summary>
    public struct ClosestHitExcept : ICollector<RaycastHit>
    {
        private readonly Entity _ignore;
        public RaycastHit Closest;

        public ClosestHitExcept(Entity ignore)
        {
            _ignore = ignore;
            Closest = default;
            MaxFraction = 1f;
            NumHits = 0;
        }

        public bool EarlyOutOnFirstHit => false;
        public float MaxFraction { get; private set; }
        public int NumHits { get; private set; }

        public bool AddHit(RaycastHit hit)
        {
            if (hit.Entity == _ignore) return false;
            MaxFraction = hit.Fraction;
            Closest = hit;
            NumHits = 1;
            return true;
        }
    }

    /// <summary>
    /// Closest hit of many rays in one Burst step, for managed callers (<c>Run()</c>): a managed all-hits ray through a city
    /// costs about 0.2 ms, a Burst closest-hit ray a few microseconds. A ray with no hit has <c>Entity.Null</c> and fraction 1.
    /// </summary>
    [BurstCompile]
    public struct RayBatchJob : IJob
    {
        [ReadOnly] public CollisionWorld World;
        [ReadOnly] public NativeArray<RaycastInput> Rays;
        public Entity Ignore;
        /// <summary>The rays are one path (an arc): stop at the first piece that hits; the later hits stay empty.</summary>
        public bool StopAtFirstHit;
        public NativeArray<RaycastHit> Hits;

        public void Execute()
        {
            var stopped = false;
            for (var i = 0; i < Rays.Length; i++)
            {
                Hits[i] = new RaycastHit { Fraction = 1f };
                if (stopped) continue;
                var collector = new ClosestHitExcept(Ignore);
                World.CastRay(Rays[i], ref collector);
                if (collector.NumHits == 0) continue;
                Hits[i] = collector.Closest;
                stopped = StopAtFirstHit;
            }
        }
    }
}
