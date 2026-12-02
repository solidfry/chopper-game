using System.IO;
using Chopper.Presentation.Bridge;
using UnityEditor;
using UnityEngine;

namespace Chopper.Editor.Tools
{
    /// <summary>
    /// Writes <c>UI/Theme/TerminalColours.uss</c> from <see cref="TerminalPalette"/> and
    /// <see cref="TerminalColourOption.Presets"/>. Run it after a change to either (a test fails while the file is out of date).
    /// </summary>
    public static class TerminalColoursWriter
    {
        public const string Path = "Assets/Chopper/UI/Theme/TerminalColours.uss";

        [MenuItem("Chopper/Tools/Write Terminal Colours")]
        public static void Write()
        {
            File.WriteAllText(Path, TerminalPalette.Uss(TerminalColourOption.Presets));
            AssetDatabase.ImportAsset(Path);
            Debug.Log($"Wrote {Path}: {TerminalColourOption.Presets.Count - 1} presets and the custom grid " +
                      $"({TerminalPalette.HueSteps} hues x {TerminalPalette.StrengthSteps} strengths, and grey).");
        }
    }
}
