using System;
using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;

namespace Chopper.Simulation.Combat
{
    /// <summary>What a seeker can lock on to.</summary>
    [Flags]
    public enum TargetClass : byte
    {
        None = 0,
        Air = 1,
        Ground = 2,
        All = Air | Ground,
    }

    public enum SeekerType : byte
    {
        /// <summary>Not a guided weapon: no lock.</summary>
        None = 0,
        /// <summary>Locks the hottest target in the cone; fooled by flares.</summary>
        Heat = 1,
        /// <summary>No lock: the missile follows the shooter's nose while the pylon trigger is held, and flies straight
        /// when it is let go (<see cref="Guidance.AimLinePoint"/>).</summary>
        Aim = 2,
    }

    /// <summary>Anything a seeker can lock: choppers (air), ground targets, later turrets, bases and the nuke.</summary>
    public struct Targetable : IComponentData
    {
        public TargetClass Class;
        /// <summary>Heat at rest. Speed and dash add to it (<see cref="Seeker.Heat"/>).</summary>
        public float BaseHeat;
        /// <summary>Seekers take this many times longer to lock it (pilot trait, WRAITH). 0 = 1 (not set).</summary>
        public float LockTimeScale;

        public float LockScale => LockTimeScale > 0f ? LockTimeScale : 1f;
    }

    /// <summary>
    /// The lock of this chopper's selected pylon weapon. Only the server writes it (<see cref="TargetLockSystem"/>);
    /// the owner gets it for the HUD.
    /// </summary>
    public struct TargetLock : IComponentData
    {
        [GhostField] public Entity Target;
        /// <summary>0 = just started, 1 = locked.</summary>
        [GhostField(Quantization = 100)] public float Progress;
        [GhostField] public bool Locked;
        /// <summary>The seeker is on the target's burning flares, not the target (see <see cref="FlareFlight"/>).</summary>
        [GhostField] public bool OnFlares;
        /// <summary>The best target in the cone that is under the lock floor (<see cref="LockFloor"/>): the HUD crosses it out.</summary>
        [GhostField] public Entity LowTarget;
        /// <summary>Server only (not sent): seconds the lock still holds with the target out of the cone or sight.</summary>
        public float Grace;
    }

    /// <summary>Server-written warnings for this chopper's pilot: how many enemies are locking it, and how many have a lock.</summary>
    public struct ThreatState : IComponentData
    {
        [GhostField] public byte Locking;
        [GhostField] public byte LockedBy;
    }

    /// <summary>Seeker maths shared by the lock system and tests. Pure functions, Burst friendly.</summary>
    public static class Seeker
    {
        /// <summary>True for seekers that lock a target (not <see cref="SeekerType.Aim"/>, which the pilot steers).</summary>
        public static bool Locks(SeekerType type) => type == SeekerType.Heat;

        /// <summary>Heat per m/s of speed (fast choppers glow brighter to a seeker).</summary>
        public const float HeatPerSpeed = 0.01f;
        /// <summary>Extra heat right after a dash (engine at full power).</summary>
        public const float DashHeat = 0.5f;

        public static float Heat(in Targetable target, float speed, bool dashing) =>
            target.BaseHeat + speed * HeatPerSpeed + (dashing ? DashHeat : 0f);

        /// <summary>True when the target is inside the seeker cone and range.</summary>
        /// <param name="coneCos">Cosine of the cone half-angle.</param>
        /// <param name="alignment">Cosine of the angle off the seeker axis (1 = dead ahead).</param>
        public static bool InCone(float3 origin, float3 forward, float3 target, float coneCos, float range,
            out float distance, out float alignment)
        {
            var offset = target - origin;
            distance = math.length(offset);
            alignment = distance > 1e-3f ? math.dot(offset / distance, forward) : 1f;
            return distance <= range && alignment >= coneCos;
        }

        /// <summary>Holding a lock with the target out of the cone or sight: it must still be lockable and this close.</summary>
        public const float GraceRangeScale = 1.25f;

        /// <summary>
        /// The grace left after this tick. In sight: full again. Out of sight: counts down; the lock breaks at 0.
        /// </summary>
        public static float TickGrace(float grace, bool inSight, float graceSeconds, float deltaTime) =>
            inSight ? graceSeconds : grace - deltaTime;

        /// <summary>Higher = better target: hot, near the centre of the cone, close.</summary>
        public static float Score(float heat, float alignment, float distance) =>
            heat * alignment * alignment / math.max(distance, 1f);
    }
}
