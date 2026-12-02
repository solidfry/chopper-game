using System.Collections.Generic;
using System.Globalization;
using System.Text;
using UnityEngine;

namespace Chopper.Presentation.Bridge
{
    /// <summary>The shades of one terminal colour (sRGB). Made by <see cref="TerminalPalette.Derive"/>.</summary>
    public readonly struct TerminalShades
    {
        /// <summary>Panel fills and button backs (the theme's dark pair).</summary>
        public readonly Color Dark;
        /// <summary>The accent: lines, borders, titles, glow.</summary>
        public readonly Color Mid;
        /// <summary>Body text.</summary>
        public readonly Color Light;
        /// <summary>The deepest background (behind the panels).</summary>
        public readonly Color Deep;
        /// <summary>Tint of the home screen's monochrome city picture.</summary>
        public readonly Color Screen;
        /// <summary>Tint of the frosted glass (the blurred city under home buttons and cards): a grey with a little accent.</summary>
        public readonly Color Glass;

        public TerminalShades(Color dark, Color mid, Color light, Color deep, Color screen, Color glass)
        {
            Dark = dark;
            Mid = mid;
            Light = light;
            Deep = deep;
            Screen = screen;
            Glass = glass;
        }
    }

    /// <summary>
    /// Makes the shades of a terminal colour from one picked colour, and writes <c>UI/Theme/TerminalColours.uss</c>.
    /// UI Toolkit cannot set a USS variable from code at run time, so every colour the player can pick is a class in that
    /// file: the presets (<see cref="TerminalColourOption.Presets"/>) and a grid of <see cref="HueSteps"/> hues by
    /// <see cref="StrengthSteps"/> strengths, plus grey. Change this file, then run Chopper → Tools → Write Terminal Colours
    /// (a test fails while the file is out of date).
    /// </summary>
    public static class TerminalPalette
    {
        /// <summary>Hue steps round the colour wheel (5 degrees each).</summary>
        public const int HueSteps = 72;

        /// <summary>Strength (saturation) steps above grey: 1 = pale, <see cref="StrengthSteps"/> = full colour. 0 = grey.</summary>
        public const int StrengthSteps = 3;

        /// <summary>
        /// Lowest relative luminance of the accent. A darker pick (deep blue, purple, red) is mixed towards white until it
        /// gets here, so lines and titles stay easy to read on the dark panels.
        /// </summary>
        public const float MinLuminance = 0.25f;

        public const string ClassPrefix = "terminal--";

        /// <summary>
        /// Console green as a class, for a part that must not follow the panel (a HUD group set to CONSOLE GREEN while the
        /// terminal is another colour). The panel itself uses the theme root for console green, no class.
        /// </summary>
        public const string GreenClass = ClassPrefix + "green";

        /// <summary>Alpha steps of the accent, as the theme names them (<c>--chopper-green-NN</c>).</summary>
        private static readonly (string name, float alpha)[] AccentAlphas =
        {
            ("02", 0.025f), ("04", 0.04f), ("08", 0.08f), ("10", 0.1f), ("faint", 0.12f), ("14", 0.14f), ("25", 0.25f),
            ("dim", 0.35f), ("40", 0.4f), ("45", 0.45f), ("50", 0.5f), ("55", 0.55f), ("90", 0.9f),
        };

        private static readonly (string name, float alpha)[] FillAlphas = { ("60", 0.6f), ("78", 0.78f), ("80", 0.8f), ("85", 0.85f) };
        private static readonly (string name, float alpha)[] DeepAlphas = { ("78", 0.78f), ("88", 0.88f), ("90", 0.9f), ("94", 0.94f) };

        /// <summary>
        /// The shades from one pick. The pick gives the hue and strength; its brightness is not used (a terminal accent
        /// glows at full brightness). Dark = the accent at about a tenth; light = the accent mixed 80 % towards white.
        /// </summary>
        public static TerminalShades Derive(Color pick)
        {
            Color.RGBToHSV(pick, out var hue, out var strength, out _);
            var full = Color.HSVToRGB(hue, strength, 1f);
            var mid = Lift(full);
            var dark = new Color(mid.r * 0.09f + 0.02f, mid.g * 0.09f + 0.02f, mid.b * 0.09f + 0.02f);
            var deep = new Color(mid.r * 0.025f + 0.008f, mid.g * 0.025f + 0.008f, mid.b * 0.025f + 0.008f);
            var light = Color.Lerp(mid, Color.white, 0.8f);
            var screen = Color.Lerp(mid, Color.white, 0.25f);
            var glass = Color.Lerp(new Color(0.5f, 0.5f, 0.5f), mid, 0.15f);
            return new TerminalShades(dark, mid, light, deep, screen, glass);
        }

        /// <summary>
        /// A tuned accent colour (material, effect) in another terminal colour: the hue of <see cref="TerminalShades.Mid"/>
        /// at the tuned brightness (its largest channel, so an HDR glow stays a glow). Alpha is kept.
        /// </summary>
        public static Color Recolour(Color tuned, TerminalShades shades)
        {
            var k = tuned.maxColorComponent;
            return new Color(shades.Mid.r * k, shades.Mid.g * k, shades.Mid.b * k, tuned.a);
        }

        /// <summary>The colour of one grid cell (full brightness). Strength 0 is white (grey class).</summary>
        public static Color Swatch(int hue, int strength)
        {
            strength = Mathf.Clamp(strength, 0, StrengthSteps);
            var h = ((hue % HueSteps) + HueSteps) % HueSteps;
            return Color.HSVToRGB(h / (float)HueSteps, strength / (float)StrengthSteps, 1f);
        }

