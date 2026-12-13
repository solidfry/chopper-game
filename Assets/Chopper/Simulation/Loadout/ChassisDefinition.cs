using System.Collections.Generic;
using Chopper.Simulation.Config;
using Chopper.Simulation.Flight;
using UnityEngine;

namespace Chopper.Simulation.Loadout
{
    /// <summary>
    /// The role a chassis belongs to. Variants of one class (a tandem and a quad Lifter) share it; the hangar groups
    /// chassis cards by it. None = not set (old asset; Setup step 1 fills it from the name).
    /// </summary>
    public enum ChassisClass : byte { None = 0, Scout = 1, Gunship = 2, Assault = 3, Lifter = 4 }

    /// <summary>Design data for one chassis (Scout, Gunship, Assault, Lifter).</summary>
    [CreateAssetMenu(menuName = "Chopper/Loadout/Chassis", fileName = "Chassis")]
    public sealed class ChassisDefinition : ScriptableObject, IValidatedAsset
    {
        [SerializeField, Tooltip("Unique, never 0, never reused. Saved in player loadouts.")]
        private ushort id;
        [SerializeField] private string displayName;
        [SerializeField, Tooltip("Role. Variants of one class share it (e.g. tandem and quad Lifter).")]
        private ChassisClass chassisClass;
        [SerializeField, TextArea] private string description;
        [SerializeField] private float baseHealth = 100f;
        [SerializeField] private float weightBudget = 90f;
        [SerializeField] private int unlockLevel;
        [SerializeField, Tooltip("Slot order is the loadout order. Each slot needs a matching socket on the prefab.")]
        private SlotType[] slots = { SlotType.Nose, SlotType.Pylon, SlotType.Utility, SlotType.Rotor, SlotType.Engine, SlotType.Armour, SlotType.Countermeasure };
        [SerializeField, Tooltip("Chopper ghost prefab for this chassis (sockets named after the slots).")]
        private GameObject prefab;
        [SerializeField, Tooltip("Base flight feel. Modules scale it (lift, turn rate, dash).")]
        private FlightTuning flight = new();
        [SerializeField] private CrashTuning crash = new();
        [SerializeField, Tooltip("Hold-to-repair: time to full health, lock after a hit.")] private RepairTuning repair = new();
        [SerializeField, Tooltip("Loadout used when a player has not chosen one, or theirs is not valid. One module per slot.")]
        private ModuleDefinition[] defaultModules = System.Array.Empty<ModuleDefinition>();
        [SerializeField, Tooltip("Ready-made builds for this chassis (bots fly them; Capture the Nuke picks the class mix). " +
                                 "Empty = only the default loadout.")]
        private ChassisPreset[] presets = System.Array.Empty<ChassisPreset>();

        [Header("Maker (hangar brand picker)")]
        [SerializeField, Tooltip("The company that builds this chassis (\"Switchyard Flight Works\"). Empty = standard issue.")]
        private string maker;
        [SerializeField, Tooltip("The maker's mark (Assets/Chopper/UI/Logos/Mark_*). Empty = no logo.")]
        private Texture2D makerMark;
        [SerializeField, Tooltip("The maker's full logo (Assets/Chopper/UI/Logos/Logo_*), for the chassis shop. Empty = mark only.")]
        private Texture2D makerLogo;
        [SerializeField, Tooltip("Shop slogan, one line.")] private string tagline;
        [SerializeField, TextArea(3, 8), Tooltip("Shop advertising copy: what the maker says about the vehicle.")]
        private string adCopy;

        [Header("Cockpit (client only: your own chopper, in cockpit views)")]
        [SerializeField, Tooltip("Interior model in chassis space (kit model Cockpit_<chassis>). Empty = no interior.")]
        private GameObject cockpit;
        [SerializeField, Tooltip("The pilot's eye in chassis space: where cockpit views sit (kit socket SOCKET_Eye_0).")]
        private Vector3 cockpitEye;

