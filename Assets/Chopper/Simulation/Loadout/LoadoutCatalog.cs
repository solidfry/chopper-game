using System.Collections.Generic;
using Chopper.Simulation.Config;
using UnityEngine;

namespace Chopper.Simulation.Loadout
{
    /// <summary>All chassis, modules and pilots in the game. One asset; the hangar and the server both read it.</summary>
    [CreateAssetMenu(menuName = "Chopper/Loadout/Catalog", fileName = "LoadoutCatalog")]
    public sealed class LoadoutCatalog : ScriptableObject, ILoadoutCatalog, IValidatedAsset
    {
        [SerializeField] private ChassisDefinition[] chassis = System.Array.Empty<ChassisDefinition>();
        [SerializeField] private ModuleDefinition[] modules = System.Array.Empty<ModuleDefinition>();
        [SerializeField, Tooltip("Plan section 5b. Any pilot flies any chassis.")]
        private PilotDefinition[] pilots = System.Array.Empty<PilotDefinition>();

        // Built on first use; assets do not change at runtime.
        private Dictionary<ushort, ChassisSpec> _chassis;
        private Dictionary<ushort, ModuleSpec> _modules;

        public IReadOnlyList<ChassisDefinition> Chassis => chassis;
        public IReadOnlyList<ModuleDefinition> Modules => modules;
        public IReadOnlyList<PilotDefinition> Pilots => pilots ?? System.Array.Empty<PilotDefinition>();

        /// <summary>Null for 0 (no pilot) and for unknown ids.</summary>
        public PilotDefinition FindPilot(ushort id)
        {
            if (id == 0 || pilots == null) return null;
            foreach (var pilot in pilots)
                if (pilot != null && pilot.Id == id) return pilot;
            return null;
        }

        /// <summary>The chassis asset with this id (its maker mark, logo, names), or null.</summary>
        public ChassisDefinition FindChassis(ushort id)
        {
            if (id == 0 || chassis == null) return null;
            foreach (var definition in chassis)
                if (definition != null && definition.Id == id) return definition;
            return null;
        }

        /// <summary>Editor only: used by the setup tool.</summary>
        public void SetPilots(PilotDefinition[] pilotList) => pilots = pilotList;

        public bool TryGetChassis(ushort id, out ChassisSpec spec)
        {
            Build();
            return _chassis.TryGetValue(id, out spec);
        }

        public bool TryGetModule(ushort id, out ModuleSpec spec)
        {
            Build();
            return _modules.TryGetValue(id, out spec);
        }

        /// <summary>Editor only: used by the default catalog tool.</summary>
        public void Initialise(ChassisDefinition[] chassisList, ModuleDefinition[] moduleList)
        {
            chassis = chassisList;
            modules = moduleList;
            _chassis = null;
            _modules = null;
        }

        private void OnValidate()
        {
            _chassis = null;
            _modules = null;
        }

        /// <summary>Duplicate or 0 ids, empty entries, and each definition's own problems.</summary>
        public void CollectProblems(List<string> problems)
        {
            var seen = new HashSet<ushort>();
            foreach (var definition in chassis)
            {
                if (definition == null) { problems.Add($"{name}: empty chassis entry."); continue; }
                if (!seen.Add(definition.Id)) problems.Add($"{name}: chassis id {definition.Id} is used twice.");
                definition.CollectProblems(problems);
            }

            seen.Clear();
            foreach (var definition in modules)
            {
                if (definition == null) { problems.Add($"{name}: empty module entry."); continue; }
                if (!seen.Add(definition.Id)) problems.Add($"{name}: module id {definition.Id} is used twice.");
                definition.CollectProblems(problems);
                if (definition.Weapon != null) definition.Weapon.CollectProblems(problems);
                if (definition.Ability != null) definition.Ability.CollectProblems(problems);
            }

            seen.Clear();
            foreach (var pilot in Pilots)
            {
                if (pilot == null) { problems.Add($"{name}: empty pilot entry."); continue; }
                if (!seen.Add(pilot.Id)) problems.Add($"{name}: pilot id {pilot.Id} is used twice.");
                pilot.CollectProblems(problems);
            }
        }

        private void Build()
        {
            if (_chassis != null) return;
            _chassis = new Dictionary<ushort, ChassisSpec>();
            _modules = new Dictionary<ushort, ModuleSpec>();
            foreach (var definition in chassis)
                if (definition != null) _chassis[definition.Id] = definition.ToSpec();
            foreach (var definition in modules)
                if (definition != null) _modules[definition.Id] = definition.ToSpec();
        }
    }
}
