using System.Collections.Generic;
using Chopper.Presentation.Hud;
using UnityEngine.UIElements;

namespace Chopper.UI.Hud
{
    /// <summary>
    /// Which elements of <c>ChopperHud.uxml</c> make each <see cref="HudGroup"/>, its name in the options menu, and how
    /// the player's opacity and colour apply to it. One place for the HUD (<see cref="ChopperHudView"/>) and the options
    /// menu's HUD tab and preview, so they always agree.
    /// </summary>
    public static class HudGroups
    {
        /// <summary>The group's name in the options menu.</summary>
        public static string Name(HudGroup group) => group switch
        {
            HudGroup.Horizon => "HORIZON",
            HudGroup.FlightRing => "FLIGHT RING",
            HudGroup.Readouts => "SPEED / ALT / HULL",
            HudGroup.Weapons => "WEAPONS",
            HudGroup.Targeting => "RETICLE / MARKERS",
            HudGroup.MatchInfo => "SCORE / TIMER",
            HudGroup.Pilot => "PILOT PORTRAIT",
            HudGroup.Radar => "RADAR",
            _ => group.ToString().ToUpperInvariant(),
        };

        /// <summary>Fills <paramref name="into"/> from the HUD tree (the <c>hud</c> element). Missing elements are skipped.</summary>
        public static void Collect(VisualElement hud, List<(HudGroup Group, VisualElement Element)> into)
        {
            into.Clear();
            var chopper = hud?.Q("chopper");
            var match = hud?.Q("match");
            Add(into, HudGroup.Horizon, chopper?.Q("attitude"));
            Add(into, HudGroup.FlightRing, chopper?.Q("ring"));
            Add(into, HudGroup.Readouts, chopper?.Q("readouts"), chopper?.Q("health"));
            Add(into, HudGroup.Weapons, chopper?.Q("left"), chopper?.Q("ability"), chopper?.Q("flares"), chopper?.Q("weapon"));
            Add(into, HudGroup.Targeting, chopper?.Q("aim-layer"), chopper?.Q("markers"));
            Add(into, HudGroup.MatchInfo, match?.Q("match-scores"), match?.Q("kill-feed"), match?.Q("timer"));
            Add(into, HudGroup.Pilot, chopper?.Q("pilot"));
            Add(into, HudGroup.Radar, chopper?.Q("radar"));
        }

        /// <summary>Sets each element's opacity from the player's option.</summary>
        public static void Apply(List<(HudGroup Group, VisualElement Element)> groups, HudOpacity opacity)
        {
            if (opacity == null) return;
            foreach (var (group, element) in groups) element.style.opacity = opacity.Get(group);
        }

        /// <summary>
        /// Puts each group's colour class on its elements (<see cref="HudGroupColour.UssClass"/>; none = it follows the
        /// terminal colour of the panel).
        /// </summary>
        public static void ApplyColours(List<(HudGroup Group, VisualElement Element)> groups, HudColours colours)
        {
            if (colours == null) return;
            foreach (var (group, element) in groups) TerminalColourBinding.SetClass(element, colours.Get(group).UssClass);
        }

        private static void Add(List<(HudGroup, VisualElement)> into, HudGroup group, params VisualElement[] elements)
        {
            foreach (var element in elements)
                if (element != null) into.Add((group, element));
        }
    }
}
