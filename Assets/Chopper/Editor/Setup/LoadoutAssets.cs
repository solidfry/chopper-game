using System.Collections.Generic;
using System.Linq;
using Chopper.Simulation.Definitions;
using Chopper.Simulation.Flight;
using Chopper.Simulation.Loadout;
using UnityEditor;
using UnityEngine;

namespace Chopper.Editor.Setup
{
    /// <summary>
    /// First version of the loadout data: 4 chassis (with flight tuning), weapon definitions, and modules from
    /// Docs/MultiplayerOverhaulPlan.md section 5. Creates only what is missing; tune the assets by hand afterwards.
    /// </summary>
    internal static class LoadoutAssets
    {
        public const string Folder = "Assets/Chopper/Data/Loadout";
        private const string CatalogPath = Folder + "/LoadoutCatalog.asset";

        /// <summary>The prefab's default loadout: Gunship with gun, two rocket pods, flares and standard parts.</summary>
        private const ushort DefaultChassis = 2;
        private const ushort FlaresId = 131;
        private const ushort SmokeId = 132;
        private static readonly ushort[] DefaultModules = { 101, 111, 111, 0, 151, 161, 171, 131 };

        private static readonly SlotType[] ScoutSlots =
            { SlotType.Nose, SlotType.Pylon, SlotType.Utility, SlotType.Rotor, SlotType.Engine, SlotType.Armour,
              SlotType.Countermeasure };
        private static readonly SlotType[] GunshipSlots =
            { SlotType.Nose, SlotType.Pylon, SlotType.Pylon, SlotType.Utility, SlotType.Rotor, SlotType.Engine, SlotType.Armour,
              SlotType.Countermeasure };
        private static readonly SlotType[] AssaultSlots =
            { SlotType.Nose, SlotType.Pylon, SlotType.Pylon, SlotType.Turret, SlotType.Utility, SlotType.Rotor, SlotType.Engine, SlotType.Armour,
              SlotType.Countermeasure };
        private static readonly SlotType[] LifterSlots =
            { SlotType.Nose, SlotType.Pylon, SlotType.Utility, SlotType.Utility, SlotType.Winch, SlotType.Rotor, SlotType.Engine, SlotType.Armour,
              SlotType.Countermeasure };

