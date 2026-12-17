using Chopper.Presentation.Hud;
using UnityEngine;
using UnityEngine.UIElements;

namespace Chopper.UI.Hud
{
    /// <summary>
    /// The picture in the middle of a kill feed row: how the kill was made, read at a glance before the weapon's name.
    /// Drawn with the painter (no textures), in the element's text colour (<c>color</c>), so the row's look stays in USS.
    /// It points from the killer to the victim.
    /// </summary>
    public sealed class KillIcon : VisualElement
    {
        private KillFeedIcon _icon;

        public KillIcon()
        {
            pickingMode = PickingMode.Ignore;
            generateVisualContent += Draw;
        }

        public KillFeedIcon Icon
        {
            set
            {
                if (_icon == value) return;
                _icon = value;
                MarkDirtyRepaint();
            }
        }

        private void Draw(MeshGenerationContext context)
        {
            var rect = contentRect;
            if (rect.width <= 0f || rect.height <= 0f) return;
            var painter = context.painter2D;
            var colour = resolvedStyle.color;
            painter.fillColor = colour;
            painter.strokeColor = colour;
            painter.lineJoin = LineJoin.Miter;
            painter.lineCap = LineCap.Butt;

            // Every picture is drawn on a 24 x 16 grid.
            var scale = Mathf.Min(rect.width / 24f, rect.height / 16f);
            var offset = rect.center - new Vector2(12f, 8f) * scale;
            switch (_icon)
            {
                case KillFeedIcon.Gun:
                    // Two rounds in flight. Three ran together at this size under the HUD's glow.
                    Round(painter, offset, scale, 10f, 3.5f);
                    Round(painter, offset, scale, 6f, 12.5f);
                    break;
                case KillFeedIcon.Blast:
                    // A missile with fins and two lines of smoke.
                    Shape(painter, offset, scale, 6f, 6f, 18f, 6f, 23f, 8f, 18f, 10f, 6f, 10f);
                    Shape(painter, offset, scale, 6f, 6f, 10f, 6f, 6f, 1.5f, 3.5f, 1.5f);
                    Shape(painter, offset, scale, 6f, 10f, 10f, 10f, 6f, 14.5f, 3.5f, 14.5f);
                    Shape(painter, offset, scale, 0f, 7.2f, 4f, 7.2f, 4f, 8.8f, 0f, 8.8f);
                    break;
                case KillFeedIcon.Burn:
                    // A flame with a hollow core.
                    Shape(painter, offset, scale, 12f, 0f, 17f, 6f, 18f, 10.5f, 15f, 15f, 13.5f, 11.5f, 12f, 9f, 10.5f, 11.5f, 9f, 15f, 6f, 10.5f,
                        7.5f, 6.5f, 10f, 7f);
                    break;
                case KillFeedIcon.Crash:
                    // Down on the ground: an arrow and the line it hits.
                    Shape(painter, offset, scale, 10f, 0f, 14f, 0f, 14f, 6f, 18.5f, 6f, 12f, 12f, 5.5f, 6f, 10f, 6f);
                    Shape(painter, offset, scale, 3f, 13.5f, 21f, 13.5f, 21f, 15.5f, 3f, 15.5f);
                    break;
                case KillFeedIcon.Building:
                    // A block that leans over, the ground, and a piece that fell off.
                    Shape(painter, offset, scale, 5f, 12.5f, 9f, 0.5f, 16.5f, 3f, 13f, 12.5f);
                    Shape(painter, offset, scale, 1f, 14f, 23f, 14f, 23f, 15.6f, 1f, 15.6f);
                    Shape(painter, offset, scale, 16.5f, 12.5f, 18f, 8.5f, 21.5f, 9.5f, 21f, 12.5f);
                    break;
                case KillFeedIcon.Bounds:
                    // Out through the edge of the arena.
                    Shape(painter, offset, scale, 2f, 0f, 4.2f, 0f, 4.2f, 4f, 2f, 4f);
                    Shape(painter, offset, scale, 2f, 12f, 4.2f, 12f, 4.2f, 16f, 2f, 16f);
                    Shape(painter, offset, scale, 1f, 6.8f, 15f, 6.8f, 15f, 2.5f, 22f, 8f, 15f, 13.5f, 15f, 9.2f, 1f, 9.2f);
                    break;
            }
        }

        /// <summary>One bullet, nose to the right, with its trail.</summary>
        private static void Round(Painter2D painter, Vector2 offset, float scale, float x, float y)
        {
            Shape(painter, offset, scale, x, y - 2.4f, x + 9f, y - 2.4f, x + 14f, y, x + 9f, y + 2.4f, x, y + 2.4f);
            Shape(painter, offset, scale, x - 6f, y - 0.9f, x - 2f, y - 0.9f, x - 2f, y + 0.9f, x - 6f, y + 0.9f);
        }

        private static void Shape(Painter2D painter, Vector2 offset, float scale, params float[] points)
        {
            painter.BeginPath();
            for (var i = 0; i < points.Length; i += 2)
            {
                var at = offset + new Vector2(points[i], points[i + 1]) * scale;
                if (i == 0) painter.MoveTo(at);
                else painter.LineTo(at);
            }
            painter.ClosePath();
            painter.Fill();
        }
    }
}
