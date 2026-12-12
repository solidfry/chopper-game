using UnityEngine;
using UnityEngine.UIElements;

namespace Chopper.UI.Hud
{
    /// <summary>
    /// The missile lock brackets, drawn with the vector API (owner, 3 Dec: the lock box "changing height and width" was
    /// jittery). The element keeps one fixed size; only the drawn square changes (<see cref="size"/>), so a shrinking
    /// lock needs no layout pass and is not snapped to whole pixels. Colour, line width and the "too low" cross come from
    /// USS (<c>--lock-colour</c>, <c>--lock-width</c>, <c>--lock-cross</c>), so states stay plain USS classes.
    /// </summary>
    [UxmlElement]
    public partial class LockBox : VisualElement
    {
        private static readonly CustomStyleProperty<Color> ColourProperty = new("--lock-colour");
        private static readonly CustomStyleProperty<float> WidthProperty = new("--lock-width");
        private static readonly CustomStyleProperty<float> CrossProperty = new("--lock-cross");

        /// <summary>How far the cross reaches past the square, as a share of its side.</summary>
        private const float CrossReach = 0.1f;

        private float _size = 140f;
        private Color _colour = new(1f, 0.84f, 0f);
        private float _width = 2f;
        private bool _cross;

        /// <summary>Side of the drawn square, in panel points (it may be bigger than the element: it is not clipped).</summary>
        [UxmlAttribute]
        public float size
        {
            get => _size;
            set
            {
                value = Mathf.Max(0f, value);
                if (Mathf.Approximately(_size, value)) return;
                _size = value;
                PlaceChildren();
                MarkDirtyRepaint();
            }
        }

        /// <summary>Space between the square and the children (the LOCK label), which ride just under it.</summary>
        [UxmlAttribute] public float childGap { get; set; } = 6f;

        /// <summary>Children stay at least this far under the centre: clear of the contact marker's range number, which a
        /// small square (too low) does not cover.</summary>
        [UxmlAttribute] public float childMinOffset { get; set; } = 34f;

        public LockBox()
        {
            pickingMode = PickingMode.Ignore;
            generateVisualContent += Draw;
            RegisterCallback<CustomStyleResolvedEvent>(OnStyleResolved);
            RegisterCallback<AttachToPanelEvent>(_ => PlaceChildren());
        }

        /// <summary>Children sit at the centre in USS (<c>top: 50%</c>); this moves them under the square, without layout.</summary>
        private void PlaceChildren()
        {
            var below = Mathf.Max(_size * 0.5f + childGap, childMinOffset);
            foreach (var child in Children()) child.style.translate = new Translate(0f, below);
        }

        private void OnStyleResolved(CustomStyleResolvedEvent evt)
        {
            if (evt.customStyle.TryGetValue(ColourProperty, out var colour)) _colour = colour;
            if (evt.customStyle.TryGetValue(WidthProperty, out var width)) _width = width;
            _cross = evt.customStyle.TryGetValue(CrossProperty, out var cross) && cross > 0.5f;
            MarkDirtyRepaint();
        }

        private void Draw(MeshGenerationContext context)
        {
            if (_size <= 0f || _width <= 0f) return;
            var centre = contentRect.center;
            var half = _size * 0.5f;
            var painter = context.painter2D;
            painter.strokeColor = _colour;
            painter.lineWidth = _width;
            painter.lineJoin = LineJoin.Miter;

            // The stroke sits inside the square's edge, as a USS border did.
            var inner = half - _width * 0.5f;
            painter.BeginPath();
            painter.MoveTo(centre + new Vector2(-inner, -inner));
            painter.LineTo(centre + new Vector2(inner, -inner));
            painter.LineTo(centre + new Vector2(inner, inner));
            painter.LineTo(centre + new Vector2(-inner, inner));
            painter.ClosePath();
            painter.Stroke();

            if (!_cross) return;
            var reach = half * (1f + 2f * CrossReach) * 0.7071f;
            painter.lineWidth = _width + 1f;
            painter.BeginPath();
            painter.MoveTo(centre + new Vector2(-reach, -reach));
            painter.LineTo(centre + new Vector2(reach, reach));
            painter.MoveTo(centre + new Vector2(reach, -reach));
            painter.LineTo(centre + new Vector2(-reach, reach));
            painter.Stroke();
        }
    }
}