        public static LoadoutCatalog Ensure()
        {
            var existing = AssetDatabase.LoadAssetAtPath<LoadoutCatalog>(CatalogPath);
            if (existing != null)
            {
                EnsureClasses(existing);
                EnsureWinchStats();
                EnsureCountermeasureSlot(existing);
                ChassisLines.Ensure(existing);
                EnsurePresets(existing);
                return existing;
            }
            System.IO.Directory.CreateDirectory(Folder);

            var gunshipFlight = CalibratedGunshipFlight();
            // Handling pass (29 Oct): Scout fast and twitchy; Gunship the tuned middle; Assault armoured and quicker to
            // turn than the Lifter; Lifter the heaviest (slowest to turn and respond) with the strongest climb.
            var scout = Chassis(1, "Scout", "Light. Flanks, scouts and fast nuke runs.", 70f, 60f, 0, ScoutSlots,
                Scaled(gunshipFlight, Handlings.Scout));
            var gunship = Chassis(DefaultChassis, "Gunship", "Medium. All-round fighter.", 100f, 90f, 0, GunshipSlots, gunshipFlight);
            var assault = Chassis(3, "Assault", "Heavy armour. Tank and base defence. Has a turret.", 150f, 130f, 4, AssaultSlots,
                Scaled(gunshipFlight, Handlings.Assault));
            var lifter = Chassis(4, "Lifter", "Heaviest. Winch, repair, best nuke carrier: slow to turn, strongest climb.", 110f, 100f, 6,
                LifterSlots, Scaled(gunshipFlight, Handlings.Lifter));

            var minigun = Hitscan("Minigun", rpm: 750f, damage: 8f, range: 600f, heatSeconds: 6f, coolSeconds: 4f);
            var autocannon = Hitscan("Autocannon", rpm: 240f, damage: 25f, range: 700f, heatSeconds: 5f, coolSeconds: 4.5f);
            var laser = Hitscan("PulseLaser", rpm: 600f, damage: 10f, range: 500f, heatSeconds: 4f, coolSeconds: 3f);
            var rocketPod = Rockets("RocketPod");
            // 3 m proximity fuse (owner, 19 Nov): bot test had 21 rockets pass within ~4 m of a chopper for no damage.
            rocketPod.SetFuse(radius: 3f, Chopper.Simulation.Combat.TargetClass.Air);
            EditorUtility.SetDirty(rocketPod);

            var modules = new List<ModuleDefinition>
            {
                // Nose (hitscan)
                Module(101, "M134 Minigun", "Fast fire, low damage per shot.", SlotType.Nose, Stats(weight: 8f), 0, minigun),
                Module(102, "20mm Autocannon", "Slow, heavy hits.", SlotType.Nose, Stats(weight: 14f), 3, autocannon),
                // Lasers are a late unlock: the world is gritty and kinetic first.
                Module(103, "Pulse Laser", "No bullet drop, overheats.", SlotType.Nose, Stats(weight: 12f), 20, laser),
                // Pylons (projectiles). TODO: weapon definitions for missiles, bombs and mines.
                Module(111, "Rocket Pod", "Unguided rockets with splash.", SlotType.Pylon, Stats(weight: 10f), 0, rocketPod),
                Module(112, "Homing Missiles", "Lock on, then fire.", SlotType.Pylon, Stats(weight: 14f), 5),
                Module(113, "Bombs", "Drop on ground targets and bases.", SlotType.Pylon, Stats(weight: 16f), 10),
                Module(114, "Air Mines", "Hang in the air, explode on contact.", SlotType.Pylon, Stats(weight: 12f), 12),
                // Turret (Assault only)
                Module(121, "Flak Turret", "Auto-aims at the closest enemy.", SlotType.Turret, Stats(weight: 20f), 0, null, assault),
                // Utility
                Module(131, "Flares", "Breaks missile locks.", SlotType.Countermeasure, Stats(weight: 4f), 0),
                Module(132, "Smoke", "A cloud that hides you. Missiles lose you.", SlotType.Countermeasure, Stats(weight: 4f), 2),
                Module(133, "Repair Drone", "Heals you or a team-mate.", SlotType.Utility, Stats(weight: 8f), 6),
                Module(134, "EMP", "Stops nearby enemy weapons for a short time.", SlotType.Utility, Stats(weight: 10f), 9),
                Module(135, "Shield", "Blocks damage from the front.", SlotType.Utility, Stats(weight: 12f), 14),
                // Winch (Lifter only)
                Module(141, "Heavy Winch", "Hooks the nuke in half the time, from further away, and carries it faster.", SlotType.Winch,
                    WinchStats(), 0, null, lifter),
                // Rotor
                Module(151, "Standard Rotor", "Balanced.", SlotType.Rotor, Stats(weight: 10f), 0),
                Module(152, "Agile Rotor", "Turns faster; less lift and top speed.", SlotType.Rotor,
                    Stats(weight: 10f, lift: 0.95f, turn: 1.15f, speed: 0.95f), 4),
                Module(153, "Heavy-Lift Rotor", "More lift; turns slower, lower top speed.", SlotType.Rotor,
                    Stats(weight: 12f, lift: 1.12f, turn: 0.92f, speed: 0.95f), 7),
                // Engine
                Module(161, "Standard Engine", "Balanced.", SlotType.Engine, Stats(weight: 12f), 0),
                Module(162, "Boost Engine", "Stronger boost, refills faster.", SlotType.Engine,
                    Stats(weight: 14f, boost: 0.75f, boostPower: 1.15f), 5),
                Module(163, "Turbine", "More lift and top speed.", SlotType.Engine, Stats(weight: 16f, lift: 1.08f, speed: 1.08f), 11),
                // Armour
                Module(171, "Light Armour", "+10 HP.", SlotType.Armour, Stats(weight: 6f, health: 10f), 0),
                Module(172, "Medium Armour", "+30 HP.", SlotType.Armour, Stats(weight: 14f, health: 30f), 3),
                Module(173, "Heavy Armour", "+60 HP; less lift and top speed.", SlotType.Armour,
                    Stats(weight: 24f, health: 60f, lift: 0.95f, speed: 0.95f), 8),
            };

            var catalog = ScriptableObject.CreateInstance<LoadoutCatalog>();
            catalog.Initialise(new[] { scout, gunship, assault, lifter }, modules.ToArray());
            AssetDatabase.CreateAsset(catalog, CatalogPath);
            AssetDatabase.SaveAssets();
            Debug.Log($"Created {CatalogPath}: 4 chassis, {modules.Count} modules, 4 weapons.");
            ChassisLines.Ensure(catalog);
            return catalog;
        }

