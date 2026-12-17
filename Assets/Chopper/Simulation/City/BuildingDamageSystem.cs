using Chopper.Simulation.Combat;
using Chopper.Simulation.Match;
using Chopper.Simulation.Session;
using Unity.Burst;
using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;
using Unity.Physics.Systems;
using Unity.Transforms;

namespace Chopper.Simulation.City
{
    /// <summary>
    /// Server only. Weapon hits on buildings: each building gets the same <see cref="DamageEvent"/> list as a chopper, so the
    /// weapons need no change. Small buildings lose health, look damaged and then fall; towers and landmarks get holes
    /// (<see cref="CityBite"/>). A building that falls hits the choppers beside it once; the pilot who did it gets the credit.
    /// The nuke's falls (<see cref="CityBlastSystem"/>) hit nobody: the round is over then.
    /// </summary>
    [BurstCompile]
    [WorldSystemFilter(WorldSystemFilterFlags.ServerSimulation)]
    [UpdateInGroup(typeof(PhysicsSystemGroup), OrderLast = true)]
    [UpdateAfter(typeof(RocketSystem))]
    [UpdateAfter(typeof(GuidedMissileSystem))]
    [UpdateBefore(typeof(BlastPushSystem))]
    [UpdateBefore(typeof(ApplyDamageSystem))]
    public partial struct BuildingDamageSystem : ISystem
    {
        /// <summary>Places on towers that are remembered before they are a hole. The one hit longest ago goes first.</summary>
        private const int MaxSpots = 256;
        /// <summary>Speed (m/s) a falling building pushes a chopper down.</summary>
        private const float FallPush = 8f;
        /// <summary>The first part of a fall hurts nobody: dust and noise warn the pilot (0.6 to 1.2 s).</summary>
        private const float WarnShare = 0.3f;

        private struct Spot
        {
            public ushort Building;
            public float3 Position;
            public float Damage;
            public double LastHit;
            /// <summary>Its place in the ghost's list; -1 = not a hole yet.</summary>
            public int Slot;
        }

        private struct Fall
        {
            public int Number;
            public float4x4 ToLocal;
            public float3 Min;
            public float3 Max;
            public float Drop;
            public double Start;
            public float Seconds;
            public Entity Source;
            public AttackerSnapshot Attacker;
        }

        private NativeList<Spot> _spots;
        private NativeList<Fall> _falls;
        private NativeList<(int Fall, Entity Chopper)> _struck;
        private int _fallNumber;
        private bool _results;
        private EntityQuery _new;

        [BurstCompile]
        public void OnCreate(ref SystemState state)
        {
            state.RequireForUpdate<CityState>();
            _new = SystemAPI.QueryBuilder().WithAll<CityBuilding, CityRuin>().WithNone<CityBuildingHealth>().Build();
            _spots = new NativeList<Spot>(MaxSpots, Allocator.Persistent);
            _falls = new NativeList<Fall>(8, Allocator.Persistent);
            _struck = new NativeList<(int, Entity)>(8, Allocator.Persistent);
        }

        [BurstCompile]
        public void OnDestroy(ref SystemState state)
        {
            _spots.Dispose();
            _falls.Dispose();
            _struck.Dispose();
        }

        [BurstCompile]
        public void OnUpdate(ref SystemState state)
        {
            var rules = SystemAPI.GetSingleton<CityDamageRules>();
            if (!_new.IsEmpty) Prepare(ref state, rules);

            var results = SystemAPI.TryGetSingleton<MatchState>(out var match) && match.Phase == MatchPhase.PostGame;
            if (_results && !results) Reset(ref state);
            _results = results;

            var now = SystemAPI.Time.ElapsedTime;
            var changes = new NativeList<(int Id, CityBuildingState State)>(Allocator.Temp);
            var bits = SystemAPI.GetSingletonBuffer<CityStateBits>(isReadOnly: true);
            foreach (var (building, health, damage, ruin, pose) in SystemAPI
                         .Query<RefRO<CityBuilding>, RefRW<CityBuildingHealth>, DynamicBuffer<DamageEvent>, RefRO<CityRuin>, RefRO<LocalToWorld>>())
            {
                if (damage.Length == 0) continue;
                var id = building.ValueRO.Id;
                var before = CityStates.Get(bits, id);
                if (results || before == CityBuildingState.Ruin)
                {
                    damage.Clear();
                    continue;
                }

                if (building.ValueRO.Kind != CityBuildingKind.Small)
                {
                    foreach (var hit in damage)
                    {
                        var amount = BuildingHits.Amount(hit.Kind, hit.Amount, rules);
                        if (amount > 0f) Mark(ref state, id, hit.Point, amount, now, rules);
                    }
                    damage.Clear();
                    continue;
                }

                // The nuke damaged it: it is as weak as it looks.
                if (before == CityBuildingState.Damaged)
                    health.ValueRW.Current = math.min(health.ValueRO.Current, health.ValueRO.Max * rules.DamagedShare);
                var last = default(DamageEvent);
                foreach (var hit in damage)
                {
                    var amount = BuildingHits.Amount(hit.Kind, hit.Amount, rules);
                    if (amount <= 0f || health.ValueRO.Current <= 0f) continue;
                    health.ValueRW.Current -= amount;
                    last = hit;
                }
                damage.Clear();

                var dead = health.ValueRO.Current <= 0f;
                var holds = dead && Holds(ref state, ruin.ValueRO, pose.ValueRO);
                var after = BuildingHits.After(before, health.ValueRO.Current, health.ValueRO.Max, holds, rules);
                if (after == before) continue;
                changes.Add((id, after));
                if (after == CityBuildingState.Ruin) StartFall(ruin.ValueRO, pose.ValueRO, last, now);
            }

            if (changes.Length > 0)
            {
                // A write marks the ghost as changed, so only when there is something.
                var write = SystemAPI.GetSingletonBuffer<CityStateBits>();
                foreach (var change in changes) CityStates.Set(write, change.Id, change.State);
            }
            if (_falls.Length > 0) HitChoppers(ref state, now, rules);
        }

