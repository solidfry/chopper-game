using System;
using System.Collections.Generic;
using Chopper.Simulation.Input;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.Controls;

namespace Chopper.Presentation.Hud
{
    public enum PromptDevice
    {
        KeyboardMouse = 0,
        Gamepad = 1,
    }

    /// <summary>
    /// Key names for on-screen prompts, for the device the player used last: "HOLD R" on the keyboard, "HOLD" and the
    /// picture of the button on a pad or the mouse (<see cref="KeyIcons"/>). Flight keys come from the input actions, so later rebinding works here too.
    /// One per <see cref="Bridge.PresentationContext"/>; the last device is saved, so it carries across scenes.
    /// In UXML, a label with the class <c>input-prompt</c> holds a template such as "{Back} = BACK" (UI: InputPromptLabels).
    /// </summary>
    public sealed class InputPrompts
    {
        private const string DeviceKey = "Chopper.Input.PromptDevice";
        private const string KeyboardGroup = "Mouse and Keyboard";
        private const string GamepadGroup = "Gamepad";
        /// <summary>Mouse movement below this (pixels squared per frame) is a bumped desk, not a switch to the mouse.</summary>
        private const float MouseMoveSquared = 16f;

        private readonly PlayerControls _controls;
        private Gamepad _pad;

        public InputPrompts(PlayerControls controls)
        {
            _controls = controls;
            Device = (PromptDevice)PlayerPrefs.GetInt(DeviceKey, (int)PromptDevice.KeyboardMouse);
            _pad = Gamepad.current;
            if (_pad == null) Device = PromptDevice.KeyboardMouse;
        }

        /// <summary>The device changed, or another kind of pad was connected.</summary>
        public event Action Changed;

        public PromptDevice Device { get; private set; }

        /// <summary>Key name in upper case. Names: Repair, Ability, Zoom, Vision, Flares, Pylon (next one), Back (leave a screen), Menu (open or close the options),
        /// Submit, Prev / Next (step through a list: codex, modes).</summary>
        public string Key(string name) => name switch
        {
            "Repair" => ActionKey(_controls.Flight.Repair),
            "Ability" => ActionKey(_controls.Flight.Ability),
            "Zoom" => ActionKey(_controls.Flight.Zoom),
            "Vision" => ActionKey(_controls.Flight.Vision),
            "Flares" => ActionKey(_controls.Flight.Fire3),
            "Pylon" => ActionKey(_controls.Flight.CyclePylon),
            "Back" => MenuKey("ESC", "<Gamepad>/buttonEast"),
            "Submit" => MenuKey("ENTER", "<Gamepad>/buttonSouth"),
            "Menu" => MenuKey("ESC", "<Gamepad>/start"),
            "Prev" => MenuKey("Q", "<Gamepad>/leftShoulder"),
            "Next" => MenuKey("E", "<Gamepad>/rightShoulder"),
            // Spectators (Camera.ObserverCameraSystem reads these keys).
            "WatchPrev" => MenuKey("\u2190", "<Gamepad>/dpad/left"),
            "WatchNext" => MenuKey("\u2192", "<Gamepad>/dpad/right"),
            "WatchView" => MenuKey("C", "<Gamepad>/buttonNorth"),
            "WatchCircle" => MenuKey("F", "<Gamepad>/buttonWest"),
            "WatchTrucks" => MenuKey("V", "<Gamepad>/dpad/up"),
            "WatchAuto" => MenuKey("SPACE", "<Gamepad>/buttonSouth"),
            "WatchLook" => MenuKey(KeyIcons.ForMouse("<Mouse>/delta"), "<Gamepad>/rightStick"),
            "WatchMove" => MenuKey("WASD", "<Gamepad>/leftStick"),
            "WatchDown" => MenuKey("Q", "<Gamepad>/leftTrigger"),
            "WatchUp" => MenuKey("E", "<Gamepad>/rightTrigger"),
            "WatchFast" => MenuKey("SHIFT", "<Gamepad>/leftShoulder"),
            _ => name,
        };

        /// <summary>"{Back} = BACK" to "ESC = BACK" or "B = BACK".</summary>
        public string Fill(string template)
        {
            if (string.IsNullOrEmpty(template)) return template;
            var text = template;
            foreach (var name in new[] { "Repair", "Ability", "Zoom", "Vision", "Flares", "Pylon", "Back", "Menu", "Submit", "Prev", "Next",
                         "WatchPrev", "WatchNext", "WatchView", "WatchCircle", "WatchTrucks", "WatchAuto", "WatchLook", "WatchMove", "WatchDown", "WatchUp", "WatchFast" })
            {
                var key = Key(name);
                // A picture needs no "=" after it.
                if (key.Length == 1 && KeyIcons.IsIcon(key[0])) text = text.Replace("{" + name + "} = ", key + " ");
                text = text.Replace("{" + name + "}", key);
            }
            return text;
        }

