using Chopper.Simulation.Combat;
using Chopper.Simulation.Match;
using Chopper.Simulation.Session;
using Unity.Burst;
using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;
using Unity.Transforms;

namespace Chopper.Simulation.City
{
    /// <summary>
    /// Server only. The nuke's shock front (<see cref="NukeShockwave"/>) breaks the buildings it passes, in groups
    /// (<see cref="CityDamageRules.BatchSeconds"/>). Ruins stay for the next rounds; the city is whole again when a new
    /// match starts (owner, 16 Dec).
    /// </summary>
    [BurstCompile]
    [WorldSystemFilter(WorldSystemFilterFlags.ServerSimulation)]
    [UpdateInGroup(typeof(SimulationSystemGroup))]
    [UpdateAfter(typeof(PredictedSimulationSystemGroup))]
    public partial struct CityBlastSystem : ISystem
    {
        private bool _results;

        [BurstCompile]
        public void OnCreate(ref SystemState state)
        {
            state.RequireForUpdate<CityState>();
        }

        [BurstCompile]
        public void OnUpdate(ref SystemState state)
        {
            if (SystemAPI.GetSingleton<CityState>().Ready == 0) SystemAPI.SetSingleton(new CityState { Ready = 1 });

            if (SystemAPI.TryGetSingleton<MatchState>(out var match))
            {
                var results = match.Phase == MatchPhase.PostGame;
                if (_results && !results)
                {
                    var all = SystemAPI.GetSingletonBuffer<CityStateBits>();
                    for (var i = 0; i < all.Length; i++) all[i] = default;
                }
                _results = results;
            }

            var rules = SystemAPI.GetSingleton<CityDamageRules>();
            var reach = math.min(rules.NukeDamageRadius, NukeShock.Radius);
            var now = SystemAPI.Time.ElapsedTime;
            foreach (var shock in SystemAPI.Query<RefRW<NukeShockwave>>())
            {
                var inner = shock.ValueRO.BuildingsReached;
                if (inner >= reach) continue;
                var outer = math.min(NukeShock.Front((float)(now - shock.ValueRO.Start)), reach);
                if (outer < reach && outer - inner < rules.BatchSeconds * NukeShock.Speed) continue;
                shock.ValueRW.BuildingsReached = outer;
                Break(ref state, shock.ValueRO.Origin, inner, outer, rules);
            }
        }

        private void Break(ref SystemState state, float3 origin, float inner, float outer, in CityDamageRules rules)
        {
            var bits = SystemAPI.GetSingletonBuffer<CityStateBits>();
            var keep = new NativeList<float3>(Allocator.Temp);
            foreach (var spawn in SystemAPI.Query<RefRO<SpawnPoint>>()) keep.Add(spawn.ValueRO.Position);
            foreach (var pad in SystemAPI.Query<RefRO<LocalToWorld>>().WithAny<NukePad, TurretConfig>()) keep.Add(pad.ValueRO.Position);
            foreach (var site in SystemAPI.Query<RefRO<NukeBase>>()) keep.Add(site.ValueRO.Dock);

            foreach (var (building, ruin, pose) in SystemAPI.Query<RefRO<CityBuilding>, RefRO<CityRuin>, RefRO<LocalToWorld>>())
            {
                var distance = math.distance(pose.ValueRO.Position.xz, origin.xz);
                if (distance < inner || distance >= outer) continue;
                var id = building.ValueRO.Id;
                var before = CityStates.Get(bits, id);
                var holds = distance < rules.NukeFallRadius && Holds(ruin.ValueRO, pose.ValueRO, keep);
                var after = CityStates.AfterNuke(before, building.ValueRO.Kind, distance, holds, rules);
                if (after != before) CityStates.Set(bits, id, after);
            }
        }

        /// <summary>One of the points stands on or in the building.</summary>
        internal static bool Holds(in CityRuin ruin, in LocalToWorld pose, in NativeList<float3> points)
        {
            if (!ruin.Whole.IsCreated) return false;
            var box = ruin.Whole.Value.CalculateAabb();
            var toLocal = math.fastinverse(pose.Value);
            for (var i = 0; i < points.Length; i++)
            {
                var local = math.transform(toLocal, points[i]);
                if (math.all(local.xz >= box.Min.xz) && math.all(local.xz <= box.Max.xz)) return true;
            }
            return false;
        }
    }
}
