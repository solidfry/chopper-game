using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;

namespace Chopper.Simulation.Ground
{
    /// <summary>
    /// How a ground vehicle drives. The vehicle is also a turret (<see cref="Combat.TurretConfig"/>): aim, fire, damage,
    /// respawn, tracers and bot targeting come from there. Server only; clients see the replicated pose.
    /// </summary>
    [GhostComponent(PrefabType = GhostPrefabType.Server)]
    public struct GroundVehicle : IComponentData
    {
        /// <summary>Metres per second.</summary>
        public float MaxSpeed;
        /// <summary>Metres per second, per second.</summary>
        public float Acceleration;
        public float Braking;
        /// <summary>Radians per second. It can turn on the spot.</summary>
        public float TurnRate;
        /// <summary>Share of <see cref="MaxSpeed"/> while its gun has a target.</summary>
        public float FightSpeed;
        /// <summary>Half the track (x) and half the wheel base (y), metres: where the ground is measured.</summary>
        public float2 HalfFootprint;
        /// <summary>Patrol ring: this far outside the base zone (or the pad's guarded area), metres.</summary>
        public float RingMargin;
        /// <summary>Places on the patrol ring.</summary>
        public int RingPoints;
        /// <summary>Seconds it waits at each place.</summary>
        public float WaitSeconds;
    }

    /// <summary>What the vehicle guards: its team's base, or the nuke pad for a neutral one. Radius 0 = not known yet.</summary>
    [GhostComponent(PrefabType = GhostPrefabType.Server)]
    public struct GroundPost : IComponentData
    {
        public float3 Centre;
        public float Radius;
    }

    [GhostComponent(PrefabType = GhostPrefabType.Server)]
    public struct GroundDriveState : IComponentData
    {
        /// <summary>Metres per second, forward.</summary>
        public float Speed;
        /// <summary>Heading, radians (0 = +z, as <see cref="quaternion.RotateY"/>).</summary>
        public float Yaw;
        /// <summary>The ground's normal, smoothed.</summary>
        public float3 Up;
        /// <summary>The patrol place it drives to.</summary>
        public int RingIndex;
        /// <summary>The next waypoint in <see cref="GroundWaypoint"/>.</summary>
        public int PathIndex;
        /// <summary>Seconds until it looks for its next path.</summary>
        public float Wait;
        /// <summary>It stands on the ground map.</summary>
        public bool Placed;
    }

    /// <summary>The path to the next patrol place, seen from above.</summary>
    [GhostComponent(PrefabType = GhostPrefabType.Server)]
    [InternalBufferCapacity(0)]
    public struct GroundWaypoint : IBufferElementData
    {
        public float2 Position;
    }

    /// <summary>The model's moving parts. Only clients use it (<c>GroundVehicleLookSystem</c>).</summary>
    [GhostComponent(PrefabType = GhostPrefabType.Client)]
    public struct GroundVehicleRig : IComponentData
    {
        /// <summary>The team lights' renderer; null when the model has none.</summary>
        public Entity Lights;
        /// <summary>Metres.</summary>
        public float WheelRadius;
    }

    /// <summary>One wheel: a child that turns about its x axis. Its x position says which side it is on.</summary>
    [GhostComponent(PrefabType = GhostPrefabType.Client)]
    [InternalBufferCapacity(8)]
    public struct GroundWheel : IBufferElementData
    {
        public Entity Value;
    }

    /// <summary>Pure driving rules, shared by the server system and the EditMode tests.</summary>
    public static class GroundDrive
    {
        /// <summary>A waypoint counts as reached at this distance, metres.</summary>
        public const float ReachDistance = 3f;
        /// <summary>With the target further to the side than this it stops and turns on the spot, radians.</summary>
        private const float PivotAngle = 0.9f;

        /// <summary>The place <paramref name="index"/> on a ring round <paramref name="centre"/>.</summary>
        public static float2 RingPoint(float2 centre, float radius, int index, int count)
        {
            math.sincos(2f * math.PI * index / math.max(count, 1), out var s, out var c);
            return centre + new float2(s, c) * radius;
        }

        /// <summary>The angle to turn to face a direction, -pi to pi.</summary>
        public static float TurnTo(float yaw, float2 direction)
        {
            var turn = math.atan2(direction.x, direction.y) - yaw;
            return math.atan2(math.sin(turn), math.cos(turn));
        }

        /// <summary>
        /// One step toward <paramref name="target"/>: turns at the turn rate, slows down for a corner, and brakes in time
        /// when the target is the end of the path. Returns the move in this step, metres.
        /// </summary>
        public static float2 Step(ref GroundDriveState state, in GroundVehicle vehicle, float2 position, float2 target,
            bool isEnd, float speedScale, float deltaTime)
        {
            var offset = target - position;
            var distance = math.length(offset);
            var turn = distance > 1e-3f ? TurnTo(state.Yaw, offset) : 0f;
            var maxTurn = vehicle.TurnRate * deltaTime;
            state.Yaw += math.clamp(turn, -maxTurn, maxTurn);

            var wanted = vehicle.MaxSpeed * speedScale * math.saturate(1f - math.abs(turn) / PivotAngle);
            if (isEnd) wanted = math.min(wanted, math.sqrt(2f * vehicle.Braking * distance));
            return Roll(ref state, vehicle, wanted, deltaTime);
        }

        /// <summary>Brings the speed toward <paramref name="wanted"/> and moves along the heading.</summary>
        public static float2 Roll(ref GroundDriveState state, in GroundVehicle vehicle, float wanted, float deltaTime)
        {
            var change = (wanted > state.Speed ? vehicle.Acceleration : vehicle.Braking) * deltaTime;
            state.Speed += math.clamp(wanted - state.Speed, -change, change);
            math.sincos(state.Yaw, out var s, out var c);
            return new float2(s, c) * (state.Speed * deltaTime);
        }

        /// <summary>
        /// The ground speed of a wheel <paramref name="side"/> metres right of the middle (left: below 0), metres per second.
        /// In a right turn the right wheels are slower; on the spot they go backward.
        /// </summary>
        public static float WheelSpeed(float speed, float yawRate, float side) => speed - yawRate * side;

        /// <summary>The rotation of a hull with this heading on ground with this normal.</summary>
        public static quaternion Rotation(float yaw, float3 up)
        {
            math.sincos(yaw, out var s, out var c);
            var heading = new float3(s, 0f, c);
            return quaternion.LookRotationSafe(heading - up * math.dot(heading, up), up);
        }

        /// <summary>The normal of the ground through four points at the ends of the footprint.</summary>
        public static float3 GroundNormal(float3 front, float3 back, float3 left, float3 right)
        {
            var normal = math.normalizesafe(math.cross(front - back, right - left), math.up());
            return normal.y < 0f ? -normal : normal;
        }
    }
}