        /// <summary>Chassis and modules of the prefab's default loadout, in slot order.</summary>
        public static (ChassisDefinition Chassis, ModuleDefinition[] Modules) DefaultLoadout(LoadoutCatalog catalog)
        {
            var chassis = catalog.Chassis.FirstOrDefault(c => c != null && c.Id == DefaultChassis);
            var modules = DefaultModules
                .Select(id => catalog.Modules.FirstOrDefault(m => m != null && m.Id == id))
                .ToArray();
            return (chassis, modules);
        }

        /// <summary>
        /// The tuned Little Bird feel is the Gunship with its default loadout. Weight slows turning and lift
        /// (<see cref="LoadoutRules"/>), so the base values are raised by that much: the default loadout then flies
        /// exactly as tuned.
        /// </summary>
        private static FlightTuning CalibratedGunshipFlight()
        {
            const float defaultLoadoutWeight = 8f + 10f + 10f + 4f + 10f + 12f + 6f;
            const float gunshipBudget = 90f;
            var fraction = defaultLoadoutWeight / gunshipBudget;

            var tuned = new FlightTuning();
            var turn = 1f / (1f - LoadoutRules.FullWeightTurnPenalty * fraction);
            var lift = 1f / (1f - LoadoutRules.FullWeightLiftPenalty * fraction);
            tuned.MaxPitchRate *= turn;
            tuned.MaxYawRate *= turn;
            tuned.MaxRollRate *= turn;
            tuned.CollectiveUp *= lift;
            return tuned;
        }

        /// <summary>
        /// A chassis's handling against the Gunship. Turn, collective, speed, push and response are multipliers; gravity,
        /// boost (m/s2) and the times are values. Push = acceleration from tilt; response = how fast the rotor and turns
        /// follow the stick (low = heavy).
        /// </summary>
        public readonly struct Handling
        {
            public readonly float Turn, Gravity, Collective, Speed, Push, Response, Boost, BoostSeconds, Refill;

            public Handling(float turn, float gravity, float collective, float speed, float push, float response, float boost,
                float boostSeconds, float refill)
            {
                Turn = turn;
                Gravity = gravity;
                Collective = collective;
                Speed = speed;
                Push = push;
                Response = response;
                Boost = boost;
                BoostSeconds = boostSeconds;
                Refill = refill;
            }
        }

        /// <summary>The chassis handling table (handling pass, 29 Oct). The Gunship is the tuned base.</summary>
        public static class Handlings
        {
            public static readonly Handling Scout = new(turn: 1.2f, gravity: 1.5f, collective: 1f, speed: 1.2f, push: 1.15f,
                response: 1.3f, boost: 28f, boostSeconds: 3f, refill: 5f);
            public static readonly Handling Assault = new(turn: 0.8f, gravity: 1.75f, collective: 0.95f, speed: 0.85f, push: 0.9f,
                response: 0.8f, boost: 22f, boostSeconds: 4f, refill: 7.5f);
            public static readonly Handling Lifter = new(turn: 0.7f, gravity: 1.9f, collective: 1.25f, speed: 0.8f, push: 0.85f,
                response: 0.65f, boost: 20f, boostSeconds: 4.5f, refill: 6.5f);
        }

        /// <summary>
        /// The Gunship's tuning with a chassis's <see cref="Handling"/>. Hover lift always cancels gravity and the tilt
        /// push grows with it, so gravity alone would make heavy chassis faster: the tilt thrust is divided by the gravity
        /// change, so push and top speed come only from <see cref="Handling.Push"/> and <see cref="Handling.Speed"/>.
        /// </summary>
        public static FlightTuning Scaled(FlightTuning source, in Handling handling)
        {
            var flight = source.Clone();
            flight.MaxPitchRate *= handling.Turn;
            flight.MaxYawRate *= handling.Turn;
            flight.MaxRollRate *= handling.Turn;
            flight.TiltThrust *= handling.Push * source.GravityScale / handling.Gravity;
            flight.GravityScale = handling.Gravity;
            flight.CollectiveUp *= handling.Collective;
            // Top speed ~ sqrt(push / drag): thin the forward drag so the speed lands on the target.
            var drag = flight.QuadraticDrag;
            drag.z *= handling.Push / (handling.Speed * handling.Speed);
            flight.QuadraticDrag = drag;
            var linear = flight.LinearDrag;
            linear.z *= handling.Push / handling.Speed;
            flight.LinearDrag = linear;
            flight.CollectiveResponse *= handling.Response;
            flight.TurnResponse *= handling.Response;
            flight.BankResponse *= handling.Response;
            flight.BoostAcceleration = handling.Boost;
            flight.BoostDuration = handling.BoostSeconds;
            flight.BoostRechargeTime = handling.Refill;
            return flight;
        }

