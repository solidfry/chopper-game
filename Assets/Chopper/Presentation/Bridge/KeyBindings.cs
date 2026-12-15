using System;
using System.Collections.Generic;
using Chopper.Presentation.Hud;
using Chopper.Simulation.Input;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.Controls;

namespace Chopper.Presentation.Bridge
{
    /// <summary>
    /// Changes the flight keys (options, CONTROLS). Each control has slots: one per key it has by default on each device.
    /// One key never does two things: when a key is in use, the two slots swap keys. Changes are saved
    /// (<see cref="ControlOverrides"/>), on-screen prompts follow, and flight input loads them when <see cref="Version"/>
    /// changes (<see cref="InputSettingsSystem"/>). Sticks, the mouse wheel, and the camera, head look and menu keys are fixed.
    /// </summary>
    public sealed class KeyBindings : IDisposable
    {
        /// <summary>One key of one control.</summary>
        public readonly struct Slot
        {
            internal readonly InputAction Action;
            internal readonly int Index;
            public readonly PromptDevice Device;
            public readonly string Label;

            internal Slot(InputAction action, int index, PromptDevice device, string label)
            {
                Action = action;
                Index = index;
                Device = device;
                Label = label;
            }
        }

        public sealed class Row
        {
            public string Group;
            public string Label;
            public readonly List<Slot> Keyboard = new();
            public readonly List<Slot> Pad = new();
        }

        /// <summary>Seconds without a press before the wait for a key ends with no change.</summary>
        public const float TimeoutSeconds = 8f;

        /// <summary>Keys that other code reads directly (menu, camera view, head look) or that Windows takes.</summary>
        private static readonly string[] Fixed =
        {
            "<Keyboard>/escape", "<Keyboard>/c", "<Keyboard>/leftAlt", "<Keyboard>/rightAlt", "<Keyboard>/alt",
            "<Keyboard>/leftMeta", "<Keyboard>/rightMeta", "<Keyboard>/contextMenu", "<Keyboard>/printScreen",
            "<Keyboard>/anyKey", "<Gamepad>/start", "<Gamepad>/buttonNorth", "<Gamepad>/leftStick", "<Gamepad>/rightStick",
            "<Gamepad>/rightStickPress",
        };

        private readonly PlayerControls _controls;
        private readonly InputPrompts _prompts;
        private readonly List<Row> _rows = new();
        private InputActionRebindingExtensions.RebindingOperation _listening;

        public KeyBindings(PlayerControls controls, InputPrompts prompts)
        {
            _controls = controls;
            _prompts = prompts;
            var f = controls.Flight;
            Add("FLIGHT", "THRUST UP", f.Thrust, "positive");
            Add("FLIGHT", "THRUST DOWN", f.Thrust, "negative");
            Add("FLIGHT", "TURN LEFT", f.Yaw, "negative");
            Add("FLIGHT", "TURN RIGHT", f.Yaw, "positive");
            Add("FLIGHT", "NOSE DOWN", f.Pitch, "positive");
            Add("FLIGHT", "NOSE UP", f.Pitch, "negative");
            Add("FLIGHT", "ROLL LEFT", f.Roll, "negative");
            Add("FLIGHT", "ROLL RIGHT", f.Roll, "positive");
            Add("FLIGHT", "BOOST", f.Dash);
            Add("FLIGHT", "DIVE", f.Dive);
            Add("WEAPONS", "PRIMARY WEAPON", f.Fire1);
            Add("WEAPONS", "SECONDARY WEAPON", f.Fire2);
            Add("WEAPONS", "FLARES", f.Fire3);
            Add("WEAPONS", "NEXT PYLON", f.CyclePylon);
            Add("WEAPONS", "PYLON 1", f.Weapon1);
            Add("WEAPONS", "PYLON 2", f.Weapon2);
            Add("WEAPONS", "PYLON 3", f.Weapon3);
            Add("WEAPONS", "PYLON 4", f.Weapon4);
            Add("WEAPONS", "PYLON 5", f.Weapon5);
            Add("WEAPONS", "ZOOM", f.Zoom);
            Add("SYSTEMS", "REPAIR (HOLD)", f.Repair);
            Add("SYSTEMS", "PILOT ABILITY", f.Ability);
            Add("SYSTEMS", "VISION MODE", f.Vision);
            Add("SYSTEMS", "LIGHTS", f.Lights);
            Add("SYSTEMS", "SCOREBOARD (HOLD)", f.Scoreboard);
        }

        public IReadOnlyList<Row> Rows => _rows;

        /// <summary>Goes up with each change, so flight input knows when to load the keys again.</summary>
        public int Version { get; private set; }

        /// <summary>A key changed.</summary>
        public event Action Changed;

        public string KeyName(Slot slot) => _prompts.KeyName(slot.Action.bindings[slot.Index], slot.Device);

        /// <summary>The player changed this key.</summary>
        public bool IsCustom(Slot slot)
        {
            var binding = slot.Action.bindings[slot.Index];
            return !string.IsNullOrEmpty(binding.overridePath) && binding.overridePath != binding.path;
        }