        private void Prepare(ref SystemState state, in CityDamageRules rules)
        {
            var buildings = _new.ToEntityArray(Allocator.Temp);
            state.EntityManager.AddComponent<DamageEvent>(_new);
            state.EntityManager.AddComponent<CityBuildingHealth>(_new);
            foreach (var building in buildings)
            {
                var ruin = SystemAPI.GetComponent<CityRuin>(building);
                var top = ruin.Whole.IsCreated ? ruin.Whole.Value.CalculateAabb().Max.y : 0f;
                var health = BuildingHits.Health(top, rules);
                SystemAPI.SetComponent(building, new CityBuildingHealth { Current = health, Max = health });
            }
        }

        /// <summary>A new match: the city is whole again (CityBlastSystem clears the states).</summary>
        private void Reset(ref SystemState state)
        {
            _spots.Clear();
            _falls.Clear();
            _struck.Clear();
            foreach (var health in SystemAPI.Query<RefRW<CityBuildingHealth>>()) health.ValueRW.Current = health.ValueRO.Max;
            var bites = SystemAPI.GetSingletonBuffer<CityBite>();
            for (var i = 0; i < bites.Length; i++) bites[i] = default;
        }

        private bool Holds(ref SystemState state, in CityRuin ruin, in LocalToWorld pose)
        {
            var keep = new NativeList<float3>(Allocator.Temp);
            foreach (var spawn in SystemAPI.Query<RefRO<SpawnPoint>>()) keep.Add(spawn.ValueRO.Position);
            foreach (var pad in SystemAPI.Query<RefRO<LocalToWorld>>().WithAny<NukePad, TurretConfig>()) keep.Add(pad.ValueRO.Position);
            foreach (var site in SystemAPI.Query<RefRO<NukeBase>>()) keep.Add(site.ValueRO.Dock);
            return CityBlastSystem.Holds(ruin, pose, keep);
        }

        // -- holes -------------------------------------------------------------------------------------------------------

        private void Mark(ref SystemState state, ushort id, float3 point, float amount, double now, in CityDamageRules rules)
        {
            var index = -1;
            var nearest = rules.BiteMaxRadius * rules.BiteMaxRadius;
            for (var i = 0; i < _spots.Length; i++)
            {
                if (_spots[i].Building != id) continue;
                var distance = math.distancesq(_spots[i].Position, point);
                if (distance >= nearest) continue;
                nearest = distance;
                index = i;
            }
            if (index < 0)
            {
                if (_spots.Length >= MaxSpots) Forget(ref state, Oldest(-1, holesOnly: false));
                index = _spots.Length;
                _spots.Add(new Spot { Building = id, Position = point, Slot = -1 });
            }

            var spot = _spots[index];
            var radiusBefore = BuildingHits.BiteRadius(spot.Damage, rules);
            var burningBefore = spot.Damage >= rules.BiteBurnDamage;
            spot.Damage = math.min(spot.Damage + amount, math.max(rules.BiteFullDamage, rules.BiteBurnDamage));
            spot.LastHit = now;
            _spots[index] = spot;
            var radius = BuildingHits.BiteRadius(spot.Damage, rules);
            var burning = spot.Damage >= rules.BiteBurnDamage;
            if (radius <= 0f || (spot.Slot >= 0 && radius == radiusBefore && burning == burningBefore)) return;

            var bites = SystemAPI.GetSingletonBuffer<CityBite>();
            if (spot.Slot < 0)
            {
                spot.Slot = FreeSlot(ref state, id, bites);
                if (spot.Slot < 0) return;
                // FreeSlot may have moved the list: find the spot again.
                for (var i = 0; i < _spots.Length; i++)
                    if (_spots[i].Building == id && _spots[i].Slot < 0 && math.all(_spots[i].Position == spot.Position)) _spots[i] = spot;
            }
            bites[spot.Slot] = new CityBite { Building = id, Position = spot.Position, Radius = radius, Burning = (byte)(burning ? 1 : 0) };
        }

