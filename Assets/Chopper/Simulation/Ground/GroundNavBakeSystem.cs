using Chopper.Simulation.Match;
using Unity.Burst;
using Unity.Collections;
using Unity.Entities;
using Unity.Jobs;
using Unity.Mathematics;
using Unity.Physics;

namespace Chopper.Simulation.Ground
{
    /// <summary>
    /// Server only. Makes the <see cref="GroundNav"/> map once the level is loaded and it has ground vehicles: rays down
    /// on the static colliders, on worker threads, over the area the vehicles patrol only (not the whole arena). The
    /// highest surface counts, so a roof is "ground" that no street leads to, and the space under a bridge is closed.
    /// No vehicles = no cost. The map goes when the last vehicle goes.
    /// <para>Separate from the bots' <see cref="Bots.NavGrid"/>: its cells are 12 m, too coarse for a street.</para>
    /// </summary>
    [BurstCompile]
    [WorldSystemFilter(WorldSystemFilterFlags.ServerSimulation)]
    [UpdateInGroup(typeof(SimulationSystemGroup))]
    public partial struct GroundNavBakeSystem : ISystem
    {
        private const float CellSize = 4f;
        private const int MaxCells = 160_000;
        /// <summary>Space round the patrol rings, metres: a way round a block.</summary>
        private const float Margin = 80f;
        /// <summary>Cells this close to lava are closed, metres.</summary>
        private const float LavaMargin = 6f;
        /// <summary>The static colliders must stay the same this long (s) before the bake starts (subscene streaming).</summary>
        private const double SettleSeconds = 1.0;
        /// <summary>
        /// Cells measured per tick. The Edgegap server has one job worker, so a long job blocks every other job: the whole
        /// map at once stopped the match for 1.3 s at the first join (16 Dec 2026). This is about 6 ms a tick there.
        /// </summary>
        private const int CellsPerTick = 800;

        private EntityQuery _vehicles;
        private Entity _entity;
        private GroundGrid _grid;
        private NativeArray<byte> _clearance;

        private bool _baking;
        private JobHandle _bake;
        /// <summary>The first cell not measured yet; past the last one while the clearance is made.</summary>
        private int _nextCell;
        private bool _clearing;
        private CollisionWorld _world;
        private NativeArray<float> _low;
        private NativeArray<float> _high;
        private NativeArray<byte> _open;
        private NativeArray<int> _queue;
        private NativeList<LavaSegment> _lava;

        private int _staticBodies;
        private double _settledSince;

        [BurstCompile]
        public void OnCreate(ref SystemState state)
        {
            _vehicles = SystemAPI.QueryBuilder().WithAll<GroundVehicle>().Build();
        }

        [BurstCompile]
        public void OnDestroy(ref SystemState state)
        {
            DisposeBake();
            if (_clearance.IsCreated) _clearance.Dispose();
        }

        [BurstCompile]
        public void OnUpdate(ref SystemState state)
        {
            if (_vehicles.IsEmptyIgnoreFilter)
            {
                if (!_clearance.IsCreated) return;
                DisposeBake();
                if (state.EntityManager.Exists(_entity)) state.EntityManager.DestroyEntity(_entity);
                _clearance.Dispose();
                _entity = Entity.Null;
                return;
            }
            if (_baking)
            {
                if (!_bake.IsCompleted) return;
                if (!_clearing)
                {
                    _bake.Complete();
                    Continue();
                    return;
                }
                DisposeBake();
                _entity = state.EntityManager.CreateEntity();
                state.EntityManager.AddComponentData(_entity, new GroundNav { Grid = _grid, Clearance = _clearance });
                return;
            }
            if (_clearance.IsCreated || !SystemAPI.TryGetSingleton<PhysicsWorldSingleton>(out var physics)) return;

            var now = SystemAPI.Time.ElapsedTime;
            var staticBodies = physics.CollisionWorld.NumStaticBodies;
            if (staticBodies != _staticBodies || staticBodies <= 1)
            {
                _staticBodies = staticBodies;
                _settledSince = now;
                return;
            }
            if (now - _settledSince < SettleSeconds) return;

            // The area: the patrol ring of every vehicle that has a post.
            var min = new float3(float.MaxValue);
            var max = new float3(float.MinValue);
            foreach (var post in SystemAPI.Query<RefRO<GroundPost>>().WithAll<GroundVehicle>())
            {
                if (post.ValueRO.Radius <= 0f) continue;
                min = math.min(min, post.ValueRO.Centre - post.ValueRO.Radius);
                max = math.max(max, post.ValueRO.Centre + post.ValueRO.Radius);
            }
            if (min.x > max.x) return;

            state.CompleteDependency();
            _lava = new NativeList<LavaSegment>(64, Allocator.Persistent);
            foreach (var traffic in SystemAPI.Query<RefRO<Visuals.CityTraffic>>())
            {
                if (!traffic.ValueRO.Paths.IsCreated) continue;
                ref var lava = ref traffic.ValueRO.Paths.Value.Lava;
                for (var i = 0; i < lava.Length; i++)
                    for (var k = 1; k < lava[i].Points.Length; k++)
                        _lava.Add(new LavaSegment
                            { A = lava[i].Points[k - 1].xz, B = lava[i].Points[k].xz, HalfWidth = lava[i].Width * 0.5f });
            }
            Start(physics.CollisionWorld, min, max);
        }

