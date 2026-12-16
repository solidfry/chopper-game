using System.Collections.Generic;
using System.Linq;
using Chopper.Presentation.Hangar;
using Chopper.Simulation.Flight;
using Chopper.Simulation.Loadout;
using Chopper.Simulation.Session;
using NUnit.Framework;
using UnityEngine;

namespace Chopper.Tests
{
    public sealed class HangarModelTests
    {
        private readonly List<Object> _created = new();
        private LoadoutCatalog _catalog;
        private ModuleDefinition _gun;
        private ModuleDefinition _heavyGun;
        private ModuleDefinition _laser;
        private ModuleDefinition _rotor;

        private sealed class Unlocks : IPlayerUnlocks
        {
            private readonly int _level;
            public Unlocks(int level) => _level = level;
            public int Level => _level;
            public bool Owns(ushort moduleId) => true;
        }

        private sealed class MemoryPrefs : IHangarPrefs
        {
            private readonly Dictionary<string, string> _strings = new();
            private readonly Dictionary<string, int> _ints = new();
            public string GetString(string key, string fallback) => _strings.TryGetValue(key, out var value) ? value : fallback;
            public int GetInt(string key, int fallback) => _ints.TryGetValue(key, out var value) ? value : fallback;
            public void SetString(string key, string value) => _strings[key] = value;
            public void SetInt(string key, int value) => _ints[key] = value;
            public void Save() { }
        }

        [SetUp]
        public void SetUp()
        {
            _gun = Module(10, "Gun", SlotType.Nose, weight: 8f, level: 0);
            _heavyGun = Module(11, "Heavy Gun", SlotType.Nose, weight: 50f, level: 0);
            _laser = Module(12, "Laser", SlotType.Nose, weight: 6f, level: 20);
            _rotor = Module(20, "Rotor", SlotType.Rotor, weight: 10f, level: 0, turn: 1.2f);

            var scout = Chassis(1, "Scout", budget: 40f, new[] { SlotType.Nose, SlotType.Rotor }, new[] { _gun, _rotor });
            var gunship = Chassis(2, "Gunship", budget: 90f, new[] { SlotType.Nose, SlotType.Rotor, SlotType.Rotor }, new[] { _gun, _rotor, _rotor });
            _catalog = ScriptableObject.CreateInstance<LoadoutCatalog>();
            _created.Add(_catalog);
            _catalog.Initialise(new[] { scout, gunship }, new[] { _gun, _heavyGun, _laser, _rotor });
        }

        private MapCatalog Maps()
        {
            var maps = ScriptableObject.CreateInstance<MapCatalog>();
            _created.Add(maps);
            maps.Add("TrainingRange", "Training Range", inTraining: true, inMatchPool: false);
            maps.Add("Map_SatansCauldron", "City04", inTraining: true, inMatchPool: true);
            maps.Add("Map_Hidden", "Hidden", inTraining: false, inMatchPool: true);
            return maps;
        }

        [Test]
        public void TrainingMaps_ListsTrainingMapsAndKeepsThePick()
        {
            var store = new LoadoutChoiceStore(new MemoryPrefs());
            var model = new HangarModel(_catalog, null, store, null, Maps());
            Assert.AreEqual(new[] { "TRAINING RANGE", "CITY04" }, model.TrainingMapNames);
            Assert.AreEqual("TrainingRange", model.TrainingScene);

            model.SetTrainingMap(1);
            Assert.AreEqual("Map_SatansCauldron", model.TrainingScene);
            var again = new HangarModel(_catalog, null, store, null, Maps());
            Assert.AreEqual(1, again.TrainingMapIndex, "the pick is saved");
        }

        [Test]
        public void MapCatalog_RandomMatchMapOnlyFromThePool()
        {
            var maps = Maps();
            for (var roll = 0f; roll < 1f; roll += 0.05f)
                Assert.IsTrue(maps.RandomMatchMap(roll).InMatchPool);
            Assert.AreEqual(3, new HashSet<byte> { maps.Maps[0].Id, maps.Maps[1].Id, maps.Maps[2].Id }.Count, "ids differ");
        }