        /// <summary>
        /// Built-in builds per chassis class (owner, 28 Nov 2026: "multiple preset builds per chassis"; bots in Capture the
        /// Nuke fly them by class). Module asset names in slot order; "" = an empty slot. Balance is the owner's: tune here
        /// or on the chassis asset.
        /// </summary>
        private static readonly Dictionary<ChassisClass, (string Name, string[] Modules)[]> PresetTable = new()
        {
            // Nose, Pylon, Utility, Rotor, Engine, Armour, Countermeasure
            [ChassisClass.Scout] = new[]
            {
                ("INTERCEPTOR", new[] { "Nose_MinigunMk2", "Pylon_HomingMissiles", "", "Rotor_AgileRotor", "Engine_BoostEngine", "Armour_LightArmour", "Utility_Flares" }),
                ("RAIDER", new[] { "Nose_HeavyMG", "Pylon_LightRockets", "", "Rotor_AgileRotor", "Engine_StandardEngine", "Armour_LightArmour", "Utility_Flares" }),
                ("SPOTTER", new[] { "Nose_M134Minigun", "Pylon_RocketPod", "Utility_TargetingOptics", "Rotor_StandardRotor", "Engine_BoostEngine", "Armour_LightArmour", "Utility_Flares" }),
            },
            // Nose, Pylon, Pylon, Utility, Rotor, Engine, Armour, Countermeasure
            [ChassisClass.Gunship] = new[]
            {
                ("STRIKE", new[] { "Nose_RotaryCannon", "Pylon_HeavyRockets", "Pylon_HomingMissiles", "", "Rotor_StandardRotor", "Engine_StandardEngine", "Armour_MediumArmour", "Utility_Flares" }),
                ("BRAWLER", new[] { "Nose_M134Minigun", "Pylon_SalvoPod", "Pylon_RocketPod", "", "Rotor_AgileRotor", "Engine_StandardEngine", "Armour_LightArmour", "Utility_Flares" }),
                ("SIEGE", new[] { "Nose_20mmAutocannon", "Pylon_GroundSeeker", "Pylon_HeavyRockets", "Utility_TargetingOptics", "Rotor_StandardRotor", "Engine_StandardEngine", "Armour_MediumArmour", "Utility_Flares" }),
            },
            // Nose, Pylon, Pylon, Turret, Utility, Rotor, Engine, Armour, Countermeasure
            [ChassisClass.Assault] = new[]
            {
                ("LINE", new[] { "Nose_M134Minigun", "Pylon_RocketPod", "Pylon_HomingMissiles", "Turret_FlakTurret", "", "Rotor_StandardRotor", "Engine_StandardEngine", "Armour_LightArmour", "Utility_Flares" }),
                ("HEAVY", new[] { "Nose_RotaryCannon", "Pylon_HeavyRockets", "Pylon_ClusterMissiles", "Turret_FlakTurret", "", "Rotor_Heavy-LiftRotor", "Engine_StandardEngine", "Armour_MediumArmour", "Utility_Flares" }),
                ("FORTRESS", new[] { "Nose_HeavyMG", "Pylon_RocketPodMk2", "Pylon_HomingMissiles", "Turret_FlakTurret", "Utility_RepairDrone", "Rotor_StandardRotor", "Engine_StandardEngine", "Armour_HeavyArmour", "Utility_Flares" }),
            },
            // Nose, Pylon, Utility, Utility, Winch, Rotor, Engine, Armour, Countermeasure
            [ChassisClass.Lifter] = new[]
            {
                ("HAULER", new[] { "Nose_M134Minigun", "Pylon_RocketPod", "", "", "Winch_HeavyWinch", "Rotor_Heavy-LiftRotor", "Engine_StandardEngine", "Armour_MediumArmour", "Utility_Flares" }),
                ("RUNNER", new[] { "Nose_M134Minigun", "Pylon_HomingMissiles", "", "", "Winch_HeavyWinch", "Rotor_StandardRotor", "Engine_BoostEngine", "Armour_LightArmour", "Utility_Flares" }),
            },
        };

