using Chopper.Presentation.Bridge;
using UnityEngine;
using UnityEngine.UIElements;

namespace Chopper.UI
{
    /// <summary>
    /// Keeps a <c>chopper-screen-grid</c> element at the player's <see cref="ScreenGridOption"/>: cell size, gap and
    /// strength, as inline styles over the theme's 3 px <c>LcdCell.png</c>. The cell texture is made here (same shape as
    /// <c>LcdCell.png</c>: white with a round, soft-edged hole), so the gap can change. Make one each time the tree is
    /// built, as <see cref="TerminalColourBinding"/>.
    /// </summary>
    public sealed class ScreenGridBinding
    {
        /// <summary>Cell texture size, as <c>LcdCell.png</c>.</summary>
        private const int CellPixels = 32;

        /// <summary>Soft edge of the hole in texture pixels, as <c>LcdCell.png</c>.</summary>
        private const float EdgePixels = 2f;

        private readonly VisualElement _grid;
        private readonly ScreenGridOption _option;
        private Texture2D _cell;
        private float _cellGap = -1f;

        public ScreenGridBinding(VisualElement grid, ScreenGridOption option)
        {
            _grid = grid;
            _option = option;
            if (_grid == null || _option == null) return;
            _option.Changed += Apply;
            Apply();
        }

        public void Dispose()
        {
            if (_grid == null || _option == null) return;
            _option.Changed -= Apply;
            if (_cell != null) Object.Destroy(_cell);
            _cell = null;
        }

        /// <summary>
        /// One cell: white (the gap, tinted by USS) with a round transparent hole (the dot shows the picture through).
        /// The hole's radius is half the cell less half the gap.
        /// </summary>
        public static void Draw(Texture2D cell, float gap)
        {
            var size = cell.width;
            var centre = size * 0.5f;
            var radius = size * 0.5f * (1f - Mathf.Clamp01(gap));
            var edge = EdgePixels * size / CellPixels;
            var pixels = new Color32[size * size];
            for (var y = 0; y < size; y++)
                for (var x = 0; x < size; x++)
                {
                    var dx = x + 0.5f - centre;
                    var dy = y + 0.5f - centre;
                    var distance = Mathf.Sqrt(dx * dx + dy * dy);
                    var alpha = Mathf.Clamp01((distance - (radius - edge * 0.5f)) / edge);
                    pixels[y * size + x] = new Color32(255, 255, 255, (byte)Mathf.RoundToInt(alpha * 255f));
                }
            cell.SetPixels32(pixels);
            cell.Apply(true);
        }

        private void Apply()
        {
            var size = new Length(_option.Size, LengthUnit.Pixel);
            _grid.style.backgroundSize = new BackgroundSize(size, size);
            _grid.style.opacity = _option.Strength;
            _grid.visible = _option.Strength > 0.001f;

            if (Mathf.Approximately(_cellGap, _option.Gap)) return;
            _cellGap = _option.Gap;
            if (_cell == null)
                _cell = new Texture2D(CellPixels, CellPixels, TextureFormat.RGBA32, true)
                {
                    name = "Screen grid cell", filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Repeat,
                    hideFlags = HideFlags.DontSave,
                };
            Draw(_cell, _cellGap);
            _grid.style.backgroundImage = Background.FromTexture2D(_cell);
        }
    }
}
