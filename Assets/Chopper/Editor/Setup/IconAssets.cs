using System.Collections.Generic;
using System.Text;
using Chopper.Simulation.Loadout;
using UnityEditor;
using UnityEngine;

namespace Chopper.Editor.Setup
{
    /// <summary>
    /// UI icons: white 128 px pictures that the UI tints. A module finds its picture by its display name
    /// ("Light Armour" = light_armour.png); a part chain tier uses the picture of its first tier.
    /// </summary>
    public static class IconAssets
    {
        private const string ModuleFolder = "Assets/Chopper/UI/Icons/Modules";
        private const string SymbolFolder = "Assets/Chopper/UI/Icons/Symbols";

        /// <summary>Modules whose picture has a shorter name than the module.</summary>
        private static readonly Dictionary<string, string> ShortNames = new()
        {
            ["20mm_autocannon"] = "autocannon",
            ["30mm_chain_gun"] = "chain_gun",
            ["gau_19_heavy_mg"] = "heavy_mg",
            ["m134_minigun"] = "minigun",
            ["air_mines"] = "air_mine",
            ["homing_missiles"] = "homing_missile",
        };

        /// <summary>Sets the import settings of all icons, and the icon of each module that has none.</summary>
        public static void Ensure(LoadoutCatalog catalog)
        {
            foreach (var guid in AssetDatabase.FindAssets("t:Texture2D", new[] { SymbolFolder }))
                ChassisLines.UiTexture(AssetDatabase.GUIDToAssetPath(guid));
            if (catalog == null) return;
            foreach (var module in catalog.Modules)
            {
                if (module == null || module.Icon != null) continue;
                var first = module;
                while (first.Parent != null) first = first.Parent;
                var key = Key(first.DisplayName);
                var icon = ChassisLines.UiTexture($"{ModuleFolder}/{(ShortNames.TryGetValue(key, out var name) ? name : key)}.png");
                if (icon == null)
                {
                    Debug.LogWarning($"Setup: no icon for module {module.DisplayName} in {ModuleFolder}.");
                    continue;
                }
                module.SetIcon(icon);
                EditorUtility.SetDirty(module);
            }
            AssetDatabase.SaveAssets();
        }

        /// <summary>"GAU-19 Heavy MG" = "gau_19_heavy_mg".</summary>
        private static string Key(string displayName)
        {
            var key = new StringBuilder();
            foreach (var letter in displayName.ToLowerInvariant())
            {
                if (char.IsLetterOrDigit(letter)) key.Append(letter);
                else if (key.Length > 0 && key[key.Length - 1] != '_') key.Append('_');
            }
            return key.ToString().TrimEnd('_');
        }
    }
}
