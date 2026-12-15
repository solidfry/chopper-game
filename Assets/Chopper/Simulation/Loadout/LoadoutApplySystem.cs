using System.Collections.Generic;
using Chopper.Simulation.Combat;
using Chopper.Simulation.Flight;
using Chopper.Simulation.Session;
using Unity.Collections;
using Unity.Entities;
using Unity.NetCode;
using UnityEngine;

namespace Chopper.Simulation.Loadout
{
    /// <summary>
    /// Client and server. When a chopper's <see cref="ChopperLoadout"/> differs from what this world applied, builds it
    /// from the catalog (<see cref="LoadoutBuilder"/>, same code as the baker) and writes flight, health, crash, repair,
    /// gun, pylons, flares and the pilot's traits. The server validates first (<see cref="LoadoutRules.Validate"/>) and falls back to the
    /// chassis default; the corrected loadout then reaches every client through the ghost field.
    /// Managed on purpose: it reuses the loadout rules and assets instead of a second, Burst copy of them.
    /// TODO: player unlocks from Cloud Save (everything is unlocked for now).
    /// </summary>
    [WorldSystemFilter(WorldSystemFilterFlags.ClientSimulation | WorldSystemFilterFlags.ServerSimulation)]
    // With the first systems: after ghosts spawn (GhostSimulationSystemGroup), before prediction, so a new chopper flies
    // with its loadout from its first predicted tick. (Prediction is OrderFirst: a plain UpdateBefore is ignored.)
    [UpdateInGroup(typeof(SimulationSystemGroup), OrderFirst = true)]
    [UpdateAfter(typeof(GhostSimulationSystemGroup))]
    [UpdateBefore(typeof(PredictedSimulationSystemGroup))]
    public partial class LoadoutApplySystem : SystemBase
    {
        private readonly Dictionary<ushort, ChassisDefinition> _chassis = new();
        private readonly Dictionary<ushort, ModuleDefinition> _modules = new();
        private LoadoutCatalog _indexed;
        private EntityQuery _changed;

        protected override void OnCreate()
        {
            RequireForUpdate<LoadoutCatalogRef>();
            RequireForUpdate<ChopperSpawner>();
            _changed = GetEntityQuery(ComponentType.ReadOnly<ChopperLoadout>(), ComponentType.ReadWrite<AppliedLoadout>());
        }

        protected override void OnUpdate()
        {
            var catalog = SystemAPI.GetSingleton<LoadoutCatalogRef>().Catalog.Value;
            if (catalog == null) return;
            Index(catalog);

            var missilePrefab = SystemAPI.GetSingleton<ChopperSpawner>().MissilePrefab;
            var isServer = World.IsServer();

            // Collect first: writing buffers while iterating a query is not allowed.
            var entities = _changed.ToEntityArray(Allocator.Temp);
            foreach (var entity in entities)
            {
                var wanted = EntityManager.GetComponentData<ChopperLoadout>(entity).Code;
                var applied = EntityManager.GetComponentData<AppliedLoadout>(entity).Code;
                if (wanted.Equals(applied)) continue;
                Apply(entity, wanted, missilePrefab, isServer);
            }
            entities.Dispose();
        }

        private void Apply(Entity entity, LoadoutCode wanted, Entity missilePrefab, bool isServer)
        {
            var sockets = new List<ChassisSocket>();
            if (EntityManager.HasBuffer<ChassisSocket>(entity))
                foreach (var socket in EntityManager.GetBuffer<ChassisSocket>(entity)) sockets.Add(socket);

            if (!_chassis.TryGetValue(wanted.ChassisId, out var chassis))
            {
                Debug.LogWarning($"[{World.Name}] Loadout asks for unknown chassis {wanted.ChassisId}; keeping the current one.");
                if (isServer) EntityManager.SetComponentData(entity, ChopperLoadout.From(EntityManager.GetComponentData<AppliedLoadout>(entity).Code));
                return;
            }

            // Unknown pilot id: no pilot (the server corrects the ghost field below).
            var pilot = _indexed.FindPilot(wanted.PilotId);
            var built = LoadoutBuilder.Build(chassis, ModulesFor(chassis, wanted), sockets, _ => missilePrefab, pilot);
            if (isServer && !built.Validation.IsValid)
            {
                Debug.LogWarning($"[Server] Loadout not valid ({built.Validation}); using the {chassis.DisplayName} default.");
                built = LoadoutBuilder.Build(chassis, chassis.DefaultModules, sockets, _ => missilePrefab, pilot);
            }
            if (isServer && !built.Code.Equals(wanted)) EntityManager.SetComponentData(entity, ChopperLoadout.From(built.Code));

            Write(entity, built, isServer);
            WriteExhausts(entity, ModulesFor(chassis, wanted), sockets);
            EntityManager.SetComponentData(entity, new AppliedLoadout { Code = isServer ? built.Code : wanted, Class = built.Class });
        }