        /// <summary>The class of one grid cell: <c>terminal--h205-s3</c> (hue in degrees, strength), or <c>terminal--grey</c>.</summary>
        public static string GridClass(int hue, int strength)
        {
            if (strength <= 0) return ClassPrefix + "grey";
            var h = ((hue % HueSteps) + HueSteps) % HueSteps;
            var degrees = h * 360 / HueSteps;
            return ClassPrefix + "h" + degrees.ToString("000", CultureInfo.InvariantCulture) + "-s" + Mathf.Min(strength, StrengthSteps);
        }

        /// <summary>Relative luminance (WCAG) of an sRGB colour.</summary>
        public static float Luminance(Color c) => 0.2126f * Linear(c.r) + 0.7152f * Linear(c.g) + 0.0722f * Linear(c.b);

        /// <summary>WCAG contrast ratio of two sRGB colours (1 to 21).</summary>
        public static float Contrast(Color a, Color b)
        {
            var la = Luminance(a);
            var lb = Luminance(b);
            return (Mathf.Max(la, lb) + 0.05f) / (Mathf.Min(la, lb) + 0.05f);
        }

        /// <summary>The whole of <c>TerminalColours.uss</c>: each preset with a class, then the grid.</summary>
        public static string Uss(IReadOnlyList<TerminalColour> presets)
        {
            var text = new StringBuilder();
            text.Append("/* Terminal colours: the player's pick for the UI accent (Options > Display > TERMINAL COLOUR).\n");
            text.Append("   MADE BY CODE: do not edit. Change TerminalPalette.cs or TerminalColourOption.Presets, then run\n");
            text.Append("   Chopper > Tools > Write Terminal Colours. Console green is the default (ChopperTheme.uss :root); each class\n");
            text.Append("   here goes on the panel root (TerminalColourBinding) and sets every accent token again from one pick: the\n");
            text.Append("   accent and its alpha steps, the dark pair and panel fills, the deep background and the text. The other\n");
            text.Append("   palette roles (cyan team A, yellow team B, red danger, pink boost, ally blue) do not change. */\n");
            foreach (var preset in presets)
                Block(text, preset.UssClass ?? GreenClass, preset.Name.ToLowerInvariant(), preset.Pick);
            text.Append("\n/* The CUSTOM picker: ").Append(HueSteps).Append(" hues by ").Append(StrengthSteps).Append(" strengths, and grey. */\n");
            Block(text, GridClass(0, 0), "grey", Swatch(0, 0));
            for (var hue = 0; hue < HueSteps; hue++)
                for (var strength = 1; strength <= StrengthSteps; strength++)
                    Block(text, GridClass(hue, strength), null, Swatch(hue, strength));
            return text.ToString();
        }

        private static void Block(StringBuilder text, string ussClass, string note, Color pick)
        {
            var s = Derive(pick);
            text.Append('\n');
            if (note != null) text.Append("/* ").Append(note).Append(" */\n");
            text.Append('.').Append(ussClass).Append(" {\n");
            Line(text, "--palette-console-green", Hex(s.Mid));
            Line(text, "--palette-console-green-dark", Hex(s.Dark));
            Line(text, "--chopper-green", Hex(s.Mid));
            Line(text, "--chopper-green-dark", Hex(s.Dark));
            foreach (var (name, alpha) in AccentAlphas) Line(text, "--chopper-green-" + name, Rgba(s.Mid, alpha));
            Line(text, "--chopper-panel", Rgba(s.Dark, 0.72f));
            Line(text, "--chopper-terminal", Rgba(s.Dark, 0.94f));
            foreach (var (name, alpha) in FillAlphas) Line(text, "--chopper-fill-" + name, Rgba(s.Dark, alpha));
            Line(text, "--chopper-deep", Hex(s.Deep));
            foreach (var (name, alpha) in DeepAlphas) Line(text, "--chopper-deep-" + name, Rgba(s.Deep, alpha));
            Line(text, "--chopper-text", Hex(s.Light));
            Line(text, "--chopper-glass", Hex(s.Glass));
            Line(text, "--unity-selection-color", Rgba(s.Mid, 0.35f));
            text.Append("}\n");
        }

        private static void Line(StringBuilder text, string token, string value) =>
            text.Append("  ").Append(token).Append(": ").Append(value).Append(";\n");

        private static string Hex(Color c) => "#" + Byte(c.r).ToString("x2") + Byte(c.g).ToString("x2") + Byte(c.b).ToString("x2");

        private static string Rgba(Color c, float alpha) =>
            "rgba(" + Byte(c.r) + ", " + Byte(c.g) + ", " + Byte(c.b) + ", " + alpha.ToString("0.###", CultureInfo.InvariantCulture) + ")";

        private static int Byte(float channel) => Mathf.Clamp(Mathf.RoundToInt(channel * 255f), 0, 255);

        /// <summary>Mixes towards white just enough to reach <see cref="MinLuminance"/> (a bright pick stays as it is).</summary>
        private static Color Lift(Color full)
        {
            if (Luminance(full) >= MinLuminance) return full;
            float low = 0f, high = 1f;
            for (var i = 0; i < 20; i++)
            {
                var t = (low + high) * 0.5f;
                if (Luminance(Color.Lerp(full, Color.white, t)) >= MinLuminance) high = t;
                else low = t;
            }
            return Color.Lerp(full, Color.white, high);
        }

        private static float Linear(float channel) =>
            channel <= 0.04045f ? channel / 12.92f : Mathf.Pow((channel + 0.055f) / 1.055f, 2.4f);
    }
}
