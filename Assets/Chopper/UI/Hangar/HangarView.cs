using System.Collections.Generic;
using Chopper.Presentation.Bridge;
using Chopper.Presentation.Hangar;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace Chopper.UI.Hangar
{
    /// <summary>
    /// Shows the <see cref="HangarModel"/> in <c>Hangar.uxml</c> (plan section 5, "New layout").
    /// <list type="bullet">
    /// <item>Overview: a callout card per socket, linked by a line to the socket on screen (from the
    /// <see cref="HangarStage"/> each frame); chassis cards and saved builds on the left; slot tiles along the bottom.
    /// A card or a tile opens the slot.</item>
    /// <item>Slot open: "SELECT &lt;SLOT&gt;", the hovered (else fitted) module's detail on the left, the slot's modules as
    /// tiles along the bottom (hover = stat preview, click = fit). Back, Escape or gamepad B closes it.</item>
    /// <item>Always: stats float on the right (big numbers and bars with the before/after change), skin, launch.</item>
    /// <item>Pilot: the PILOT card opens the select screen (<see cref="PilotSelectView"/>).</item>
    /// </list>
    /// Rebuilds on <see cref="HangarModel.Changed"/>; on <see cref="HangarModel.StatsChanged"/> only the stats and the
    /// detail change (so hovering does not rebuild the tiles under the pointer).
    /// </summary>
    [RequireComponent(typeof(PanelRenderer))]
    public sealed class HangarView : MonoBehaviour
    {
        private const string SelectedClass = "hangar-tile--selected";
        private const string FittedClass = "hangar-tile--fitted";
        private const string SkinSelectedClass = "hangar-skin--selected";
        private const string SkinLockedClass = "hangar-skin--locked";
        /// <summary>Colour bands in a skin swatch (patterns have up to four colours).</summary>
        private const int MaxSwatchColours = 4;
        private const string EmptyClass = "hangar-tile--empty";
        private const string LockedClass = "hangar-tile--locked";
        private const string MarkEquippedClass = "hangar-tile__mark--equipped";
        private const string MarkLockedClass = "hangar-tile__mark--locked";
        /// <summary>No state: the tag keeps its space (names stay at the same height) but does not show.</summary>
        private const string HiddenMarkClass = "hangar-tile__mark--none";
        private const string ActiveCardClass = "hangar-chassis--active";
        private const string CalloutEmptyClass = "hangar-callout--empty";
        private const string CalloutRightClass = "hangar-callout--right";
        private const string WorseClass = "hangar-stat__delta--worse";
        private const string BetterValueClass = "hangar-headline__value--better";
        private const string WorseValueClass = "hangar-headline__value--worse";
        private const string OverClass = "hangar-stat--over";
        private const string CancelClass = "hangar__button--cancel";
        private const string HiddenClass = "hangar--hidden";
        private const string TagEquippedClass = "hangar__tag--equipped";
        private const string TagLockedClass = "hangar__tag--locked";
        private const string FindMatchText = "[ FIND MATCH ]";
        private const string CancelSearchText = "[ CANCEL SEARCH ]";
        private const string NoPreset = "-";
        /// <summary>Pixels between the chopper's widest socket and the card column.</summary>
        private const float CalloutReach = 70f;
        private const float CalloutGap = 6f;
        /// <summary>Pixels between the chopper's outline and the card columns.</summary>
        private const float CalloutClearance = 16f;
        /// <summary>Pixels the side columns take (margin + 380 px column + a gap): cards stay between them.</summary>
        private const float SideColumn = 418f;
        /// <summary>Pixels the cards keep from the left edge (the page margin).</summary>
        private const float LeftMargin = 28f;
        /// <summary>Gamepad right stick dead zone for turning the chopper.</summary>
        private const float StickDeadZone = 0.15f;

        [SerializeField, Tooltip("Scene presentation bridge; it owns the hangar model.")]
        private PresentationBridge bridge;
        [SerializeField, Tooltip("The 3D view: gives the socket positions on screen for the callouts.")]
        private HangarStage stage;

        private HangarModel _model;
        private PanelRenderer _renderer;
        private VisualElement _root;
        private VisualElement _callouts;
        private CalloutLines _calloutLines;
        private VisualElement _overviewPanel;
        private VisualElement _focusPanel;
        private Label _chassisName;
        private Label _chassisDescription;
        private VisualElement _chassisGrid;
        private ChassisShopView _shop;
        /// <summary>The wireframe setting before the shop forced it on (restored when the shop closes).</summary>
        private bool _wireframeBeforeShop;
        private DropdownField _preset;
        private TextField _presetName;
        private Button _presetSave;
        private Button _presetRename;
        private Button _presetDelete;
        private Button _back;
        private Label _focusTitle;
        private Label _detailName;
        private Label _detailDescription;
        private Label _detailState;
        private Label _detailWeight;
        private VisualElement _headline;
        private VisualElement _stats;
        private VisualElement _weaponBlock;
        private VisualElement _weaponStats;
        private Label _weaponTitle;
        private VisualElement _weightRow;
        private VisualElement _weightFill;
        private VisualElement _weightDelta;
        private Label _weightText;
        private VisualElement _skins;
        private Button _wireframe;
        private Label _tilesTitle;
        private VisualElement _tiles;
        private Label _error;
        private Button _launch;
        private DropdownField _trainingMap;
        private Button _findMatch;
        private Button _home;
        private Label _matchStatus;
        /// <summary>Unscaled time the current search started; -1 when not searching.</summary>
        private float _searchStart = -1f;
        private int _shownSeconds = -1;
        /// <summary>Preset picked in the dropdown (-1 = none); the target of rename and delete.</summary>
        private int _presetIndex = -1;
        /// <summary>The left mouse button went down on the empty view (not on UI) and is still held.</summary>
        private bool _dragging;
        private readonly List<(VisualElement Fill, VisualElement Delta, Label Text)> _bars = new();
        private readonly List<(Label Value, Label Unit)> _headlines = new();
        private readonly List<Callout> _cards = new();
        /// <summary>Overview slot tiles by slot index (empty when a slot is open).</summary>
        private readonly List<VisualElement> _slotTiles = new();
        /// <summary>The slot whose tile or card is hovered or focused: both light up, with its line (-1 = none).</summary>
        private int _linkedSlot = -1;
        private const string CalloutLinkedClass = "hangar-callout--linked";
        private const string TileLinkedClass = "hangar-tile--linked";
        private readonly List<int> _left = new();
        private readonly List<int> _right = new();

        private sealed class Callout
        {
            public Button Card;
            /// <summary>The socket on screen at the turntable's starting pose (panel space).</summary>
            public Vector2 Rest;
            public Vector2 Position;
            public bool Visible;
            public bool Right;
        }

        /// <summary>Editor only: used by the setup tool.</summary>
        public void SetBridge(PresentationBridge value) => bridge = value;

        /// <summary>Editor only: used by the setup tool.</summary>
        public void SetStage(HangarStage value) => stage = value;

        private PilotSelectView _pilots;
        private InputPromptLabels _prompts;
        private TerminalColourBinding _terminal;
        private IconGlitchBinding _iconGlitch;
        /// <summary>Keeps the content in a centred 16:9 frame on wide screens.</summary>
        private SafeFrameBinding _safeFrame;
        /// <summary>Every list on the screen can be grabbed and dragged (owner, 9 Dec).</summary>
        private DragScrollBinding _dragScroll;

        private void OnEnable()
        {
            if (bridge == null)
            {
                Debug.LogError($"{name}: no presentation bridge set. Run Chopper → Setup, step 7.", this);
                enabled = false;
                return;
            }
            _model = bridge.Context.Hangar;
            if (_model == null)
            {
                Debug.LogError($"{name}: the game config has no loadout catalog. Run Chopper → Setup.", this);
                enabled = false;
                return;
            }
            if (stage == null) stage = FindAnyObjectByType<HangarStage>();
            if (stage == null) Debug.LogWarning($"{name}: no hangar stage set: no callouts. Run Chopper → Setup, step 7.", this);
            _model.Changed += Refresh;
            _model.StatsChanged += RefreshStats;
            _renderer = GetComponent<PanelRenderer>();
            _renderer.RegisterUIReloadCallback(OnUIReload);
        }

        private void OnDisable()
        {
            if (_model != null)
            {
                _model.Changed -= Refresh;
                _model.StatsChanged -= RefreshStats;
            }
            if (_renderer != null) _renderer.UnregisterUIReloadCallback(OnUIReload);
            Unbind();
        }

        private void OnUIReload(PanelRenderer panelRenderer, VisualElement rootElement, int version)
        {
            Unbind();
            _root = rootElement?.Q("hangar");
            if (_root == null) return;
            _callouts = _root.Q("callouts");
            _calloutLines = _root.Q<CalloutLines>("callout-lines");
            _overviewPanel = _root.Q("overview-panel");
            _focusPanel = _root.Q("focus-panel");
            _chassisName = _root.Q<Label>("chassis-name");
            _chassisDescription = _root.Q<Label>("chassis-description");
            _chassisGrid = _root.Q("chassis-grid");
            _preset = _root.Q<DropdownField>("preset");
            _presetName = _root.Q<TextField>("preset-name");
            _presetSave = _root.Q<Button>("preset-save");
            _presetRename = _root.Q<Button>("preset-rename");
            _presetDelete = _root.Q<Button>("preset-delete");
            _back = _root.Q<Button>("back");
            _focusTitle = _root.Q<Label>("focus-title");
            _detailName = _root.Q<Label>("detail-name");
            _detailDescription = _root.Q<Label>("detail-description");
            _detailState = _root.Q<Label>("detail-state");
            _detailWeight = _root.Q<Label>("detail-weight");
            _headline = _root.Q("stats-headline");
            _stats = _root.Q("stats");
            _weaponBlock = _root.Q("weapon-block");
            _weaponStats = _root.Q("weapon-stats");
            _weaponTitle = _root.Q<Label>("weapon-title");
            _weightRow = _root.Q("weight-track").parent;
            _weightFill = _root.Q("weight-fill");
            _weightDelta = _root.Q("weight-delta");
            _weightText = _root.Q<Label>("weight-text");
            _skins = _root.Q("skins");
            _wireframe = _root.Q<Button>("wireframe");
            if (_wireframe != null) _wireframe.clicked += OnWireframe;
            _tilesTitle = _root.Q<Label>("tiles-title");
            _tiles = _root.Q("tiles");
            _error = _root.Q<Label>("error");
            _launch = _root.Q<Button>("launch");
            _trainingMap = _root.Q<DropdownField>("training-map");
            _findMatch = _root.Q<Button>("find-match");
            _home = _root.Q<Button>("home");
            _matchStatus = _root.Q<Label>("match-status");

            _preset.RegisterValueChangedCallback(OnPresetChanged);
            _presetSave.clicked += OnPresetSave;
            _presetRename.clicked += OnPresetRename;
            _presetDelete.clicked += OnPresetDelete;
            _back.clicked += OnBack;
            _launch.clicked += OnLaunch;
            _trainingMap?.RegisterValueChangedCallback(OnTrainingMapChanged);
            _findMatch.clicked += OnFindMatch;
            if (_home != null)
            {
                _home.clicked += OnHome;
                _home.EnableInClassList(HiddenClass, !bridge.Context.CanOpenHome);
            }
            _model.MatchStatusChanged += RefreshMatch;
            _pilots = new PilotSelectView(_root, _model.Pilots, bridge.Context);
            _shop = new ChassisShopView(_root, _model, bridge.Context, Hologram, () => (_model.Searching ? _findMatch : _launch)?.Focus());
            _prompts = new InputPromptLabels(_root, bridge.Context.Prompts);
            _terminal = new TerminalColourBinding(_root, bridge.Context.TerminalColour);
            _iconGlitch = new IconGlitchBinding(_root, bridge.Context.HudLook);
            _safeFrame = new SafeFrameBinding(_root);
            _dragScroll = new DragScrollBinding(_root);
            Refresh();
            _launch.Focus();
        }

        private void Unbind()
        {
            if (_root == null) return;
            _preset.UnregisterValueChangedCallback(OnPresetChanged);
            if (_wireframe != null) _wireframe.clicked -= OnWireframe;
            _presetSave.clicked -= OnPresetSave;
            _presetRename.clicked -= OnPresetRename;
            _presetDelete.clicked -= OnPresetDelete;
            _back.clicked -= OnBack;
            _launch.clicked -= OnLaunch;
            _trainingMap?.UnregisterValueChangedCallback(OnTrainingMapChanged);
            _findMatch.clicked -= OnFindMatch;
            if (_home != null) _home.clicked -= OnHome;
            _model.MatchStatusChanged -= RefreshMatch;
            _pilots?.Dispose();
            _pilots = null;
            _shop?.Dispose();
            _shop = null;
            _prompts?.Dispose();
            _terminal?.Dispose();
            _terminal = null;
            _iconGlitch?.Dispose();
            _iconGlitch = null;
            _safeFrame?.Dispose();
            _dragScroll?.Dispose();
            _dragScroll = null;
            _safeFrame = null;
            _prompts = null;
            _cards.Clear();
            _root = null;
        }

        private void Update()
        {
            var escape = Keyboard.current != null && Keyboard.current.escapeKey.wasPressedThisFrame;
            var back = Gamepad.current != null && Gamepad.current.buttonEast.wasPressedThisFrame;
            if (escape || back)
            {
                // Back out of a slot first: the loadout can be changed while a search runs.
                if (_model.Back()) (_model.Searching ? _findMatch : _launch)?.Focus();
                else if (_model.Searching) _model.CancelSearch();
                // Overview, no search: back to the main menu.
                else OnHome();
            }
            _shop?.Update();
            TickSearchTime();
            TurnChopper();
            PlaceCallouts();
        }

        /// <summary>
        /// Mouse drag on the empty view (not on a panel, card or tile) turns the chopper; so does the gamepad right
        /// stick.
        /// </summary>
        private void TurnChopper()
        {
            if (stage == null) return;
            var mouse = Mouse.current;
            if (mouse != null)
            {
                if (mouse.leftButton.wasPressedThisFrame && !PointerOverUI(mouse.position.ReadValue())) _dragging = true;
                if (!mouse.leftButton.isPressed) _dragging = false;
                if (_dragging) stage.Drag(mouse.delta.ReadValue().x);
            }
            else _dragging = false;
            stage.Holding = _dragging;

            var pad = Gamepad.current;
            if (pad == null) return;
            var axis = pad.rightStick.ReadValue().x;
            if (Mathf.Abs(axis) > StickDeadZone) stage.Steer(axis);
        }

        /// <summary>True when the screen point (pixels, y up) is on a hangar control or panel.</summary>
        private bool PointerOverUI(Vector2 screen)
        {
            if (_root?.panel == null) return false;
            var point = RuntimePanelUtils.ScreenToPanel(_root.panel, new Vector2(screen.x, Screen.height - screen.y));
            var picked = _root.panel.Pick(point);
            return picked != null && picked != _root && _root.Contains(picked);
        }

        /// <summary>Updates the elapsed search time once a second.</summary>
        private void TickSearchTime()
        {
            if (_root == null || _searchStart < 0f) return;
            var seconds = (int)(Time.unscaledTime - _searchStart);
            if (seconds == _shownSeconds) return;
            _shownSeconds = seconds;
            _matchStatus.text = $"{_model.MatchStatus} {seconds / 60}:{seconds % 60:00}";
        }

        private void Refresh()
        {
            if (_root == null) return;
            var focused = _model.FocusedSlot != HangarModel.Overview;
            _overviewPanel.EnableInClassList(HiddenClass, focused);
            _focusPanel.EnableInClassList(HiddenClass, !focused);
            _callouts.EnableInClassList(HiddenClass, focused);
            // The shop is a showroom over the pad: the overview, columns and slot row step aside.
            _root.EnableInClassList("hangar--shopping", _model.ShopOpen);

            _chassisName.text = _model.ChassisIndex < _model.ChassisNames.Count ? _model.ChassisNames[_model.ChassisIndex] : "";
            _chassisDescription.text = _model.ChassisDescription;
            _focusTitle.text = focused ? $"SELECT {_model.FocusTitle}" : "";
            BuildChassisCards();
            BuildPresets();
            BuildCallouts();
            BuildTiles();
            BuildStats();
            RefreshDetail();
            _shop?.Refresh();

            BuildSkins();
            BuildTrainingMaps();
            _error.text = _model.Error;
            RefreshMatch();
        }

        /// <summary>
        /// While a search runs: training is off, FIND MATCH becomes CANCEL SEARCH, and the status line shows the step
        /// and the time searched. The rest of the hangar stays usable.
        /// </summary>
        private void RefreshMatch()
        {
            if (_root == null) return;
            var searching = _model.Searching;
            if (searching && _searchStart < 0f) _searchStart = Time.unscaledTime;
            if (!searching) _searchStart = -1f;
            _shownSeconds = -1;
            _launch.SetEnabled(_model.CanLaunch && !searching);
            _findMatch.SetEnabled(searching || _model.CanLaunch);
            _findMatch.text = searching ? CancelSearchText : FindMatchText;
            _findMatch.EnableInClassList(CancelClass, searching);
            _matchStatus.text = _model.MatchStatus;
            TickSearchTime();
        }

        // ---- Overview: chassis cards and saved builds ----

        /// <summary>
        /// One column per class (owner, 1 Dec 2026): the class card (click shows the class), and under it the brand the
        /// class is set to (mark, maker, name, CHANGE ›): click opens the chassis bay on that class.
        /// </summary>
        private void BuildChassisCards()
        {
            _chassisGrid.Clear();
            for (var i = 0; i < _model.ClassCards.Count; i++)
            {
                var index = i;
                var data = _model.ClassCards[i];
                var column = new VisualElement();
                column.AddToClassList("hangar-class");

                var card = new Button(() => _model.SelectClass(index));
                card.AddToClassList("hangar-chassis");
                card.EnableInClassList(ActiveCardClass, i == _model.ClassIndex);
                // Top: name, and the class mastery as a small badge on the right.
                var head = new VisualElement { pickingMode = PickingMode.Ignore };
                head.AddToClassList("hangar-chassis__head");
                head.Add(Text(data.Name, "hangar-chassis__name", title: true));
                if (data.Mastery > 0) head.Add(Text($"MST {data.Mastery}", "hangar-chassis__badge"));
                card.Add(head);

                // Below: the stats as number + caption cells.
                var stats = new VisualElement { pickingMode = PickingMode.Ignore };
                stats.AddToClassList("hangar-chassis__stats");
                stats.Add(Stat(data.Slots, "SLOTS"));
                stats.Add(Stat(data.Weight, "KG MAX"));
                card.Add(stats);
                column.Add(card);

                if (i < _model.ClassBrands.Count) column.Add(BrandStrip(index, _model.ClassBrands[i], i == _model.ClassIndex));
                _chassisGrid.Add(column);
            }
        }

        /// <summary>The brand a class is set to, under its card: opens the shop.</summary>
        private Button BrandStrip(int classIndex, HangarBrandRow brand, bool active)
        {
            var strip = new Button(() =>
            {
                var context = bridge != null ? bridge.Context : null;
                if (context?.Sounds != null && context.Sounds.UIClick != null) context.Audio.Play(context.Sounds.UIClick);
                _model.OpenShop(classIndex);
            });
            strip.AddToClassList("hangar-brand");
            strip.EnableInClassList("hangar-brand--active", active);

            var mark = new VisualElement { pickingMode = PickingMode.Ignore };
            mark.AddToClassList("hangar-brand__mark");
            if (brand.Mark != null) mark.style.backgroundImage = new StyleBackground(brand.Mark);
            else mark.AddToClassList("hangar-brand__mark--none");
            strip.Add(mark);

            var text = new VisualElement { pickingMode = PickingMode.Ignore };
            text.AddToClassList("hangar-brand__text");
            text.Add(Text(brand.Maker, "hangar-brand__maker"));
            text.Add(Text(brand.Name, "hangar-brand__name", title: true));
            strip.Add(text);
            strip.Add(Text("CHANGE", "hangar-brand__shop"));
            var arrow = Icon("hangar-brand__arrow", "ui-icon--arrow");
            arrow.AddToClassList("ui-icon--flip");
            strip.Add(arrow);
            return strip;
        }
        /// <summary>Training map list (online matches get a random map from the server). Hidden with no maps.</summary>
        private void BuildTrainingMaps()
        {
            if (_trainingMap == null) return;
            var names = _model.TrainingMapNames;
            _trainingMap.style.display = names.Count > 0 ? DisplayStyle.Flex : DisplayStyle.None;
            if (names.Count == 0) return;
            _trainingMap.choices = new List<string>(names);
            _trainingMap.SetValueWithoutNotify(names[Mathf.Clamp(_model.TrainingMapIndex, 0, names.Count - 1)]);
            _trainingMap.SetEnabled(!_model.Searching);
        }

        private void OnTrainingMapChanged(ChangeEvent<string> evt) => _model.SetTrainingMap(_trainingMap.index);

        private void BuildPresets()
        {
            var choices = new List<string> { NoPreset };
            choices.AddRange(_model.PresetNames);
            _preset.choices = choices;
            if (_presetIndex >= _model.PresetNames.Count) _presetIndex = -1;
            _preset.SetValueWithoutNotify(_presetIndex >= 0 ? _model.PresetNames[_presetIndex] : NoPreset);
            _presetRename.SetEnabled(_presetIndex >= 0);
            _presetDelete.SetEnabled(_presetIndex >= 0);
        }

        private void OnPresetChanged(ChangeEvent<string> evt)
        {
            _presetIndex = -1;
            for (var i = 0; i < _model.PresetNames.Count; i++)
                if (_model.PresetNames[i] == evt.newValue) _presetIndex = i;
            if (_presetIndex < 0)
            {
                BuildPresets();
                return;
            }
            _presetName.SetValueWithoutNotify(_model.PresetNames[_presetIndex]);
            _model.ApplyPreset(_presetIndex);
        }

        /// <summary>Saves under the typed name, else over the picked preset, else as "BUILD n".</summary>
        private void OnPresetSave()
        {
            var name = _presetName.value;
            if (string.IsNullOrWhiteSpace(name))
                name = _presetIndex >= 0 ? _model.PresetNames[_presetIndex] : $"BUILD {_model.PresetNames.Count + 1}";
            var index = _model.SavePreset(name);
            if (index < 0) return;
            _presetIndex = index;
            _presetName.SetValueWithoutNotify(_model.PresetNames[index]);
            BuildPresets();
        }

        private void OnPresetRename()
        {
            if (_presetIndex < 0 || !_model.RenamePreset(_presetIndex, _presetName.value)) return;
            _presetName.SetValueWithoutNotify(_model.PresetNames[_presetIndex]);
            BuildPresets();
        }

        private void OnPresetDelete()
        {
            if (_presetIndex < 0) return;
            var index = _presetIndex;
            _presetIndex = -1;
            _presetName.SetValueWithoutNotify("");
            _model.DeletePreset(index);
        }

        // ---- Callouts: a card per slot, placed beside the chopper each frame ----

        private void BuildCallouts()
        {
            foreach (var callout in _cards) callout.Card.RemoveFromHierarchy();
            _cards.Clear();
            for (var i = 0; i < _model.Slots.Count; i++)
            {
                var slot = i;
                var row = _model.Slots[i];
                var card = new Button(() => _model.FocusSlot(slot));
                card.AddToClassList("hangar-callout");
                card.EnableInClassList(CalloutEmptyClass, row.Empty);
                card.Add(Text(row.Label, "hangar-callout__slot"));
                if (row.Empty) card.Add(Icon("hangar-callout__icon", "ui-icon--plus"));
                else card.Add(Text(row.Module, "hangar-callout__module"));
                card.style.position = Position.Absolute;
                card.style.visibility = Visibility.Hidden;
                _callouts.Add(card);
                _cards.Add(new Callout { Card = card });
                LinkSlot(card, slot);
            }
            ShowLinkedSlot(_linkedSlot);
        }

        /// <summary>
        /// Cards in two columns beside the chopper, laid out for the turntable's starting pose, so they stay still
        /// while the chopper turns (owner): only the lines move, from each card to its socket now. A socket left of
        /// the centre (at rest) gets a card on the left, else on the right; each column keeps the sockets'
        /// top-to-bottom order without overlap. A socket behind the camera hides only its line.
        /// </summary>
        private void PlaceCallouts()
        {
            if (_root == null || _calloutLines == null) return;
            _calloutLines.ClearLines();
            if (stage == null || _model.FocusedSlot != HangarModel.Overview || _cards.Count == 0) return;
            var size = _callouts.layout.size;
            if (size.x <= 0f || size.y <= 0f) return;

            var centre = ToPanel(stage.CentreViewportPoint, size);
            var reach = 0f;
            _left.Clear();
            _right.Clear();
            for (var i = 0; i < _cards.Count; i++)
            {
                var callout = _cards[i];
                callout.Visible = stage.TryGetSlotRestViewportPoint(i, out var rest);
                if (!callout.Visible) continue;
                callout.Rest = ToPanel(rest, size);
                reach = Mathf.Max(reach, Mathf.Abs(callout.Rest.x - centre.x));
                callout.Right = callout.Rest.x >= centre.x;
                (callout.Right ? _right : _left).Add(i);
            }
            reach += CalloutReach;
            // Off the chopper where the screen allows (owner): columns just outside its outline at any yaw.
            var leftEdge = centre.x - reach;
            var rightEdge = centre.x + reach;
            if (stage.TryGetChopperViewportSpan(out var spanLeft, out var spanRight))
            {
                leftEdge = spanLeft * size.x - CalloutClearance;
                rightEdge = spanRight * size.x + CalloutClearance;
            }

            Stack(_left, leftEdge, size);
            Stack(_right, rightEdge, size);

            foreach (var callout in _cards)
            {
                var card = callout.Card;
                card.style.visibility = callout.Visible ? Visibility.Visible : Visibility.Hidden;
                if (!callout.Visible) continue;
                card.style.left = callout.Position.x;
                card.style.top = callout.Position.y;
                card.EnableInClassList(CalloutRightClass, callout.Right);

                if (!stage.TryGetSlotViewportPoint(_cards.IndexOf(callout), out var socket)) continue;
                var height = card.layout.height > 0f ? card.layout.height : 0f;
                var width = card.layout.width > 0f ? card.layout.width : 0f;
                var edge = new Vector2(callout.Right ? callout.Position.x : callout.Position.x + width, callout.Position.y + height * 0.5f);
                _calloutLines.AddLine(ToPanel(socket, size), edge, _cards.IndexOf(callout) == _linkedSlot);
            }
            _calloutLines.Commit();
        }

        /// <summary>One column: cards in rest-socket order, pushed down so they do not overlap, kept on screen.</summary>
        private void Stack(List<int> column, float edge, Vector2 size)
        {
            column.Sort((a, b) => _cards[a].Rest.y.CompareTo(_cards[b].Rest.y));
            var next = float.MinValue;
            foreach (var index in column)
            {
                var callout = _cards[index];
                var card = callout.Card.layout;
                var width = card.width > 0f ? card.width : 0f;
                var height = card.height > 0f ? card.height : 0f;
                var x = callout.Right ? edge : edge - width;
                var y = Mathf.Max(callout.Rest.y - height * 0.5f, next);
                // Left: only the page margin (the chassis panel is a header now); right: the stats column.
                var right = Mathf.Max(LeftMargin, size.x - Mathf.Min(SideColumn, size.x * 0.5f) - width);
                x = Mathf.Clamp(x, LeftMargin, right);
                y = Mathf.Clamp(y, 0f, Mathf.Max(0f, size.y - height));
                callout.Position = new Vector2(x, y);
                next = y + height + CalloutGap;
            }
        }

        /// <summary>Shop open: the chopper on the pad shows as a wireframe hologram; closed: back to the player's setting.</summary>
        private void Hologram(bool on)
        {
            if (stage == null) return;
            if (on) _wireframeBeforeShop = stage.WireframeShown;
            stage.WireframeShown = on || _wireframeBeforeShop;
            if (_wireframe != null) _wireframe.text = stage.WireframeShown ? "WIREFRAME: ON" : "WIREFRAME: OFF";
        }

        /// <summary>Wireframe over the paint on or off.</summary>
        private void OnWireframe()
        {
            if (stage == null) return;
            stage.WireframeShown = !stage.WireframeShown;
            _wireframe.text = stage.WireframeShown ? "WIREFRAME: ON" : "WIREFRAME: OFF";
        }

        /// <summary>Hover or focus on a slot tile or callout card lights up the other one too (owner, 27 Nov).</summary>
        private void LinkSlot(VisualElement element, int slot)
        {
            element.RegisterCallback<PointerEnterEvent>(_ => ShowLinkedSlot(slot));
            element.RegisterCallback<FocusInEvent>(_ => ShowLinkedSlot(slot));
            element.RegisterCallback<PointerLeaveEvent>(_ => { if (_linkedSlot == slot) ShowLinkedSlot(-1); });
            element.RegisterCallback<FocusOutEvent>(_ => { if (_linkedSlot == slot) ShowLinkedSlot(-1); });
        }

        private void ShowLinkedSlot(int slot)
        {
            _linkedSlot = slot;
            for (var i = 0; i < _cards.Count; i++) _cards[i].Card.EnableInClassList(CalloutLinkedClass, i == slot);
            for (var i = 0; i < _slotTiles.Count; i++) _slotTiles[i].EnableInClassList(TileLinkedClass, i == slot);
        }

        private static Vector2 ToPanel(Vector2 viewport, Vector2 size) => new(viewport.x * size.x, (1f - viewport.y) * size.y);

        // ---- Tiles: slots in the overview, the slot's modules when a slot is open ----

        private void BuildTiles()
        {
            _tiles.Clear();
            _slotTiles.Clear();
            var focused = _model.FocusedSlot != HangarModel.Overview;
            _tilesTitle.text = focused ? $"// {_model.FocusTitle}" : "// SLOTS";
            if (!focused)
            {
                for (var i = 0; i < _model.Slots.Count; i++)
                {
                    var slot = i;
                    var row = _model.Slots[i];
                    var tile = row.Empty
                        ? Tile(i, row.Label, null, null, "SELECT MODULE", () => _model.FocusSlot(slot))
                        : Tile(i, row.Label, row.Icon, null, row.Module, () => _model.FocusSlot(slot));
                    tile.EnableInClassList(EmptyClass, row.Empty);
                    _tiles.Add(tile);
                    _slotTiles.Add(tile);
                    LinkSlot(tile, slot);
                }
                ShowLinkedSlot(_linkedSlot);
                return;
            }

            for (var i = 0; i < _model.Options.Count; i++)
            {
                var option = i;
                var row = _model.Options[i];
                // One state picture per tile: a padlock or a tick. The detail panel says it in words.
                var state = row.Locked ? "ui-icon--locked" : row.Fitted ? "ui-icon--tick" : null;
                var tile = Tile(i, $"{row.Cost} KG", row.Icon, state, row.Name, () => _model.Fit(option), "ui-icon--error");
                tile.EnableInClassList(FittedClass, row.Fitted);
                tile.EnableInClassList(LockedClass, row.Locked);
                tile.EnableInClassList(EmptyClass, row.Empty);
                tile.RegisterCallback<PointerEnterEvent>(_ => _model.Hover(option));
                tile.RegisterCallback<PointerLeaveEvent>(_ => _model.Hover(-1));
                tile.RegisterCallback<FocusInEvent>(_ => _model.Hover(option));
                _tiles.Add(tile);
            }
        }

        /// <summary>
        /// A square tile: corner text, the module's picture in the middle (without one: <paramref name="emptyClass"/>), the name at the
        /// bottom. <paramref name="stateClass"/>: a small tick or padlock beside the picture (null = none). Top right: the
        /// tile number in the dot font (decoration only).
        /// </summary>
        private static Button Tile(int index, string corner, Texture2D icon, string stateClass, string name, System.Action onClick,
            string emptyClass = "ui-icon--plus")
        {
            var tile = new Button(onClick);
            tile.AddToClassList("hangar-tile");
            var serial = Text($"{index + 1:00}", "chopper-deco-dot");
            serial.AddToClassList("hangar-tile__serial");
            tile.Add(serial);
            tile.Add(Text(corner, "hangar-tile__corner"));
            var picture = Icon("hangar-tile__icon", icon == null ? emptyClass : null);
            if (icon != null) picture.style.backgroundImage = new StyleBackground(icon);
            tile.Add(picture);
            if (stateClass != null) tile.Add(Icon("hangar-tile__state", stateClass));
            // A part chain tier shares its first tier's picture: the bars tell them apart.
            if (name.EndsWith(" MK III")) tile.Add(Icon("hangar-tile__tier", "ui-icon--mk3"));
            else if (name.EndsWith(" MK II")) tile.Add(Icon("hangar-tile__tier", "ui-icon--mk2"));
            tile.Add(Text(name, "hangar-tile__name"));
            return tile;
        }

        /// <summary>A tinted picture (theme class ui-icon). <paramref name="iconClass"/> picks the symbol; null = set in code.</summary>
        private static VisualElement Icon(string className, string iconClass)
        {
            var icon = new VisualElement { pickingMode = PickingMode.Ignore };
            icon.AddToClassList("ui-icon");
            icon.AddToClassList(className);
            if (iconClass != null) icon.AddToClassList(iconClass);
            return icon;
        }

        // ---- Detail of the hovered (else fitted) module ----

        private void RefreshDetail()
        {
            if (_root == null) return;
            var index = _model.DetailOption;
            if (index < 0 || index >= _model.Options.Count)
            {
                _detailName.text = "";
                _detailDescription.text = "";
                _detailState.text = "";
                _detailWeight.text = "";
                return;
            }
            var row = _model.Options[index];
            _detailName.text = row.Name;
            _detailDescription.text = row.Description;
            _detailState.text = row.Locked ? $"LOCKED: {row.Detail}" : row.Fitted ? "EQUIPPED" : "CLICK TO FIT";
            _detailState.EnableInClassList(TagEquippedClass, row.Fitted);
            _detailState.EnableInClassList(TagLockedClass, row.Locked);
            _detailWeight.text = $"{row.Cost} KG";
        }

        // ---- Stats ----

        private void BuildStats()
        {
            _headline.Clear();
            _stats.Clear();
            _headlines.Clear();
            _bars.Clear();
            foreach (var stat in _model.Stats)
            {
                if (stat.Headline)
                {
                    var block = new VisualElement { pickingMode = PickingMode.Ignore };
                    block.AddToClassList("hangar-headline");
                    block.Add(Text(stat.Label, "hangar-headline__label"));
                    var value = Text("", "hangar-headline__value", title: true);
                    var unit = Text("", "hangar-headline__unit");
                    block.Add(value);
                    block.Add(unit);
                    _headline.Add(block);
                    _headlines.Add((value, unit));
                    continue;
                }

                var row = new VisualElement { pickingMode = PickingMode.Ignore };
                row.AddToClassList("hangar-stat");
                row.Add(Text(stat.Label, "hangar-stat__label"));
                var track = new VisualElement();
                track.AddToClassList("hangar-stat__track");
                var fill = new VisualElement();
                fill.AddToClassList("hangar-stat__fill");
                var delta = new VisualElement();
                delta.AddToClassList("hangar-stat__delta");
                track.Add(fill);
                track.Add(delta);
                var text = Text("", "hangar-stat__text");
                row.Add(track);
                row.Add(text);
                _stats.Add(row);
                _bars.Add((fill, delta, text));
            }
            RefreshStats();
        }

        private void RefreshStats()
        {
            if (_root == null) return;
            int bar = 0, headline = 0;
            foreach (var stat in _model.Stats)
            {
                if (stat.Headline)
                {
                    if (headline >= _headlines.Count) continue;
                    var (value, unit) = _headlines[headline++];
                    value.text = stat.Value;
                    unit.text = stat.Unit;
                    var change = stat.PreviewFraction - stat.Fraction;
                    value.EnableInClassList(BetterValueClass, change > 0.0005f);
                    value.EnableInClassList(WorseValueClass, change < -0.0005f);
                    continue;
                }
                if (bar >= _bars.Count) continue;
                var (fill, delta, text) = _bars[bar++];
                SetBar(fill, delta, stat.Fraction, stat.PreviewFraction, higherIsBetter: true);
                text.text = stat.Text;
            }

            SetBar(_weightFill, _weightDelta, _model.WeightFraction, _model.PreviewWeightFraction, higherIsBetter: false);
            _weightRow.EnableInClassList(OverClass, _model.OverWeight);
            _weightText.text = _model.WeightText;
            RefreshWeaponStats();
            RefreshDetail();
        }

        /// <summary>The open weapon slot's numbers: rebuilt each time (the row set changes between guns and rockets).</summary>
        private void RefreshWeaponStats()
        {
            if (_weaponBlock == null) return;
            var rows = _model.WeaponStats;
            _weaponBlock.style.display = rows.Count > 0 ? DisplayStyle.Flex : DisplayStyle.None;
            _weaponTitle.text = $"// {_model.WeaponTitle}";
            _weaponStats.Clear();
            foreach (var stat in rows)
            {
                var row = new VisualElement { pickingMode = PickingMode.Ignore };
                row.AddToClassList("hangar-stat");
                row.Add(Text(stat.Label, "hangar-stat__label"));
                var track = new VisualElement();
                track.AddToClassList("hangar-stat__track");
                var fill = new VisualElement();
                fill.AddToClassList("hangar-stat__fill");
                var delta = new VisualElement();
                delta.AddToClassList("hangar-stat__delta");
                track.Add(fill);
                track.Add(delta);
                row.Add(track);
                row.Add(Text(stat.Text.Trim(), "hangar-stat__text"));
                _weaponStats.Add(row);
                SetBar(fill, delta, stat.Fraction, stat.PreviewFraction, higherIsBetter: true);
            }
        }

        /// <summary>Fill to the smaller value; the part between now and the preview is green (better) or red (worse).</summary>
        private static void SetBar(VisualElement fill, VisualElement delta, float now, float preview, bool higherIsBetter)
        {
            var low = Mathf.Min(now, preview);
            var high = Mathf.Max(now, preview);
            fill.style.width = Length.Percent(low * 100f);
            delta.style.left = Length.Percent(low * 100f);
            delta.style.width = Length.Percent((high - low) * 100f);
            var better = (preview >= now) == higherIsBetter;
            delta.EnableInClassList(WorseClass, !better);
        }

        /// <summary>A chassis card stat: the value large, its caption small after it.</summary>
        private static VisualElement Stat(string value, string caption)
        {
            var cell = new VisualElement { pickingMode = PickingMode.Ignore };
            cell.AddToClassList("hangar-chassis__stat");
            cell.Add(Text(value, "hangar-chassis__stat-value"));
            cell.Add(Text(caption, "hangar-chassis__stat-caption"));
            return cell;
        }

        private static Label Text(string text, string className, bool title = false)
        {
            var label = new Label(text) { pickingMode = PickingMode.Ignore };
            label.AddToClassList(className);
            if (title) label.AddToClassList("chopper-title");
            return label;
        }

        // ---- Paint: a grid of skin tiles ----

        /// <summary>
        /// One tile per skin: a swatch of its main colours, the name, and one state line in the same tag style as the
        /// module tiles (EQUIPPED, LEVEL n when locked, else the pattern). Click = paint the chopper with it.
        /// </summary>
        private void BuildSkins()
        {
            _skins.Clear();
            for (var i = 0; i < _model.Skins.Count; i++)
            {
                var index = i;
                var row = _model.Skins[i];
                var tile = new Button(() => _model.SelectSkin(index));
                tile.AddToClassList("hangar-skin");
                tile.EnableInClassList(SkinSelectedClass, row.Selected);
                tile.EnableInClassList(SkinLockedClass, row.Locked);

                var swatch = new VisualElement { pickingMode = PickingMode.Ignore };
                swatch.AddToClassList("hangar-skin__swatch");
                var count = Mathf.Min(row.Colours.Count, MaxSwatchColours);
                for (var c = 0; c < count; c++)
                {
                    var band = new VisualElement { pickingMode = PickingMode.Ignore };
                    band.AddToClassList("hangar-skin__band");
                    var colour = row.Colours[c];
                    band.style.backgroundColor = new Color(colour.r, colour.g, colour.b, 1f);
                    swatch.Add(band);
                }
                tile.Add(swatch);
                tile.Add(Text(row.Name, "hangar-skin__name"));

                var state = row.Locked ? $"LEVEL {row.UnlockLevel}" : row.Selected ? "EQUIPPED" : row.Pattern;
                var tag = Text(state, "hangar-skin__state");
                tag.AddToClassList("hangar-tile__mark");
                if (row.Locked) tag.AddToClassList(MarkLockedClass);
                else if (row.Selected) tag.AddToClassList(MarkEquippedClass);
                else tag.AddToClassList("hangar-skin__state--plain");
                tile.Add(tag);
                _skins.Add(tile);
            }
        }

        /// <summary>Back to the main menu (home screen), if it is in the build.</summary>
        private void OnHome()
        {
            if (_model.Searching) _model.CancelSearch();
            bridge.Context.OpenHome();
        }

        private void OnBack()
        {
            if (_model.Back()) (_model.Searching ? _findMatch : _launch)?.Focus();
        }

        private void OnLaunch() => _model.Launch();

        private void OnFindMatch()
        {
            if (_model.Searching) _model.CancelSearch();
            else _model.FindMatch();
        }
    }
}