        private ModuleDefinition[] ModulesFor(ChassisDefinition chassis, in LoadoutCode code)
        {
            var modules = new ModuleDefinition[chassis.Slots.Count];
            for (var slot = 0; slot < modules.Length; slot++)
                modules[slot] = _modules.TryGetValue(code.GetModule(slot), out var module) ? module : null;
            return modules;
        }

        private void Write(Entity entity, BuiltLoadout built, bool isServer)
        {
            EntityManager.SetComponentData(entity, built.Flight);
            EntityManager.SetComponentData(entity, built.Crash);
            if (EntityManager.HasComponent<RepairConfig>(entity)) EntityManager.SetComponentData(entity, built.Repair);
            EntityManager.SetComponentData(entity, built.Gun);
            // Older baked prefabs do not have it yet: no turret until they bake again.
            if (EntityManager.HasComponent<ChopperTurret>(entity)) EntityManager.SetComponentData(entity, built.Turret);
            EntityManager.SetComponentData(entity, built.Countermeasure);
            // Added here, not baked, so old chopper prefabs need no re-bake.
            if (EntityManager.HasComponent<Match.NukeHookConfig>(entity)) EntityManager.SetComponentData(entity, built.NukeHook);
            else EntityManager.AddComponentData(entity, built.NukeHook);
            // Older baked prefabs do not have it yet: zoom then stays off until the subscene bakes again.
            if (EntityManager.HasComponent<OpticsConfig>(entity)) EntityManager.SetComponentData(entity, built.Optics);
            if (EntityManager.HasComponent<PilotTraits>(entity)) EntityManager.SetComponentData(entity, built.Traits);
            if (EntityManager.HasComponent<AbilityConfig>(entity)) EntityManager.SetComponentData(entity, built.Ability);
            if (EntityManager.HasComponent<Targetable>(entity)) EntityManager.SetComponentData(entity, built.Target);

            // Max is not sent; the server also starts the new chopper at full health.
            var health = EntityManager.GetComponentData<Health>(entity);
            health.Max = built.Health;
            if (isServer) health.Current = built.Health;
            EntityManager.SetComponentData(entity, health);

            var pylons = EntityManager.GetBuffer<PylonWeapon>(entity);
            pylons.Clear();
            foreach (var pylon in built.Pylons) pylons.Add(pylon);
            var cooldowns = EntityManager.GetBuffer<PylonWeaponState>(entity);
            cooldowns.ResizeUninitialized(built.Pylons.Count);
            for (var i = 0; i < cooldowns.Length; i++) cooldowns[i] = default;

            var selection = EntityManager.GetComponentData<PylonSelection>(entity);
            if (selection.Selected >= built.Pylons.Count) EntityManager.SetComponentData(entity, new PylonSelection());
        }

        /// <summary>
        /// Client looks: the exhaust points become the fitted engine's nozzles on every engine socket (a heavy body shows
        /// the engine on each pod). An engine without nozzle data keeps the baked points.
        /// </summary>
        private void WriteExhausts(Entity entity, ModuleDefinition[] modules, List<ChassisSocket> sockets)
        {
            if (!EntityManager.HasBuffer<Chopper.Simulation.Visuals.ExhaustPoint>(entity)) return;
            ModuleDefinition engine = null;
            foreach (var module in modules)
                if (module != null && module.Slot == SlotType.Engine && module.Exhausts.Count > 0) { engine = module; break; }
            if (engine == null) return;

            var buffer = EntityManager.GetBuffer<Chopper.Simulation.Visuals.ExhaustPoint>(entity);
            buffer.Clear();
            foreach (var socket in sockets)
            {
                if (socket.Slot != SlotType.Engine) continue;
                var scale = socket.Scale > 0f ? socket.Scale : 1f;
                foreach (var nozzle in engine.Exhausts)
                    buffer.Add(new Chopper.Simulation.Visuals.ExhaustPoint
                    {
                        LocalPosition = socket.LocalPosition + Unity.Mathematics.math.rotate(socket.LocalRotation, (Unity.Mathematics.float3)nozzle.Position * scale),
                        LocalDirection = Unity.Mathematics.math.rotate(socket.LocalRotation, new Unity.Mathematics.float3(0f, 0f, -1f)),
                        Size = (nozzle.Size > 0f ? nozzle.Size : 1f) * scale,
                    });
            }
        }

        private void Index(LoadoutCatalog catalog)
        {
            if (_indexed == catalog) return;
            _indexed = catalog;
            _chassis.Clear();
            _modules.Clear();
            foreach (var chassis in catalog.Chassis) if (chassis != null) _chassis[chassis.Id] = chassis;
            foreach (var module in catalog.Modules) if (module != null) _modules[module.Id] = module;
        }
    }
}