        private void Start(in CollisionWorld world, float3 min, float3 max)
        {
            _grid = GroundGrid.Over(min.xz - Margin, max.xz + Margin, CellSize, MaxCells);
            var count = _grid.Count;
            _world = world.Clone();
            _low = new NativeArray<float>(count, Allocator.Persistent);
            _high = new NativeArray<float>(count, Allocator.Persistent);
            _open = new NativeArray<byte>(count, Allocator.Persistent);
            _queue = new NativeArray<int>(count, Allocator.Persistent, NativeArrayOptions.UninitializedMemory);
            _clearance = new NativeArray<byte>(count, Allocator.Persistent);
            _baking = true;
            _clearing = false;
            _nextCell = 0;
            Continue();
        }

        /// <summary>Starts the next part: some cells, or the clearance when every cell is measured.</summary>
        private void Continue()
        {
            var cells = math.min(CellsPerTick, _grid.Count - _nextCell);
            if (cells > 0)
            {
                _bake = new HeightJob
                {
                    World = _world, Grid = _grid, First = _nextCell, Lava = _lava.AsArray(), LavaMargin = LavaMargin,
                    Low = _low.GetSubArray(_nextCell, cells), High = _high.GetSubArray(_nextCell, cells),
                    Open = _open.GetSubArray(_nextCell, cells),
                }.Schedule(cells, 64);
                _nextCell += cells;
                return;
            }
            _clearing = true;
            _bake = new ClearanceJob
            {
                Grid = _grid, Low = _low, High = _high, Open = _open, Clearance = _clearance, Queue = _queue,
            }.Schedule();
        }

        private void DisposeBake()
        {
            if (!_baking) return;
            _bake.Complete();
            _world.Dispose();
            _low.Dispose();
            _high.Dispose();
            _open.Dispose();
            _queue.Dispose();
            _lava.Dispose();
            _baking = false;
        }

        /// <summary>The lowest and highest ground in each cell: five rays, so a wall inside a cell is seen.</summary>
        [BurstCompile]
        private struct HeightJob : IJobParallelFor
        {
            [ReadOnly] public CollisionWorld World;
            public GroundGrid Grid;
            /// <summary>The cell of index 0 in this part.</summary>
            public int First;
            [ReadOnly] public NativeArray<LavaSegment> Lava;
            public float LavaMargin;
            [WriteOnly] public NativeArray<float> Low;
            [WriteOnly] public NativeArray<float> High;
            [WriteOnly] public NativeArray<byte> Open;

            public void Execute(int index)
            {
                var centre = Grid.Centre(Grid.CellOf(First + index));
                var open = true;
                for (var i = 0; i < Lava.Length && open; i++) open = !Lava[i].Near(centre, LavaMargin);
                Open[index] = open ? (byte)1 : (byte)0;

                var low = float.PositiveInfinity;
                var high = float.NegativeInfinity;
                var arm = Grid.CellSize * 0.4f;
                for (var i = 0; i < 5 && open; i++)
                {
                    // The middle, then the four corners.
                    var offset = i == 0 ? float2.zero : new float2((i & 1) == 0 ? arm : -arm, i < 3 ? arm : -arm);
                    if (!GroundRay.Top(World, centre + offset, out var height))
                    {
                        low = float.PositiveInfinity; // a hole: closed
                        break;
                    }
                    low = math.min(low, height);
                    high = math.max(high, height);
                }
                Low[index] = low;
                High[index] = high;
            }
        }

        [BurstCompile]
        private struct ClearanceJob : IJob
        {
            public GroundGrid Grid;
            [ReadOnly] public NativeArray<float> Low;
            [ReadOnly] public NativeArray<float> High;
            [ReadOnly] public NativeArray<byte> Open;
            public NativeArray<byte> Clearance;
            public NativeArray<int> Queue;

            public void Execute() => GroundNavRules.BuildClearance(Grid, Low.AsReadOnlySpan(), High.AsReadOnlySpan(),
                Open.AsReadOnlySpan(), Clearance.AsSpan(), Queue.AsSpan());
        }
    }

    /// <summary>Rays straight down on the level (static colliders only: no choppers, no vehicles).</summary>
    public static class GroundRay
    {
        private const float Sky = 2000f;

        /// <summary>The highest static surface at a point seen from above.</summary>
        public static bool Top(in CollisionWorld world, float2 point, out float height) =>
            Between(world, point, Sky, -Sky, out height);

        /// <summary>The first static surface between two heights, from above.</summary>
        public static bool Between(in CollisionWorld world, float2 point, float from, float to, out float height)
        {
            var hits = new ClosestStatic(world.NumDynamicBodies);
            world.CastRay(new RaycastInput
            {
                Start = new float3(point.x, from, point.y),
                End = new float3(point.x, to, point.y),
                Filter = CollisionFilter.Default,
            }, ref hits);
            height = math.lerp(from, to, hits.MaxFraction);
            return hits.NumHits > 0;
        }

        /// <summary>The closest hit on a static body (static bodies come after the dynamic ones in the world).</summary>
        private struct ClosestStatic : ICollector<RaycastHit>
        {
            private readonly int _firstStatic;

            public ClosestStatic(int firstStatic)
            {
                _firstStatic = firstStatic;
                MaxFraction = 1f;
                NumHits = 0;
            }

            public bool EarlyOutOnFirstHit => false;
            public float MaxFraction { get; private set; }
            public int NumHits { get; private set; }

            public bool AddHit(RaycastHit hit)
            {
                if (hit.RigidBodyIndex < _firstStatic) return false;
                if (hit.Material.CollisionResponse == CollisionResponsePolicy.RaiseTriggerEvents) return false;
                MaxFraction = hit.Fraction;
                NumHits = 1;
                return true;
            }
        }
    }
}
