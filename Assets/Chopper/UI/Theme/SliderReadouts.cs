using System;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using UnityEngine.UIElements;

namespace Chopper.UI
{
    /// <summary>
    /// The value of each slider as text at its right (owner, 2 Dec 2026: "show what the actual value is on the right of
    /// the sliders"). It changes as the slider moves; call <see cref="Refresh"/> after a SetValueWithoutNotify (that
    /// sends no event). The label has class <see cref="ValueClass"/> (ChopperTheme.uss). Make one each time the tree is
    /// built and dispose it with the tree, as <see cref="InputPromptLabels"/>.
    /// </summary>
    public sealed class SliderReadouts
    {
        public const string ValueClass = "slider-value";

        private readonly List<(Action Refresh, Action Dispose)> _items = new();

        /// <summary>0..1 as a whole percent: "75%".</summary>
        public static string Percent(float value) => Mathf.RoundToInt(value * 100f).ToString(CultureInfo.InvariantCulture) + "%";

        /// <summary>A scale: "1.25×".</summary>
        public static string Times(float value) => value.ToString("0.00", CultureInfo.InvariantCulture) + "×";

        public void Add(Slider slider, Func<float, string> format) => Add<float>(slider, format);

        public void Add(SliderInt slider, Func<int, string> format) => Add<int>(slider, format);

        /// <summary>Shows every slider's current value (after values were set without an event).</summary>
        public void Refresh()
        {
            foreach (var item in _items) item.Refresh();
        }

        public void Dispose()
        {
            foreach (var item in _items) item.Dispose();
            _items.Clear();
        }

        private void Add<T>(BaseSlider<T> slider, Func<T, string> format) where T : IComparable<T>
        {
            if (slider == null || format == null) return;
            var label = new Label { pickingMode = PickingMode.Ignore };
            label.AddToClassList(ValueClass);
            label.AddToClassList("chopper-body");
            // A field lays out its label and input in a row; this goes after the input.
            slider.Add(label);
            EventCallback<ChangeEvent<T>> changed = evt => label.text = format(evt.newValue);
            slider.RegisterValueChangedCallback(changed);
            label.text = format(slider.value);
            _items.Add((() => label.text = format(slider.value), () =>
            {
                slider.UnregisterValueChangedCallback(changed);
                label.RemoveFromHierarchy();
            }));
        }
    }
}
