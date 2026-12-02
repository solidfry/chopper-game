using Chopper.Presentation.Bridge;
using UnityEngine;
using UnityEngine.UIElements;

namespace Chopper.UI.Options
{
    /// <summary>
    /// A CUSTOM colour editor in the options menu, for any <see cref="IColourPick"/> (the terminal colour, each HUD group):
    /// a HUE slider on a rainbow track, a STRENGTH slider (grey to full colour), each with its value, and the
    /// DARK / MID / LIGHT shades that <see cref="TerminalPalette.Derive"/> makes from the pick. It makes its own elements
    /// in the given parent and shows only while CUSTOM is the choice; the colour applies as the sliders move. Sliders work
    /// with a gamepad (left / right). Make one each time the tree is built.
    /// </summary>
    public sealed class TerminalColourPicker
    {
        private const string TrackerClass = "unity-base-slider__tracker";

        private readonly IColourPick _pick;
        private readonly VisualElement _box;
        private readonly SliderInt _hue;
        private readonly SliderInt _strength;
        private readonly Label _dark;
        private readonly Label _mid;
        private readonly Label _light;
        private readonly Texture2D _hueTrack;
        private readonly Texture2D _strengthTrack;
        private readonly SliderReadouts _readouts = new();

        public TerminalColourPicker(VisualElement parent, IColourPick pick)
        {
            _pick = pick;
            if (parent == null || _pick == null) return;

            _box = new VisualElement();
            _box.AddToClassList("options__custom");
            _hue = new SliderInt("HUE", 0, TerminalPalette.HueSteps - 1);
            _hue.AddToClassList("options__row");
            _strength = new SliderInt("STRENGTH", 0, TerminalPalette.StrengthSteps);
            _strength.AddToClassList("options__row");
            var shades = new VisualElement { pickingMode = PickingMode.Ignore };
            shades.AddToClassList("options__shades");
            _dark = Shade(shades, "DARK");
            _mid = Shade(shades, "MID");
            _light = Shade(shades, "LIGHT");
            _box.Add(_hue);
            _box.Add(_strength);
            _box.Add(shades);
            parent.Add(_box);

            // The tracks show the colours: every hue at full strength, and grey to full colour at the chosen hue.
            _hueTrack = Strip(TerminalPalette.HueSteps, FilterMode.Bilinear);
            for (var i = 0; i < TerminalPalette.HueSteps; i++)
                _hueTrack.SetPixel(i, 0, TerminalPalette.Derive(TerminalPalette.Swatch(i, TerminalPalette.StrengthSteps)).Mid);
            _hueTrack.Apply();
            _strengthTrack = Strip(TerminalPalette.StrengthSteps + 1, FilterMode.Point);
            SetTrack(_hue, _hueTrack);
            SetTrack(_strength, _strengthTrack);

            _readouts.Add(_hue, hue => (hue * 360 / TerminalPalette.HueSteps) + "°");
            _readouts.Add(_strength, strength => SliderReadouts.Percent(strength / (float)TerminalPalette.StrengthSteps));
            _hue.RegisterValueChangedCallback(OnHue);
            _strength.RegisterValueChangedCallback(OnStrength);
            _pick.Changed += Refresh;
            Refresh();
        }

        public void Dispose()
        {
            if (_box == null) return;
            _pick.Changed -= Refresh;
            _hue.UnregisterValueChangedCallback(OnHue);
            _strength.UnregisterValueChangedCallback(OnStrength);
            _readouts.Dispose();
            _box.RemoveFromHierarchy();
            Object.Destroy(_hueTrack);
            Object.Destroy(_strengthTrack);
        }

        /// <summary>Shows or hides the editor and shows the saved values (also when the menu opens).</summary>
        public void Refresh()
        {
            if (_box == null) return;
            _box.style.display = _pick.IsCustom ? DisplayStyle.Flex : DisplayStyle.None;
            _hue.SetValueWithoutNotify(_pick.CustomHue);
            _strength.SetValueWithoutNotify(_pick.CustomStrength);
            _readouts.Refresh();

            for (var i = 0; i <= TerminalPalette.StrengthSteps; i++)
                _strengthTrack.SetPixel(i, 0, TerminalPalette.Derive(TerminalPalette.Swatch(_pick.CustomHue, i)).Mid);
            _strengthTrack.Apply();

            var shades = _pick.Custom.Shades;
            Paint(_dark, shades.Dark, shades.Light);
            Paint(_mid, shades.Mid, shades.Deep);
            Paint(_light, shades.Light, shades.Deep);
        }

        private void OnHue(ChangeEvent<int> evt) => _pick.CustomHue = evt.newValue;

        private void OnStrength(ChangeEvent<int> evt) => _pick.CustomStrength = evt.newValue;

        private static Label Shade(VisualElement row, string text)
        {
            var label = new Label(text) { pickingMode = PickingMode.Ignore };
            label.AddToClassList("options__shade");
            label.AddToClassList("chopper-title");
            row.Add(label);
            return label;
        }

        private static void Paint(Label label, Color back, Color text)
        {
            label.style.backgroundColor = back;
            label.style.color = text;
        }

        private static Texture2D Strip(int width, FilterMode filter) =>
            new(width, 1, TextureFormat.RGBA32, false) { filterMode = filter, wrapMode = TextureWrapMode.Clamp, hideFlags = HideFlags.DontSave };

        private static void SetTrack(SliderInt slider, Texture2D texture)
        {
            var tracker = slider.Q(className: TrackerClass);
            if (tracker == null) return;
            // Inline, so it wins over the theme's thin line (background-image: none; height: 2px).
            tracker.style.backgroundImage = Background.FromTexture2D(texture);
            tracker.style.backgroundSize = new BackgroundSize(Length.Percent(100), Length.Percent(100));
            tracker.style.height = 8;
            tracker.style.marginTop = -4;
        }
    }
}
