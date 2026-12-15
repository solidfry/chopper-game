using System.IO;
using UnityEditor;
using UnityEngine;

namespace Chopper.Editor.Setup
{
    /// <summary>
    /// Takes one unused keyword out of Buto's light shader. <c>MAIN_LIGHT_CALCULATE_SHADOWS</c> is a name URP's
    /// Shadows.hlsl defines itself when shadow cascades are on, so Buto's own declaration gives the warning "macro
    /// redefinition" and doubles the variants. No code turns the keyword on, so the fog looks the same without it.
    /// The package is git-ignored: a fresh copy loses the patch, and Setup step 9 applies it again
    /// (as <see cref="ButoFogMapPatch"/>).
    /// </summary>
    internal static class ButoShadowKeywordPatch
    {
        private const string ShaderPath = "Packages/com.occasoftware.buto/Shaders/Resources/LightingSampler.compute";
        private const string KeywordLine = "#pragma multi_compile _ MAIN_LIGHT_CALCULATE_SHADOWS";
        private const string PatchedLine = "// CHOPPER: MAIN_LIGHT_CALCULATE_SHADOWS is not a keyword here; URP's Shadows.hlsl defines it.";

        /// <summary>True when there is nothing to do (patched, no Buto, or a Buto version without the line).</summary>
        public static bool IsClean => !File.Exists(ShaderPath) || !File.ReadAllText(ShaderPath).Contains(KeywordLine);

        public static void Apply()
        {
            if (IsClean) return;
            File.WriteAllText(ShaderPath, File.ReadAllText(ShaderPath).Replace(KeywordLine, PatchedLine));
            AssetDatabase.ImportAsset(ShaderPath);
            Debug.Log($"Setup: took the unused shadow keyword out of {ShaderPath}.");
        }
    }
}
