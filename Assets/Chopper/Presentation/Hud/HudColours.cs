using System;
using Chopper.Presentation.Bridge;
using UnityEngine;

namespace Chopper.Presentation.Hud
{
    /// <summary>
    /// One HUD group's colour (owner, 26 Nov / 2 Dec 2026: "custom colours for the HUD"): TERMINAL (the group follows the
    /// terminal colour, the default), a preset, or CUSTOM. Saved in PlayerPrefs per group. The group's elements get
    /// <see cref="UssClass"/> (a <c>TerminalColours.uss</c> class), which sets every accent token for that part of the HUD.
    /// </summary>
    public sealed class HudGroupColour : IColourPick
    {
        private const string KeyPrefix = "Chopper.Hud.Colour.";

        public const string TerminalName = "TERMINAL";

        /// <summary>TERMINAL, the terminal presets, then CUSTOM.</summary>
        public static int ChoiceCount => TerminalColourOption.Presets.Count + 2;

        /// <summary>The colour this group shows: its own, or the terminal colour when none is chosen.</summary>
        public TerminalColour Resolve(TerminalColourOption terminal) =>
            Index == 0 ? terminal.Current : IsCustom ? Custom : TerminalColourOption.Presets[Index - 1];

        public static int CustomIndex => ChoiceCount - 1;

        public static string ChoiceName(int index) =>
            index <= 0 ? TerminalName
            : index < CustomIndex ? TerminalColourOption.Presets[index - 1].Name
            : TerminalColourOption.CustomName;

        private readonly HudGroup _group;
        private int _index;
        private int _hue;
        private int _strength;

        public HudGroupColour(HudGroup group)
        {
            _group = group;
            _index = Mathf.Clamp(PlayerPrefs.GetInt(Key("Choice"), 0), 0, ChoiceCount - 1);
            _hue = Mathf.Clamp(PlayerPrefs.GetInt(Key("Hue"), 40), 0, TerminalPalette.HueSteps - 1);
            _strength = Mathf.Clamp(PlayerPrefs.GetInt(Key("Strength"), TerminalPalette.StrengthSteps), 0, TerminalPalette.StrengthSteps);
        }

        public event Action Changed;

        public int Index
        {
            get => _index;
            set
            {
                var index = Mathf.Clamp(value, 0, ChoiceCount - 1);
                if (index == _index) return;
                _index = index;
                PlayerPrefs.SetInt(Key("Choice"), index);
                Changed?.Invoke();
            }
        }

        public bool IsCustom => _index == CustomIndex;

        public int CustomHue
        {
            get => _hue;
            set
            {
                var hue = Mathf.Clamp(value, 0, TerminalPalette.HueSteps - 1);
                if (hue == _hue) return;
                _hue = hue;
                PlayerPrefs.SetInt(Key("Hue"), hue);
                if (IsCustom) Changed?.Invoke();
            }
        }

        public int CustomStrength
        {
            get => _strength;
            set
            {
                var strength = Mathf.Clamp(value, 0, TerminalPalette.StrengthSteps);
                if (strength == _strength) return;
                _strength = strength;
                PlayerPrefs.SetInt(Key("Strength"), strength);
                if (IsCustom) Changed?.Invoke();
            }
        }

        public TerminalColour Custom =>
            new(TerminalColourOption.CustomName, TerminalPalette.GridClass(_hue, _strength), TerminalPalette.Swatch(_hue, _strength));

        /// <summary>The class for the group's elements; null = none (it follows the panel's terminal colour).</summary>
        public string UssClass
        {
            get
            {
                if (_index == 0) return null;
                if (IsCustom) return Custom.UssClass;
                return TerminalColourOption.Presets[_index - 1].UssClass ?? TerminalPalette.GreenClass;
            }
        }

        private string Key(string part) => KeyPrefix + part + "." + _group;
    }

    /// <summary>The colour of every <see cref="HudGroup"/>. One per <see cref="Bridge.PresentationContext"/>.</summary>
    public sealed class HudColours
    {
        private readonly HudGroupColour[] _groups;

        public HudColours()
        {
            var groups = (HudGroup[])Enum.GetValues(typeof(HudGroup));
            _groups = new HudGroupColour[groups.Length];
            foreach (var group in groups)
            {
                var colour = new HudGroupColour(group);
                colour.Changed += OnGroupChanged;
                _groups[(int)group] = colour;
            }
        }

        /// <summary>After any group's colour changes.</summary>
        public event Action Changed;

        public HudGroupColour Get(HudGroup group) => _groups[(int)group];

        private void OnGroupChanged() => Changed?.Invoke();
    }
}
