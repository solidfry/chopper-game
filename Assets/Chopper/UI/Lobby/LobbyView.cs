using System.Collections.Generic;
using Chopper.Presentation.Bridge;
using Chopper.Presentation.Lobby;
using Chopper.UI.Home;
using UnityEngine;
using UnityEngine.UIElements;

namespace Chopper.UI.Lobby
{
    /// <summary>
    /// The pre-match lobby screen (<c>Lobby.uxml</c>), from <see cref="LobbyModel"/>: the players in two columns (team
    /// modes: your team on the left in ally blue, the other team red; Free For All: everyone split over both, enemies
    /// red), empty places as dim "SEARCHING" cards, your own card green, the time left, and the chat.
    /// While it shows, the cursor is free and flight input is off (<see cref="PresentationContext.MenuOpen"/>).
    /// </summary>
    [RequireComponent(typeof(PanelRenderer))]
    public sealed class LobbyView : MonoBehaviour
    {
        private const string HiddenClass = "lobby--hidden";

        [SerializeField, Tooltip("Scene presentation bridge; it owns the lobby model.")]
        private PresentationBridge bridge;

        private PresentationContext _context;
        private LobbyModel _model;
        private PanelRenderer _renderer;
        private VisualElement _root;
        private Label _status;
        private Label _timer;
        private Button _start;
        /// <summary>The creator can still edit the custom lobby (START, bot slots) as last drawn.</summary>
        private bool _shownEditable;
        private Label _leftName;
        private Label _rightName;
        private VisualElement _leftTeam;
        private VisualElement _rightTeam;
        private VisualElement _leftCards;
        private VisualElement _rightCards;
        private ScrollView _chatLines;
        private TextField _chatInput;
        private Button _chatSend;
        private CodecScan _scan;
        private VisualElement _loadout;
        private Label _loadoutHead;
        private Label _chassisName;
        private Label _pilotName;
        private Button _chassisPrev;
        private Button _chassisNext;
        private Button _pilotPrev;
        private Button _pilotNext;
        private bool _loadoutShownOpen = true;
        private TerminalColourBinding _terminal;
        private IconGlitchBinding _iconGlitch;
        /// <summary>Keeps the content in a centred 16:9 frame on wide screens.</summary>
        private SafeFrameBinding _safeFrame;
        /// <summary>Every list on the screen can be grabbed and dragged (owner, 9 Dec).</summary>
        private DragScrollBinding _dragScroll;
        private ScreenGridBinding _screenGrid;
        private readonly List<LobbySlot> _slots = new();
        private bool _ownsMenu;
        private int _shownSeconds = -1;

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
            _model = _context.Lobby;
            _model.VisibleChanged += RefreshVisible;
            _model.SlotsChanged += Fill;
            _model.LinesChanged += FillChat;
            _context.LobbyLoadout.Changed += FillLoadout;
            _renderer = GetComponent<PanelRenderer>();
            _renderer.RegisterUIReloadCallback(OnUIReload);
        }

        private void OnDisable()
        {
            if (_renderer != null) _renderer.UnregisterUIReloadCallback(OnUIReload);
            if (_model != null)
            {
                _model.VisibleChanged -= RefreshVisible;
                _model.SlotsChanged -= Fill;
                _model.LinesChanged -= FillChat;
            }
            if (_context != null) _context.LobbyLoadout.Changed -= FillLoadout;
            Unbind();
            ReleaseMenu();
        }

