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

        public CityDamageRules Rules => new()
        {
            NukeFallRadius = nukeFallRadius,
            NukeDamageRadius = nukeDamageRadius,
            BatchSeconds = batchSeconds,
            RuinShare = ruinShare,
            RuinMinHeight = ruinMinHeight,
            RuinMaxHeight = ruinMaxHeight,
        };

        public void CollectProblems(List<string> problems)
        {
            if (nukeDamageRadius < nukeFallRadius) problems.Add($"{name}: the damage radius is smaller than the fall radius.");
            if (nukeDamageRadius > NukeShock.Radius) problems.Add($"{name}: the damage radius is larger than the shock front's reach ({NukeShock.Radius} m).");
            if (ruinMaxHeight < ruinMinHeight) problems.Add($"{name}: the highest ruin is lower than the lowest ruin.");
        }
    }
}
