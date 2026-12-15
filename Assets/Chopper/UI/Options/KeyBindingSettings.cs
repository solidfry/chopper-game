using System;
using System.Collections.Generic;
using Chopper.Presentation.Bridge;
using UnityEngine.UIElements;

namespace Chopper.UI.Options
{
    /// <summary>
    /// The CONTROLS tab's key list (<see cref="KeyBindings"/>): one line per control with its keyboard / mouse keys and its
    /// gamepad buttons. Press one, then press the new key. The line under the title says what to do and what changed; it
    /// has a fixed height, so the list does not move. Make one each time the tree is built.
    /// </summary>
    public sealed class KeyBindingSettings : IDisposable
    {
        private const string WaitingClass = "options__key--waiting";
        private const string CustomClass = "options__key--custom";
        private const string Help = "SELECT A KEY TO CHANGE IT. FIXED: ESC, C, ALT, WHEEL, STICKS.";
        /// <summary>The press that ends the wait must not also press a button or close the menu.</summary>
        private const long SettleMs = 250;

        private readonly KeyBindings _keys;
        private readonly Label _status = new(Help);
        private readonly List<(Button Button, KeyBindings.Slot Slot)> _buttons = new();
        private bool _disposed;

        public KeyBindingSettings(VisualElement container, KeyBindings keys)
        {
            _keys = keys;
            if (container == null || _keys == null) return;
            container.Clear();

            var title = new Label("// KEYS");
            title.AddToClassList("options__section");
            title.AddToClassList("chopper-title");
            container.Add(title);
            _status.AddToClassList("options__key-status");
            _status.AddToClassList("chopper-body");
            container.Add(_status);

            string group = null;
            foreach (var row in _keys.Rows)
            {
                if (row.Group != group) container.Add(Header(group = row.Group));
                var line = new VisualElement();
                line.AddToClassList("options__key-row");
                var name = new Label(row.Label);
                name.AddToClassList("options__key-name");
                line.Add(name);
                line.Add(Cell(row.Keyboard));
                line.Add(Cell(row.Pad));
                container.Add(line);
            }

            var reset = new Button(() => { if (!Busy) _keys.ResetAll(); }) { text = "[ RESET ALL KEYS ]" };
            reset.AddToClassList("options__button");
            reset.AddToClassList("options__button--secondary");
            reset.AddToClassList("options__key-reset");
            reset.AddToClassList("chopper-title");
            container.Add(reset);

            _keys.Changed += Refresh;
            Refresh();
        }

        /// <summary>Waiting for a key (and a moment after): other keys of the menu must do nothing.</summary>
        public bool Busy { get; private set; }

        /// <summary>The menu closes: stop waiting, change nothing.</summary>
        public void Cancel() => _keys?.Cancel();

        public void Dispose()
        {
            _disposed = true;
            if (_keys == null) return;
            _keys.Cancel();
            _keys.Changed -= Refresh;
        }

        private static VisualElement Header(string group)
        {
            var line = new VisualElement();
            line.AddToClassList("options__key-row");
            foreach (var (text, style) in new[] { (group, "options__key-name"), ("KEYBOARD / MOUSE", "options__key-cell"), ("GAMEPAD", "options__key-cell") })
            {
                var label = new Label(text);
                label.AddToClassList(style);
                label.AddToClassList("options__key-header");
                line.Add(label);
            }
            return line;
        }

        private VisualElement Cell(List<KeyBindings.Slot> slots)
        {
            var cell = new VisualElement();
            cell.AddToClassList("options__key-cell");
            foreach (var slot in slots)
            {
                var button = new Button();
                button.AddToClassList("options__key");
                button.clicked += () => Listen(button, slot);
                cell.Add(button);
                _buttons.Add((button, slot));
            }
            if (slots.Count == 0)
            {
                var none = new Label("-");
                none.AddToClassList("options__key-none");
                cell.Add(none);
            }
            return cell;
        }

        private void Listen(Button button, KeyBindings.Slot slot)
        {
            if (Busy) return;
            Busy = true;
            button.AddToClassList(WaitingClass);
            button.text = "...";
            _status.text = $"PRESS THE NEW KEY FOR {slot.Label}. ESC = KEEP THE OLD KEY.";
            _keys.Listen(slot, swapped =>
            {
                if (_disposed) return;
                button.RemoveFromClassList(WaitingClass);
                Refresh();
                _status.text = swapped == null ? Help
                    : swapped == slot.Label ? $"THE TWO {slot.Label} KEYS CHANGED PLACES."
                    : $"THAT KEY WAS IN USE: {swapped} HAS THE OLD {slot.Label} KEY NOW.";
                _status.schedule.Execute(() => Busy = false).ExecuteLater(SettleMs);
            });
        }

        private void Refresh()
        {
            foreach (var (button, slot) in _buttons)
            {
                button.text = _keys.KeyName(slot);
                button.EnableInClassList(CustomClass, _keys.IsCustom(slot));
            }
        }
    }
}