        private void OnUIReload(PanelRenderer panelRenderer, VisualElement rootElement, int version)
        {
            Unbind();
            _root = rootElement?.Q("lobby");
            if (_root == null) return;
            _status = _root.Q<Label>("status");
            _timer = _root.Q<Label>("timer");
            _start = _root.Q<Button>("start");
            if (_start != null) _start.clicked += OnStart;
            _leftName = _root.Q<Label>("team-left-name");
            _rightName = _root.Q<Label>("team-right-name");
            _leftCards = _root.Q("team-left");
            _rightCards = _root.Q("team-right");
            _leftTeam = _leftCards?.parent;
            _rightTeam = _rightCards?.parent;
            _chatLines = _root.Q<ScrollView>("chat-lines");
            _chatInput = _root.Q<TextField>("chat-input");
            _chatSend = _root.Q<Button>("chat-send");
            _scan = _root.Q<CodecScan>("scan");
            // The player's terminal colour and screen grid (Options), as Home and the hangar.
            _terminal = new TerminalColourBinding(_root, _context.TerminalColour);
            _iconGlitch = new IconGlitchBinding(_root, _context.HudLook);
            _safeFrame = new SafeFrameBinding(_root);
            _dragScroll = new DragScrollBinding(_root);
            _screenGrid = new ScreenGridBinding(_root.Q(className: "lobby__grid"), _context.ScreenGrid);
            if (_chatSend != null) _chatSend.clicked += SendChat;
            _loadout = _root.Q("loadout");
            _loadoutHead = _root.Q<Label>("loadout-head");
            _chassisName = _root.Q<Label>("chassis-name");
            _pilotName = _root.Q<Label>("pilot-name");
            _chassisPrev = _root.Q<Button>("chassis-prev");
            _chassisNext = _root.Q<Button>("chassis-next");
            _pilotPrev = _root.Q<Button>("pilot-prev");
            _pilotNext = _root.Q<Button>("pilot-next");
            if (_chassisPrev != null) _chassisPrev.clicked += ChassisPrev;
            if (_chassisNext != null) _chassisNext.clicked += ChassisNext;
            if (_pilotPrev != null) _pilotPrev.clicked += PilotPrev;
            if (_pilotNext != null) _pilotNext.clicked += PilotNext;
            _chatInput?.RegisterCallback<KeyDownEvent>(OnChatKey, TrickleDown.TrickleDown);
            _shownSeconds = -1;
            Fill();
            FillChat();
            RefreshVisible();
        }

        private void Unbind()
        {
            _terminal?.Dispose();
            _terminal = null;
            _iconGlitch?.Dispose();
            _iconGlitch = null;
            _safeFrame?.Dispose();
            _dragScroll?.Dispose();
            _dragScroll = null;
            _safeFrame = null;
            _screenGrid?.Dispose();
            _screenGrid = null;
            if (_start != null) _start.clicked -= OnStart;
            if (_chatSend != null) _chatSend.clicked -= SendChat;
            if (_chassisPrev != null) _chassisPrev.clicked -= ChassisPrev;
            if (_chassisNext != null) _chassisNext.clicked -= ChassisNext;
            if (_pilotPrev != null) _pilotPrev.clicked -= PilotPrev;
            if (_pilotNext != null) _pilotNext.clicked -= PilotNext;
            _chatInput?.UnregisterCallback<KeyDownEvent>(OnChatKey, TrickleDown.TrickleDown);
            _root = null;
        }

        private void Update()
        {
            if (_root == null || !_model.Visible) return;
            FocusChatOnEnter();
            if (_model.LoadoutOpen != _loadoutShownOpen) FillLoadout();
            var seconds = Mathf.CeilToInt(_model.SecondsLeft);
            if (seconds == _shownSeconds) return;
            _shownSeconds = seconds;
            RefreshStatus();
        }

        private void RefreshVisible()
        {
            if (_root == null) return;
            var visible = _model.Visible;
            _root.EnableInClassList(HiddenClass, !visible);
            if (visible && !_ownsMenu)
            {
                _ownsMenu = true;
                _context.MenuOpen = true;
                if (_context.CameraRig != null) _context.CameraRig.SetCursorFree(true);
                _scan?.Burst();
                _context.LobbyLoadout.Refresh();
                Fill();
                _chatInput?.Focus();
            }
            else if (!visible) ReleaseMenu();
        }

        private void ReleaseMenu()
        {
            if (!_ownsMenu || _context == null || _context.IsDisposed) return;
            _ownsMenu = false;
            _context.MenuOpen = false;
            if (_context.CameraRig != null) _context.CameraRig.SetCursorFree(false);
        }