        [TearDown]
        public void TearDown()
        {
            foreach (var asset in _created) Object.DestroyImmediate(asset);
            _created.Clear();
        }

        [Test]
        public void New_StartsOnTheFirstChassisWithItsDefaults()
        {
            var model = new HangarModel(_catalog, null, null, null);

            Assert.That(model.ChassisNames, Is.EqualTo(new[] { "SCOUT", "GUNSHIP" }));
            Assert.That(model.Fitted, Is.EqualTo(new[] { _gun, _rotor }));
            Assert.That(model.FocusedSlot, Is.EqualTo(HangarModel.Overview));
            Assert.That(model.CanLaunch, Is.True);
        }

        [Test]
        public void ClassPicker_OneCardPerClassAndBrandsCycleWithinIt()
        {
            var scout = _catalog.Chassis[0];
            var gunship = _catalog.Chassis[1];
            scout.SetClass(ChassisClass.Scout);
            gunship.SetClass(ChassisClass.Gunship);
            var thirdrail = Chassis(12, "Thirdrail", budget: 99f, new[] { SlotType.Nose, SlotType.Rotor, SlotType.Rotor }, new[] { _gun, _rotor, _rotor });
            thirdrail.SetClass(ChassisClass.Gunship);
            thirdrail.SetMaker("Switchyard Flight Works", null);
            _catalog.Initialise(new[] { scout, gunship, thirdrail }, new[] { _gun, _heavyGun, _laser, _rotor });

            var model = new HangarModel(_catalog, null, null, null);
            Assert.That(model.ClassCards.Select(c => c.Name), Is.EqualTo(new[] { "SCOUT", "GUNSHIP" }));

            model.SelectClass(1);
            Assert.That(model.Chassis, Is.SameAs(gunship));
            Assert.That(model.Brands.Select(b => b.Name), Is.EqualTo(new[] { "GUNSHIP", "THIRDRAIL" }));
            Assert.That(model.Brands[0].Maker, Is.EqualTo("STANDARD ISSUE"));
            Assert.That(model.Brands[1].Maker, Is.EqualTo("SWITCHYARD FLIGHT WORKS"));

            model.CycleBrand(1);
            Assert.That(model.Chassis, Is.SameAs(thirdrail));
            Assert.That(model.ClassCards[1].Weight, Is.EqualTo("99"), "the class card shows the picked brand");
            model.CycleBrand(1);
            Assert.That(model.Chassis, Is.SameAs(gunship), "wraps round");

            model.CycleBrand(-1);
            model.SelectClass(0);
            model.SelectClass(1);
            Assert.That(model.Chassis, Is.SameAs(thirdrail), "a class remembers its last brand");
        }

