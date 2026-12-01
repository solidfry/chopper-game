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

        // Corvid Heavy Industries (owner, 1 Dec 2026: "the default can have a brand too"): the standard-issue class chassis
        // themselves. Only its name and logo are used; the class chassis keep their own numbers.
        private const string Corvid = "Corvid Heavy Industries";
        private const string CorvidKey = "corvid";
        private static readonly string[] Standard = { "Scout", "Gunship", "Assault", "Lifter" };
        private const string LogoFolder = "Assets/Chopper/UI/Logos";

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

        /// <summary>
        /// Shop slogan and advertising copy per chassis (owner, 1 Dec 2026: "each chopper should have advertising copy
        /// explaining the vehicle"). Filled only where the asset has none, so hand edits stay. Placeholder copy: the
        /// owner rewrites it.
        /// </summary>
        private static readonly Dictionary<string, (string Tagline, string Copy)> Copy = new()
        {
            ["Scout"] = ("Light. Cheap. Gone before they look up.",
                "Corvid Heavy Industries built ten thousand of these for wars nobody won. Thin armour, a hot rotor and a " +
                "nose that fits one gun. It is the frame every pilot starts on and the one most of them die in."),
            ["Gunship"] = ("The workhorse of the low sky.",
                "Corvid's standard-issue attack frame. Two pylons, an honest hull and handling that forgives the first mistake, not " +
                "the second. Every gang, cartel and city militia flies one. So will you."),
            ["Assault"] = ("Bring the wall with you.",
                "Corvid heavy armour plate bolted over a gunship spine, with a flak turret on the roof. Slow to turn and hard to " +
                "kill. It holds a landing pad while everyone else is still choosing a target."),
            ["Lifter"] = ("If it has a hook point, it is yours.",
                "Corvid's heavy hauler: a cargo winch and the strongest climb in the standard fleet. It turns like a " +
                "freight barge. That is fine: it carries the nuke, and everyone else carries the fight."),

            ["Turnstile"] = ("Built in the yard. Proven on the line.",
                "Switchyard Flight Works builds the Turnstile from rail-grade steel and spares nothing on weight. It turns " +
                "slower than a stock scout and shrugs off what kills one. Single tail wheel, armoured visor, no excuses."),
            ["Thirdrail"] = ("Touch it and find out.",
                "The Mk III Thirdrail is Switchyard's answer to a war that never pays on time: a gunship you can weld back " +
                "together in a freight depot. More hull, more payload, and a long boost that gets you home on fumes."),
            ["Lockgate"] = ("Nothing gets through the Lockgate.",
                "Switchyard's armoured assault frame. Riveted plate over a reinforced spine, a flak turret, and the " +
                "toughest hull money can buy. Heavy on the stick. When it parks on the pad, the pad stays parked."),
            ["Nightfreight"] = ("Every cargo. Every night. No questions.",
                "Four wheels, four tie-downs and a winch rated for whatever you are not declaring. The Nightfreight lifts " +
                "more than any lifter in the yard and keeps its boost burning for the long run home."),

            ["Needle"] = ("You will not hear it coming.",
                "Vanta Dynamics' Blackline Needle is an interceptor built for one job: arrive, strike, leave. A wasp tail, " +
                "a hard short burst of boost and controls that answer before you finish the thought. Armour is optional. " +
                "So is a second pass."),
            ["Harrow"] = ("Strike. Withdraw. Deny everything.",
                "Blackline Division's strike gunship. Crosswing rotors, a low radar face and a boost that kicks like a " +
                "breach charge. The Harrow does not hold ground. It removes what is standing on it."),
            ["Citadel"] = ("Heavy armour. Light conscience.",
                "A turret gunship from Vanta's Blackline Division that turns faster than anything this heavy should. " +
                "Skids, not wheels: it lands anywhere and leaves no tracks. Thinner plate than a yard-built bunker, and " +
                "far fewer witnesses."),
            ["Cargo"] = ("What cargo?",
                "Blackline Cargo moves assets that do not exist between places that are not on the map. Quick on the " +
                "winch, quick off the pad, and painted the colour of a power cut. Vanta Dynamics denies building it."),

            ["Wisp"] = ("Elegance at the speed of panic.",
                "Arcus Aerodyne's Wisp is the fastest chassis in the city: a long teardrop pod, a rotor that whispers and " +
                "handling smooth enough to pour. Light armour. Arcus prefers the word 'efficient'."),
            ["Lance"] = ("Precision is a luxury. Afford it.",
                "The Lance is an attack craft for pilots who measure fights in milliseconds. A low profile, framed " +
                "glass, a nose sharpened in a wind tunnel. High speed, exact turns, and a price tag nobody mentions."),
            ["Aegis"] = ("Protection, refined.",
                "Arcus builds armour the way it builds everything: lighter, faster, beautiful. The Aegis carries a turret " +
                "and stub wings and flies like a gunship a class below. Its plate is thinner than a yard bunker's. Do not " +
                "let it get hit."),
            ["Halo"] = ("Lift, rendered beautifully.",
                "A coaxial heavy lifter with a long window strip and swept roof engines. The Halo is the fastest nuke " +
                "carrier on the market and the only one with leather seats. Arcus Aerodyne: the city looks better from up here."),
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
                variant.SetMaker(row.Trait.Company, Mark(row.Trait.Mark), Logo(row.Trait.Mark));
                if (Copy.TryGetValue(row.Name, out var copy)) variant.SetCopy(copy.Tagline, copy.Copy);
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

        /// <summary>
        /// Every chassis gets its maker, mark and logo (variants from their row, the standard four Corvid), and its shop
        /// copy where it has none.
        /// </summary>
        private static void EnsureMakers(IEnumerable<ChassisDefinition> chassis)
        {
            foreach (var definition in chassis)
            {
                var key = definition.name.Replace("Chassis_", "");
                if (Copy.TryGetValue(key, out var copy) && string.IsNullOrEmpty(definition.AdCopy))
                {
                    definition.SetCopy(copy.Tagline, copy.Copy);
                    EditorUtility.SetDirty(definition);
                }
                var row = Rows.FirstOrDefault(r => r.Name == key);
                string company, logoKey;
                if (row.Name != null) (company, logoKey) = (row.Trait.Company, row.Trait.Mark);
                else if (Standard.Contains(key)) (company, logoKey) = (Corvid, CorvidKey);
                else continue;
                var mark = Mark(logoKey);
                var logo = Logo(logoKey);
                if (definition.Maker == company && definition.MakerMark == mark && definition.MakerLogo == logo) continue;
                definition.SetMaker(company, mark, logo);
                EditorUtility.SetDirty(definition);
            }
        }

        private static Texture2D Mark(string key) => UiTexture($"{LogoFolder}/Mark_{key}.png");

        private static Texture2D Logo(string key) => UiTexture($"{LogoFolder}/Logo_{key}.png");

        /// <summary>
        /// A logo for UI: kept at its own size (a 1200x400 logo scaled to a power of two read squashed), no mipmaps,
        /// clamped, uncompressed so the thin lines stay clean.
        /// </summary>
        private static Texture2D UiTexture(string path)
        {
            if (AssetImporter.GetAtPath(path) is TextureImporter importer &&
                (importer.npotScale != TextureImporterNPOTScale.None || importer.mipmapEnabled ||
                 importer.wrapMode != TextureWrapMode.Clamp || importer.textureCompression != TextureImporterCompression.Uncompressed ||
                 !importer.alphaIsTransparency))
            {
                importer.npotScale = TextureImporterNPOTScale.None;
                importer.mipmapEnabled = false;
                importer.wrapMode = TextureWrapMode.Clamp;
                importer.textureCompression = TextureImporterCompression.Uncompressed;
                importer.alphaIsTransparency = true;
                importer.SaveAndReimport();
            }
            return AssetDatabase.LoadAssetAtPath<Texture2D>(path);
        }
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