        /// <summary>
        /// Waits for the next key or button on the slot's device and gives it to the slot. Escape, or no press in
        /// <see cref="TimeoutSeconds"/>, changes nothing. Stops an earlier wait.
        /// </summary>
        /// <param name="done">Called once at the end: the name of the control that got this slot's old key, else null.</param>
        public void Listen(Slot slot, Action<string> done)
        {
            Cancel();
            string swapped = null;
            void End(InputActionRebindingExtensions.RebindingOperation operation)
            {
                if (_listening == operation) _listening = null;
                operation.Dispose();
                done?.Invoke(swapped);
            }

            var wait = new InputActionRebindingExtensions.RebindingOperation()
                .WithExpectedControlType<ButtonControl>()
                .WithCancelingThrough("<Keyboard>/escape")
                .WithMatchingEventsBeingSuppressed()
                .OnMatchWaitForAnother(0.05f)
                .WithTimeout(TimeoutSeconds)
                .OnApplyBinding((_, path) => swapped = Assign(slot, path))
                .OnComplete(End)
                .OnCancel(End);
            if (slot.Device == PromptDevice.Gamepad) wait.WithControlsHavingToMatchPath("<Gamepad>");
            else wait.WithControlsHavingToMatchPath("<Keyboard>").WithControlsHavingToMatchPath("<Mouse>");
            foreach (var path in Fixed) wait.WithControlsExcluding(path);
            _listening = wait;
            wait.Start();
        }

        /// <summary>Stops the wait for a key, with no change.</summary>
        public void Cancel() => _listening?.Cancel();

        /// <summary>Gives a key to a slot. A slot that has the key now gets this slot's old key; returns its label, else null.</summary>
        public string Assign(Slot slot, string path)
        {
            var old = PathOf(slot);
            if (SameKey(old, path)) return null;
            string swapped = null;
            foreach (var row in _rows)
                foreach (var other in slot.Device == PromptDevice.Gamepad ? row.Pad : row.Keyboard)
                {
                    if (other.Action == slot.Action && other.Index == slot.Index) continue;
                    if (!SameKey(PathOf(other), path)) continue;
                    Set(other, old);
                    swapped = row.Label;
                }
            Set(slot, path);
            Commit();
            return swapped;
        }

        /// <summary>All keys back to the defaults.</summary>
        public void ResetAll()
        {
            Cancel();
            _controls.RemoveAllBindingOverrides();
            Commit();
        }

        public void Dispose() => Cancel();

        private void Commit()
        {
            ControlOverrides.Save(_controls);
            Version++;
            _prompts.KeysChanged();
            Changed?.Invoke();
        }

        private static string PathOf(Slot slot) => slot.Action.bindings[slot.Index].effectivePath ?? "";

        private static void Set(Slot slot, string path)
        {
            // Back on the default key: no override, so the slot does not read as changed.
            if (slot.Action.bindings[slot.Index].path == path) slot.Action.RemoveBindingOverride(slot.Index);
            else slot.Action.ApplyBindingOverride(slot.Index, path);
        }

        /// <summary>The same key, also for "shift" (either side) against "leftShift" or "rightShift".</summary>
        private static bool SameKey(string a, string b)
        {
            if (string.Equals(a, b, StringComparison.OrdinalIgnoreCase)) return true;
            return Either(a, b, "shift") || Either(a, b, "ctrl");
        }

        private static bool Either(string a, string b, string modifier)
        {
            var any = "<Keyboard>/" + modifier;
            bool IsSide(string path) =>
                string.Equals(path, "<Keyboard>/left" + modifier, StringComparison.OrdinalIgnoreCase) ||
                string.Equals(path, "<Keyboard>/right" + modifier, StringComparison.OrdinalIgnoreCase);
            return (string.Equals(a, any, StringComparison.OrdinalIgnoreCase) && IsSide(b)) ||
                   (string.Equals(b, any, StringComparison.OrdinalIgnoreCase) && IsSide(a));
        }

        /// <param name="part">The side of an axis ("positive" or "negative"); null = a plain button.</param>
        private void Add(string group, string label, InputAction action, string part = null)
        {
            var row = new Row { Group = group, Label = label };
            var bindings = action.bindings;
            for (var i = 0; i < bindings.Count; i++)
            {
                var binding = bindings[i];
                if (binding.isComposite || binding.isPartOfComposite != (part != null)) continue;
                if (part != null && !string.Equals(binding.name, part, StringComparison.OrdinalIgnoreCase)) continue;
                // The default path decides: sticks and the wheel are fixed.
                if (binding.path.Contains("Stick/") || binding.path.Contains("/scroll")) continue;
                var pad = binding.path.StartsWith("<Gamepad>", StringComparison.OrdinalIgnoreCase);
                (pad ? row.Pad : row.Keyboard).Add(new Slot(action, i, pad ? PromptDevice.Gamepad : PromptDevice.KeyboardMouse, label));
            }
            _rows.Add(row);
        }
    }
}
