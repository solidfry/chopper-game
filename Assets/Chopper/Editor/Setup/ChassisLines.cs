using System.Collections.Generic;
using System.Linq;
using Chopper.Simulation.Flight;
using Chopper.Simulation.Loadout;
using UnityEditor;
using UnityEngine;

namespace Chopper.Editor.Setup
{
    /// <summary>
    /// The maker lines (owner, 1 Dec 2026): each kit chassis beyond the rugged four is a variant of a class chassis
    /// (Chassis_Scout, _Gunship, _Assault, _Lifter). A variant copies its class chassis (slots, default loadout, presets,
    /// crash and repair), then takes its own id, name, unlock level, health, weight budget and a handling that is the
    /// class handling times its maker's trait. Modules limited to the class chassis (turret, winch) also fit the variant.
    /// Creates only what is missing: tune the assets by hand afterwards, or change a row and delete the asset.
    /// </summary>
    internal static class ChassisLines
    {
        /// <summary>
        /// A maker's trait: multipliers on its class chassis. Health and budget scale the class numbers; the rest scale
        /// the class flight (turn rates, gravity, collective, top speed, tilt push, response, boost power, boost time,
        /// boost refill time).
        /// </summary>
        private readonly struct Trait
        {
            public readonly string Company, Mark;
            public readonly float Health, Budget;
            public readonly LoadoutAssets.Handling Handling;

            public Trait(string company, string mark, float health, float budget, LoadoutAssets.Handling handling)
            {
                Company = company;
                Mark = mark;
                Health = health;
                Budget = budget;
                Handling = handling;
            }
        }

        // Switchyard Flight Works Mk III: rail-yard industrial. Tough and roomy, heavier on the stick, long boost.
        private static readonly Trait Switchyard = new("Switchyard Flight Works", "switchyard", 1.15f, 1.10f, new LoadoutAssets.Handling(turn: 0.9f, gravity: 1.05f,
            collective: 1.05f, speed: 0.92f, push: 0.95f, response: 0.9f, boost: 0.95f, boostSeconds: 1.15f, refill: 1f));
        // Vanta Dynamics Blackline: black-ops. Punchy and quick to answer, short hard boost, a little less armour.
        private static readonly Trait Blackline = new("Vanta Dynamics", "vanta", 0.95f, 0.95f, new LoadoutAssets.Handling(turn: 1.05f, gravity: 1f,
            collective: 1f, speed: 1.05f, push: 1.1f, response: 1.15f, boost: 1.15f, boostSeconds: 0.85f, refill: 0.9f));
        // Arcus Aerodyne: premium and sleek. Fastest and smoothest, lightest armour.
        private static readonly Trait Arcus = new("Arcus Aerodyne", "arcus", 0.9f, 1f, new LoadoutAssets.Handling(turn: 1.1f, gravity: 0.95f,
            collective: 1.05f, speed: 1.12f, push: 1.05f, response: 1.1f, boost: 1.05f, boostSeconds: 1.1f, refill: 0.9f));

        private readonly struct Row
        {
            public readonly ushort Id;
            public readonly string Name;
            public readonly ChassisClass Class;
            public readonly Trait Trait;
            public readonly int Level;
            public readonly string Text;

            public Row(ushort id, string name, ChassisClass chassisClass, Trait trait, int level, string text)
            {
                Id = id;
                Name = name;
                Class = chassisClass;
                Trait = trait;
                Level = level;
                Text = text;
            }
        }

        /// <summary>
        /// The variants. Names match the kit parts (Chassis_&lt;Name&gt;, kits.py). Ids are saved in player loadouts: never
        /// change or reuse one. Levels are account levels (cap 50); balance is the owner's.
        /// </summary>
        private static readonly Row[] Rows =
        {
            new(11, "Turnstile", ChassisClass.Scout, Switchyard, 3, "Switchyard scout. Armoured light frame: tougher than a Scout, heavier to turn."),
            new(12, "Thirdrail", ChassisClass.Gunship, Switchyard, 5, "Switchyard gunship. Rugged all-rounder with room for heavy kit."),
            new(13, "Lockgate", ChassisClass.Assault, Switchyard, 9, "Switchyard assault. A rolling bunker with a turret: the toughest hull."),
            new(14, "Nightfreight", ChassisClass.Lifter, Switchyard, 11, "Switchyard lifter. Four-wheel freight hauler: big lift, long boost."),
            new(21, "Needle", ChassisClass.Scout, Blackline, 14, "Blackline scout. Black-ops interceptor: quick to answer, hard short boost."),
            new(22, "Harrow", ChassisClass.Gunship, Blackline, 17, "Blackline gunship. Strike craft that hits and leaves."),
            new(23, "Citadel", ChassisClass.Assault, Blackline, 21, "Blackline assault. Turret gunship that turns faster than it looks."),
            new(24, "Cargo", ChassisClass.Lifter, Blackline, 24, "Blackline lifter. Covert hauler: the quickest winch runs."),
            new(31, "Wisp", ChassisClass.Scout, Arcus, 27, "Arcus scout. The fastest chassis: light armour, smooth handling."),
            new(32, "Lance", ChassisClass.Gunship, Arcus, 31, "Arcus gunship. Sleek attack craft: high speed, precise turns."),
            new(33, "Aegis", ChassisClass.Assault, Arcus, 35, "Arcus assault. Winged turret gunship: fast for its class, thinner armour."),
            new(34, "Halo", ChassisClass.Lifter, Arcus, 38, "Arcus lifter. Coaxial heavy lifter: the fastest nuke carrier."),
        };

