using System;
using System.Collections.Generic;

namespace Chopper.Simulation.Loadout
{
    public static class SlotLabels
    {
        /// <summary>The slot name on screen, upper case. "COUNTERMEASURE" does not fit a hangar tile.</summary>
        public static string Label(this SlotType slot) =>
            slot == SlotType.Countermeasure ? "DECOY" : slot.ToString().ToUpperInvariant();
    }

    /// <summary>
    /// Countermeasures have their own slot, always the last one of a chassis (owner, 13 Dec 2026). Before that, flares and
    /// smoke sat in a utility slot. This moves a build from the old layout to the new one: saved builds
    /// (<c>LoadoutChoiceStore.Upgrade</c>) and the chassis and bot assets (Setup).
    /// </summary>
    public static class CountermeasureSlot
    {
        /// <summary>
        /// The build in the new layout, or null when <paramref name="modules"/> is not an old build of this chassis. The
        /// first countermeasure moves to the new slot; a second one has no slot any more and is dropped. A build that had
        /// none gets <paramref name="standard"/> when the weight allows it.
        /// </summary>
        public static ushort[] Upgrade(IReadOnlyList<ushort> modules, ChassisSpec chassis, Func<ushort, ModuleSpec> find, ushort standard)
        {
            var last = chassis.Slots.Count - 1;
            if (last < 0 || chassis.Slots[last] != SlotType.Countermeasure || modules.Count != last) return null;

            var upgraded = new ushort[chassis.Slots.Count];
            var weight = 0f;
            for (var slot = 0; slot < last; slot++)
            {
                var module = modules[slot] != LoadoutSelection.EmptySlot ? find(modules[slot]) : null;
                if (module != null && module.Slot == SlotType.Countermeasure)
                {
                    if (upgraded[last] != LoadoutSelection.EmptySlot) continue;
                    upgraded[last] = module.Id;
                }
                else upgraded[slot] = modules[slot];
                if (module != null) weight += module.Stats.Weight;
            }

            if (upgraded[last] != LoadoutSelection.EmptySlot) return upgraded;
            var fallback = standard != LoadoutSelection.EmptySlot ? find(standard) : null;
            if (fallback != null && weight + fallback.Stats.Weight <= chassis.WeightBudget) upgraded[last] = standard;
            return upgraded;
        }
    }
}
