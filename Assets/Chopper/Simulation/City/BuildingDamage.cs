using Chopper.Simulation.Combat;
using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;

namespace Chopper.Simulation.City
{
    /// <summary>
    /// A hole that weapons made in a tower or landmark: looks only, the collision stays. In the city ghost, so a late player
    /// and a spectator see the same holes. A fixed number of slots; a slot with no radius is empty.
    /// </summary>
    [InternalBufferCapacity(0)]
    public struct CityBite : IBufferElementData
    {
        /// <summary>Slots for the whole city, and the most for one building (the shader has room for four).</summary>
        public const int Slots = 64;
        public const int PerBuilding = 4;

        /// <summary><see cref="CityBuilding.Id"/>.</summary>
        [GhostField] public ushort Building;
        /// <summary>World position of the first hit (m).</summary>
        [GhostField(Quantization = 4)] public float3 Position;
        /// <summary>Size (m); 0 = this slot is empty.</summary>
        [GhostField(Quantization = 4)] public float Radius;
        /// <summary>1 = it burns and smokes.</summary>
        [GhostField] public byte Burning;
    }

    /// <summary>Server only, added when the city loads. Not <see cref="Health"/>: a building is no kill, XP or kill feed line.</summary>
    public struct CityBuildingHealth : IComponentData
    {
        public float Current;
        public float Max;
    }

    /// <summary>Pure rules of weapon damage to buildings (Docs/BuildingDestructionDesign.md, section 6). Tests.</summary>
    public static class BuildingHits
    {
        /// <summary>The weapon's name of a kill by a falling building (kill feed, match log).</summary>
        public const string FallWeapon = "Falling Building";

        private const float LowTop = 12f;
        private const float HighTop = 40f;

        /// <summary>Health of a building whose roof is <paramref name="top"/> m high: a slum hut to a full block.</summary>
        public static float Health(float top, in CityDamageRules rules) =>
            math.lerp(rules.LowHealth, rules.HighHealth, math.saturate((top - LowTop) / (HighTop - LowTop)));

        /// <summary>Damage that a hit does to a building: bullets do little, crashes and burns nothing.</summary>
        public static float Amount(DamageKind kind, float amount, in CityDamageRules rules) => kind switch
        {
            DamageKind.Bullet => math.max(amount, 0f) * rules.BulletScale,
            DamageKind.Explosion => math.max(amount, 0f),
            _ => 0f,
        };

        /// <summary>State after hits left a small building with <paramref name="current"/> health. It never goes back. One that
        /// <paramref name="holds"/> a spawn point or an objective does not fall.</summary>
        public static CityBuildingState After(CityBuildingState now, float current, float max, bool holds, in CityDamageRules rules)
        {
            var next = current <= 0f && !holds ? CityBuildingState.Ruin
                : current < max * rules.DamagedShare ? CityBuildingState.Damaged
                : CityBuildingState.Whole;
            return next > now ? next : now;
        }

        /// <summary>Radius (m) of a hole after this much damage at one place; 0 = no hole yet.</summary>
        public static float BiteRadius(float damage, in CityDamageRules rules) => damage < rules.BiteDamage ? 0f
            : math.lerp(rules.BiteMinRadius, rules.BiteMaxRadius,
                math.saturate((damage - rules.BiteDamage) / math.max(rules.BiteFullDamage - rules.BiteDamage, 1f)));

        /// <summary>Seconds a fall takes: 2 s for a low block to 4 s for a tower.</summary>
        public static float FallSeconds(float drop) => math.lerp(2f, 4f, math.saturate((drop - 15f) / 185f));

        /// <summary>Share of the drop done after <paramref name="share"/> of the time: slow at first, then faster.</summary>
        public static float FallCurve(float share)
        {
            share = math.saturate(share);
            return share * share;
        }

        /// <summary>The falling building hits a chopper at <paramref name="local"/> (building space): in its plot, or up to
        /// <paramref name="margin"/> beside it, and not above the roof as it is now.</summary>
        public static bool Struck(float3 local, float3 min, float3 max, float roof, float margin) =>
            math.all(local.xz > min.xz - margin) && math.all(local.xz < max.xz + margin) && local.y < roof;
    }
}