        public void Use(PromptDevice device)
        {
            if (device == Device) return;
            Device = device;
            Changed?.Invoke();
        }

        /// <summary>The player changed a key (<see cref="Bridge.KeyBindings"/>): prompts on screen are made again.</summary>
        public void KeysChanged() => Changed?.Invoke();

        /// <summary>Call once per frame: a real press or move on a device makes it the current one.</summary>
        public void Tick()
        {
            var pad = Gamepad.current;
            var padChanged = pad != _pad;
            _pad = pad;

            var before = Device;
            if (pad == null) Device = PromptDevice.KeyboardMouse;
            else if (pad.wasUpdatedThisFrame && !pad.CheckStateIsAtDefaultIgnoringNoise()) Device = PromptDevice.Gamepad;
            if (KeyboardOrMouseUsed()) Device = PromptDevice.KeyboardMouse;

            if (Device != before) PlayerPrefs.SetInt(DeviceKey, (int)Device);
            if (Device != before || padChanged) Changed?.Invoke();
        }

        private static bool KeyboardOrMouseUsed()
        {
            var keyboard = Keyboard.current;
            if (keyboard != null && keyboard.anyKey.wasPressedThisFrame) return true;
            var mouse = Mouse.current;
            return mouse != null && (mouse.leftButton.wasPressedThisFrame || mouse.rightButton.wasPressedThisFrame ||
                                     mouse.delta.ReadValue().sqrMagnitude > MouseMoveSquared);
        }

        private string ActionKey(InputAction action)
        {
            var group = Device == PromptDevice.Gamepad ? GamepadGroup : KeyboardGroup;
            var mask = InputBinding.MaskByGroup(group);
            foreach (var binding in action.bindings)
            {
                if (!mask.Matches(binding)) continue;
                return KeyName(binding, Device);
            }
            return "";
        }

        /// <summary>One line of the controls page: what it does, and its keys on each device ("-" = none).</summary>
        public readonly struct ControlRow
        {
            public readonly string Group;
            public readonly string Label;
            public readonly string Keyboard;
            public readonly string Pad;

            public ControlRow(string group, string label, string keyboard, string pad)
            {
                Group = group;
                Label = label;
                Keyboard = string.IsNullOrEmpty(keyboard) ? "-" : keyboard;
                Pad = string.IsNullOrEmpty(pad) ? "-" : pad;
            }
        }

        /// <summary>
        /// Every control, grouped (FLIGHT, WEAPONS, SYSTEMS, VIEW, MENUS), with the keys of both devices. Flight keys come
        /// from the input actions (so rebinding shows here); camera, head look and menu keys are fixed in code.
        /// </summary>
        public void ControlRows(List<ControlRow> into)
        {
            into.Clear();
            var f = _controls.Flight;
            void Row(string group, string label, InputAction action) =>
                into.Add(new ControlRow(group, label, Binding(action, PromptDevice.KeyboardMouse), Binding(action, PromptDevice.Gamepad)));

            void UpFirst(string group, string label, InputAction action) =>
                into.Add(new ControlRow(group, label, Binding(action, PromptDevice.KeyboardMouse, true), Binding(action, PromptDevice.Gamepad, true)));

            UpFirst("FLIGHT", "THRUST UP / DOWN", f.Thrust);
            Row("FLIGHT", "TURN (YAW)", f.Yaw);
            Row("FLIGHT", "PITCH", f.Pitch);
            Row("FLIGHT", "ROLL", f.Roll);
            into.Add(new ControlRow("FLIGHT", "AIM (PITCH, ROLL OR TURN)", KeyIcons.ForMouse("<Mouse>/delta"), ""));
            Row("FLIGHT", "BOOST", f.Dash);
            Row("FLIGHT", "DIVE", f.Dive);
            Row("WEAPONS", "PRIMARY WEAPON", f.Fire1);
            Row("WEAPONS", "SECONDARY WEAPON", f.Fire2);
            Row("WEAPONS", "FLARES", f.Fire3);
            Row("WEAPONS", "NEXT PYLON", f.CyclePylon);
            Row("WEAPONS", "ZOOM", f.Zoom);
            Row("SYSTEMS", "REPAIR (HOLD)", f.Repair);
            Row("SYSTEMS", "PILOT ABILITY", f.Ability);
            Row("SYSTEMS", "VISION MODE", f.Vision);
            Row("SYSTEMS", "SCOREBOARD (HOLD)", f.Scoreboard);
            into.Add(new ControlRow("VIEW", "CAMERA VIEW", "C", PadKey("<Gamepad>/buttonNorth")));
            into.Add(new ControlRow("VIEW", "HEAD LOOK (HOLD)", "ALT + MOUSE", PadKey("<Gamepad>/rightStickPress") + " + " + PadKey("<Gamepad>/rightStick")));
            into.Add(new ControlRow("MENUS", "MENU", "ESC", PadKey("<Gamepad>/start")));
            into.Add(new ControlRow("MENUS", "SELECT", "ENTER", PadKey("<Gamepad>/buttonSouth")));
            into.Add(new ControlRow("MENUS", "BACK", "ESC", PadKey("<Gamepad>/buttonEast")));
            into.Add(new ControlRow("MENUS", "PREVIOUS / NEXT", "Q / E", PadKey("<Gamepad>/leftShoulder") + " / " + PadKey("<Gamepad>/rightShoulder")));
        }

