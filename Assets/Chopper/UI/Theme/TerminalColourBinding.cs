using System;
using System.Collections.Generic;
using Chopper.Presentation.Bridge;
using UnityEngine.UIElements;

namespace Chopper.UI
{
    /// <summary>
    /// Keeps the player's terminal colour class (<c>TerminalColours.uss</c>) on the panel root of a tree: when the tree
    /// joins a panel and when the option changes. The class is on the panel root, so every document of that panel and
    /// its pop-ups (dropdown lists open at the panel root) take it. Make one each time the tree is built, as
    /// <see cref="InputPromptLabels"/>.
    /// </summary>
    public sealed class TerminalColourBinding
    {
        private readonly VisualElement _element;
        private readonly TerminalColourOption _option;

        public TerminalColourBinding(VisualElement element, TerminalColourOption option)
        {
            _element = element;
            _option = option;
            if (_element == null || _option == null) return;
            _option.Changed += Apply;
            _element.RegisterCallback<AttachToPanelEvent>(OnAttach);
            Apply();
        }

        public void Dispose()
        {
            if (_element == null || _option == null) return;
            _option.Changed -= Apply;
            _element.UnregisterCallback<AttachToPanelEvent>(OnAttach);
        }

        /// <summary>Sets the colour's class on the panel root of <paramref name="element"/> (and clears any other terminal class).</summary>
        public static void Apply(VisualElement element, TerminalColour colour) => SetClass(element?.panel?.visualTree, colour.UssClass);

        /// <summary>
        /// Puts one terminal class on <paramref name="target"/> and clears any other (null = none: it takes its parent's
        /// colour). The class sets every accent token for the element and its children (a HUD group, a panel root).
        /// </summary>
        public static void SetClass(VisualElement target, string ussClass)
        {
            if (target == null) return;
            List<string> old = null;
            foreach (var each in target.GetClasses())
                if (each.StartsWith(TerminalPalette.ClassPrefix, StringComparison.Ordinal) && each != ussClass)
                    (old ??= new List<string>()).Add(each);
            if (old != null)
                foreach (var each in old) target.RemoveFromClassList(each);
            if (ussClass != null) target.AddToClassList(ussClass);
        }

        private void OnAttach(AttachToPanelEvent _) => Apply();

        private void Apply() => Apply(_element, _option.Current);
    }
}
