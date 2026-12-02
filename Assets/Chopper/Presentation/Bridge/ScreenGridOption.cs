using System;
using UnityEngine;

namespace Chopper.Presentation.Bridge
{
    /// <summary>
    /// The LED dot grid over the home screen's live city picture and the loading screen (<c>chopper-screen-grid</c>): cell
    /// size, gap and strength, set in Options > Display (owner, 2 Dec 2026: "a way to change the pixel grid overlay").
    /// Saved in PlayerPrefs, as <see cref="InputOptions"/>. The defaults are the theme's (3 px, 6 % gap, full strength).
    /// </summary>
    public sealed class ScreenGridOption
    {
        private const string SizeKey = "Chopper.Ui.ScreenGridSize";
        private const string StrengthKey = "Chopper.Ui.ScreenGridStrength";
        private const string GapKey = "Chopper.Ui.ScreenGridGap";

        public const int MinSize = 2;
        public const int MaxSize = 10;
        public const int DefaultSize = 3;

        /// <summary>Gap between dots as a part of the cell (<c>LcdCell.png</c>: dot radius 0.47, so 0.06).</summary>
        public const float DefaultGap = 0.06f;
        public const float MaxGap = 0.8f;

        private int _size = Mathf.Clamp(PlayerPrefs.GetInt(SizeKey, DefaultSize), MinSize, MaxSize);
        private float _strength = Mathf.Clamp01(PlayerPrefs.GetFloat(StrengthKey, 1f));
        private float _gap = Mathf.Clamp(PlayerPrefs.GetFloat(GapKey, DefaultGap), 0f, MaxGap);

        /// <summary>After the size, gap or strength changes.</summary>
        public event Action Changed;

        /// <summary>Cell size in panel pixels (one dot per cell).</summary>
        public int Size
        {
            get => _size;
            set
            {
                var size = Mathf.Clamp(value, MinSize, MaxSize);
                if (size == _size) return;
                _size = size;
                PlayerPrefs.SetInt(SizeKey, size);
                Changed?.Invoke();
            }
        }

        /// <summary>
        /// Gap between neighbouring dots, as a part of the cell: 0 = the dots touch, <see cref="MaxGap"/> = small dots
        /// far apart. The dot's diameter is the cell less the gap.
        /// </summary>
        public float Gap
        {
            get => _gap;
            set
            {
                var gap = Mathf.Clamp(value, 0f, MaxGap);
                if (Mathf.Approximately(gap, _gap)) return;
                _gap = gap;
                PlayerPrefs.SetFloat(GapKey, gap);
                Changed?.Invoke();
            }
        }

        /// <summary>0 = no grid, 1 = the full grid (the gaps between the dots at full opacity).</summary>
        public float Strength
        {
            get => _strength;
            set
            {
                var strength = Mathf.Clamp01(value);
                if (Mathf.Approximately(strength, _strength)) return;
                _strength = strength;
                PlayerPrefs.SetFloat(StrengthKey, strength);
                Changed?.Invoke();
            }
        }
    }
}
