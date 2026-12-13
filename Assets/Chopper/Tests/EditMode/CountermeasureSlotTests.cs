using System.Collections.Generic;
using Chopper.Simulation.Loadout;
using NUnit.Framework;

namespace Chopper.Tests
{
    /// <summary>Builds saved before countermeasures had their own slot.</summary>
    public class CountermeasureSlotTests
    {
        private const ushort Gun = 101, Optics = 136, Flares = 131, Smoke = 132;

        private static readonly Dictionary<ushort, ModuleSpec> Modules = new()
        {
            [Gun] = new ModuleSpec(Gun, "Gun", SlotType.Nose, Weight(8f)),
            [Optics] = new ModuleSpec(Optics, "Optics", SlotType.Utility, Weight(5f)),
            [Flares] = new ModuleSpec(Flares, "Flares", SlotType.Countermeasure, Weight(4f)),
            [Smoke] = new ModuleSpec(Smoke, "Smoke", SlotType.Countermeasure, Weight(4f)),
        };

        private static ModuleStats Weight(float weight)
        {
            var stats = ModuleStats.None;
            stats.Weight = weight;
            return stats;
        }

        private static ChassisSpec Chassis(float budget) => new(1, "Test", 100f, budget,
            new[] { SlotType.Nose, SlotType.Utility, SlotType.Utility, SlotType.Countermeasure });

        private static ushort[] Upgrade(float budget, params ushort[] build) =>
            CountermeasureSlot.Upgrade(build, Chassis(budget), id => Modules.TryGetValue(id, out var m) ? m : null, Flares);

        [Test]
        public void FlaresMoveToTheirSlot() =>
            Assert.That(Upgrade(60f, Gun, Flares, Optics), Is.EqualTo(new ushort[] { Gun, 0, Optics, Flares }));

        [Test]
        public void SecondCountermeasureIsDropped() =>
            Assert.That(Upgrade(60f, Gun, Smoke, Flares), Is.EqualTo(new ushort[] { Gun, 0, 0, Smoke }));

        [Test]
        public void BuildWithoutOneGetsFlaresWhenTheWeightAllows()
        {
            Assert.That(Upgrade(17f, Gun, Optics, 0), Is.EqualTo(new ushort[] { Gun, Optics, 0, Flares }));
            Assert.That(Upgrade(16f, Gun, Optics, 0), Is.EqualTo(new ushort[] { Gun, Optics, 0, 0 }));
        }

        [Test]
        public void NewBuildIsLeftAlone() => Assert.That(Upgrade(60f, Gun, Optics, 0, 0), Is.Null);
    }
}
