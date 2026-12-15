using Chopper.Simulation.Combat;
using Chopper.Simulation.Match;
using Unity.Burst;
using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;
using Unity.Physics;
using Unity.Physics.Systems;
using Unity.Transforms;

namespace Chopper.Simulation.Ground
{
    /// <summary>
    /// Server only. Drives the ground vehicles (<see cref="GroundVehicle"/>): each one patrols a ring round its post on the
    /// streets of the <see cref="GroundNav"/> map, slows down while its gun has a target, and stands still while it is
    /// destroyed (<see cref="TurretState.Down"/>; it is repaired where it stands). The body is kinematic and moves by its
    /// velocity, so a chopper that hits it feels a solid, moving thing.
    /// </summary>
    [BurstCompile]
    [WorldSystemFilter(WorldSystemFilterFlags.ServerSimulation)]
    [UpdateInGroup(typeof(PhysicsSystemGroup))]
    [UpdateBefore(typeof(PhysicsInitializeGroup))]
    public partial struct GroundVehicleSystem : ISystem
    {
        /// <summary>How far from a wanted place a street may be, in cells.</summary>
        private const int SnapCells = 8;
        private const int MaxWaypoints = 64;
        /// <summary>Seconds before it tries the next place when there is no way to this one.</summary>
        private const float RetrySeconds = 0.5f;
        /// <summary>How fast the hull follows the slope and height of the ground, per second.</summary>
        private const float GroundResponse = 8f;
        /// <summary>The ground is looked for this far above and below the vehicle, metres.</summary>
        private const float GroundReach = 3f;

        private NativeArray<float> _cost;
        private NativeArray<float> _score;
        private NativeArray<int> _parent;
        private NativeArray<int> _heap;
        private NativeArray<int> _slot;

        [BurstCompile]
        public void OnCreate(ref SystemState state)
        {
            state.RequireForUpdate<GroundVehicle>();
            state.RequireForUpdate<PhysicsWorldSingleton>();
        }

        [BurstCompile]
        public void OnDestroy(ref SystemState state) => Free();

        [BurstCompile]
        public void OnUpdate(ref SystemState state)
        {
            // What each vehicle guards: its team's base, or the nuke pad.
            foreach (var (post, vehicle, turret) in SystemAPI.Query<RefRW<GroundPost>, RefRO<GroundVehicle>, RefRO<TurretConfig>>())
            {
                if (post.ValueRO.Radius > 0f) continue;
                var team = turret.ValueRO.Team;
                var margin = vehicle.ValueRO.RingMargin;
                if (team == 0)
                {
                    if (SystemAPI.TryGetSingleton<NukePad>(out var pad))
                        post.ValueRW = new GroundPost { Centre = pad.Position, Radius = pad.Radius + margin };
                    continue;
                }
                foreach (var zone in SystemAPI.Query<RefRO<NukeBase>>())
                    if (zone.ValueRO.Team == team)
                        post.ValueRW = new GroundPost { Centre = zone.ValueRO.Position, Radius = zone.ValueRO.Radius + margin };
            }

            if (!SystemAPI.TryGetSingleton<GroundNav>(out var nav)) return;
            if (!_cost.IsCreated || _cost.Length < nav.Grid.Count) Allocate(nav.Grid.Count);

            var world = SystemAPI.GetSingleton<PhysicsWorldSingleton>().CollisionWorld;
            var deltaTime = SystemAPI.Time.DeltaTime;
            var searched = false; // one path search a tick

            foreach (var (vehicle, post, drive, turret, velocity, transform, path, entity) in SystemAPI
                         .Query<RefRO<GroundVehicle>, RefRO<GroundPost>, RefRW<GroundDriveState>, RefRO<TurretState>,
                             RefRW<PhysicsVelocity>, RefRW<LocalTransform>, DynamicBuffer<GroundWaypoint>>()
                         .WithAll<PhysicsMass>().WithEntityAccess())
            {
                ref var s = ref drive.ValueRW;
                velocity.ValueRW = default;
                if (post.ValueRO.Radius <= 0f) continue;
                if (!s.Placed && !Place(nav, world, post.ValueRO, vehicle.ValueRO, ref s, ref transform.ValueRW)) continue;

                var position = transform.ValueRO.Position;
                float2 move;
                if (!turret.ValueRO.Down && s.PathIndex < path.Length)
                {
                    var target = path[s.PathIndex].Position;
                    var isEnd = s.PathIndex == path.Length - 1;
                    var scale = turret.ValueRO.Target != Entity.Null ? vehicle.ValueRO.FightSpeed : 1f;
                    move = GroundDrive.Step(ref s, vehicle.ValueRO, position.xz, target, isEnd, scale, deltaTime);
                    if (math.distance(position.xz + move, target) < GroundDrive.ReachDistance)
                    {
                        s.PathIndex++;
                        if (isEnd) s.Wait = vehicle.ValueRO.WaitSeconds;
                    }
                }
                else
                {
                    move = GroundDrive.Roll(ref s, vehicle.ValueRO, 0f, deltaTime);
                    if (!turret.ValueRO.Down) s.Wait -= deltaTime;
                    if (!turret.ValueRO.Down && s.Wait <= 0f && !searched)
                    {
                        searched = true;
                        s.RingIndex = (s.RingIndex + 1) % vehicle.ValueRO.RingPoints;
                        if (!Plan(nav, post.ValueRO, vehicle.ValueRO, position.xz, ref s, path)) s.Wait = RetrySeconds;
                    }
                }

                var next = OnGround(world, vehicle.ValueRO, ref s, position + new float3(move.x, 0f, move.y), deltaTime);
                velocity.ValueRW = PhysicsVelocity.CalculateVelocityToTarget(SystemAPI.GetComponent<PhysicsMass>(entity), position,
                    transform.ValueRO.Rotation, next, 1f / deltaTime);
            }
        }