        [Test]
        public void Shop_PreviewsThenEquipsOrGoesBack()
        {
            var scout = _catalog.Chassis[0];
            var gunship = _catalog.Chassis[1];
            scout.SetClass(ChassisClass.Scout);
            gunship.SetClass(ChassisClass.Gunship);
            var thirdrail = Chassis(12, "Thirdrail", budget: 99f, new[] { SlotType.Nose, SlotType.Rotor, SlotType.Rotor }, new[] { _gun, _rotor, _rotor });
            thirdrail.SetClass(ChassisClass.Gunship);
            thirdrail.SetCopy("Touch it and find out.", "Rugged gunship.");
            _catalog.Initialise(new[] { scout, gunship, thirdrail }, new[] { _gun, _heavyGun, _laser, _rotor });
            var model = new HangarModel(_catalog, null, null, null);

            model.OpenShop(1);
            Assert.That(model.ShopOpen, Is.True);
            Assert.That(model.Chassis, Is.SameAs(gunship));
            model.ShowBrand(1);
            Assert.That(model.Chassis, Is.SameAs(thirdrail), "preview on the pad");
            Assert.That(model.Brands[1].Tagline, Is.EqualTo("Touch it and find out."));
            Assert.That(model.Brands[1].Specs.Count, Is.EqualTo(5));
            Assert.That(model.ClassBrands[1].Name, Is.EqualTo("GUNSHIP"), "a preview does not change the class");

            Assert.That(model.Back(), Is.True);
            Assert.That(model.ShopOpen, Is.False);
            Assert.That(model.Chassis, Is.SameAs(gunship), "closing goes back");

            model.OpenShop(1);
            model.ShowBrand(1);
            Assert.That(model.EquipShown(), Is.True);
            Assert.That(model.ShopOpen, Is.True, "stays open to assign other classes");
            Assert.That(model.ClassBrands[1].Name, Is.EqualTo("THIRDRAIL"));
            Assert.That(model.ClassBrands[1].Equipped, Is.True);

            model.ShowShopClass(0);
            Assert.That(model.Chassis, Is.SameAs(scout), "another class's offers");
            Assert.That(model.Brands.Count, Is.EqualTo(1));
            model.ShowShopClass(1);
            Assert.That(model.Chassis, Is.SameAs(thirdrail), "a class shows its equipped brand");
            model.CycleShopClass(1);
            Assert.That(model.Chassis, Is.SameAs(scout), "next tab wraps round");
            model.CycleShopClass(-1);
            Assert.That(model.Chassis, Is.SameAs(thirdrail), "previous tab wraps round");

            Assert.That(model.Back(), Is.True);
            Assert.That(model.ShopOpen, Is.False);
            Assert.That(model.Chassis, Is.SameAs(thirdrail), "closing stays on the last equipped");
        }

        [Test]
        public void Slots_NumberRepeatedTypes()
        {
            var model = new HangarModel(_catalog, null, null, null);
            model.SelectChassis(1);

            Assert.That(model.Slots[0].Label, Is.EqualTo("NOSE"));
            Assert.That(model.Slots[1].Label, Is.EqualTo("ROTOR 1"));
            Assert.That(model.Slots[2].Label, Is.EqualTo("ROTOR 2"));
        }

        [Test]
        public void FocusSlot_ListsEmptyThenModulesOfThatSlotByLevel()
        {
            var model = new HangarModel(_catalog, null, null, new Unlocks(0));
            model.FocusSlot(0);

            Assert.That(model.Options.Count, Is.EqualTo(4));
            Assert.That(model.Options[0].Name, Is.EqualTo("EMPTY"));
            Assert.That(model.Options[1].Name, Is.EqualTo("GUN"));
            Assert.That(model.Options[1].Fitted, Is.True);
            Assert.That(model.Options[3].Name, Is.EqualTo("LASER"));
            Assert.That(model.Options[3].Locked, Is.True);
            Assert.That(model.Options[3].Detail, Is.EqualTo("LEVEL 20"));
        }

        [Test]
        public void Fit_LockedModuleDoesNothing()
        {
            var model = new HangarModel(_catalog, null, null, new Unlocks(0));
            model.FocusSlot(0);
            model.Fit(3);

            Assert.That(model.Fitted[0], Is.EqualTo(_gun));
        }

        [Test]
        public void Fit_OverBudgetBlocksLaunch()
        {
            var model = new HangarModel(_catalog, null, null, null);
            model.FocusSlot(0);
            model.Fit(2); // Heavy Gun: 50 + rotor 10 > Scout budget 40.

            Assert.That(model.OverWeight, Is.True);
            Assert.That(model.CanLaunch, Is.False);
            Assert.That(model.Launch(), Is.False);
        }

        [Test]
        public void Fit_EmptySlotIsAllowed()
        {
            var model = new HangarModel(_catalog, null, null, null);
            model.FocusSlot(0);
            model.Fit(0);

            Assert.That(model.Fitted[0], Is.Null);
            Assert.That(model.Slots[0].Empty, Is.True);
            Assert.That(model.CanLaunch, Is.True);
        }

