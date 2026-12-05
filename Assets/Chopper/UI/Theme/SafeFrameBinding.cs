using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Chopper.UI
{
    /// <summary>
    /// Keeps screen content inside a centred 16:9 frame (owner, 5 Dec: on very wide monitors the UI must not spread to
    /// the edges). Elements with the class <see cref="ClassName"/> get extra left and right margins of
    /// (screen width - height x 16/9) / 2; backgrounds without the class (shade, grid, city) still fill the screen. On a
    /// 16:9 or narrower screen the margins are the elements' own. Works for absolute layers (left/right 0) and flex
    /// children alike. Make one each time a screen's tree is built, as <see cref="TerminalColourBinding"/>.
    /// </summary>
    public sealed class SafeFrameBinding
    {
        public const string ClassName = "chopper-safe-frame";
        /// <summary>Widest content shape: 16:9.</summary>
        public const float MaxAspect = 16f / 9f;

        private readonly VisualElement _root;
        /// <summary>Each element's own margins (from its style sheet), read once before this adds to them.</summary>
        private readonly Dictionary<VisualElement, Vector2> _ownMargins = new();
        private float _inset = -1f;

        /// <param name="root">The screen's full-screen root.</param>
        public SafeFrameBinding(VisualElement root)
        {
            _root = root;
            if (_root == null) return;
            _root.RegisterCallback<GeometryChangedEvent>(OnGeometryChanged);
            Apply();
        }

        public void Dispose()
        {
            if (_root == null) return;
            _root.UnregisterCallback<GeometryChangedEvent>(OnGeometryChanged);
            _ownMargins.Clear();
        }

        /// <summary>The side margin a screen of this size needs (0 at 16:9 or narrower).</summary>
        public static float InsetFor(float width, float height) =>
            width > 0f && height > 0f ? Mathf.Max(0f, (width - height * MaxAspect) * 0.5f) : 0f;

        private void OnGeometryChanged(GeometryChangedEvent _) => Apply();

        private void Apply()
        {
            var size = _root.panel?.visualTree?.layout ?? _root.layout;
            if (float.IsNaN(size.width) || float.IsNaN(size.height)) return;
            var inset = Mathf.Round(InsetFor(size.width, size.height));
            if (Mathf.Approximately(inset, _inset)) return;
            _inset = inset;
            _root.Query(className: ClassName).ForEach(Frame);
            if (_root.ClassListContains(ClassName)) Frame(_root);
        }

        private void Frame(VisualElement element)
        {
            if (!_ownMargins.TryGetValue(element, out var own))
            {
                // Before the first change: the style sheet's margins (NaN = auto, taken as 0).
                var left = element.resolvedStyle.marginLeft;
                var right = element.resolvedStyle.marginRight;
                own = new Vector2(float.IsNaN(left) ? 0f : left, float.IsNaN(right) ? 0f : right);
                _ownMargins[element] = own;
            }
            element.style.marginLeft = own.x + _inset;
            element.style.marginRight = own.y + _inset;
        }
    }
}