        /// <summary>Adds the missing variants to the catalog. Returns true when it created any.</summary>
        public static bool Ensure(LoadoutCatalog catalog)
        {
            if (catalog == null) return false;
            var chassis = catalog.Chassis.Where(c => c != null).ToList();
            EnsureMakers(chassis);
            var created = new List<(ChassisDefinition Variant, ChassisDefinition Base)>();
            foreach (var row in Rows)
            {
                if (chassis.Any(c => c.name == $"Chassis_{row.Name}")) continue;
                if (chassis.Any(c => c.Id == row.Id))
                {
                    Debug.LogWarning($"Setup: chassis id {row.Id} is taken; {row.Name} not created.");
                    continue;
                }
                var classChassis = chassis.FirstOrDefault(c => c.name == $"Chassis_{row.Class}");
                if (classChassis == null)
                {
                    Debug.LogWarning($"Setup: no Chassis_{row.Class} to base {row.Name} on.");
                    continue;
                }

                var variant = ScriptableObject.CreateInstance<ChassisDefinition>();
                EditorUtility.CopySerialized(classChassis, variant);
                var spec = classChassis.ToSpec();
                variant.Initialise(row.Id, row.Name, row.Text, Mathf.Round(spec.BaseHealth * row.Trait.Health),
                    Mathf.Round(spec.WeightBudget * row.Trait.Budget), row.Level, spec.Slots.ToArray(),
                    Flight(classChassis.Flight, row.Trait.Handling));
                variant.SetClass(row.Class);
                variant.SetMaker(row.Trait.Company, Mark(row.Trait.Mark));
                // Its own kit model and interior: step 6 builds them (a copied class prefab would stop it).
                var serialized = new SerializedObject(variant);
                serialized.FindProperty("prefab").objectReferenceValue = null;
                serialized.FindProperty("cockpit").objectReferenceValue = null;
                serialized.ApplyModifiedPropertiesWithoutUndo();
                AssetDatabase.CreateAsset(variant, $"{LoadoutAssets.Folder}/Chassis_{row.Name}.asset");
                chassis.Add(variant);
                created.Add((variant, classChassis));
            }
            if (created.Count == 0) return false;

            catalog.Initialise(chassis.ToArray(), catalog.Modules.ToArray());
            EditorUtility.SetDirty(catalog);
            AllowOnVariants(catalog, created);
            AssetDatabase.SaveAssets();
            Debug.Log($"Setup: added {created.Count} chassis variant(s): {string.Join(", ", created.Select(c => c.Variant.DisplayName))}.");
            return true;
        }

        /// <summary>Variants made before the maker field get their maker and mark.</summary>
        private static void EnsureMakers(IEnumerable<ChassisDefinition> chassis)
        {
            foreach (var definition in chassis)
            {
                var row = Rows.FirstOrDefault(r => definition.name == $"Chassis_{r.Name}");
                if (row.Name == null) continue;
                var mark = Mark(row.Trait.Mark);
                if (definition.Maker == row.Trait.Company && definition.MakerMark == mark) continue;
                definition.SetMaker(row.Trait.Company, mark);
                EditorUtility.SetDirty(definition);
            }
        }

        private static Texture2D Mark(string key) =>
            AssetDatabase.LoadAssetAtPath<Texture2D>($"Assets/Chopper/UI/Logos/Mark_{key}.png");

        /// <summary>The class flight times the maker trait (<see cref="LoadoutAssets.Scaled"/> with values made relative).</summary>
        private static FlightTuning Flight(FlightTuning source, in LoadoutAssets.Handling trait) =>
            LoadoutAssets.Scaled(source, new LoadoutAssets.Handling(trait.Turn, source.GravityScale * trait.Gravity,
                trait.Collective, trait.Speed, trait.Push, trait.Response, source.BoostAcceleration * trait.Boost,
                source.BoostDuration * trait.BoostSeconds, source.BoostRechargeTime * trait.Refill));

        /// <summary>A module limited to some chassis (turret, winch and their chain tiers) also fits their variants.</summary>
        private static void AllowOnVariants(LoadoutCatalog catalog,
            IReadOnlyCollection<(ChassisDefinition Variant, ChassisDefinition Base)> created)
        {
            foreach (var module in catalog.Modules)
            {
                if (module == null) continue;
                var serialized = new SerializedObject(module);
                var allowed = serialized.FindProperty("allowedChassis");
                if (allowed == null || allowed.arraySize == 0) continue;
                var list = Enumerable.Range(0, allowed.arraySize)
                    .Select(i => allowed.GetArrayElementAtIndex(i).objectReferenceValue as ChassisDefinition).ToList();
                var added = false;
                foreach (var (variant, classChassis) in created)
                {
                    if (!list.Contains(classChassis) || list.Contains(variant)) continue;
                    list.Add(variant);
                    added = true;
                }
                if (!added) continue;
                allowed.arraySize = list.Count;
                for (var i = 0; i < list.Count; i++) allowed.GetArrayElementAtIndex(i).objectReferenceValue = list[i];
                serialized.ApplyModifiedPropertiesWithoutUndo();
                EditorUtility.SetDirty(module);
            }
        }
    }
}