        /// <summary>
        /// Moves flares and smoke to the countermeasure slot, and adds that slot (last) to each chassis without one. The
        /// default loadouts and presets follow. Safe to run again.
        /// </summary>
        private static void EnsureCountermeasureSlot(LoadoutCatalog catalog)
        {
            var modules = new Dictionary<ushort, ModuleDefinition>();
            foreach (var module in catalog.Modules)
            {
                if (module == null) continue;
                modules[module.Id] = module;
                if (module.Id != FlaresId && module.Id != SmokeId || module.Slot == SlotType.Countermeasure) continue;
                var serialized = new SerializedObject(module);
                serialized.FindProperty("slot").intValue = (int)SlotType.Countermeasure;
                serialized.ApplyModifiedPropertiesWithoutUndo();
                EditorUtility.SetDirty(module);
            }

            var changed = 0;
            foreach (var chassis in catalog.Chassis)
            {
                if (chassis == null || chassis.Slots.Contains(SlotType.Countermeasure)) continue;
                chassis.SetSlots(chassis.Slots.Append(SlotType.Countermeasure).ToArray());
                chassis.SetDefaults(null, WithCountermeasure(chassis.DefaultModules, chassis, modules));
                // Built-in builds (bots fly them) always take flares: smoke is the pilot's own choice.
                chassis.SetPresets(chassis.Presets.Select(p => new ChassisPreset(p.Name, WithCountermeasure(
                    p.Modules.Select(m => m != null && m.Id == SmokeId ? null : m).ToArray(), chassis, modules))).ToArray());
                EditorUtility.SetDirty(chassis);
                changed++;
            }
            if (changed == 0) return;
            AssetDatabase.SaveAssets();
            Debug.Log($"Setup: countermeasure slot added to {changed} chassis.");
        }

        /// <summary>A build from before the countermeasure slot, in the new layout. A new build comes back as it is.</summary>
        public static ModuleDefinition[] WithCountermeasure(IReadOnlyList<ModuleDefinition> build, ChassisDefinition chassis,
            LoadoutCatalog catalog) =>
            WithCountermeasure(build, chassis, catalog.Modules.Where(m => m != null).ToDictionary(m => m.Id));

        private static ModuleDefinition[] WithCountermeasure(IReadOnlyList<ModuleDefinition> build, ChassisDefinition chassis,
            IReadOnlyDictionary<ushort, ModuleDefinition> modules)
        {
            ModuleDefinition Find(ushort id) => modules.TryGetValue(id, out var module) ? module : null;
            var ids = build.Select(m => m != null ? m.Id : LoadoutSelection.EmptySlot).ToArray();
            var upgraded = CountermeasureSlot.Upgrade(ids, chassis.ToSpec(), id => Find(id)?.ToSpec(), FlaresId);
            return upgraded != null ? upgraded.Select(Find).ToArray() : build.ToArray();
        }

        /// <summary>No unlock limits: built-in builds are checked for slots and weight only.</summary>
        private sealed class AllUnlocked : IPlayerUnlocks
        {
            public int Level => int.MaxValue;
            public bool Owns(ushort moduleId) => true;
        }

        /// <summary>Chassis with no presets get the built-in builds (<see cref="PresetTable"/>); a build that fails the rules is skipped.</summary>
        private static void EnsurePresets(LoadoutCatalog catalog)
        {
            var byName = new Dictionary<string, ModuleDefinition>();
            foreach (var module in catalog.Modules)
                if (module != null) byName[module.name] = module;
            foreach (var chassis in catalog.Chassis)
            {
                if (chassis == null || chassis.Presets.Count > 0 || !PresetTable.TryGetValue(chassis.Class, out var rows)) continue;
                var presets = new List<ChassisPreset>();
                foreach (var (presetName, names) in rows)
                {
                    var modules = new ModuleDefinition[chassis.Slots.Count];
                    var missing = false;
                    for (var i = 0; i < modules.Length && i < names.Length; i++)
                    {
                        if (string.IsNullOrEmpty(names[i])) continue;
                        if (!byName.TryGetValue(names[i], out modules[i]) || modules[i].Slot != chassis.Slots[i]) missing = true;
                    }
                    var preset = new ChassisPreset(presetName, modules);
                    var result = LoadoutRules.Validate(preset.ToCode(chassis).ToSelection(chassis.Slots.Count), catalog, new AllUnlocked());
                    if (missing || !result.IsValid)
                    {
                        Debug.LogWarning($"Setup: {chassis.name} preset {presetName} skipped ({(missing ? "module missing or wrong slot" : result.ToString())}).");
                        continue;
                    }
                    presets.Add(preset);
                }
                chassis.SetPresets(presets.ToArray());
                EditorUtility.SetDirty(chassis);
                Debug.Log($"Setup: {chassis.name} has {presets.Count} preset(s).");
            }
        }

