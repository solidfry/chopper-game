using System.Collections.Generic;
using Chopper.Presentation.Bridge;
using Chopper.Simulation.City;
using Chopper.Simulation.Visuals;
using Unity.Entities;
using Unity.NetCode;
using Unity.Transforms;
using UnityEngine;

namespace Chopper.Presentation.Effects
{
    /// <summary>
    /// Client only, looks only: a building that becomes a ruin (<see cref="CityBuildingShown"/>) sinks into the ground until
    /// its roof is at the ruin height, in a dust cloud. A ruin that was there before we joined is put down at once.
    /// The simple look of step 2 (Docs/BuildingDestructionDesign.md); step 3 gives the broken top.
    /// </summary>
    [WorldSystemFilter(WorldSystemFilterFlags.ClientSimulation)]
    [UpdateInGroup(typeof(PresentationSystemGroup))]
    public partial class CityFallSystem : PresentationSystemBase
    {
        /// <summary>This many falls at a time get all their dust, the nearest first; the others get a little.</summary>
        private const int FullClouds = 8;
        private const int FullPuffs = 22;
        private const int FewPuffs = 5;
        private const float PuffSeconds = 0.35f;

        private struct Fall
        {
            public Entity Building;
            public float Start;
            /// <summary>0 = at once.</summary>
            public float Seconds;
            public float Drop;
            public Vector3 Foot;
            public float Radius;
            public float RuinHeight;
            public bool Full;
            public float NextPuff;
        }

        private readonly List<Fall> _falls = new();
        private readonly List<Fall> _new = new();
        /// <summary>How far each ruin's model is under its place (m).</summary>
        private readonly Dictionary<Entity, float> _sunk = new();

        protected override void OnCreate()
        {
            base.OnCreate();
            RequireForUpdate<CityState>();
            RequireForUpdate<NetworkStreamInGame>();
        }

        /// <summary>The city is unloaded: its entities are gone, so there is nothing to put back.</summary>
        protected override void OnStopRunning()
        {
            _falls.Clear();
            _sunk.Clear();
        }

        /// <summary>Seconds a fall takes: 2 s for a low block to 4 s for a tower.</summary>
        public static float FallSeconds(float drop) => Mathf.Lerp(2f, 4f, Mathf.InverseLerp(15f, 200f, drop));

        /// <summary>Share of the drop done after <paramref name="share"/> of the time: slow at first, then faster.</summary>
        public static float FallCurve(float share)
        {
            share = Mathf.Clamp01(share);
            return share * share;
        }

        protected override void OnUpdate()
        {
            var now = UnityEngine.Time.time;
            Collect(now);
            StartFalls();
            if (_falls.Count == 0) return;

            TryGetContext(out var context);
            var particles = context?.Effects?.Particles;
            var hasAtmosphere = SystemAPI.TryGetSingleton<CityAtmosphere>(out var atmosphere);
            var dust = DamageParticles.MapDust(context?.Effects?.Settings, hasAtmosphere, atmosphere.Colour);
            for (var i = _falls.Count - 1; i >= 0; i--)
            {
                var fall = _falls[i];
                if (!EntityManager.Exists(fall.Building) || !_sunk.ContainsKey(fall.Building))
                {
                    _falls.RemoveAt(i);
                    continue;
                }
                var share = (now - fall.Start) / fall.Seconds;
                Sink(fall.Building, fall.Drop * FallCurve(share));
                if (now >= fall.NextPuff)
                {
                    particles?.EmitCollapse(fall.Foot, fall.Radius, fall.RuinHeight, dust, fall.Full ? FullPuffs : FewPuffs);
                    fall.NextPuff = now + (fall.Full ? PuffSeconds : PuffSeconds * 3f);
                }
                _falls[i] = fall;
                if (share >= 1f) _falls.RemoveAt(i);
            }
        }

        private void Collect(float now)
        {
            _new.Clear();
            foreach (var (shown, ruin, pose, entity) in SystemAPI
                         .Query<RefRO<CityBuildingShown>, RefRO<CityRuin>, RefRO<LocalToWorld>>()
                         .WithChangeFilter<CityBuildingShown>().WithEntityAccess())
            {
                var isRuin = shown.ValueRO.State == CityBuildingState.Ruin;
                if (isRuin == _sunk.ContainsKey(entity)) continue;
                var shape = ruin.ValueRO.Ruin;
                var size = shape.IsCreated ? shape.Value.CalculateAabb().Extents : default;
                _new.Add(new Fall
                {
                    Building = entity,
                    Start = now,
                    Seconds = isRuin && shown.ValueRO.Live ? FallSeconds(ruin.ValueRO.Drop) : 0f,
                    Drop = isRuin ? ruin.ValueRO.Drop : 0f,
                    Foot = pose.ValueRO.Position,
                    Radius = Mathf.Max(size.x, size.z) * 0.5f,
                    RuinHeight = size.y,
                    NextPuff = now,
                });
            }
        }

        private void StartFalls()
        {
            if (_new.Count == 0) return;
            var main = UnityEngine.Camera.main;
            var eye = main != null ? main.transform.position : Vector3.zero;
            _new.Sort((a, b) => (a.Foot - eye).sqrMagnitude.CompareTo((b.Foot - eye).sqrMagnitude));
            var full = 0;
            foreach (var fall in _falls)
                if (fall.Full) full++;
            foreach (var next in _new)
            {
                var fall = next;
                _sunk.TryAdd(fall.Building, 0f);
                if (fall.Seconds > 0f)
                {
                    fall.Full = full < FullClouds;
                    if (fall.Full) full++;
                    _falls.Add(fall);
                    continue;
                }
                Sink(fall.Building, fall.Drop);
                // Whole again (a new match).
                if (fall.Drop <= 0f) _sunk.Remove(fall.Building);
            }
        }

        private void Sink(Entity building, float depth)
        {
            var step = depth - _sunk[building];
            if (Mathf.Approximately(step, 0f)) return;
            _sunk[building] = depth;
            foreach (var part in EntityManager.GetBuffer<CityBuildingPart>(building, isReadOnly: true))
            {
                if (!EntityManager.HasComponent<LocalToWorld>(part.Value)) continue;
                var pose = EntityManager.GetComponentData<LocalToWorld>(part.Value);
                pose.Value.c3.y -= step;
                EntityManager.SetComponentData(part.Value, pose);
            }
        }
    }
}
