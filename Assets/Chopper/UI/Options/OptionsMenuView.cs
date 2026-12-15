using System.Collections.Generic;
using Chopper.Presentation.Audio;
using Chopper.Presentation.Bridge;
using Chopper.Presentation.Hud;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace Chopper.UI.Options
{
    /// <summary>
    /// In-game options overlay (<c>OptionsMenu.uxml</c>): controls (mouse steer, sensitivity, invert), start camera view, terminal colour, home screen grid, HUD look preset,
    /// "reduce flicker / effects", volumes, and HANGAR (leave the match to change the loadout).
    /// Escape or gamepad Start opens and closes it. While open, the cursor is free and flight input is blocked
    /// (<see cref="PresentationContext.MenuOpen"/>). Values are saved by the services they belong to
    /// (<see cref="InputOptions"/>, <see cref="HudLook"/>, <see cref="IAudioService"/>, the camera rig's default view). The first part of the menu port (old UGUI menus).
    /// </summary>
    [RequireComponent(typeof(PanelRenderer))]
    public sealed class OptionsMenuView : MonoBehaviour
    {
        private const string HiddenClass = "options--hidden";
        private const string ButtonHiddenClass = "options__button--hidden";
        private const string TabOnClass = "options__tab--on";
        private const string GroupHiddenClass = "options__group--hidden";
        /// <summary>Tab button and settings group names, in tab order.</summary>
        private static readonly string[] TabNames = { "controls", "display", "hud", "audio" };

        [SerializeField, Tooltip("Scene presentation bridge; it owns the HUD look and the audio service.")]
        private PresentationBridge bridge;
        [SerializeField, Tooltip("Escape / Start opens and closes it. Off on the home screen: the home view decides.")]
        private bool toggleWithEscape = true;

        private PresentationContext _context;
        private PanelRenderer _renderer;
        private VisualElement _root;
        private DropdownField _mouseSteer;
        private Slider _mouseSensitivity;
        private Toggle _invertPitch;
        private DropdownField _defaultView;
        private DropdownField _hudLook;
        private DropdownField _terminalColour;
        private TerminalColourPicker _picker;
        private SliderInt _gridSize;
        private Slider _gridStrength;
        private Slider _gridGap;
        private SliderReadouts _readouts;
        private ScreenGridBinding _gridPreview;
        private HudPreview _hudPreview;
        private Toggle _reduceEffects;
        private Button _resume;
        private Button _hangar;
        private Button _home;
        private InputPromptLabels _prompts;
        private TerminalColourBinding _terminal;
        /// <summary>Keeps the content in a centred 16:9 frame on wide screens.</summary>
        private SafeFrameBinding _safeFrame;
        /// <summary>Every list on the screen can be grabbed and dragged (owner, 9 Dec).</summary>
        private DragScrollBinding _dragScroll;
        private readonly List<(Slider Slider, AudioChannel Channel)> _volumes = new();
        private HudGroupSettings _hudGroups;
        private KeyBindingSettings _keys;
        private readonly List<(Button Tab, VisualElement Group, System.Action Show)> _tabs = new();
        private int _tab;
        /// <summary>Same order as the option's choices (<see cref="TerminalColourOption.ChoiceName"/>).</summary>
        private readonly List<string> _terminalNames = new();
        /// <summary>Same order as <see cref="HudLookPreset"/>.</summary>
        private readonly List<string> _presetNames = new() { "CLEAN", "VECTOR", "CRT 84" };
        /// <summary>Same order as <see cref="InputOptions.MouseSteerIndex"/>.</summary>
        private readonly List<string> _steerNames = new() { "TURN (AIM)", "ROLL (BATTLEFIELD)" };
        /// <summary>The camera views (<see cref="Presentation.Camera.CameraSettings.Views"/>), upper case; filled when the menu opens.</summary>
        private readonly List<string> _viewNames = new();

        public bool IsOpen { get; private set; }

        /// <summary>The CONTROLS tab waits for a new key: Escape and the pad buttons belong to it.</summary>
        public bool TakesKeys => _keys != null && _keys.Busy;

        /// <summary>Editor only: used by the setup tool (home screen: false).</summary>
        public void SetToggleWithEscape(bool value) => toggleWithEscape = value;

        /// <summary>Opens the overlay (home screen OPTIONS).</summary>
        public void Open()
        {
            if (_root != null) SetOpen(true);
        }

        /// <summary>Editor only: used by the setup tool.</summary>
        public void SetBridge(PresentationBridge value) => bridge = value;

        private void OnEnable()
        {
            if (bridge == null)
            {
                Debug.LogError($"{name}: no presentation bridge set. Run Chopper → Setup.", this);
                enabled = false;
                return;
            }
            _context = bridge.Context;
            _renderer = GetComponent<PanelRenderer>();
            // Called at once if the tree exists, and again after each rebuild.
            _renderer.RegisterUIReloadCallback(OnUIReload);
        }

        private void OnUIReload(PanelRenderer panelRenderer, VisualElement rootElement, int version)
        {
            Unbind();
            _root = rootElement?.Q("options");
            if (_root == null) return;
            _mouseSteer = _root.Q<DropdownField>("mouse-steer");
            _mouseSensitivity = _root.Q<Slider>("mouse-sensitivity");
            _invertPitch = _root.Q<Toggle>("invert-pitch");
            _defaultView = _root.Q<DropdownField>("default-view");
            _hudLook = _root.Q<DropdownField>("hud-look");
            _terminalColour = _root.Q<DropdownField>("terminal-colour");
            _gridSize = _root.Q<SliderInt>("screen-grid-size");
            _gridStrength = _root.Q<Slider>("screen-grid-strength");
            _gridGap = _root.Q<Slider>("screen-grid-gap");
            _reduceEffects = _root.Q<Toggle>("reduce-effects");
            _resume = _root.Q<Button>("resume");
            _hangar = _root.Q<Button>("hangar");
            _home = _root.Q<Button>("home");

            _mouseSteer.choices = _steerNames;
            _mouseSteer.RegisterValueChangedCallback(OnMouseSteerChanged);
            _mouseSensitivity.RegisterValueChangedCallback(OnSensitivityChanged);
            _invertPitch.RegisterValueChangedCallback(OnInvertPitchChanged);
            _defaultView.choices = _viewNames;
            _defaultView.RegisterValueChangedCallback(OnDefaultViewChanged);
            _hudLook.choices = _presetNames;
            if (_gridSize != null)
            {
                _gridSize.lowValue = ScreenGridOption.MinSize;
                _gridSize.highValue = ScreenGridOption.MaxSize;
                _gridSize.RegisterValueChangedCallback(OnGridSizeChanged);
            }
            _gridStrength?.RegisterValueChangedCallback(OnGridStrengthChanged);
            if (_gridGap != null)
            {
                _gridGap.lowValue = 0f;
                _gridGap.highValue = ScreenGridOption.MaxGap;
                _gridGap.RegisterValueChangedCallback(OnGridGapChanged);
            }
            if (_terminalColour != null)
            {
                _terminalNames.Clear();
                for (var i = 0; i < TerminalColourOption.ChoiceCount; i++) _terminalNames.Add(TerminalColourOption.ChoiceName(i));
                _terminalColour.choices = _terminalNames;
                _terminalColour.RegisterValueChangedCallback(OnTerminalColourChanged);
            }
            _hudLook.RegisterValueChangedCallback(OnHudLookChanged);
            _reduceEffects.RegisterValueChangedCallback(OnReduceEffectsChanged);
            _resume.clicked += Close;
            if (_hangar != null) _hangar.clicked += OpenHangar;
            if (_home != null) _home.clicked += OpenHome;

            _volumes.Clear();
            AddVolume("volume-master", AudioChannel.Master);
            AddVolume("volume-music", AudioChannel.Music);
            AddVolume("volume-effects", AudioChannel.Effects);
            AddVolume("volume-ui", AudioChannel.UI);
            AddVolume("volume-ambient", AudioChannel.Ambient);

            _tabs.Clear();
            for (var i = 0; i < TabNames.Length; i++)
            {
                var tab = _root.Q<Button>("tab-" + TabNames[i]);
                var group = _root.Q("group-" + TabNames[i]);
                if (tab == null || group == null) continue;
                var index = i;
                System.Action show = () => ShowTab(index);
                tab.clicked += show;
                _tabs.Add((tab, group, show));
            }
            ShowTab(_tab);

            _prompts = new InputPromptLabels(_root, _context.Prompts);
            _terminal = new TerminalColourBinding(_root, _context.TerminalColour);
            _safeFrame = new SafeFrameBinding(_root);
            _dragScroll = new DragScrollBinding(_root);
            _picker = new TerminalColourPicker(_root.Q("terminal-custom"), _context.TerminalColour);
            // Each number slider shows its value at its right (the colour picker has its own).
            _gridPreview = new ScreenGridBinding(_root.Q(className: "options__grid-preview-dots"), _context.ScreenGrid);
            _hudPreview = new HudPreview(_root.Q("hud-preview"), _context);
            _hudGroups = new HudGroupSettings(_root.Q("hud-groups"), _context);
            _keys = new KeyBindingSettings(_root.Q("key-bindings"), _context.Keys);
            _readouts = new SliderReadouts();
            _readouts.Add(_mouseSensitivity, SliderReadouts.Times);
            _readouts.Add(_gridSize, size => size + " PX");
            _readouts.Add(_gridGap, SliderReadouts.Percent);
            _readouts.Add(_gridStrength, SliderReadouts.Percent);
            foreach (var (slider, _) in _volumes) _readouts.Add(slider, SliderReadouts.Percent);
            SetOpen(IsOpen);
        }

        private void OnDisable()
        {
            if (_renderer != null) _renderer.UnregisterUIReloadCallback(OnUIReload);
            Unbind();
            if (IsOpen && !_context.IsDisposed) _context.MenuOpen = false;
            IsOpen = false;
        }

        private void Unbind()
        {
            if (_root == null) return;
            _prompts?.Dispose();
            _terminal?.Dispose();
            _terminal = null;
            _safeFrame?.Dispose();
            _dragScroll?.Dispose();
            _dragScroll = null;
            _safeFrame = null;
            _picker?.Dispose();
            _readouts?.Dispose();
            _readouts = null;
            _gridPreview?.Dispose();
            _gridPreview = null;
            _hudPreview?.Dispose();
            _hudPreview = null;
            _hudGroups?.Dispose();
            _hudGroups = null;
            _keys?.Dispose();
            _keys = null;
            _picker = null;
            _prompts = null;
            _mouseSteer.UnregisterValueChangedCallback(OnMouseSteerChanged);
            _mouseSensitivity.UnregisterValueChangedCallback(OnSensitivityChanged);
            _invertPitch.UnregisterValueChangedCallback(OnInvertPitchChanged);
            _defaultView.UnregisterValueChangedCallback(OnDefaultViewChanged);
            _hudLook.UnregisterValueChangedCallback(OnHudLookChanged);
            _terminalColour?.UnregisterValueChangedCallback(OnTerminalColourChanged);
            _gridSize?.UnregisterValueChangedCallback(OnGridSizeChanged);
            _gridStrength?.UnregisterValueChangedCallback(OnGridStrengthChanged);
            _gridGap?.UnregisterValueChangedCallback(OnGridGapChanged);
            _reduceEffects.UnregisterValueChangedCallback(OnReduceEffectsChanged);
            _resume.clicked -= Close;
            if (_hangar != null) _hangar.clicked -= OpenHangar;
            if (_home != null) _home.clicked -= OpenHome;
            foreach (var (slider, _) in _volumes) slider.UnregisterValueChangedCallback(OnVolumeChanged);
            foreach (var (tab, _, show) in _tabs) tab.clicked -= show;
            _tabs.Clear();
            _root = null;
        }

        private void Update()
        {
            if (TakesKeys) return;
            var escape = Keyboard.current != null && Keyboard.current.escapeKey.wasPressedThisFrame;
            var start = Gamepad.current != null && Gamepad.current.startButton.wasPressedThisFrame;
            if (toggleWithEscape && (escape || start) && _root != null) SetOpen(!IsOpen);
            // Shoulder buttons step through the tabs.
            if (IsOpen && Gamepad.current != null && _tabs.Count > 0)
            {
                if (Gamepad.current.rightShoulder.wasPressedThisFrame) ShowTab((_tab + 1) % _tabs.Count);
                if (Gamepad.current.leftShoulder.wasPressedThisFrame) ShowTab((_tab + _tabs.Count - 1) % _tabs.Count);
            }
        }

        public void Close()
        {
            if (_root != null) SetOpen(false);
        }

        /// <summary>Leave for the main menu (stops a local match).</summary>
        private void OpenHome()
        {
            IsOpen = false;
            _context.OpenHome();
        }

        /// <summary>Leave the match for the hangar (change the loadout). The cursor stays free there.</summary>
        private void OpenHangar()
        {
            IsOpen = false;
            _context.OpenHangar();
        }

        private void SetOpen(bool open)
        {
            IsOpen = open;
            _root.EnableInClassList(HiddenClass, !open);
            if (!_context.IsDisposed) _context.MenuOpen = open;
            if (_context.CameraRig != null) _context.CameraRig.SetCursorFree(open);
            if (!open)
            {
                _keys?.Cancel();
                return;
            }

            // Show the saved values each time it opens.
            var input = _context.InputOptions;
            _mouseSteer.SetValueWithoutNotify(_steerNames[Mathf.Clamp(input.MouseSteerIndex, 0, _steerNames.Count - 1)]);
            _mouseSensitivity.SetValueWithoutNotify(input.MouseSensitivity);
            _invertPitch.SetValueWithoutNotify(input.InvertPitch);
            ShowDefaultView();
            _hudLook.SetValueWithoutNotify(_presetNames[Mathf.Clamp((int)_context.HudLook.Preset, 0, _presetNames.Count - 1)]);
            _terminalColour?.SetValueWithoutNotify(TerminalColourOption.ChoiceName(_context.TerminalColour.Index));
            _picker?.Refresh();
            _gridSize?.SetValueWithoutNotify(_context.ScreenGrid.Size);
            _gridStrength?.SetValueWithoutNotify(_context.ScreenGrid.Strength);
            _reduceEffects.SetValueWithoutNotify(_context.HudLook.ReduceEffects);
            foreach (var (slider, channel) in _volumes) slider.SetValueWithoutNotify(_context.Audio.GetVolume(channel));
            _hudGroups?.Refresh();
            _gridGap?.SetValueWithoutNotify(_context.ScreenGrid.Gap);
            _readouts?.Refresh();
            _hangar?.EnableInClassList(ButtonHiddenClass, !_context.CanOpenHangar);
            _home?.EnableInClassList(ButtonHiddenClass, !_context.CanOpenHome);
            _resume.Focus();
        }

        /// <summary>One settings group at a time (the menu stays inside the screen); remembered while the scene lives.</summary>
        private void ShowTab(int index)
        {
            if (_tabs.Count == 0) return;
            _tab = Mathf.Clamp(index, 0, _tabs.Count - 1);
            for (var i = 0; i < _tabs.Count; i++)
            {
                _tabs[i].Tab.EnableInClassList(TabOnClass, i == _tab);
                _tabs[i].Group.EnableInClassList(GroupHiddenClass, i != _tab);
            }
        }

        private void AddVolume(string elementName, AudioChannel channel)
        {
            var slider = _root.Q<Slider>(elementName);
            if (slider == null) return;
            slider.userData = channel;
            slider.RegisterValueChangedCallback(OnVolumeChanged);
            _volumes.Add((slider, channel));
        }


        private void OnMouseSteerChanged(ChangeEvent<string> evt)
        {
            var index = _steerNames.IndexOf(evt.newValue);
            if (index >= 0) _context.InputOptions.MouseSteerIndex = index;
        }

        private void OnSensitivityChanged(ChangeEvent<float> evt) => _context.InputOptions.MouseSensitivity = evt.newValue;

        private void OnInvertPitchChanged(ChangeEvent<bool> evt) => _context.InputOptions.InvertPitch = evt.newValue;

        /// <summary>Lists the camera views and shows the saved one. Hidden when there is no rig or only one view.</summary>
        private void ShowDefaultView()
        {
            _viewNames.Clear();
            var rig = _context.CameraRig;
            var current = -1;
            if (rig != null)
            {
                var views = rig.ActiveSettings.Views;
                var wanted = rig.DefaultView;
                foreach (var view in views)
                {
                    if (view == null) continue;
                    if (view.Name == wanted) current = _viewNames.Count;
                    _viewNames.Add(view.Name.ToUpperInvariant());
                }
            }
            _defaultView.choices = _viewNames;
            _defaultView.style.display = _viewNames.Count > 1 ? DisplayStyle.Flex : DisplayStyle.None;
            if (_viewNames.Count > 0) _defaultView.SetValueWithoutNotify(_viewNames[Mathf.Max(current, 0)]);
        }

        /// <summary>Saved for the next match; the current view does not change (C / gamepad Y does that).</summary>
        private void OnDefaultViewChanged(ChangeEvent<string> evt)
        {
            var rig = _context.CameraRig;
            if (rig == null) return;
            foreach (var view in rig.ActiveSettings.Views)
                if (view != null && view.Name.ToUpperInvariant() == evt.newValue) rig.DefaultView = view.Name;
        }

        private void OnHudLookChanged(ChangeEvent<string> evt)
        {
            var index = _presetNames.IndexOf(evt.newValue);
            if (index >= 0) _context.HudLook.Preset = (HudLookPreset)index;
        }

        private void OnReduceEffectsChanged(ChangeEvent<bool> evt) => _context.HudLook.ReduceEffects = evt.newValue;

        /// <summary>The home screen's dot grid follows at once (<see cref="ScreenGridBinding"/>); saved.</summary>
        private void OnGridSizeChanged(ChangeEvent<int> evt) => _context.ScreenGrid.Size = evt.newValue;

        private void OnGridStrengthChanged(ChangeEvent<float> evt) => _context.ScreenGrid.Strength = evt.newValue;

        private void OnGridGapChanged(ChangeEvent<float> evt) => _context.ScreenGrid.Gap = evt.newValue;

        /// <summary>Every screen takes it at once (<see cref="TerminalColourBinding"/>); saved.</summary>
        private void OnTerminalColourChanged(ChangeEvent<string> evt)
        {
            var index = _terminalNames.IndexOf(evt.newValue);
            if (index >= 0) _context.TerminalColour.Index = index;
        }

        private void OnVolumeChanged(ChangeEvent<float> evt)
        {
            if (evt.target is Slider { userData: AudioChannel channel })
                _context.Audio.SetVolume(channel, evt.newValue);
        }
    }
}