        private void RefreshStatus()
        {
            if (_status == null) return;
            if (Editable != _shownEditable)
            {
                Fill();
                return;
            }
            var size = _model.Size;
            var count = size > 0 ? $" {_model.PlayerCount}/{size}" : "";
            var waiting = _model.WaitingForCreator;
            _status.text = waiting
                ? _model.IsCreator ? "PRESS START WHEN READY" + count : "WAITING FOR THE HOST" + count
                : _model.IsCustom ? "MATCH STARTS IN"
                : _model.Full ? "LOBBY FULL • MATCH STARTS IN"
                : "WAITING FOR PILOTS" + count;
            var seconds = Mathf.Max(0, Mathf.CeilToInt(_model.SecondsLeft));
            _timer.text = $"{seconds / 60}:{seconds % 60:00}";
            // Custom lobby: no wait limit, so no clock until START.
            _timer.style.display = waiting ? DisplayStyle.None : DisplayStyle.Flex;
            _timer.EnableInClassList("lobby__timer--full", _model.Full || (_model.IsCustom && !waiting));
            if (_start != null) _start.style.display = Editable ? DisplayStyle.Flex : DisplayStyle.None;
        }

        /// <summary>The creator of a custom lobby before START: the START button and clickable slots.</summary>
        private bool Editable => _model.IsCreator && _model.WaitingForCreator;

        private void OnStart() => _model.RequestStart();

        /// <summary>The two columns from the model's players.</summary>
        private void Fill()
        {
            if (_root == null) return;
            _shownEditable = Editable;
            _leftCards.Clear();
            _rightCards.Clear();
            var teams = _model.IsTeamMode;
            if (teams)
            {
                // Your team on the left (ally blue), the other team on the right (red). Before your team is known: team 1.
                var local = LocalTeam();
                var left = local != LobbyModel.NoTeam ? local : (byte)1;
                var right = left == 1 ? (byte)2 : (byte)1;
                SetTeamHead(_leftTeam, _leftName, $"TEAM {TeamLetter(left)}", ally: true);
                SetTeamHead(_rightTeam, _rightName, $"TEAM {TeamLetter(right)}", ally: false);
                FillColumn(_leftCards, left, ally: true);
                FillColumn(_rightCards, right, ally: false);
            }
            else
            {
                // Free For All: everyone is an enemy but you; half the places in each column.
                SetTeamHead(_leftTeam, _leftName, "FREE FOR ALL", ally: null);
                SetTeamHead(_rightTeam, _rightName, "", ally: null);
                _model.SlotsOf(LobbyModel.NoTeam, _slots);
                var total = Mathf.Max(_model.Size, _slots.Count);
                var half = (total + 1) / 2;
                for (var i = 0; i < total; i++)
                {
                    var column = i < half ? _leftCards : _rightCards;
                    column.Add(i < _slots.Count ? Slot(_slots[i], ally: false) : Empty(LobbyModel.NoTeam));
                }
            }
            RefreshStatus();
        }

        private void FillColumn(VisualElement column, byte team, bool ally)
        {
            _model.SlotsOf(team, _slots);
            foreach (var slot in _slots) column.Add(Slot(slot, ally));
            var empty = _model.EmptyOf(team);
            for (var i = 0; i < empty; i++) column.Add(Empty(team));
        }

        /// <summary>A player's card; for the creator, a bot's card removes the bot on a click.</summary>
        private VisualElement Slot(in LobbySlot slot, bool ally)
        {
            var card = Card(slot, ally);
            if (!_shownEditable || !slot.IsBot) return card;
            var id = slot.NetworkId;
            MakeClickable(card, "lobby-card--removable", () => _model.RequestRemoveBot(id));
            return card;
        }