        /// <summary>All of an action's keys on one device, e.g. "LMB / Q" or "LEFT STICK UP/DOWN"; "" with none.
        /// <paramref name="positiveFirst"/>: a pair shows its positive key first, for a label such as "UP / DOWN".</summary>
        public string Binding(InputAction action, PromptDevice device, bool positiveFirst = false)
        {
            if (action == null) return "";
            var mask = InputBinding.MaskByGroup(device == PromptDevice.Gamepad ? GamepadGroup : KeyboardGroup);
            var parts = new List<string>();
            var bindings = action.bindings;
            for (var i = 0; i < bindings.Count; i++)
            {
                var binding = bindings[i];
                if (binding.isComposite)
                {
                    var names = new List<string>();
                    var positiveAt = -1;
                    var directions = new List<string>();
                    string stick = null;
                    var oneStick = true;
                    for (var j = i + 1; j < bindings.Count && bindings[j].isPartOfComposite; j++)
                    {
                        var part = bindings[j];
                        if (!mask.Matches(part)) continue;
                        if (string.Equals(part.name, "positive", StringComparison.OrdinalIgnoreCase)) positiveAt = names.Count;
                        names.Add(KeyName(part, device));
                        var path = part.effectivePath ?? "";
                        var slash = path.LastIndexOf('/');
                        var parent = slash > 0 ? path.Substring(0, slash) : path;
                        if (parent.EndsWith("Stick", StringComparison.OrdinalIgnoreCase))
                        {
                            directions.Add(path.Substring(slash + 1).ToUpperInvariant());
                            if (stick == null) stick = parent;
                            else if (stick != parent) oneStick = false;
                        }
                        else oneStick = false;
                    }
                    if (names.Count == 0) continue;
                    if (positiveFirst && positiveAt == 1 && names.Count == 2)
                    {
                        names.Reverse();
                        directions.Reverse();
                    }
                    parts.Add(stick != null && oneStick
                        ? PadKey(stick) + " " + string.Join("/", directions)
                        : string.Join(" / ", names));
                    continue;
                }
                if (binding.isPartOfComposite || !mask.Matches(binding)) continue;
                var name = KeyName(binding, device);
                if (name.Length > 0 && !parts.Contains(name)) parts.Add(name);
            }
            return string.Join(" OR ", parts);
        }

        /// <summary>Name of one binding's key, upper case, or its picture.</summary>
        public string KeyName(InputBinding binding, PromptDevice device)
        {
            var path = binding.effectivePath ?? "";
            if (device == PromptDevice.Gamepad) return PadKey(path);
            var mouse = KeyIcons.ForMouse(path);
            if (mouse.Length > 0) return mouse;
            return binding.ToDisplayString(InputBinding.DisplayStringOptions.DontIncludeInteractions).ToUpperInvariant();
        }


        private string MenuKey(string keyboard, string padPath) => Device == PromptDevice.Gamepad ? PadKey(padPath) : keyboard;

        /// <summary>The picture of the button on the connected pad. Without one: the pad's own name for it, or the binding's.</summary>
        private string PadKey(string path)
        {
            var icon = KeyIcons.ForPad(path, KeyIcons.FamilyOf(_pad));
            if (icon.Length > 0) return icon;
            var control = _pad != null ? InputControlPath.TryFindControl(_pad, path) : null;
            var name = control != null ? control.displayName.ToUpperInvariant() : "";
            // A generic pad has only layout names ("Button West"): the binding's name reads better ("X").
            if (name.Length > 0 && !name.StartsWith("BUTTON ", StringComparison.Ordinal))
                return control.parent is DpadControl && !name.StartsWith("D-PAD", StringComparison.Ordinal) ? "D-PAD " + name : name;
            var binding = new InputBinding { path = path };
            return binding.ToDisplayString(InputBinding.DisplayStringOptions.DontIncludeInteractions).Replace('/', ' ').ToUpperInvariant();
        }
    }
}