        /// <summary>A slot for a new hole: an empty one; else the one of the oldest hole (of this building when it has its most).</summary>
        private int FreeSlot(ref SystemState state, ushort id, DynamicBuffer<CityBite> bites)
        {
            var own = 0;
            var empty = -1;
            for (var i = 0; i < bites.Length; i++)
            {
                if (bites[i].Radius <= 0f) empty = empty < 0 ? i : empty;
                else if (bites[i].Building == id) own++;
            }
            if (own < CityBite.PerBuilding && empty >= 0) return empty;
            var oldest = Oldest(own >= CityBite.PerBuilding ? id : -1, holesOnly: true);
            if (oldest < 0) return empty;
            var slot = _spots[oldest].Slot;
            Forget(ref state, oldest);
            return slot;
        }

        private int Oldest(int building, bool holesOnly)
        {
            var oldest = -1;
            for (var i = 0; i < _spots.Length; i++)
            {
                if ((building >= 0 && _spots[i].Building != building) || (holesOnly && _spots[i].Slot < 0)) continue;
                if (oldest < 0 || _spots[i].LastHit < _spots[oldest].LastHit) oldest = i;
            }
            return oldest;
        }

        private void Forget(ref SystemState state, int index)
        {
            var slot = _spots[index].Slot;
            if (slot >= 0)
            {
                var bites = SystemAPI.GetSingletonBuffer<CityBite>();
                bites[slot] = default;
            }
            _spots.RemoveAtSwapBack(index);
        }

        // -- falls -------------------------------------------------------------------------------------------------------

        private void StartFall(in CityRuin ruin, in LocalToWorld pose, in DamageEvent hit, double now)
        {
            if (!ruin.Whole.IsCreated) return;
            var box = ruin.Whole.Value.CalculateAabb();
            _falls.Add(new Fall
            {
                Number = ++_fallNumber,
                ToLocal = math.fastinverse(pose.Value),
                Min = box.Min,
                Max = box.Max,
                Drop = ruin.Drop,
                Start = now,
                Seconds = BuildingHits.FallSeconds(ruin.Drop),
                Source = hit.Source,
                Attacker = hit.Attacker,
            });
        }

        private void HitChoppers(ref SystemState state, double now, in CityDamageRules rules)
        {
            for (var i = _falls.Length - 1; i >= 0; i--)
            {
                var fall = _falls[i];
                var share = (float)((now - fall.Start) / fall.Seconds);
                if (share >= 1f)
                {
                    _falls.RemoveAtSwapBack(i);
                    continue;
                }
                if (share < WarnShare) continue;
                var roof = fall.Max.y - fall.Drop * BuildingHits.FallCurve(share);
                foreach (var (health, pose, damage, chopper) in SystemAPI
                             .Query<RefRO<Health>, RefRO<LocalTransform>, DynamicBuffer<DamageEvent>>()
                             .WithAll<CrashSensor>().WithEntityAccess())
                {
                    if (health.ValueRO.IsDead) continue;
                    var at = pose.ValueRO.Position;
                    if (!BuildingHits.Struck(math.transform(fall.ToLocal, at), fall.Min, fall.Max, roof, rules.FallMargin)) continue;
                    if (Was(fall.Number, chopper)) continue;
                    _struck.Add((fall.Number, chopper));
                    // Explosion and not impact: an impact with a source counts as a ram.
                    damage.Add(new DamageEvent
                    {
                        Amount = rules.FallDamage,
                        Source = fall.Source,
                        Attacker = fall.Attacker,
                        Point = at + math.up(),
                        Normal = math.up(),
                        Push = math.down() * FallPush,
                        Kind = DamageKind.Explosion,
                        Weapon = BuildingHits.FallWeapon,
                    });
                }
            }
            if (_falls.Length == 0) _struck.Clear();
        }

        private bool Was(int fall, Entity chopper)
        {
            foreach (var struck in _struck)
                if (struck.Fall == fall && struck.Chopper == chopper) return true;
            return false;
        }
    }
}