        /// <summary>Old chassis assets have no class: take it from the display name (Scout, Gunship, Assault, Lifter).</summary>
        private static void EnsureClasses(LoadoutCatalog catalog)
        {
            foreach (var chassis in catalog.Chassis)
            {
                if (chassis == null || chassis.Class != ChassisClass.None) continue;
                if (!System.Enum.TryParse<ChassisClass>(chassis.DisplayName, true, out var value) || value == ChassisClass.None) continue;
                chassis.SetClass(value);
                EditorUtility.SetDirty(chassis);
                Debug.Log($"Setup: {chassis.name} class set to {value}.");
            }
        }

        private static ChassisDefinition Chassis(ushort id, string name, string text, float health, float budget, int level,
            SlotType[] slots, FlightTuning flight)
        {
            var asset = ScriptableObject.CreateInstance<ChassisDefinition>();
            asset.Initialise(id, name, text, health, budget, level, slots, flight);
            if (System.Enum.TryParse<ChassisClass>(name, out var chassisClass)) asset.SetClass(chassisClass);
            AssetDatabase.CreateAsset(asset, $"{Folder}/Chassis_{name}.asset");
            return asset;
        }

        private static HitscanWeaponDefinition Hitscan(string name, float rpm, float damage, float range, float heatSeconds, float coolSeconds)
        {
            var asset = ScriptableObject.CreateInstance<HitscanWeaponDefinition>();
            asset.Initialise(rpm, damage, range);
            asset.SetHeat(heatSeconds, coolSeconds);
            asset.SetMuzzleOffset(new Vector3(0f, -0.6f, 2.5f));
            AssetDatabase.CreateAsset(asset, $"{Folder}/Weapon_{name}.asset");
            return asset;
        }

        private static RocketWeaponDefinition Rockets(string name)
        {
            var asset = ScriptableObject.CreateInstance<RocketWeaponDefinition>();
            asset.SetMuzzleOffset(new Vector3(1.4f, -0.8f, 1.5f));
            AssetDatabase.CreateAsset(asset, $"{Folder}/Weapon_{name}.asset");
            return asset;
        }

        private static ModuleDefinition Module(ushort id, string name, string text, SlotType slot, ModuleStats stats, int level,
            WeaponDefinition weapon = null, params ChassisDefinition[] chassis)
        {
            var asset = ScriptableObject.CreateInstance<ModuleDefinition>();
            asset.Initialise(id, name, text, slot, stats, level, chassis);
            asset.SetWeapon(weapon);
            AssetDatabase.CreateAsset(asset, $"{Folder}/{slot}_{name.Replace(" ", "")}.asset");
            return asset;
        }

        /// <summary>Catalogs made before the hook stats (20 Nov): give the Heavy Winch its hook and carry stats.</summary>
        private static void EnsureWinchStats()
        {
            var winch = AssetDatabase.LoadAssetAtPath<ModuleDefinition>($"{Folder}/Winch_HeavyWinch.asset");
            if (winch == null || Mathf.Approximately(winch.Stats.HookTimeMultiplier, WinchStats().HookTimeMultiplier)) return;
            var stats = winch.Stats;
            var wanted = WinchStats();
            stats.HookTimeMultiplier = wanted.HookTimeMultiplier;
            stats.HookRangeMultiplier = wanted.HookRangeMultiplier;
            stats.CarrySpeedMultiplier = wanted.CarrySpeedMultiplier;
            winch.SetStats(stats);
            EditorUtility.SetDirty(winch);
        }

        /// <summary>The Heavy Winch: hook in half the time (5 s), 1.5x the reach, carry speed 0.75 -> 0.95.</summary>
        public static ModuleStats WinchStats()
        {
            var stats = Stats(weight: 10f);
            stats.HookTimeMultiplier = 0.5f;
            stats.HookRangeMultiplier = 1.5f;
            stats.CarrySpeedMultiplier = 1.27f;
            return stats;
        }

        private static ModuleStats Stats(float weight, float health = 0f, float lift = 1f, float turn = 1f, float boost = 1f,
            float speed = 1f, float boostPower = 1f) => new()
        {
            Weight = weight,
            HealthBonus = health,
            LiftMultiplier = lift,
            TurnRateMultiplier = turn,
            BoostRechargeMultiplier = boost,
            SpeedMultiplier = speed,
            BoostPowerMultiplier = boostPower,
        };
    }
}
