using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;

namespace Chopper.Simulation.Combat
{
    /// <summary>
    /// The automatic gun on a chopper's turret slot (<see cref="Definitions.TurretWeaponDefinition"/>). On every chopper, as a
    /// ghost's component set is fixed; <see cref="HitscanWeaponConfig.FireInterval"/> 0 = this loadout has no turret.
    /// </summary>
    public struct ChopperTurret : IComponentData
    {
        /// <summary>The gun. <see cref="HitscanWeaponConfig.MuzzleOffset"/> = the turret's centre in chopper space.</summary>
        public HitscanWeaponConfig Gun;
        /// <summary>Centre to barrel tip, metres.</summary>
        public float BarrelLength;
        /// <summary>Radians per second, relative to the chopper.</summary>
        public float TurnRate;
        /// <summary>Fires only when the barrel is within this angle of the aim point, radians.</summary>
        public float FireCone;
        /// <summary>Random aim error per shot, radians.</summary>
        public float Spread;
        /// <summary>How far up it can aim, radians above the chopper's own level.</summary>
        public float MaxUp;
    }

    /// <summary>Written by the server. Clients turn the model and draw tracers from it.</summary>
    public struct ChopperTurretState : IComponentData
    {
        /// <summary>Direction of the barrel in chopper space, so it does not shake when the chopper turns. 0 = forward.</summary>
        [GhostField(Quantization = 1000)] public float3 Aim;
        /// <summary>Shots fired so far; clients draw a tracer each time it goes up.</summary>
        [GhostField] public uint ShotCount;
        public float Cooldown;
        public Random Random;
    }

    /// <summary>Pure rules of the chopper turret, shared by the server, the clients and the EditMode tests.</summary>
    public static class ChopperTurretRules
    {
        /// <summary>The barrel can point there: not up through its own chopper. Direction in chopper space, unit length.</summary>
        public static bool InArc(float3 localDirection, float maxUp) => localDirection.y <= math.sin(maxUp);

        /// <summary>The barrel in world space.</summary>
        public static float3 WorldAim(quaternion chopper, float3 localAim) =>
            math.mul(chopper, math.normalizesafe(localAim, math.forward()));

        /// <summary>World muzzle: the turret's centre plus the barrel along the aim.</summary>
        public static float3 Muzzle(float3 position, quaternion rotation, in ChopperTurret turret, float3 worldAim) =>
            position + math.mul(rotation, turret.Gun.MuzzleOffset) + worldAim * turret.BarrelLength;

        /// <summary>
        /// The turn of the model on its mount. The mount ring is part of the model, so it turns fully left and right, but
        /// tilts only <paramref name="maxTilt"/> (the ring would leave the hull). Rounds always follow the true aim.
        /// </summary>
        public static quaternion ModelTurn(float3 localAim, float maxTilt)
        {
            var aim = math.normalizesafe(localAim, math.forward());
            var level = math.length(aim.xz);
            // Straight down has no left or right.
            var yaw = level > 1e-3f ? math.atan2(aim.x, aim.z) : 0f;
            var down = math.clamp(-math.atan2(aim.y, level), -maxTilt, maxTilt);
            return math.mul(quaternion.RotateY(yaw), quaternion.RotateX(down));
        }
    }
}
