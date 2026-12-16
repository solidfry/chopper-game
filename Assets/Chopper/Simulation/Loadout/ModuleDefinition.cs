using System.Collections.Generic;
using Chopper.Simulation.Config;
using Chopper.Simulation.Definitions;
using UnityEngine;

namespace Chopper.Simulation.Loadout
{
    /// <summary>
    /// Design data for one module (rotor, engine, armour, weapon, utility). Weapon modules point to their weapon
    /// tuning (<see cref="WeaponDefinition"/>).
    /// </summary>
    [CreateAssetMenu(menuName = "Chopper/Loadout/Module", fileName = "Module")]
    public sealed class ModuleDefinition : ScriptableObject, IValidatedAsset
    {
        [SerializeField, Tooltip("Unique, never 0, never reused. Saved in player loadouts.")]
        private ushort id;
        [SerializeField] private string displayName;
        [SerializeField, TextArea] private string description;
        [SerializeField] private SlotType slot;
        [SerializeField] private ModuleStats stats = ModuleStats.None;
        [SerializeField, Tooltip("Account level needed.")] private int unlockLevel;
        [SerializeField, Tooltip("Part chain: mastery level of the chassis class it is fitted on. 0 = no mastery needed.")]
        private int masteryLevel;
        [SerializeField, Tooltip("Part chain: the tier before this one (same slot). Empty = first tier or not in a chain.")]
        private ModuleDefinition parent;
        [SerializeField, Tooltip("Empty = fits every chassis.")]
        private ChassisDefinition[] allowedChassis = System.Array.Empty<ChassisDefinition>();
        [SerializeField, Tooltip("White picture for the UI, tinted there (Assets/Chopper/UI/Icons/Modules). Setup step 1 fills it.")]
        private Texture2D icon;
        [SerializeField, Tooltip("Mesh shown on the chassis socket (hangar and in game).")]
        private GameObject visual;
        [SerializeField, Tooltip("Degrees per second on the visual's local axes (rotor blades). Odd sockets turn the other way.")]
        private Vector3 visualSpin;
        [SerializeField, Tooltip("Weapons: barrel tip relative to the socket, in the visual's space (z = forward). Shots and " +
                                 "launches start here. Setup step 6 measures it from the kit model when it is zero.")]
        private Vector3 muzzle;
        [SerializeField, Tooltip("Engines: each nozzle mouth relative to the socket (z = forward; jets point back) and its size " +
                                 "(1 = the standard engine's). Boost jets, damage smoke and fire come from here. Setup step 6 " +
                                 "reads them from the kit's Exhaust sockets.")]
        private ExhaustNozzle[] exhausts = System.Array.Empty<ExhaustNozzle>();
        [SerializeField, Tooltip("Nose: a hitscan weapon. Pylon: a rocket or guided missile. Empty for non-weapon modules.")]
        private WeaponDefinition weapon;
        [SerializeField, Tooltip("Utility behaviour (flares, later EMP, shield...). Empty for most modules.")]
        private ModuleAbilityDefinition ability;

        public ushort Id => id;
        public string DisplayName => displayName;
        public string Description => description;
        public SlotType Slot => slot;
        public Texture2D Icon => icon;
        public GameObject Visual => visual;
        public Vector3 VisualSpin => visualSpin;
        public Vector3 Muzzle => muzzle;
        public IReadOnlyList<ExhaustNozzle> Exhausts => exhausts ?? System.Array.Empty<ExhaustNozzle>();
        public WeaponDefinition Weapon => weapon;
        public ModuleAbilityDefinition Ability => ability;
        public ModuleStats Stats => stats;
        public int UnlockLevel => unlockLevel;
        public int MasteryLevel => masteryLevel;
        public ModuleDefinition Parent => parent;

