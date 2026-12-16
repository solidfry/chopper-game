using System.Collections.Generic;
using Chopper.Presentation.Hud;
using UnityEngine;
using UnityEngine.UIElements;

namespace Chopper.UI
{
    /// <summary>
    /// A short glitch on one or two icons of a screen every few seconds (slices jump, cyan and magenta ghosts). The filter
    /// is on an icon only during its burst, so a still screen costs nothing. Off with the option REDUCE FLICKER / EFFECTS.
    /// Make one each time the tree is built, as <see cref="TerminalColourBinding"/>.
    /// </summary>
    public sealed class IconGlitchBinding
    {
        private const long StepMilliseconds = 45;
        private const float MinWait = 2.5f;
        private const float MaxWait = 6f;
        private const int MinSteps = 4;
        private const int MaxSteps = 7;
        private const float SecondIconChance = 0.3f;
        /// <summary>Chance that a step shows the clean icon: the burst stutters and the icon stays readable.</summary>
        private const float CleanStepChance = 0.25f;
        /// <summary>Smaller icons (arrows) are left alone: the effect is only noise on them.</summary>
        private const float MinSize = 16f;

        private readonly VisualElement _root;
        private readonly HudLook _look;
        private readonly IVisualElementScheduledItem _schedule;
        private readonly List<VisualElement> _visible = new();
        private readonly List<VisualElement> _active = new();
        private int _stepsLeft;
        private float _nextBurst;

        public IconGlitchBinding(VisualElement root, HudLook look)
        {
            _root = root;
            _look = look;
            if (_root == null || _look?.IconGlitch == null) return;
            Wait();
            _schedule = _root.schedule.Execute(Step).Every(StepMilliseconds);
        }

        public void Dispose()
        {
            _schedule?.Pause();
            Clear();
        }

        private void Wait() => _nextBurst = Time.realtimeSinceStartup + Random.Range(MinWait, MaxWait);

        private void Step()
        {
            if (_stepsLeft == 0)
            {
                if (Time.realtimeSinceStartup < _nextBurst) return;
                if (_look.ReduceEffects || !Begin())
                {
                    Wait();
                    return;
                }
            }
            if (--_stepsLeft == 0 || _look.ReduceEffects)
            {
                Clear();
                Wait();
                return;
            }
            foreach (var icon in _active)
            {
                if (Random.value < CleanStepChance) icon.style.filter = StyleKeyword.Null;
                else icon.style.filter = new List<FilterFunction> { Filter(Random.Range(0.5f, 1f), Random.Range(0f, 100f)) };
            }
        }

        /// <summary>Picks the icons of the next burst; false when the screen shows none.</summary>
        private bool Begin()
        {
            _visible.Clear();
            _root.Query(className: "ui-icon").ForEach(icon =>
            {
                if (IsShown(icon)) _visible.Add(icon);
            });
            if (_visible.Count == 0) return false;
            Clear();
            _active.Add(_visible[Random.Range(0, _visible.Count)]);
            if (Random.value < SecondIconChance)
            {
                var second = _visible[Random.Range(0, _visible.Count)];
                if (second != _active[0]) _active.Add(second);
            }
            _visible.Clear();
            _stepsLeft = Random.Range(MinSteps, MaxSteps + 1) + 1;
            return true;
        }

        private static bool IsShown(VisualElement icon)
        {
            var bound = icon.worldBound;
            if (!(bound.width >= MinSize) || !(bound.height >= MinSize) || icon.panel == null) return false;
            for (var each = icon; each != null; each = each.hierarchy.parent)
            {
                var style = each.resolvedStyle;
                if (style.display == DisplayStyle.None || style.visibility == Visibility.Hidden || style.opacity < 0.1f) return false;
            }
            return icon.panel.visualTree.worldBound.Overlaps(bound);
        }

        private FilterFunction Filter(float strength, float seed)
        {
            var filter = new FilterFunction(_look.IconGlitch);
            filter.AddParameter(new FilterParameter(strength));
            filter.AddParameter(new FilterParameter(seed));
            return filter;
        }

        private void Clear()
        {
            foreach (var icon in _active) icon.style.filter = StyleKeyword.Null;
            _active.Clear();
            _stepsLeft = 0;
        }
    }
}
