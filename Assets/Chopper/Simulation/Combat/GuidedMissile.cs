using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;

namespace Chopper.Simulation.Combat
{
    /// <summary>
    /// A guided missile ghost. The server owns and flies it; the shooter predicts its own copy (predicted spawn), so the
    /// launch is instant; others see it interpolated. Fields that steering needs are ghost fields, so any copy can fly.
    /// </summary>
    public struct GuidedMissile : IComponentData
    {
        [GhostField] public Entity Target;
        [GhostField(Quantization = 100)] public float3 Velocity;
        [GhostField(Quantization = 10)] public float Speed;
        [GhostField(Quantization = 1000)] public float TurnRate;
        [GhostField(Quantization = 100)] public float NavigationGain;
        [GhostField(Quantization = 100)] public float Remaining;
        [GhostField(Quantization = 100)] public float ArmRemaining;
        public SeekerType Seeker;

        // Server only (damage is decided there).
        public Entity Shooter;
        /// <summary>Server only (not sent): the shooter at launch, for kill credit if its chopper is gone at impact.</summary>
        public AttackerSnapshot Attacker;
        public float ProximityFuse;
        /// <summary>Server: with no target, the fuse goes off near these (weapons that fire without a lock). None = contact only.</summary>
        public TargetClass FreeFuse;
        public float DirectDamage;
        public float SplashDamage;
        public float SplashRadius;
        /// <summary>Cluster payload; <see cref="ClusterConfig.Count"/> 0 = a normal missile.</summary>
        public ClusterConfig Cluster;
        /// <summary>Server: time left to the timed split (clusters only).</summary>
        public float SplitRemaining;
        /// <summary>Flares do not fool this one (part of a swarm salvo).</summary>
        public bool IgnoresFlares;
        /// <summary>Fooled: it chases the target's flare cloud, and loses the target when the flares burn out. Sent to
        /// clients: the target's missile warning stops once the flares fooled it (owner bug, 18 Nov 2026).</summary>
        [GhostField] public bool Decoyed;
        /// <summary>Pylon module id, for the client's look and sound (Docs/WeaponFeelPlan.md). Set once at launch; a ghost
        /// field so other players' clients see it too.</summary>
        [GhostField] public ushort ModuleId;
        /// <summary>Server: short name of the weapon that fired it, for the match log.</summary>
        public Unity.Collections.FixedString32Bytes Weapon;

        // Set at launch the same way on the server and the shooter's predicted copy (no ghost fields: they never change).
        /// <summary>The curving flight; the age comes from <see cref="Lifetime"/> - <see cref="Remaining"/>.</summary>
        public MissileArc Arc;
        public float Lifetime;
        public float FullSpeed;
        public float WeavePhase;
    }

    /// <summary>Server to all: a missile exploded here (its ghost is removed, so clients need the place).</summary>
    public struct MissileDetonatedRpc : IRpcCommand
    {
        public float3 Position;
    }

    /// <summary>Steering maths shared by the missile system and tests.</summary>
    public static class Guidance
    {
        /// <summary>How far ahead of the missile the aim point sits, in seconds of flight. Shorter = it snaps to the line and swings past it.</summary>
        private const float AimLeadSeconds = 0.4f;

        /// <summary>
        /// Where an aim-guided missile steers: a point on the shooter's nose line, a little ahead of the missile. So it
        /// joins the line and then flies along it, at any range. The line moves with the shooter: its sideways speed goes into
        /// the point, or a drifting shooter's missile stays beside the line (measured: 11 m at 30 m/s).
        /// </summary>
        public static float3 AimLinePoint(float3 origin, float3 forward, float3 shooterVelocity, float3 missile, float speed)
        {
            var along = math.max(0f, math.dot(missile - origin, forward));
            var drift = shooterVelocity - forward * math.dot(shooterVelocity, forward);
            return origin + forward * (along + speed * AimLeadSeconds) + drift * AimLeadSeconds;
        }

        /// <summary>
        /// Lead pursuit: aim at where the target will be when the missile arrives (scaled by the navigation gain; 3 =
        /// full lead), then turn the velocity towards it by at most <paramref name="turnRate"/> × dt. Speed is kept.
        /// </summary>
        public static float3 Steer(float3 position, float3 velocity, float3 targetPosition, float3 targetVelocity,
            float speed, float turnRate, float navigationGain, float deltaTime)
        {
            var toTarget = targetPosition - position;
            var timeToGo = math.length(toTarget) / math.max(speed, 1f);
            var lead = math.saturate(navigationGain / 3f) * timeToGo;
            var aim = math.normalizesafe(toTarget + targetVelocity * lead, math.normalizesafe(velocity));

            var heading = math.normalizesafe(velocity, aim);
            var angle = math.acos(math.clamp(math.dot(heading, aim), -1f, 1f));
            var maxTurn = turnRate * deltaTime;
            if (angle <= maxTurn || angle < 1e-5f) return aim * speed;

            // Rotate the heading towards the aim by maxTurn around their common axis.
            var axis = math.normalizesafe(math.cross(heading, aim), math.up());
            var turned = math.mul(quaternion.AxisAngle(axis, maxTurn), heading);
            return math.normalizesafe(turned) * speed;
        }

        /// <summary>
        /// Time for a straight projectile at <paramref name="projectileSpeed"/> (relative to the shooter) to meet a target
        /// at <paramref name="relativePosition"/> moving at <paramref name="relativeVelocity"/> (both relative to the
        /// shooter). False when the projectile can never catch it. The aim point is position + velocity × time.
        /// </summary>
        public static bool InterceptTime(float3 relativePosition, float3 relativeVelocity, float projectileSpeed, out float time)
        {
            // |p + v t| = s t  →  (v·v − s²) t² + 2 (p·v) t + p·p = 0
            var a = math.dot(relativeVelocity, relativeVelocity) - projectileSpeed * projectileSpeed;
            var b = 2f * math.dot(relativePosition, relativeVelocity);
            var c = math.dot(relativePosition, relativePosition);
            time = 0f;

            if (math.abs(a) < 1e-4f)
            {
                // Target as fast as the projectile: one root, only if it comes towards us.
                if (b >= 0f) return false;
                time = -c / b;
                return true;
            }

            var discriminant = b * b - 4f * a * c;
            if (discriminant < 0f) return false;
            var root = math.sqrt(discriminant);
            var t1 = (-b - root) / (2f * a);
            var t2 = (-b + root) / (2f * a);
            // The smallest positive root.
            time = t1 > 0f && (t1 < t2 || t2 <= 0f) ? t1 : t2;
            return time > 0f;
        }
    }
}