        /// <summary>Puts the vehicle on the first place of its ring that has a street, one try a tick.</summary>
        private static bool Place(in GroundNav nav, in CollisionWorld world, in GroundPost post, in GroundVehicle vehicle,
            ref GroundDriveState s, ref LocalTransform transform)
        {
            var cell = GroundNavRules.Nearest(nav.Grid, nav.Clearance.AsReadOnlySpan(), PatrolPlace(post, vehicle, s), SnapCells);
            var point = cell < 0 ? default : nav.Grid.Centre(nav.Grid.CellOf(cell));
            if (cell < 0 || !GroundRay.Top(world, point, out var height))
            {
                s.RingIndex = (s.RingIndex + 1) % vehicle.RingPoints;
                return false;
            }
            s.Placed = true;
            transform.Position = new float3(point.x, height, point.y);
            transform.Rotation = GroundDrive.Rotation(s.Yaw, s.Up);
            return true;
        }

        private static float2 PatrolPlace(in GroundPost post, in GroundVehicle vehicle, in GroundDriveState s) =>
            GroundDrive.RingPoint(post.Centre.xz, post.Radius, s.RingIndex, vehicle.RingPoints);

        /// <summary>Finds the way to the patrol place. False = no way there.</summary>
        private bool Plan(in GroundNav nav, in GroundPost post, in GroundVehicle vehicle, float2 from, ref GroundDriveState s,
            DynamicBuffer<GroundWaypoint> path)
        {
            path.Clear();
            s.PathIndex = 0;
            var clearance = nav.Clearance.AsReadOnlySpan();
            var start = GroundNavRules.Nearest(nav.Grid, clearance, from, SnapCells);
            var goal = GroundNavRules.Nearest(nav.Grid, clearance, PatrolPlace(post, vehicle, s), SnapCells);
            var memory = new GroundSearchMemory
            {
                Cost = _cost.AsSpan(), Score = _score.AsSpan(), Parent = _parent.AsSpan(), Heap = _heap.AsSpan(), Slot = _slot.AsSpan(),
            };
            var points = new NativeArray<float2>(MaxWaypoints, Allocator.Temp);
            var count = GroundNavRules.FindPath(nav.Grid, clearance, start, goal, memory, points.AsSpan());
            for (var i = 0; i < count; i++) path.Add(new GroundWaypoint { Position = points[i] });
            points.Dispose();
            return count > 0;
        }

        /// <summary>The pose on the ground at a place: height and slope from four rays at the ends of the footprint.</summary>
        private static RigidTransform OnGround(in CollisionWorld world, in GroundVehicle vehicle, ref GroundDriveState s,
            float3 position, float deltaTime)
        {
            math.sincos(s.Yaw, out var sin, out var cos);
            var forward = new float2(sin, cos) * vehicle.HalfFootprint.y;
            var side = new float2(cos, -sin) * vehicle.HalfFootprint.x;
            if (GroundAt(world, position, forward, out var front) && GroundAt(world, position, -forward, out var back) &&
                GroundAt(world, position, side, out var right) && GroundAt(world, position, -side, out var left))
            {
                var blend = 1f - math.exp(-GroundResponse * deltaTime);
                s.Up = math.normalizesafe(math.lerp(s.Up, GroundDrive.GroundNormal(front, back, left, right), blend), math.up());
                position.y = math.lerp(position.y, (front.y + back.y + left.y + right.y) * 0.25f, blend);
            }
            return new RigidTransform(GroundDrive.Rotation(s.Yaw, s.Up), position);
        }

        private static bool GroundAt(in CollisionWorld world, float3 position, float2 offset, out float3 point)
        {
            var at = position.xz + offset;
            var found = GroundRay.Between(world, at, position.y + GroundReach, position.y - GroundReach, out var height);
            point = new float3(at.x, height, at.y);
            return found;
        }

        private void Allocate(int cells)
        {
            Free();
            _cost = new NativeArray<float>(cells, Allocator.Persistent);
            _score = new NativeArray<float>(cells, Allocator.Persistent);
            _parent = new NativeArray<int>(cells, Allocator.Persistent);
            _heap = new NativeArray<int>(cells, Allocator.Persistent);
            _slot = new NativeArray<int>(cells, Allocator.Persistent);
        }

        private void Free()
        {
            if (!_cost.IsCreated) return;
            _cost.Dispose();
            _score.Dispose();
            _parent.Dispose();
            _heap.Dispose();
            _slot.Dispose();
        }
    }
}
