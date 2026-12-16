using System;
using System.Collections.Generic;
using UnityEngine.InputSystem;

namespace Chopper.Presentation.Hud
{
    /// <summary>The button names and pictures of one kind of pad.</summary>
    public enum PadFamily
    {
        /// <summary>Also any pad we do not know: most PC pads copy it.</summary>
        Xbox,
        PlayStation,
        Nintendo,
    }

    /// <summary>
    /// Pictures of pad buttons and mouse keys, as characters of our own font (Assets/Fonts/ChopperKeys, a fallback font of
    /// the panel's text settings). So a picture goes in any text and takes its colour. The code points follow the font.
    /// </summary>
    public static class KeyIcons
    {
        private const char First = '\uE000';
        private const char Last = '\uE02E';

        /// <summary>Control path without the device: the picture on each family (Xbox, PlayStation, Nintendo).</summary>
        private static readonly Dictionary<string, string> Pad = new(StringComparer.OrdinalIgnoreCase)
        {
            // By place, not by letter: the lower button is A, cross, B.
            ["buttonSouth"] = "\uE000\uE014\uE003",
            ["buttonEast"] = "\uE002\uE015\uE001",
            ["buttonWest"] = "\uE004\uE016\uE007",
            ["buttonNorth"] = "\uE006\uE017\uE005",
            ["leftShoulder"] = "\uE008\uE00C\uE010",
            ["rightShoulder"] = "\uE009\uE00D\uE012",
            ["leftTrigger"] = "\uE00A\uE00E\uE011",
            ["rightTrigger"] = "\uE00B\uE00F\uE013",
            ["start"] = "\uE018\uE01A\uE01C",
            ["select"] = "\uE019\uE01B\uE01D",
            ["dpad/up"] = "\uE01E\uE01E\uE01E",
            ["dpad/right"] = "\uE01F\uE01F\uE01F",
            ["dpad/down"] = "\uE020\uE020\uE020",
            ["dpad/left"] = "\uE021\uE021\uE021",
            ["dpad"] = "\uE022\uE022\uE022",
            ["leftStick"] = "\uE023\uE023\uE023",
            ["leftStickPress"] = "\uE024\uE025\uE024",
            ["rightStick"] = "\uE026\uE026\uE026",
            ["rightStickPress"] = "\uE027\uE028\uE027",
        };

        private static readonly Dictionary<string, string> Mouse = new(StringComparer.OrdinalIgnoreCase)
        {
            ["<Mouse>/leftButton"] = "\uE029",
            ["<Mouse>/rightButton"] = "\uE02A",
            ["<Mouse>/middleButton"] = "\uE02B",
            ["<Mouse>/scroll/up"] = "\uE02C",
            ["<Mouse>/scroll/down"] = "\uE02D",
            ["<Mouse>/delta"] = "\uE02E",
        };

        public static bool IsIcon(char letter) => letter >= First && letter <= Last;

        /// <summary>The picture of a pad control such as "&lt;Gamepad&gt;/buttonWest"; "" without one.</summary>
        public static string ForPad(string path, PadFamily family)
        {
            var slash = path?.IndexOf('/') ?? -1;
            return slash >= 0 && Pad.TryGetValue(path.Substring(slash + 1), out var icons) ? icons[(int)family].ToString() : "";
        }

        /// <summary>The picture of a mouse control such as "&lt;Mouse&gt;/leftButton"; "" without one.</summary>
        public static string ForMouse(string path) => path != null && Mouse.TryGetValue(path, out var icon) ? icon : "";

        public static PadFamily FamilyOf(Gamepad pad)
        {
            if (pad == null) return PadFamily.Xbox;
            if (InputSystem.IsFirstLayoutBasedOnSecond(pad.layout, "DualShockGamepad")) return PadFamily.PlayStation;
            // The layout exists only on platforms that support the pad.
            return pad.layout.StartsWith("Switch", StringComparison.OrdinalIgnoreCase) ? PadFamily.Nintendo : PadFamily.Xbox;
        }
    }
}
