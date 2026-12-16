using System.Collections.Generic;
using UnityEngine.UIElements;

namespace Chopper.UI
{
    /// <summary>The theme's symbol pictures (ChopperTheme.uss, classes "ui-icon--...") picked by a name in the data.</summary>
    public static class UiIcon
    {
        private const string SymbolClass = "ui-icon--";

        /// <summary>
        /// Shows the symbol of a name: ("ability-", "NANITE CLOUD") = class "ui-icon--ability-nanite-cloud". It replaces
        /// the symbol the element had. An empty name shows none.
        /// </summary>
        public static void Show(VisualElement element, string prefix, string name)
        {
            if (element == null) return;
            var wanted = string.IsNullOrEmpty(name) ? null : SymbolClass + prefix + name.Trim().ToLowerInvariant().Replace(' ', '-');
            if (wanted != null && element.ClassListContains(wanted)) return;
            foreach (var old in new List<string>(element.GetClasses()))
                if (old.StartsWith(SymbolClass)) element.RemoveFromClassList(old);
            if (wanted != null) element.AddToClassList(wanted);
        }
    }
}