        /// <summary>An empty place: SEARCHING in a public lobby; in a custom lobby the creator clicks it to add a bot.</summary>
        private VisualElement Empty(byte team)
        {
            if (!_model.IsCustom) return EmptyCard("SEARCHING…", "OPEN SLOT");
            if (!_shownEditable) return EmptyCard("EMPTY", "OPEN SLOT");
            var card = EmptyCard("ADD BOT", "CLICK TO FILL");
            var plus = new VisualElement { pickingMode = PickingMode.Ignore };
            plus.AddToClassList("ui-icon");
            plus.AddToClassList("ui-icon--plus");
            var box = card.Q(className: "lobby-card__avatar");
            box.AddToClassList("ui-icon-button");
            box.Add(plus);
            MakeClickable(card, "lobby-card--add", () => _model.RequestBot(team));
            return card;
        }

        private static void MakeClickable(VisualElement card, string className, System.Action onClick)
        {
            card.pickingMode = PickingMode.Position;
            card.AddToClassList("lobby-card--clickable");
            card.AddToClassList(className);
            card.RegisterCallback<ClickEvent>(_ => onClick());
        }

        private byte LocalTeam()
        {
            foreach (var slot in _model.Slots)
                if (slot.IsLocal) return slot.Team;
            return LobbyModel.NoTeam;
        }

        private static string TeamLetter(byte team) => team >= 1 && team <= 26 ? ((char)('A' + team - 1)).ToString() : team.ToString();

        private static void SetTeamHead(VisualElement team, Label name, string text, bool? ally)
        {
            if (team == null || name == null) return;
            name.text = text;
            team.EnableInClassList("lobby-team--ally", ally == true);
            team.EnableInClassList("lobby-team--enemy", ally == false);
            team.EnableInClassList("lobby-team--none", ally == null);
        }

        /// <summary>
        /// A player's card: picture (Steam avatar, else the pilot portrait, else the pilot's letter), name, the pilot
        /// and chassis they fly, and the account level.
        /// </summary>
        private static VisualElement Card(in LobbySlot slot, bool ally)
        {
            var card = Frame();
            card.AddToClassList(slot.IsLocal ? "lobby-card--you" : ally ? "lobby-card--ally" : "lobby-card--enemy");
            var look = slot.Look;
            var avatar = card.Q(className: "lobby-card__avatar");
            if (look.Picture != null)
            {
                avatar.style.backgroundImage = new StyleBackground(look.Picture);
                avatar.AddToClassList("lobby-card__avatar--picture");
            }
            else
            {
                var letter = new Label(look.Monogram) { pickingMode = PickingMode.Ignore };
                letter.AddToClassList("lobby-card__monogram");
                letter.AddToClassList("chopper-title");
                avatar.Add(letter);
            }
            var sub = look.Pilot.Length > 0 && look.Chassis.Length > 0 ? $"PILOT {look.Pilot} • {look.Chassis}"
                : look.Pilot.Length > 0 ? $"PILOT {look.Pilot}"
                : look.Chassis.Length > 0 ? look.Chassis
                : "PILOT";
            AddText(card, slot.IsLocal ? $"{slot.Name} (YOU)" : slot.Name, sub.ToUpperInvariant());
            if (look.Level > 0)
            {
                var level = new Label($"LVL {look.Level}") { pickingMode = PickingMode.Ignore };
                level.AddToClassList("lobby-card__level");
                level.AddToClassList("chopper-title");
                card.Add(level);
            }
            return card;
        }

        private static VisualElement EmptyCard(string title, string sub)
        {
            var card = Frame();
            card.AddToClassList("lobby-card--empty");
            AddText(card, title, sub);
            return card;
        }

        private static VisualElement Frame()
        {
            var card = new VisualElement { pickingMode = PickingMode.Ignore };
            card.AddToClassList("lobby-card");
            var top = new VisualElement { pickingMode = PickingMode.Ignore };
            top.AddToClassList("lobby-card__tick");
            top.AddToClassList("lobby-card__tick--top");
            var bottom = new VisualElement { pickingMode = PickingMode.Ignore };
            bottom.AddToClassList("lobby-card__tick");
            bottom.AddToClassList("lobby-card__tick--bottom");
            var avatar = new VisualElement { pickingMode = PickingMode.Ignore };
            avatar.AddToClassList("lobby-card__avatar");
            card.Add(top);
            card.Add(bottom);
            card.Add(avatar);
            return card;
        }