        public void CollectProblems(List<string> problems)
        {
            if (id == 0) problems.Add($"{name}: id must not be 0.");
            if (string.IsNullOrWhiteSpace(displayName)) problems.Add($"{name}: no display name.");
            if (stats.Weight < 0f) problems.Add($"{name}: weight must not be below 0.");
            if (stats.LiftMultiplier <= 0f || stats.TurnRateMultiplier <= 0f || stats.BoostRechargeMultiplier <= 0f ||
                stats.SpeedMultiplier <= 0f || stats.BoostPowerMultiplier <= 0f)
                problems.Add($"{name}: stat multipliers must be above 0 (1 = no change).");
            if (weapon is HitscanWeaponDefinition && slot != SlotType.Nose)
                problems.Add($"{name}: a hitscan weapon must be in the Nose slot.");
            if ((weapon is RocketWeaponDefinition || weapon is GuidedMissileDefinition || weapon is RepairDroneDefinition) && slot != SlotType.Pylon)
                problems.Add($"{name}: rockets and missiles must be in a Pylon slot.");
            if (weapon is TurretWeaponDefinition && slot != SlotType.Turret)
                problems.Add($"{name}: a turret weapon must be in the Turret slot.");
            CollectChainProblems(problems);
        }

        /// <summary>Longest part chain the check follows (a longer one is a loop or a mistake).</summary>
        private const int MaxChainLength = 8;

        /// <summary>A tier must be in its parent's slot, must not need less than its parent, and the chain must end.</summary>
        private void CollectChainProblems(List<string> problems)
        {
            if (masteryLevel < 0) problems.Add($"{name}: mastery level must not be below 0.");
            if (parent == null) return;
            if (parent == this) { problems.Add($"{name}: a module must not be its own chain parent."); return; }
            if (parent.slot != slot) problems.Add($"{name}: chain parent {parent.name} is in another slot.");
            if (parent.masteryLevel > masteryLevel || parent.unlockLevel > unlockLevel)
                problems.Add($"{name}: needs a lower level than its chain parent {parent.name}.");
            var step = parent;
            for (var i = 0; i < MaxChainLength && step != null; i++) step = step.parent;
            if (step != null) problems.Add($"{name}: part chain is a loop or longer than {MaxChainLength} tiers.");
        }

        /// <summary>Editor only: used by the setup tool.</summary>
        public void SetChain(ModuleDefinition chainParent, int mastery)
        {
            parent = chainParent;
            masteryLevel = mastery;
        }

        /// <summary>Editor only: used by the setup tool.</summary>
        public void SetWeapon(WeaponDefinition definition) => weapon = definition;

        /// <summary>Editor setup: new stats on an existing module (a stat added after the asset was made).</summary>
        public void SetStats(ModuleStats moduleStats) => stats = moduleStats;

        /// <summary>Editor only: used by the setup tool.</summary>
        public void SetIcon(Texture2D texture) => icon = texture;

        /// <summary>Editor only: used by the setup tool.</summary>
        public void SetVisual(GameObject prefab) => visual = prefab;

        /// <summary>Editor only: used by the setup tool.</summary>
        public void SetVisualSpin(Vector3 degreesPerSecond) => visualSpin = degreesPerSecond;

        /// <summary>Editor only: used by the setup tool.</summary>
        public void SetMuzzle(Vector3 offset) => muzzle = offset;

        /// <summary>Editor only: used by the setup tool.</summary>
        public void SetExhausts(ExhaustNozzle[] nozzles) => exhausts = nozzles;

        /// <summary>Editor only: used by the setup tool.</summary>
        public void SetAbility(ModuleAbilityDefinition definition) => ability = definition;

        public ModuleSpec ToSpec()
        {
            var chassisIds = new ushort[allowedChassis.Length];
            for (var i = 0; i < allowedChassis.Length; i++)
                chassisIds[i] = allowedChassis[i] != null ? allowedChassis[i].Id : (ushort)0;
            return new ModuleSpec(id, displayName, slot, stats, unlockLevel, chassisIds, masteryLevel,
                parent != null ? parent.id : (ushort)0);
        }

        /// <summary>Editor only: used by the default catalog tool.</summary>
        public void Initialise(ushort moduleId, string name, string text, SlotType slotType, ModuleStats moduleStats, int level,
            ChassisDefinition[] chassis = null)
        {
            id = moduleId;
            displayName = name;
            description = text;
            slot = slotType;
            stats = moduleStats;
            unlockLevel = level;
            allowedChassis = chassis ?? System.Array.Empty<ChassisDefinition>();
        }
    }
}