        [Test]
        public void SelectChassis_EachChassisKeepsItsOwnModules()
        {
            var model = new HangarModel(_catalog, null, null, null);
            model.FocusSlot(0);
            model.Fit(0);
            model.SelectChassis(1);
            Assert.That(model.Fitted[0], Is.EqualTo(_gun));
            Assert.That(model.FocusedSlot, Is.EqualTo(HangarModel.Overview));

            model.SelectChassis(0);
            Assert.That(model.Fitted[0], Is.Null);
        }

        [Test]
        public void Hover_PreviewsStatsWithoutChangingTheBuild()
        {
            var model = new HangarModel(_catalog, null, null, null);
            model.FocusSlot(1);
            var changed = 0;
            var statsChanged = 0;
            model.Changed += () => changed++;
            model.StatsChanged += () => statsChanged++;

            model.Hover(0); // Empty rotor slot: lighter, turns slower (no x1.2).
            var turn = model.Stats[2];

            Assert.That(turn.Label, Is.EqualTo("TURN"));
            Assert.That(turn.PreviewFraction, Is.LessThan(turn.Fraction));
            Assert.That(model.PreviewWeightFraction, Is.LessThan(model.WeightFraction));
            Assert.That(model.Fitted[1], Is.EqualTo(_rotor));
            Assert.That(changed, Is.EqualTo(0));
            Assert.That(statsChanged, Is.EqualTo(1));
        }

        [Test]
        public void Searching_LoadoutStaysEditableAndSaveChoiceFollowsIt()
        {
            var model = new HangarModel(_catalog, null, null, null);
            Assert.That(model.FindMatch(), Is.True);

            model.FocusSlot(0);
            model.Fit(0);
            Assert.That(model.Fitted[0], Is.Null, "Fitting works while searching.");
            Assert.That(model.SaveChoice(), Is.True);

            model.Fit(2); // Heavy Gun: over the Scout budget.
            Assert.That(model.SaveChoice(), Is.False, "An invalid loadout is not saved; the last valid one stays.");
            Assert.That(model.Back(), Is.True, "Back works while searching.");
            Assert.That(model.Searching, Is.True);
        }

        [Test]
        public void Back_ReturnsToOverviewOnce()
        {
            var model = new HangarModel(_catalog, null, null, null);
            model.FocusSlot(1);

            Assert.That(model.Back(), Is.True);
            Assert.That(model.FocusedSlot, Is.EqualTo(HangarModel.Overview));
            Assert.That(model.Back(), Is.False);
        }

        [Test]
        public void Launch_ValidRaisesLaunched()
        {
            var model = new HangarModel(_catalog, null, null, null);
            var launched = false;
            model.Launched += () => launched = true;

            Assert.That(model.Launch(), Is.True);
            Assert.That(launched, Is.True);
        }

        [Test]
        public void FindMatch_SearchesAndBlocksLaunchUntilItEnds()
        {
            var model = new HangarModel(_catalog, null, null, null);
            var requested = 0;
            var cancelled = 0;
            model.MatchRequested += () => requested++;
            model.SearchCancelled += () => cancelled++;

            Assert.That(model.FindMatch(), Is.True);
            Assert.That(model.Searching, Is.True);
            Assert.That(model.FindMatch(), Is.False, "One search at a time.");
            Assert.That(model.Launch(), Is.False, "No training launch while searching.");
            Assert.That(requested, Is.EqualTo(1));

            model.CancelSearch();
            Assert.That(cancelled, Is.EqualTo(1));
            model.SetMatchStatus("", false);
            Assert.That(model.Searching, Is.False);
            Assert.That(model.Launch(), Is.True);
            model.CancelSearch();
            Assert.That(cancelled, Is.EqualTo(1), "Nothing to cancel when idle.");
        }

