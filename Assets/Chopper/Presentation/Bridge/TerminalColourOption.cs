using System;
using System.Collections.Generic;
using UnityEngine;

namespace Chopper.Presentation.Bridge
{
    /// <summary>
    /// One terminal colour: the name in the options menu, its USS class (null: the theme default, no class) and the
    /// picked colour that <see cref="TerminalPalette.Derive"/> makes the shades from.
    /// </summary>
    public readonly struct TerminalColour
    {
        public readonly string Name;
        public readonly string UssClass;
        public readonly Color Pick;

        public TerminalColour(string name, string ussClass, Color pick)
        {
            Name = name;
            UssClass = ussClass;
            Pick = pick;
        }

        public TerminalShades Shades => TerminalPalette.Derive(Pick);
    }

    /// <summary>
    /// The player's terminal colour: the UI accent of every screen (owner, 26 Nov 2026: "the player picks a terminal
    /// colour that sets the main menu look"; 2 Dec: a CUSTOM colour from a picker, with dark / mid / light shades made
    /// from it). Saved in PlayerPrefs, as <see cref="InputOptions"/>. The choices are the <see cref="Presets"/> and then
    /// CUSTOM (a cell of the <see cref="TerminalPalette"/> grid). <c>TerminalColourBinding</c> puts the class on each panel root.
    /// </summary>
    public sealed class TerminalColourOption : IColourPick
    {
        private const string Key = "Chopper.Ui.TerminalColour";
        private const string HueKey = "Chopper.Ui.TerminalHue";
        private const string StrengthKey = "Chopper.Ui.TerminalStrength";

        public const string CustomName = "CUSTOM";

        /// <summary>Index 0 is console green, the theme default (no class). Their classes are in <c>TerminalColours.uss</c>.</summary>
        public static readonly IReadOnlyList<TerminalColour> Presets = new[]
        {
            new TerminalColour("CONSOLE GREEN", null, new Color(0f, 1f, 0.58f)),
            new TerminalColour("PHOSPHOR AMBER", "terminal--amber", new Color(1f, 0.69f, 0f)),
            new TerminalColour("NIGHT VIOLET", "terminal--violet", new Color(0.745f, 0.47f, 1f)),
            new TerminalColour("WHITE PHOSPHOR", "terminal--white", new Color(0.886f, 0.941f, 0.925f)),
        };

        /// <summary>The choices in the options menu: the presets, then <see cref="CustomName"/> (index <see cref="CustomIndex"/>).</summary>
        public static int ChoiceCount => Presets.Count + 1;

        public static int CustomIndex => Presets.Count;

        public static string ChoiceName(int index) => index < Presets.Count ? Presets[index].Name : CustomName;

        private int _index;
        private int _hue;
        private int _strength;

        public TerminalColourOption()
        {
            _index = Mathf.Clamp(PlayerPrefs.GetInt(Key, 0), 0, ChoiceCount - 1);
            // A sky blue until the player moves the sliders.
            _hue = Mathf.Clamp(PlayerPrefs.GetInt(HueKey, 40), 0, TerminalPalette.HueSteps - 1);
            _strength = Mathf.Clamp(PlayerPrefs.GetInt(StrengthKey, TerminalPalette.StrengthSteps), 0, TerminalPalette.StrengthSteps);
        }

        /// <summary>After the choice or the custom colour changes.</summary>
        public event Action Changed;

        public int Index
        {
            get => _index;
            set
            {
                var index = Mathf.Clamp(value, 0, ChoiceCount - 1);
                if (index == _index) return;
                _index = index;
                PlayerPrefs.SetInt(Key, index);
                Changed?.Invoke();
            }
        }

        public bool IsCustom => _index == CustomIndex;

        /// <summary>Custom hue: 0 to <see cref="TerminalPalette.HueSteps"/> - 1.</summary>
        public int CustomHue
        {
            get => _hue;
            set
            {
                var hue = Mathf.Clamp(value, 0, TerminalPalette.HueSteps - 1);
                if (hue == _hue) return;
                _hue = hue;
                PlayerPrefs.SetInt(HueKey, hue);
                if (IsCustom) Changed?.Invoke();
            }
        }

        /// <summary>Custom strength: 0 (grey) to <see cref="TerminalPalette.StrengthSteps"/> (full colour).</summary>
        public int CustomStrength
        {
            get => _strength;
            set
            {
                var strength = Mathf.Clamp(value, 0, TerminalPalette.StrengthSteps);
                if (strength == _strength) return;
                _strength = strength;
                PlayerPrefs.SetInt(StrengthKey, strength);
                if (IsCustom) Changed?.Invoke();
            }
        }

        /// <summary>The custom colour as a choice (also when it is not the current one).</summary>
        public TerminalColour Custom =>
            new(CustomName, TerminalPalette.GridClass(_hue, _strength), TerminalPalette.Swatch(_hue, _strength));

        public TerminalColour Current => IsCustom ? Custom : Presets[_index];
    }
}