        public ushort Id => id;
        public string DisplayName => displayName;
        public ChassisClass Class => chassisClass;
        public string Description => description;
        public GameObject Prefab => prefab;
        public FlightTuning Flight => flight;
        public CrashTuning Crash => crash;
        public RepairTuning Repair => repair ??= new RepairTuning();
        public IReadOnlyList<SlotType> Slots => slots;
        public IReadOnlyList<ModuleDefinition> DefaultModules => defaultModules;
        public IReadOnlyList<ChassisPreset> Presets => presets ?? System.Array.Empty<ChassisPreset>();

        /// <summary>Editor only: used by the setup tool.</summary>
        public void SetPresets(ChassisPreset[] value) => presets = value ?? System.Array.Empty<ChassisPreset>();
        public GameObject Cockpit => cockpit;
        public Vector3 CockpitEye => cockpitEye;
        public string Maker => maker ?? "";
        public Texture2D MakerMark => makerMark;
        public Texture2D MakerLogo => makerLogo;
        public string Tagline => tagline ?? "";
        public string AdCopy => adCopy ?? "";

        /// <summary>Editor only: used by the setup tool.</summary>
        public void SetMaker(string company, Texture2D mark, Texture2D logo = null)
        {
            maker = company;
            makerMark = mark;
            makerLogo = logo;
        }

        /// <summary>Editor only: used by the setup tool (shop slogan and advertising copy).</summary>
        public void SetCopy(string slogan, string copy)
        {
            tagline = slogan;
            adCopy = copy;
        }

        /// <summary>Editor only: used by the setup tool. Give a matching default loadout and presets too.</summary>
        public void SetSlots(SlotType[] slotLayout) => slots = slotLayout;

        /// <summary>Editor only: used by the setup tool.</summary>
        public void SetDefaults(GameObject chassisPrefab, ModuleDefinition[] modules)
        {
            if (chassisPrefab != null) prefab = chassisPrefab;
            if (modules != null) defaultModules = modules;
        }

        /// <summary>Editor only: used by the setup tool (kit cockpit model and its eye socket).</summary>
        public void SetCockpit(GameObject model, Vector3 eye)
        {
            cockpit = model;
            cockpitEye = eye;
        }

        public void CollectProblems(List<string> problems)
        {
            if (id == 0) problems.Add($"{name}: id must not be 0.");
            if (string.IsNullOrWhiteSpace(displayName)) problems.Add($"{name}: no display name.");
            if (chassisClass == ChassisClass.None) problems.Add($"{name}: no chassis class (Setup step 1 fills it from the name).");
            if (slots == null || slots.Length == 0) problems.Add($"{name}: no slots.");
            if (baseHealth <= 0f) problems.Add($"{name}: base health must be above 0.");
            if (weightBudget <= 0f) problems.Add($"{name}: weight budget must be above 0.");
            if (prefab == null) problems.Add($"{name}: no chassis ghost prefab.");
            if (defaultModules == null || defaultModules.Length != (slots?.Length ?? 0))
                problems.Add($"{name}: default loadout needs one entry per slot ({slots?.Length ?? 0}).");
            foreach (var preset in Presets)
                if (preset == null || preset.Modules == null || preset.Modules.Length != (slots?.Length ?? 0))
                    problems.Add($"{name}: preset {preset?.Name} needs one entry per slot ({slots?.Length ?? 0}).");
        }

        public ChassisSpec ToSpec() => new(id, displayName, baseHealth, weightBudget, slots, unlockLevel, chassisClass);

        /// <summary>Editor only: the setup tool sets the class (also on old assets).</summary>
        public void SetClass(ChassisClass value) => chassisClass = value;

        /// <summary>Editor only: used by the default catalog tool.</summary>
        public void Initialise(ushort chassisId, string name, string text, float health, float budget, int level, SlotType[] slotLayout,
            FlightTuning flightTuning)
        {
            flight = flightTuning;
            id = chassisId;
            displayName = name;
            description = text;
            baseHealth = health;
            weightBudget = budget;
            unlockLevel = level;
            slots = slotLayout;
        }
    }
}