        private static void AddText(VisualElement card, string name, string sub)
        {
            var text = new VisualElement { pickingMode = PickingMode.Ignore };
            text.AddToClassList("lobby-card__text");
            var nameLabel = new Label(name) { pickingMode = PickingMode.Ignore };
            nameLabel.AddToClassList("lobby-card__name");
            nameLabel.AddToClassList("chopper-title");
            var subLabel = new Label(sub) { pickingMode = PickingMode.Ignore };
            subLabel.AddToClassList("lobby-card__sub");
            subLabel.AddToClassList("chopper-body");
            text.Add(nameLabel);
            text.Add(subLabel);
            card.Add(text);
        }

        private void ChassisPrev() => StepLoadout(chassis: -1);
        private void ChassisNext() => StepLoadout(chassis: 1);
        private void PilotPrev() => StepLoadout(pilot: -1);
        private void PilotNext() => StepLoadout(pilot: 1);

        private void StepLoadout(int chassis = 0, int pilot = 0)
        {
            if (!_model.LoadoutOpen) return;
            if (chassis != 0) _context.LobbyLoadout.StepChassis(chassis);
            if (pilot != 0) _context.LobbyLoadout.StepPilot(pilot);
        }

        /// <summary>The picker's names, and its locked look in the last seconds.</summary>
        private void FillLoadout()
        {
            if (_loadout == null) return;
            var loadout = _context.LobbyLoadout;
            _loadout.style.display = loadout.Available ? DisplayStyle.Flex : DisplayStyle.None;
            _chassisName.text = loadout.ChassisName.ToUpperInvariant();
            _pilotName.text = loadout.PilotName.ToUpperInvariant();
            _loadoutShownOpen = _model.LoadoutOpen;
            _loadout.EnableInClassList("lobby-loadout--locked", !_loadoutShownOpen);
            _loadoutHead.text = _loadoutShownOpen ? "// LOADOUT" : "// LOADOUT LOCKED";
        }

        private void FillChat()
        {
            if (_chatLines == null) return;
            _chatLines.Clear();
            foreach (var line in _model.Lines)
            {
                var label = new Label($"{line.Name}: {line.Text}") { pickingMode = PickingMode.Ignore };
                label.AddToClassList("lobby-chat__line");
                label.AddToClassList("chopper-body");
                label.EnableInClassList("lobby-chat__line--you", line.IsLocal);
                _chatLines.Add(label);
            }
            // Newest line in view once the layout has run.
            _chatLines.schedule.Execute(() => _chatLines.scrollOffset = new Vector2(0f, float.MaxValue));
        }

        /// <summary>
        /// Enter anywhere in the lobby puts the cursor in the chat; Enter in the chat sends (<see cref="OnChatKey"/>)
        /// and keeps the cursor there (owner, 5 Dec).
        /// </summary>
        private void FocusChatOnEnter()
        {
            var keyboard = UnityEngine.InputSystem.Keyboard.current;
            if (keyboard == null || _chatInput == null) return;
            if (!keyboard.enterKey.wasPressedThisFrame && !keyboard.numpadEnterKey.wasPressedThisFrame) return;
            var focused = _chatInput.panel?.focusController?.focusedElement as VisualElement;
            if (focused != null && (focused == _chatInput || _chatInput.Contains(focused))) return;
            _chatInput.Focus();
        }

        private void OnChatKey(KeyDownEvent e)
        {
            if (e.keyCode != KeyCode.Return && e.keyCode != KeyCode.KeypadEnter) return;
            SendChat();
            e.StopPropagation();
        }

        private void SendChat()
        {
            if (_chatInput == null) return;
            _model.Send(_chatInput.value);
            _chatInput.value = "";
            _chatInput.Focus();
        }
    }
}