        [Test]
        public void Builds_EachChassisKeepsItsBuildAcrossSessions()
        {
            var prefs = new MemoryPrefs();
            var model = new HangarModel(_catalog, null, new LoadoutChoiceStore(prefs), null);
            model.FocusSlot(0);
            model.Fit(0); // Scout: empty nose.
            model.SelectChassis(1);
            model.FocusSlot(1);
            model.Fit(0); // Gunship: empty first rotor.

            var next = new HangarModel(_catalog, null, new LoadoutChoiceStore(prefs), null);
            Assert.That(next.Fitted, Is.EqualTo(new[] { null, _rotor }), "Scout build kept.");
            next.SelectChassis(1);
            Assert.That(next.Fitted, Is.EqualTo(new[] { _gun, null, _rotor }), "Gunship build kept.");
        }

        [Test]
        public void Builds_LaunchedChassisShowsFirstWithItsNewestBuild()
        {
            var prefs = new MemoryPrefs();
            var model = new HangarModel(_catalog, null, new LoadoutChoiceStore(prefs), null);
            model.SelectChassis(1);
            Assert.That(model.Launch(), Is.True);
            model.FocusSlot(0);
            model.Fit(0); // Changed after the launch.

            var next = new HangarModel(_catalog, null, new LoadoutChoiceStore(prefs), null);
            Assert.That(next.ChassisIndex, Is.EqualTo(1));
            Assert.That(next.Fitted[0], Is.Null);
        }

        [Test]
        public void Presets_SaveApplyRenameDelete()
        {
            var prefs = new MemoryPrefs();
            var model = new HangarModel(_catalog, null, new LoadoutChoiceStore(prefs), null);
            Assert.That(model.SavePreset("  stock "), Is.EqualTo(0));
            model.FocusSlot(0);
            model.Fit(0);
            Assert.That(model.SavePreset("light"), Is.EqualTo(1));
            Assert.That(model.PresetNames, Is.EqualTo(new[] { "STOCK", "LIGHT" }));
            Assert.That(model.SavePreset("   "), Is.EqualTo(-1), "No empty names.");

            model.ApplyPreset(0);
            Assert.That(model.Fitted, Is.EqualTo(new[] { _gun, _rotor }));

            Assert.That(model.RenamePreset(1, "stock"), Is.False, "Names stay unique.");
            Assert.That(model.RenamePreset(1, "fast"), Is.True);
            model.DeletePreset(0);
            Assert.That(model.PresetNames, Is.EqualTo(new[] { "FAST" }));

            var next = new HangarModel(_catalog, null, new LoadoutChoiceStore(prefs), null);
            Assert.That(next.PresetNames, Is.EqualTo(new[] { "FAST" }), "Presets are saved.");
            next.SelectChassis(1);
            Assert.That(next.PresetNames, Is.Empty, "Presets are per chassis.");
            next.SelectChassis(0);
            next.ApplyPreset(0);
            Assert.That(next.Fitted, Is.EqualTo(new[] { null, _rotor }));
        }

        [Test]
        public void Presets_SameNameReplaces()
        {
            var model = new HangarModel(_catalog, null, null, null);
            model.SavePreset("A");
            model.FocusSlot(0);
            model.Fit(0);
            Assert.That(model.SavePreset("a"), Is.EqualTo(0));
            Assert.That(model.PresetNames.Count, Is.EqualTo(1));
            model.Fit(1);
            model.ApplyPreset(0);
            Assert.That(model.Fitted[0], Is.Null);
        }

        [Test]
        public void PresetText_RoundTripsAndSkipsBrokenLines()
        {
            var presets = new List<LoadoutPreset>
            {
                new("Fast\tone", new ushort[] { 10, 0 }),
                new("", new ushort[] { 1 }),
                new("Heavy", new ushort[] { 11, 20, 20 }),
            };

            var text = LoadoutChoiceStore.EncodePresets(presets);
            var decoded = LoadoutChoiceStore.DecodePresets(text + "\nbroken\nX\t1,y");

            Assert.That(decoded.Count, Is.EqualTo(2));
            Assert.That(decoded[0].Name, Is.EqualTo("FASTONE"));
            Assert.That(decoded[0].Modules, Is.EqualTo(new ushort[] { 10, 0 }));
            Assert.That(decoded[1].Name, Is.EqualTo("HEAVY"));
            Assert.That(decoded[1].Modules, Is.EqualTo(new ushort[] { 11, 20, 20 }));
        }

