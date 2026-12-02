using System.Collections.Generic;
using System.IO;
using System.Text.RegularExpressions;
using Chopper.Presentation.Bridge;
using Chopper.Presentation.Hud;
using NUnit.Framework;
using UnityEngine;

namespace Chopper.Tests
{
    /// <summary>
    /// The terminal colours: the generated stylesheet (TerminalColours.uss) against the theme (ChopperTheme.uss) and the
    /// option's choices, and the shades <see cref="TerminalPalette.Derive"/> makes (readable on the dark panels).
    /// </summary>
    public sealed class TerminalColourTests
    {
        private const string ThemePath = "Assets/Chopper/UI/Theme/ChopperTheme.uss";
        private const string ColoursPath = "Assets/Chopper/UI/Theme/TerminalColours.uss";
        private static readonly Regex Token = new(@"(--(?:chopper-(?:green[\w-]*|fill-\d+|deep[\w-]*|panel|terminal|text|glass)|palette-console-green(?:-dark)?))\s*:");
        private static readonly Regex ClassBlock = new(@"\n\.(terminal--[\w-]+) \{([^}]*)\}");

        [Test]
        public void TheStylesheetIsUpToDate()
        {
            var file = File.ReadAllText(ColoursPath).Replace("\r\n", "\n");
            Assert.That(file, Is.EqualTo(TerminalPalette.Uss(TerminalColourOption.Presets)),
                "TerminalColours.uss is out of date: run Chopper > Tools > Write Terminal Colours.");
        }

        [Test]
        public void EveryChoiceHasAClass_AndTheDefaultHasNone()
        {
            var classes = Classes();
            Assert.That(TerminalColourOption.Presets[0].UssClass, Is.Null, "index 0 is the theme default");
            for (var i = 1; i < TerminalColourOption.Presets.Count; i++)
                Assert.That(classes, Does.ContainKey(TerminalColourOption.Presets[i].UssClass), TerminalColourOption.Presets[i].Name);
            for (var hue = 0; hue < TerminalPalette.HueSteps; hue++)
                for (var strength = 0; strength <= TerminalPalette.StrengthSteps; strength++)
                    Assert.That(classes, Does.ContainKey(TerminalPalette.GridClass(hue, strength)), $"hue {hue}, strength {strength}");
            Assert.That(TerminalColourOption.ChoiceName(TerminalColourOption.CustomIndex), Is.EqualTo(TerminalColourOption.CustomName));
            Assert.That(classes, Does.ContainKey(TerminalPalette.GreenClass), "console green for a HUD group");
        }

        /// <summary>A HUD group offers TERMINAL (follow the panel), every preset, then CUSTOM.</summary>
        [Test]
        public void HudGroupChoices_FollowTheTerminal_ThenPresets_ThenCustom()
        {
            Assert.That(HudGroupColour.ChoiceCount, Is.EqualTo(TerminalColourOption.Presets.Count + 2));
            Assert.That(HudGroupColour.ChoiceName(0), Is.EqualTo(HudGroupColour.TerminalName));
            for (var i = 0; i < TerminalColourOption.Presets.Count; i++)
                Assert.That(HudGroupColour.ChoiceName(i + 1), Is.EqualTo(TerminalColourOption.Presets[i].Name));
            Assert.That(HudGroupColour.ChoiceName(HudGroupColour.CustomIndex), Is.EqualTo(TerminalColourOption.CustomName));
        }

        [Test]
        public void EveryClassSetsEveryAccentToken()
        {
            var theme = File.ReadAllText(ThemePath);
            var rootBlock = theme.Substring(theme.IndexOf(":root {"));
            rootBlock = rootBlock.Substring(0, rootBlock.IndexOf("\n}"));
            var wanted = new HashSet<string>();
            foreach (Match match in Token.Matches(rootBlock)) wanted.Add(match.Groups[1].Value);
            Assert.That(wanted, Does.Contain("--chopper-green-50").And.Contain("--chopper-deep").And.Contain("--chopper-text"));

            foreach (var pair in Classes())
            {
                var set = new HashSet<string>();
                foreach (Match match in Token.Matches(pair.Value)) set.Add(match.Groups[1].Value);
                var missing = new List<string>(wanted);
                missing.RemoveAll(set.Contains);
                Assert.That(missing, Is.Empty, pair.Key + " does not set these tokens");
            }
        }

        /// <summary>Every pick, also deep blue and red: lines and text stay readable on the deep background (WCAG ratios).</summary>
        [Test]
        public void EveryPickStaysReadable()
        {
            for (var hue = 0; hue < TerminalPalette.HueSteps; hue++)
                for (var strength = 0; strength <= TerminalPalette.StrengthSteps; strength++)
                {
                    var shades = TerminalPalette.Derive(TerminalPalette.Swatch(hue, strength));
                    var name = TerminalPalette.GridClass(hue, strength);
                    Assert.That(TerminalPalette.Luminance(shades.Mid), Is.GreaterThanOrEqualTo(TerminalPalette.MinLuminance - 0.001f), name);
                    Assert.That(TerminalPalette.Contrast(shades.Mid, shades.Deep), Is.GreaterThanOrEqualTo(4.5f), name + " mid on deep");
                    Assert.That(TerminalPalette.Contrast(shades.Light, shades.Deep), Is.GreaterThanOrEqualTo(7f), name + " light on deep");
                    Assert.That(TerminalPalette.Contrast(shades.Light, shades.Dark), Is.GreaterThanOrEqualTo(7f), name + " light on dark");
                }
        }

        [Test]
        public void ABrightPickKeepsItsColour_ADarkOneIsLifted()
        {
            var amber = TerminalPalette.Derive(new Color(1f, 0.69f, 0f)).Mid;
            Assert.That(amber.r, Is.EqualTo(1f).Within(0.01f));
            Assert.That(amber.g, Is.EqualTo(0.69f).Within(0.01f));
            Assert.That(amber.b, Is.EqualTo(0f).Within(0.01f));

            var blue = TerminalPalette.Derive(Color.blue).Mid;
            Assert.That(blue.b, Is.EqualTo(1f).Within(0.01f));
            Assert.That(blue.r, Is.GreaterThan(0.3f), "mixed towards white to be readable");
            Assert.That(blue.r, Is.LessThan(blue.b));
        }

        private static Dictionary<string, string> Classes()
        {
            var uss = File.ReadAllText(ColoursPath).Replace("\r\n", "\n");
            var classes = new Dictionary<string, string>();
            foreach (Match match in ClassBlock.Matches(uss)) classes[match.Groups[1].Value] = match.Groups[2].Value;
            return classes;
        }
    }
}
