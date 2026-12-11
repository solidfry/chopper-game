using System.Linq;
using UnityEditor;
using UnityEngine.TextCore.Text;

namespace Chopper.Editor.Setup
{
    /// <summary>
    /// Keeps run-time glyphs out of the font asset files. The fonts in <see cref="FontAssets"/> are dynamic: text drawn in
    /// play fills their atlases, and the next project save wrote that to disk (a git change after each run). The files in
    /// git hold the empty state, the same as a build writes (Clear Dynamic Data On Build). A font asset with glyphs
    /// is left out of the save; an empty one is saved. To save a font setting by hand, first use Reset on the asset.
    /// </summary>
    internal sealed class FontAtlasSaveGuard : AssetModificationProcessor
    {
        private static string[] OnWillSaveAssets(string[] paths) =>
            paths.Any(FontAssets.IsCentredFont) ? paths.Where(path => !HasRuntimeGlyphs(path)).ToArray() : paths;

        private static bool HasRuntimeGlyphs(string path)
        {
            if (!FontAssets.IsCentredFont(path)) return false;
            var asset = AssetDatabase.LoadAssetAtPath<FontAsset>(path);
            if (asset == null) return false;
            using var data = new SerializedObject(asset);
            return data.FindProperty("m_GlyphTable") is { arraySize: > 0 };
        }
    }
}