        [Test]
        public void DetailOption_IsHoveredElseFitted()
        {
            var model = new HangarModel(_catalog, null, null, null);
            Assert.That(model.DetailOption, Is.EqualTo(-1));
            model.FocusSlot(0);
            Assert.That(model.DetailOption, Is.EqualTo(1), "The fitted gun.");
            model.Hover(2);
            Assert.That(model.DetailOption, Is.EqualTo(2));
            model.Hover(-1);
            Assert.That(model.DetailOption, Is.EqualTo(1));
        }

        [Test]
        public void ChoiceText_RoundTrips()
        {
            var selection = new LoadoutSelection(2, new ushort[] { 10, 0, 20 });

            var text = LoadoutChoiceStore.Encode(selection);
            Assert.That(text, Is.EqualTo("2:10,0,20"));
            Assert.That(LoadoutChoiceStore.TryDecode(text, out var decoded), Is.True);
            Assert.That(decoded.ChassisId, Is.EqualTo(2));
            Assert.That(decoded.Modules, Is.EqualTo(new ushort[] { 10, 0, 20 }));
        }

        [TestCase("")]
        [TestCase("0:1,2")]
        [TestCase("2")]
        [TestCase("2:1,x")]
        [TestCase("2:1,2,3,4,5,6,7,8,9,10,11,12,13")]
        public void ChoiceText_RejectsBadText(string text)
        {
            Assert.That(LoadoutChoiceStore.TryDecode(text, out _), Is.False);
        }

        [Test]
        public void Wireframe_CubeHasTwelveEdgesAndNoDiagonals()
        {
            // A cube made like a flat-shaded export: 4 vertices per face, 2 triangles per face.
            var vertices = new List<Vector3>();
            var triangles = new List<int>();
            var normals = new[] { Vector3.right, Vector3.left, Vector3.up, Vector3.down, Vector3.forward, Vector3.back };
            foreach (var normal in normals)
            {
                var u = Vector3.Cross(normal, Mathf.Abs(normal.y) > 0.5f ? Vector3.forward : Vector3.up);
                var v = Vector3.Cross(normal, u);
                var start = vertices.Count;
                vertices.Add((normal - u - v) * 0.5f);
                vertices.Add((normal + u - v) * 0.5f);
                vertices.Add((normal + u + v) * 0.5f);
                vertices.Add((normal - u + v) * 0.5f);
                triangles.AddRange(new[] { start, start + 1, start + 2, start, start + 2, start + 3 });
            }

            var (points, lines) = WireframeMesh.Build(vertices, triangles, creaseDegrees: 30f, push: 0f);

            Assert.That(lines.Length / 2, Is.EqualTo(12));
            Assert.That(points.Length, Is.EqualTo(24));
        }

        private ModuleDefinition Module(ushort id, string name, SlotType slot, float weight, int level, float turn = 1f)
        {
            var module = ScriptableObject.CreateInstance<ModuleDefinition>();
            _created.Add(module);
            var stats = ModuleStats.None;
            stats.Weight = weight;
            stats.TurnRateMultiplier = turn;
            module.Initialise(id, name, "", slot, stats, level);
            return module;
        }

        private ChassisDefinition Chassis(ushort id, string name, float budget, SlotType[] slots, ModuleDefinition[] defaults)
        {
            var chassis = ScriptableObject.CreateInstance<ChassisDefinition>();
            _created.Add(chassis);
            chassis.Initialise(id, name, "", 100f, budget, 0, slots, new FlightTuning());
            chassis.SetDefaults(null, defaults);
            return chassis;
        }
    }
}
