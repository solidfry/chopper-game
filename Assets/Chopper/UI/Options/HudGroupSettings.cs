using System;
using System.Collections.Generic;
using Chopper.Presentation.Bridge;
using Chopper.Presentation.Hud;
using Chopper.UI.Hud;
using UnityEngine.UIElements;

namespace Chopper.UI.Options
{
    /// <summary>
    /// The HUD tab's settings, one block per <see cref="HudGroup"/> (owner, 2 Dec 2026: "custom colours for the HUD;
    /// group each setting"): the group's name, OPACITY (with its value) and COLOUR (TERMINAL, a preset or CUSTOM; CUSTOM
    /// opens a <see cref="TerminalColourPicker"/>). Made in code from the enum and <see cref="HudGroups.Name"/>, so a new
    /// group gets its block. The HUD and the preview take each change at once. Make one each time the tree is built.
    /// </summary>
    public sealed class HudGroupSettings
    {
        private sealed class Block
        {
            public VisualElement Root;
            public HudGroup Group;
            public HudGroupColour Colour;
            public Slider Opacity;
            public DropdownField Choice;
            public TerminalColourPicker Picker;
            public EventCallback<ChangeEvent<float>> OpacityChanged;
            public EventCallback<ChangeEvent<string>> ChoiceChanged;
        }

        private readonly PresentationContext _context;
        private readonly List<Block> _blocks = new();
        private readonly List<string> _choices = new();
        private readonly SliderReadouts _readouts = new();

        public HudGroupSettings(VisualElement container, PresentationContext context)
        {
            _context = context;
            if (container == null || _context == null) return;
            for (var i = 0; i < HudGroupColour.ChoiceCount; i++) _choices.Add(HudGroupColour.ChoiceName(i));

            foreach (HudGroup group in Enum.GetValues(typeof(HudGroup)))
            {
                var block = new Block { Group = group, Colour = _context.HudColours.Get(group), Root = new VisualElement() };
                block.Root.AddToClassList("options__hud-group");
                var title = new Label("// " + HudGroups.Name(group));
                title.AddToClassList("options__hud-group-title");
                title.AddToClassList("chopper-title");
                block.Root.Add(title);

                block.Opacity = new Slider("OPACITY", 0f, 1f);
                block.Opacity.AddToClassList("options__row");
                block.OpacityChanged = evt => _context.HudOpacity.Set(group, evt.newValue);
                block.Opacity.RegisterValueChangedCallback(block.OpacityChanged);
                block.Root.Add(block.Opacity);
                _readouts.Add(block.Opacity, SliderReadouts.Percent);

                block.Choice = new DropdownField("COLOUR", _choices, 0);
                block.Choice.AddToClassList("options__row");
                var colour = block.Colour;
                block.ChoiceChanged = evt =>
                {
                    var index = _choices.IndexOf(evt.newValue);
                    if (index >= 0) colour.Index = index;
                };
                block.Choice.RegisterValueChangedCallback(block.ChoiceChanged);
                block.Root.Add(block.Choice);

                block.Picker = new TerminalColourPicker(block.Root, block.Colour);
                container.Add(block.Root);
                _blocks.Add(block);
            }
            Refresh();
        }

        /// <summary>Shows the saved values (when the menu opens).</summary>
        public void Refresh()
        {
            foreach (var block in _blocks)
            {
                block.Opacity.SetValueWithoutNotify(_context.HudOpacity.Get(block.Group));
                block.Choice.SetValueWithoutNotify(HudGroupColour.ChoiceName(block.Colour.Index));
                block.Picker.Refresh();
            }
            _readouts.Refresh();
        }

        public void Dispose()
        {
            foreach (var block in _blocks)
            {
                block.Opacity.UnregisterValueChangedCallback(block.OpacityChanged);
                block.Choice.UnregisterValueChangedCallback(block.ChoiceChanged);
                block.Picker.Dispose();
                block.Root.RemoveFromHierarchy();
            }
            _blocks.Clear();
            _readouts.Dispose();
        }
    }
}
