using System.Collections.Generic;
using Chopper.Simulation.Config;
using Chopper.Simulation.Match;
using UnityEngine;

namespace Chopper.Simulation.City
{
    /// <summary>
    /// How buildings break (Docs/BuildingDestructionDesign.md, section 6). On the CityState prefab, so it is baked into each
    /// city scene: after a change, the server and the game must be built again.
    /// </summary>
    [CreateAssetMenu(menuName = "Chopper/City Damage Settings")]
    public sealed class CityDamageSettings : ScriptableObject, IValidatedAsset
    {
        [Header("Nuke")]
        [SerializeField, Tooltip("Buildings nearer than this to the blast fall (m).")]
        private float nukeFallRadius = 300f;
        [SerializeField, Tooltip("Buildings nearer than this are damaged (m).")]
        private float nukeDamageRadius = 600f;
        [SerializeField, Tooltip("Falls happen in groups this far apart (s). Longer = less server work.")]
        private float batchSeconds = 0.1f;

        [Header("Ruin")]
        [SerializeField, Range(0.05f, 0.9f), Tooltip("Share of the height that stays.")]
        private float ruinShare = 0.25f;
        [SerializeField, Tooltip("Lowest ruin (m).")]
        private float ruinMinHeight = 6f;
        [SerializeField, Tooltip("Highest ruin (m).")]
        private float ruinMaxHeight = 25f;

        [Header("Weapons against small buildings")]
        [SerializeField, Min(1f), Tooltip("Health of the lowest buildings (12 m or less). A full load of bombs does about 360.")]
        private float lowHealth = 250f;
        [SerializeField, Min(1f), Tooltip("Health of the highest ones (40 m or more).")]
        private float highHealth = 400f;
        [SerializeField, Range(0f, 1f), Tooltip("Bullets do this share of their damage; explosions do all.")]
        private float bulletScale = 0.25f;
        [SerializeField, Range(0f, 1f), Tooltip("Under this share of its health a building looks damaged.")]
        private float damagedShare = 0.5f;

        [Header("Weapons against towers and landmarks: holes")]
        [SerializeField, Min(1f), Tooltip("Damage at one place that makes a hole.")]
        private float biteDamage = 60f;
        [SerializeField, Min(1f), Tooltip("Damage at one place that sets the hole on fire.")]
        private float biteBurnDamage = 240f;
        [SerializeField, Min(1f), Tooltip("Damage at one place that makes the hole full size.")]
        private float biteFullDamage = 360f;
        [SerializeField, Min(1f), Tooltip("Radius of a new hole (m).")]
        private float biteMinRadius = 5f;
        [SerializeField, Min(1f), Tooltip("Radius of a full hole (m).")]
        private float biteMaxRadius = 7.5f;

        [Header("Choppers beside a building that weapons bring down")]
        [SerializeField, Min(0f), Tooltip("Damage, once per fall. Choppers have 63 to 172 health without armour.")]
        private float fallDamage = 90f;
        [SerializeField, Min(0f), Tooltip("It still hits this far beside its walls (m).")]
        private float fallMargin = 4f;

        public CityDamageRules Rules => new()
        {
            NukeFallRadius = nukeFallRadius,
            NukeDamageRadius = nukeDamageRadius,
            BatchSeconds = batchSeconds,
            RuinShare = ruinShare,
            RuinMinHeight = ruinMinHeight,
            RuinMaxHeight = ruinMaxHeight,
            LowHealth = lowHealth,
            HighHealth = highHealth,
            BulletScale = bulletScale,
            DamagedShare = damagedShare,
            BiteDamage = biteDamage,
            BiteBurnDamage = biteBurnDamage,
            BiteFullDamage = biteFullDamage,
            BiteMinRadius = biteMinRadius,
            BiteMaxRadius = biteMaxRadius,
            FallDamage = fallDamage,
            FallMargin = fallMargin,
        };

        public void CollectProblems(List<string> problems)
        {
            if (nukeDamageRadius < nukeFallRadius) problems.Add($"{name}: the damage radius is smaller than the fall radius.");
            if (nukeDamageRadius > NukeShock.Radius) problems.Add($"{name}: the damage radius is larger than the shock front's reach ({NukeShock.Radius} m).");
            if (highHealth < lowHealth) problems.Add($"{name}: high buildings have less health than low ones.");
            if (biteFullDamage < biteDamage || biteMaxRadius < biteMinRadius) problems.Add($"{name}: a full hole is smaller than a new one.");
            if (ruinMaxHeight < ruinMinHeight) problems.Add($"{name}: the highest ruin is lower than the lowest ruin.");
        }
    }
}
