using System;
using System.Collections.Generic;
using Chopper.Presentation.Bridge;
using Chopper.Presentation.Flow;
using Chopper.Presentation.Hangar;
using Chopper.Presentation.Menu;
using Chopper.Presentation.Social;
using Chopper.UI.Cockpit;
using Chopper.UI.Hangar;
using Chopper.UI.Options;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace Chopper.UI.Home
{
    /// <summary>
    /// The home screen (main menu) in <c>Home.uxml</c>, over the live city picture (<c>HomeFlyover</c>).
    /// <list type="bullet">
    /// <item>Opens with a short typed boot log (any key or click skips it), then the menu slides in.</item>
    /// <item>Menu: PLAY opens mode select (<see cref="ModesPage"/>; DEPLOY saves the mode, then the hangar), HANGAR opens
    /// the hangar (loadout and FIND MATCH), TRAINING starts the saved training map,
    /// PILOTS opens the codex, OPTIONS the options overlay, QUIT leaves.</item>
    /// <item>Profile card: your pilot (portrait under a <see cref="CodecScan"/>), level bar; click = codex.</item>
    /// <item>Pilot codex: every pilot, read-only, with SET AS PILOT. Q / E or the shoulder buttons step through it.</item>
    /// </list>
    /// Escape / gamepad B: close options, else back out of the codex. Start: options.
    /// </summary>
    [RequireComponent(typeof(PanelRenderer))]
    public sealed class HomeView : MonoBehaviour
    {
        private const string ReadyClass = "home--ready";
        private const string LiveClass = "home--live";
        private const string DimmedClass = "home--dimmed";
        private const string HiddenClass = "home--hidden";
        private const string GlitchClass = "home-title--glitch";
        private const string ShownRowClass = "codex-tile--shown";
        private const string SwitchClass = "codex-feature--switch";
        private const string BadEffectClass = "codex-effect--bad";
        private const float BootCharsPerSecond = 220f;

        private static readonly string[] BootLines =
        {
            "AWN//OS 2.6  (C) AIRWING NITRO CORP",
            "MEM CHECK ........ 65536K OK",
            "ROTOR BUS ........ ONLINE",
            "SEEKER CAL ....... NOMINAL",
            "UPLINK ........... LOCAL",
            "OPERATOR AUTH .... ACCEPTED",
        };

        [SerializeField, Tooltip("Scene presentation bridge; it owns the home model.")]
        private PresentationBridge bridge;
        [SerializeField, Tooltip("The options overlay in this scene (OPTIONS). Its own Escape toggle should be off.")]
        private OptionsMenuView options;

        private PresentationContext _context;
        private HomeModel _model;
        private PanelRenderer _renderer;
        private VisualElement _root;
        private InputPromptLabels _prompts;
        private TerminalColourBinding _terminal;
        private IconGlitchBinding _iconGlitch;
        /// <summary>Keeps the content in a centred 16:9 frame on wide screens.</summary>
        private SafeFrameBinding _safeFrame;
        /// <summary>Every list on the screen can be grabbed and dragged (owner, 9 Dec).</summary>
        private DragScrollBinding _dragScroll;
        private ScreenGridBinding _screenGrid;

        private VisualElement _pageMain;
        private VisualElement _pagePilots;
        private VisualElement _pageModes;
        private ModesPage _modesPage;
        /// <summary>The page shown at the last refresh: the mode cards are built once, when their page opens.</summary>
        private HomePage _refreshedPage = HomePage.Main;
        private VisualElement _title;
        private Label _boot;
        private Label _hint;
        private Label _clock;
        private readonly List<(Button Button, Action Action, Func<string> Hint)> _nav = new();

        private float _portraitTick;
        private float _portraitGlitch;
        private VisualElement _city;
        private Texture _shownCity;
        /// <summary>Frosted glass layers (blurred city cut to their element), placed each frame.</summary>
        private readonly List<VisualElement> _glass = new();

        private Button _profile;
        private VisualElement _pageProfile;
        private ProfilePage _profilePage;
        private VisualElement _pageUnlocks;
        private UnlocksPage _unlocksPage;
        private VisualElement _pageControls;
        private ControlsPage _controlsPage;
        private VisualElement _pageCustom;
        private CustomGamesPage _customPage;
        private SocialPanelModel _socialModel;
        private SocialPanel _socialPanel;
        private VisualElement _profilePortrait;
        private PilotPortrait _profileDrawn;
        private CodecScan _profileScan;
        private Label _profileName;
        private Label _profileSign;
        private Label _profileRole;
        private Label _profileLevel;
        /// <summary>The hangar chassis on the profile card: maker mark and name (owner, 2 Dec: logos outside the hangar).</summary>
        private VisualElement _profileMark;
        private Label _profileChassis;
        private SegmentBar _profileXp;

        private ScrollView _codexList;
        private Label _codexCount;
        private VisualElement _feature;
        private VisualElement _codexPortrait;
        private PilotPortrait _codexDrawn;
        private CodecScan _codexScan;
        private Label _codexSerial;
        private Label _codexRole;
        private Label _codexSign;
        private Label _codexPassive;
        private Label _codexAbilityName;
        private Label _codexAbilityText;
        private Label _codexAbilityMeta;
        private VisualElement _codexEffects;
        private Label _codexState;
        private Button _codexSelect;
        private Button _codexBack;
        private Button _codexPrev;
        private Button _codexNext;
        private readonly List<Button> _rows = new();

        private string _bootText = "";
        private float _bootTime;
        private bool _ready;
        private float _nextGlitch;
        private float _glitchEnd;
        private int _shownSecond = -1;

        /// <summary>Editor only: used by the setup tool.</summary>
        public void Configure(PresentationBridge value, OptionsMenuView overlay)
        {
            bridge = value;
            options = overlay;
        }

        private void OnEnable()
        {
            if (bridge == null)
            {
                Debug.LogError($"{name}: no presentation bridge set. Run Chopper → Setup, step 11.", this);
                enabled = false;
                return;
            }
            _context = bridge.Context;
            _model = _context.Home;
            if (_model == null)
            {
                Debug.LogError($"{name}: the game config has no loadout catalog. Run Chopper → Setup.", this);
                enabled = false;
                return;
            }
            _model.Changed += Refresh;
            _model.ShotCut += OnShotCut;
            _model.ShownChanged += ShowPilot;
            if (_model.Identity != null) _model.Identity.Changed += Refresh;
            _bootText = string.Join("\n", BootLines);
            _renderer = GetComponent<PanelRenderer>();
            _renderer.RegisterUIReloadCallback(OnUIReload);
            if (_context.TestAutoStart) InvokeRepeating(nameof(TestOpenHangar), TestAutoStartDelay, TestAutoStartDelay);
        }

        /// <summary>Seconds on the home screen before a test window (<c>-autoMatch</c>, <c>-join</c>) goes to the hangar.</summary>
        private const float TestAutoStartDelay = 2f;

        /// <summary>Runs until this screen closes: a slow PC can still be in the last scene change, which refuses a new one.</summary>
        private void TestOpenHangar() => _context.OpenHangar();

        private void OnDisable()
        {
            CancelInvoke(nameof(TestOpenHangar));
            if (_model != null)
            {
                _model.Changed -= Refresh;
                _model.ShotCut -= OnShotCut;
                _model.ShownChanged -= ShowPilot;
                if (_model.Identity != null) _model.Identity.Changed -= Refresh;
            }
            if (_renderer != null) _renderer.UnregisterUIReloadCallback(OnUIReload);
            Unbind();
        }

        private void OnUIReload(PanelRenderer panelRenderer, VisualElement rootElement, int version)
        {
            Unbind();
            _root = rootElement?.Q("home");
            if (_root == null) return;
            _prompts = new InputPromptLabels(_root, _context.Prompts);
            _terminal = new TerminalColourBinding(_root, _context.TerminalColour);
            _iconGlitch = new IconGlitchBinding(_root, _context.HudLook);
            _safeFrame = new SafeFrameBinding(_root);
            _dragScroll = new DragScrollBinding(_root);
            _screenGrid = new ScreenGridBinding(_root.Q(className: "home__grid"), _context.ScreenGrid);

            _pageMain = _root.Q("page-main");
            _pagePilots = _root.Q("page-pilots");
            _pageProfile = _root.Q("page-profile");
            _pageModes = _root.Q("page-modes");
            _pageUnlocks = _root.Q("page-unlocks");
            _pageControls = _root.Q("page-controls");
            _controlsPage = _pageControls != null ? new ControlsPage(_pageControls) : null;
            if (_controlsPage?.Back != null) _controlsPage.Back.clicked += Back;
            _pageCustom = _root.Q("page-custom");
            // One custom games model for the browser page and the social panel (its JOIN and open-game count).
            var customGames = new CustomGamesModel(_context);
            _customPage = _pageCustom != null ? new CustomGamesPage(_pageCustom, customGames) : null;
            _socialModel = new SocialPanelModel(_context.Social, customGames, _context.Identity);
            _socialModel.Joining += OpenCustomGames;
            // A party member: the leader's search started; the hangar follows the leader's ticket.
            _socialModel.LeaderSearching += OpenHangar;
            var social = _root.Q("social");
            _socialPanel = social != null ? new SocialPanel(social, _socialModel, _context.Avatars, OpenCustomGames) : null;
            _socialModel.Open();
            _liveModel = new LiveMatchesModel(_context);
            var live = _root.Q("live");
            _livePanel = live != null ? new LivePanel(live, _liveModel) : null;
            if (_customPage?.Back != null) _customPage.Back.clicked += Back;
            _unlocksPage = _pageUnlocks != null ? new UnlocksPage(_pageUnlocks) : null;
            if (_unlocksPage?.Back != null) _unlocksPage.Back.clicked += Back;
            _modesPage = _pageModes != null ? new ModesPage(_pageModes, _model) : null;
            if (_modesPage != null)
            {
                if (_modesPage.Back != null) _modesPage.Back.clicked += Back;
                _modesPage.Deploy += DeployMode;
                _modesPage.Moved += PlayNavigate;
            }
            _refreshedPage = HomePage.Main;
            _profilePage = _pageProfile != null ? new ProfilePage(_pageProfile) : null;
            if (_profilePage?.Back != null) _profilePage.Back.clicked += Back;
            _title = _root.Q("title");
            _boot = _root.Q<Label>("boot-log");
            _hint = _root.Q<Label>("nav-hint");
            _clock = _root.Q<Label>("clock");
            _city = _root.Q("city");
            _shownCity = null;

            AddNav("nav-play", OpenModes, () => _model.HasModes
                ? $"DEPLOY: PICK A MODE ({_model.SelectedMode.DisplayName.ToUpperInvariant()}), BUILD YOUR CHOPPER, FIND A MATCH"
                : "DEPLOY: BUILD YOUR CHOPPER, THEN FIND A MATCH");
            AddNav("nav-custom", () => _model.ShowPage(HomePage.Custom), () => "HOST A GAME FOR FRIENDS, OR JOIN ONE FROM THE LIST");
            AddNav("nav-training", StartTraining, () =>
                _model.HasTrainingMap ? $"FLY SOLO // {_model.TrainingMapName}" : "NO TRAINING MAP SET UP");
            AddNav("nav-hangar", OpenHangar, () => "CHASSIS, MODULES, SKINS AND PILOT");
            AddNav("nav-pilots", () => _model.ShowPage(HomePage.Pilots), () => "PILOT CODEX: ROLES, PASSIVES, ABILITIES");
            AddNav("nav-unlocks", () => _model.ShowPage(HomePage.Unlocks), () =>
            {
                var next = _model.Unlocks.NextUnlockText();
                return next.Length > 0 ? $"WHAT YOUR LEVELS UNLOCK // {next}" : "WHAT YOUR LEVELS UNLOCK";
            });
            AddNav("nav-controls", () => _model.ShowPage(HomePage.Controls), () => "EVERY KEY, ON KEYBOARD AND GAMEPAD");
            AddNav("nav-options", OpenOptions, () => "SENSITIVITY, AUDIO, HUD LOOK");
            AddNav("nav-quit", Quit, () => "CLOSE THE TERMINAL");

            _profile = _root.Q<Button>("profile");
            _profilePortrait = _root.Q("profile-portrait");
            _profileDrawn = _root.Q<PilotPortrait>("profile-drawn");
            _profileScan = _root.Q<CodecScan>("profile-scan");
            _profileName = _root.Q<Label>("profile-name");
            _profileSign = _root.Q<Label>("profile-sign");
            _profileRole = _root.Q<Label>("profile-role");
            _profileLevel = _root.Q<Label>("profile-level");
            _profileMark = _root.Q("profile-chassis-mark");
            _profileChassis = _root.Q<Label>("profile-chassis");
            _profileXp = _root.Q<SegmentBar>("profile-xp");
            if (_profile != null) _profile.clicked += OpenProfile;

            if (_profile != null) AddGlass(_profile);

            _codexList = _root.Q<ScrollView>("codex-list");
            _codexCount = _root.Q<Label>("codex-count");
            _feature = _root.Q("codex-feature");
            _codexPortrait = _root.Q("codex-portrait");
            _codexDrawn = _root.Q<PilotPortrait>("codex-drawn");
            _codexScan = _root.Q<CodecScan>("codex-scan");
            _codexSerial = _root.Q<Label>("codex-serial");
            _codexRole = _root.Q<Label>("codex-role");
            _codexSign = _root.Q<Label>("codex-sign");
            _codexPassive = _root.Q<Label>("codex-passive");
            _codexAbilityName = _root.Q<Label>("codex-ability-name");
            _codexAbilityText = _root.Q<Label>("codex-ability-text");
            _codexAbilityMeta = _root.Q<Label>("codex-ability-meta");
            _codexEffects = _root.Q("codex-effects");
            _codexState = _root.Q<Label>("codex-state");
            _codexSelect = _root.Q<Button>("codex-select");
            _codexBack = _root.Q<Button>("codex-back");
            _codexPrev = _root.Q<Button>("codex-prev");
            _codexNext = _root.Q<Button>("codex-next");
            if (_codexSelect != null) _codexSelect.clicked += SelectPilot;
            if (_codexBack != null) _codexBack.clicked += Back;
            if (_codexPrev != null) _codexPrev.clicked += PreviousPilot;
            if (_codexNext != null) _codexNext.clicked += NextPilot;

            _root.RegisterCallback<PointerDownEvent>(OnAnyPointer, TrickleDown.TrickleDown);

            // The boot log runs once per visit; a rebuilt panel keeps the state.
            if (_ready) FinishBoot();
            else _boot.text = "";
            Refresh();
        }

        private void AddNav(string elementName, Action action, Func<string> hint)
        {
            var button = _root.Q<Button>(elementName);
            if (button == null) return;
            button.clicked += action;
            button.RegisterCallback<PointerEnterEvent>(_ => ShowHint(hint));
            button.RegisterCallback<FocusInEvent>(_ => ShowHint(hint));
            _nav.Add((button, action, hint));
        }

        private void ShowHint(Func<string> hint)
        {
            if (_hint != null) _hint.text = "> " + hint();
        }

        private LiveMatchesModel _liveModel;
        private LivePanel _livePanel;

        private void Unbind()
        {
            if (_root == null) return;
            _prompts?.Dispose();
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
            _prompts = null;
            foreach (var (button, action, _) in _nav) button.clicked -= action;
            _nav.Clear();
            if (_profile != null) _profile.clicked -= OpenProfile;
            if (_profilePage?.Back != null) _profilePage.Back.clicked -= Back;
            _profilePage = null;
            _socialPanel?.Dispose();
            _socialPanel = null;
            _livePanel?.Dispose();
            _livePanel = null;
            _liveModel?.Dispose();
            _liveModel = null;
            if (_socialModel != null)
            {
                _socialModel.Joining -= OpenCustomGames;
                _socialModel.LeaderSearching -= OpenHangar;
                _socialModel.Dispose();
                _socialModel = null;
            }
            if (_customPage != null)
            {
                if (_customPage.Back != null) _customPage.Back.clicked -= Back;
                _customPage.Hide();
                _customPage.Dispose();
                _customPage = null;
            }
            if (_controlsPage != null)
            {
                if (_controlsPage.Back != null) _controlsPage.Back.clicked -= Back;
                _controlsPage.Dispose();
                _controlsPage = null;
            }
            if (_modesPage != null)
            {
                if (_modesPage.Back != null) _modesPage.Back.clicked -= Back;
                _modesPage.Deploy -= DeployMode;
                _modesPage.Moved -= PlayNavigate;
                _modesPage.Dispose();
                _modesPage = null;
            }
            if (_codexSelect != null) _codexSelect.clicked -= SelectPilot;
            if (_codexBack != null) _codexBack.clicked -= Back;
            if (_codexPrev != null) _codexPrev.clicked -= PreviousPilot;
            if (_codexNext != null) _codexNext.clicked -= NextPilot;
            _root.UnregisterCallback<PointerDownEvent>(OnAnyPointer, TrickleDown.TrickleDown);
            _rows.Clear();
            _glass.Clear();
            _city = null;
            _root = null;
        }

        private void Update()
        {
            if (_root == null) return;
            var time = Time.unscaledTime;
            TickBoot(Time.unscaledDeltaTime);
            _socialModel?.Tick(Time.unscaledDeltaTime);
            _liveModel?.Tick(Time.unscaledDeltaTime, _model.Page == HomePage.Main);
            TickGlitch(time);
            TickClock();
            PlaceGlass();
            AnimatePortrait();
            var dimmed = _model.Page != HomePage.Main || OptionsOpen;
            _model.SetDimmed(dimmed);
            _root.EnableInClassList(DimmedClass, dimmed);

            var keyboard = Keyboard.current;
            var gamepad = Gamepad.current;
            if (!_ready && ((keyboard != null && keyboard.anyKey.wasPressedThisFrame) ||
                            (gamepad != null && gamepad.buttonSouth.wasPressedThisFrame)))
                FinishBoot();

            // The options wait for a new key: this press is for them.
            if (options != null && options.TakesKeys) return;
            var back = (keyboard != null && keyboard.escapeKey.wasPressedThisFrame) ||
                       (gamepad != null && gamepad.buttonEast.wasPressedThisFrame);
            var start = gamepad != null && gamepad.startButton.wasPressedThisFrame;
            if (back) Back();
            else if (start) OpenOptions();
            else if (_ready && !OptionsOpen && NavKeyPressed(keyboard, gamepad) && !HasFocus()) FocusPage();

            if (OptionsOpen || (_model.Page != HomePage.Pilots && _model.Page != HomePage.Modes)) return;
            var previous = (keyboard != null && keyboard.qKey.wasPressedThisFrame) || (gamepad != null && gamepad.leftShoulder.wasPressedThisFrame);
            var next = (keyboard != null && keyboard.eKey.wasPressedThisFrame) || (gamepad != null && gamepad.rightShoulder.wasPressedThisFrame);
            if (_model.Page == HomePage.Modes)
            {
                if (previous) StepMode(-1);
                if (next) StepMode(1);
                return;
            }
            if (previous) PreviousPilot();
            if (next) NextPilot();
        }

        private bool OptionsOpen => options != null && options.IsOpen;

        /// <summary>Arrows, WASD, Enter, Space, Tab or the D-pad / stick: a key that should move or press a menu item.</summary>
        private static bool NavKeyPressed(Keyboard keyboard, Gamepad gamepad)
        {
            if (keyboard != null && (keyboard.upArrowKey.wasPressedThisFrame || keyboard.downArrowKey.wasPressedThisFrame ||
                                     keyboard.leftArrowKey.wasPressedThisFrame || keyboard.rightArrowKey.wasPressedThisFrame ||
                                     keyboard.wKey.wasPressedThisFrame || keyboard.sKey.wasPressedThisFrame ||
                                     keyboard.enterKey.wasPressedThisFrame || keyboard.spaceKey.wasPressedThisFrame ||
                                     keyboard.tabKey.wasPressedThisFrame))
                return true;
            return gamepad != null && (gamepad.dpad.up.wasPressedThisFrame || gamepad.dpad.down.wasPressedThisFrame ||
                                       gamepad.leftStick.up.wasPressedThisFrame || gamepad.leftStick.down.wasPressedThisFrame ||
                                       gamepad.buttonSouth.wasPressedThisFrame);
        }

        /// <summary>True when a visible element of this view holds focus (a mouse click on empty space clears it).</summary>
        private bool HasFocus()
        {
            var focused = _root?.panel?.focusController?.focusedElement as VisualElement;
            return focused != null && focused.resolvedStyle.display != DisplayStyle.None && _root.Contains(focused);
        }

        /// <summary>Gives the keyboard back to the shown page: its default item.</summary>
        private void FocusPage()
        {
            switch (_model.Page)
            {
                case HomePage.Main: if (_nav.Count > 0) _nav[0].Button.Focus(); break;
                case HomePage.Modes: _modesPage?.FocusShown(); break;
                case HomePage.Unlocks: _unlocksPage?.Back?.Focus(); break;
                case HomePage.Controls: _controlsPage?.Back?.Focus(); break;
                case HomePage.Custom: _customPage?.Focus(); break;
                case HomePage.Profile: _profilePage?.Back?.Focus(); break;
                case HomePage.Pilots:
                    var shown = _model.ShownPilot;
                    if (shown >= 0 && shown < _rows.Count) _rows[shown].Focus();
                    break;
            }
        }

        // ---- Boot, title glitch, clock ----

        private void TickBoot(float deltaTime)
        {
            if (_ready || _boot == null) return;
            _bootTime += deltaTime;
            var count = Mathf.Min(_bootText.Length, Mathf.FloorToInt(_bootTime * BootCharsPerSecond));
            var cursor = Mathf.FloorToInt(_bootTime * 4f) % 2 == 0 ? "_" : " ";
            _boot.text = _bootText.Substring(0, count) + cursor;
            if (count >= _bootText.Length && _bootTime > _bootText.Length / BootCharsPerSecond + 0.25f) FinishBoot();
        }

        private void FinishBoot()
        {
            _ready = true;
            if (_root == null) return;
            if (_boot != null) _boot.text = BootLines[0] + "\n" + BootLines[BootLines.Length - 1];
            if (_root.ClassListContains(ReadyClass)) return;
            _root.AddToClassList(ReadyClass);
            if (_model.Page == HomePage.Main && _nav.Count > 0) _nav[0].Button.Focus();
            Play(_context.Sounds != null ? _context.Sounds.ChassisScan : null);
        }

        private void OnAnyPointer(PointerDownEvent evt)
        {
            if (!_ready) FinishBoot();
        }

        /// <summary>The title splits into pink and cyan ghosts for a moment every few seconds.</summary>
        private void TickGlitch(float time)
        {
            if (_title == null) return;
            if (_glitchEnd > 0f && time >= _glitchEnd)
            {
                _title.RemoveFromClassList(GlitchClass);
                _glitchEnd = 0f;
            }
            if (time < _nextGlitch) return;
            _title.AddToClassList(GlitchClass);
            _glitchEnd = time + UnityEngine.Random.Range(0.06f, 0.16f);
            _nextGlitch = time + UnityEngine.Random.Range(1.8f, 5f);
        }

        /// <summary>The backdrop camera cut: a short CRT glitch over the city hides the jump.</summary>
        private void OnShotCut() => _root?.Q<CodecScan>(className: "home__crt")?.Burst();

        /// <summary>A glass layer under the element's content (first child, not picked).</summary>
        private void AddGlass(VisualElement owner)
        {
            var glass = new VisualElement { pickingMode = PickingMode.Ignore };
            glass.AddToClassList("home-glass");
            glass.style.backgroundRepeat = new BackgroundRepeat(Repeat.NoRepeat, Repeat.NoRepeat);
            owner.Insert(0, glass);
            _glass.Add(glass);
        }

        /// <summary>
        /// The live city image, and each glass layer showing the blurred city at the panel size, shifted so the part
        /// under the element lines up with the city behind it (follows buttons as they slide).
        /// </summary>
        private void PlaceGlass()
        {
            var city = _model.BackdropTexture;
            if (_city != null && city != _shownCity)
            {
                _shownCity = city;
                _city.style.backgroundImage = city is RenderTexture rt ? new StyleBackground(Background.FromRenderTexture(rt)) : new StyleBackground(StyleKeyword.None);
            }

            var blur = _model.BlurTexture as RenderTexture;
            var panel = _root.worldBound;
            foreach (var glass in _glass)
            {
                glass.style.display = blur != null ? DisplayStyle.Flex : DisplayStyle.None;
                if (blur == null) continue;
                glass.style.backgroundImage = new StyleBackground(Background.FromRenderTexture(blur));
                var bound = glass.worldBound;
                glass.style.backgroundSize = new BackgroundSize(new Length(panel.width), new Length(panel.height));
                glass.style.backgroundPositionX = new BackgroundPosition(BackgroundPositionKeyword.Left, new Length(panel.x - bound.x));
                glass.style.backgroundPositionY = new BackgroundPosition(BackgroundPositionKeyword.Top, new Length(panel.y - bound.y));
            }
        }

        private void TickClock()
        {
            if (_clock == null) return;
            var now = DateTime.Now;
            if (now.Second == _shownSecond) return;
            _shownSecond = now.Second;
            _clock.text = TabularText.Wrap(now.ToString("HH:mm:ss"));
        }

        // ---- Pages ----

        private void Refresh()
        {
            if (_root == null) return;
            _root.EnableInClassList(LiveClass, _model.LiveBackdrop);
            var codex = _model.Page == HomePage.Pilots;
            var profile = _model.Page == HomePage.Profile;
            _pageMain?.EnableInClassList(HiddenClass, _model.Page != HomePage.Main);
            _pagePilots?.EnableInClassList(HiddenClass, !codex);
            _pageProfile?.EnableInClassList(HiddenClass, !profile);
            var unlocks = _model.Page == HomePage.Unlocks;
            _pageUnlocks?.EnableInClassList(HiddenClass, !unlocks);
            if (unlocks && _refreshedPage != HomePage.Unlocks && _unlocksPage != null)
            {
                _unlocksPage.Show(_model.Unlocks);
                _unlocksPage.Back?.Focus();
            }
            var controls = _model.Page == HomePage.Controls;
            _pageControls?.EnableInClassList(HiddenClass, !controls);
            if (controls && _refreshedPage != HomePage.Controls && _controlsPage != null)
            {
                _controlsPage.Show(_context.Prompts);
                _controlsPage.Back?.Focus();
            }
            var modes = _model.Page == HomePage.Modes;
            _pageModes?.EnableInClassList(HiddenClass, !modes);
            if (modes && _refreshedPage != HomePage.Modes && _modesPage != null)
            {
                _modesPage.Build();
                _modesPage.FocusShown();
            }
            var custom = _model.Page == HomePage.Custom;
            _pageCustom?.EnableInClassList(HiddenClass, !custom);
            if (_customPage != null && custom && _refreshedPage != HomePage.Custom) _customPage.Show();
            if (_customPage != null && !custom && _refreshedPage == HomePage.Custom) _customPage.Hide();
            // Back on the main page: friends and the open-game count read again.
            if (_model.Page == HomePage.Main && _refreshedPage != HomePage.Main) _socialModel?.Open();
            _refreshedPage = _model.Page;
            ShowProfile();
            if (profile) ShowProfilePage();
            if (codex)
            {
                BuildCodex();
                ShowPilot();
            }
        }

        private void ShowChassis()
        {
            var mark = _model.SelectedChassisMark;
            if (_profileMark != null)
            {
                _profileMark.style.backgroundImage = mark != null ? new StyleBackground(mark) : new StyleBackground(StyleKeyword.None);
                _profileMark.style.display = mark != null ? DisplayStyle.Flex : DisplayStyle.None;
            }
            if (_profileChassis != null)
                _profileChassis.text = _model.SelectedChassisName;
        }

        private void ShowProfile()
        {
            var pilot = _model.SelectedPilot;
            if (_profileName != null)
            {
                // No known name: hide the line (its old fallback "OPERATOR" repeated the "// OPERATOR" title above).
                var name = _model.OperatorName;
                _profileName.text = name.ToUpperInvariant();
                _profileName.style.display = string.IsNullOrWhiteSpace(name) ? DisplayStyle.None : DisplayStyle.Flex;
            }
            if (_profileLevel != null) _profileLevel.text = TabularText.Wrap($"LVL {_model.Level:00}");
            if (_profileXp != null) _profileXp.value = _model.LevelProgress;
            ShowChassis();
            if (pilot == null)
            {
                if (_profileSign != null) _profileSign.text = "NO PILOT";
                return;
            }
            var card = pilot.Value;
            if (_profileSign != null)
            {
                _profileSign.text = card.CallSign;
                _profileSign.style.color = card.Accent;
            }
            if (_profileRole != null) _profileRole.text = card.Role;
            // The profile card shows the player's own Steam avatar (owner, 5 Dec); the pilot face only off Steam.
            if (!ShowAvatar(_profilePortrait, _profileDrawn, _model.Identity?.Avatar, card.Accent))
                ShowFace(_profilePortrait, _profileDrawn, card);
            if (_profileScan != null)
            {
                _profileScan.tint = card.Accent;
                _profileScan.style.display = _model.Identity?.Avatar != null ? DisplayStyle.None : DisplayStyle.Flex;
            }
        }

        /// <summary>The account's square picture in the frame (true), or false when there is none.</summary>
        private static bool ShowAvatar(VisualElement frame, PilotPortrait drawn, Texture2D avatar, Color accent)
        {
            if (frame == null) return avatar != null;
            frame.EnableInClassList("home-profile__portrait--avatar", avatar != null);
            if (avatar == null) return false;
            frame.style.backgroundImage = new StyleBackground(avatar);
            frame.style.unityBackgroundImageTintColor = Color.white;
            frame.style.borderTopColor = frame.style.borderBottomColor = frame.style.borderLeftColor = frame.style.borderRightColor = accent;
            if (drawn != null) drawn.style.display = DisplayStyle.None;
            return true;
        }

        /// <summary>
        /// The pilot's live portrait (the shared <see cref="Presentation.Pilots.PilotPortraitRig"/>, in the pilot's accent,
        /// as on the hangar select screen); without the rig the still art tinted in the accent; without art the drawn
        /// helmet. The frame in the pilot's accent. One pilot at a time is live: the codex card, else the profile card.
        /// </summary>
        private void ShowFace(VisualElement frame, PilotPortrait drawn, in PilotCard card)
        {
            if (frame == null) return;
            var rig = _context.PilotPortrait;
            var live = card.Portrait != null && rig != null && rig.Texture != null;
            if (live)
            {
                card.ShowOn(rig);
                rig.UiColour = false;
                frame.style.backgroundImage = new StyleBackground(Background.FromRenderTexture(rig.Texture));
                frame.style.unityBackgroundImageTintColor = Color.white;
            }
            else
            {
                frame.style.backgroundImage = card.Portrait != null ? new StyleBackground(card.Portrait) : new StyleBackground(StyleKeyword.None);
                frame.style.unityBackgroundImageTintColor = card.Accent;
            }
            frame.style.borderTopColor = frame.style.borderBottomColor = frame.style.borderLeftColor = frame.style.borderRightColor = card.Accent;
            if (drawn == null) return;
            drawn.style.display = card.Portrait == null ? DisplayStyle.Flex : DisplayStyle.None;
            drawn.Set(card.Id, card.Accent);
        }

        /// <summary>Animates the live portrait (blink, breath, voice), facing the menu camera, as the hangar does.</summary>
        private void AnimatePortrait()
        {
            var now = Time.unscaledTime;
            var deltaTime = _portraitTick > 0f ? now - _portraitTick : 0f;
            _portraitTick = now;
            var rig = _context.PilotPortrait;
            if (rig == null || !rig.HasPilot) return;
            var camera = UnityEngine.Camera.main;
            var facing = camera != null ? Quaternion.LookRotation(-camera.transform.forward, camera.transform.up) : Quaternion.identity;
            _portraitGlitch = Mathf.MoveTowards(_portraitGlitch, 0f, deltaTime * 3f);
            rig.Tick(deltaTime, new Presentation.Pilots.PilotPortraitInput
            {
                Facing = facing,
                Voice = rig.OwnVoice(_context.Audio),
                Glitch = _portraitGlitch,
            });
        }

        private void BuildCodex()
        {
            if (_codexList == null) return;
            _codexList.Clear();
            _rows.Clear();
            var pilots = _model.Pilots;
            // A grid of face tiles, as the hangar's pilot select: still art in the UI green, the call sign on a strip,
            // the pilot's accent along the bottom edge.
            // Wrap set here: the ScrollView's own content rules beat a USS selector.
            var content = _codexList.contentContainer;
            content.style.flexDirection = FlexDirection.Row;
            content.style.flexWrap = Wrap.Wrap;
            content.style.alignContent = Align.FlexStart;
            for (var i = 0; i < pilots.Count; i++)
            {
                var index = i;
                var card = pilots[i];
                var tile = new Button(() => _model.ShowPilot(index));
                tile.AddToClassList("codex-tile");
                tile.style.borderBottomColor = card.Accent;
                tile.RegisterCallback<PointerEnterEvent>(_ => _model.ShowPilot(index));
                tile.RegisterCallback<FocusInEvent>(_ => _model.ShowPilot(index));

                if (card.Portrait != null)
                {
                    var art = new VisualElement { pickingMode = PickingMode.Ignore };
                    art.AddToClassList("codex-tile__art");
                    art.style.backgroundImage = new StyleBackground(card.Portrait);
                    var faceFrame = card.FaceFrame;
                    art.RegisterCallback<GeometryChangedEvent>(_ => PilotSelectView.FrameFace(art, faceFrame));
                    tile.Add(art);
                }
                else
                {
                    var drawn = new PilotPortrait { pickingMode = PickingMode.Ignore };
                    drawn.AddToClassList("codex-tile__drawn");
                    drawn.Set(card.Id, card.Accent);
                    tile.Add(drawn);
                }
                tile.Add(Text(HomeModel.Serial(i), "codex-tile__serial", title: false));
                if (card.Id == _model.SelectedPilotId) tile.Add(Text("ACTIVE", "codex-tile__tag", title: true));
                tile.Add(Text(card.CallSign, "codex-tile__sign", title: true));
                _codexList.Add(tile);
                _rows.Add(tile);
            }
            if (_codexCount != null) _codexCount.text = TabularText.Wrap($"{pilots.Count:00} ON FILE");
            var shown = _model.ShownPilot;
            if (shown >= 0 && shown < _rows.Count) _rows[shown].Focus();
        }

        private void ShowPilot()
        {
            var shown = _model.Shown;
            if (shown == null || _root == null) return;
            var card = shown.Value;
            for (var i = 0; i < _rows.Count; i++) _rows[i].EnableInClassList(ShownRowClass, i == _model.ShownPilot);

            ShowFace(_codexPortrait, _codexDrawn, card);
            _portraitGlitch = 1f;
            if (_codexScan != null)
            {
                _codexScan.tint = card.Accent;
                _codexScan.Burst();
            }
            if (_codexSerial != null) _codexSerial.text = TabularText.Wrap($"P-{card.Id:00}");
            if (_codexRole != null) _codexRole.text = card.Role;
            if (_codexSign != null)
            {
                _codexSign.text = card.CallSign;
                _codexSign.style.color = card.Accent;
            }
            if (_codexPassive != null) _codexPassive.text = card.Passive;
            if (_codexAbilityName != null) _codexAbilityName.text = card.AbilityName;
            UiIcon.Show(_codexAbilityName, "ability-", card.AbilityName);
            if (_codexAbilityText != null) _codexAbilityText.text = card.AbilityText;
            if (_codexAbilityMeta != null) _codexAbilityMeta.text = card.AbilityMeta;
            if (_codexEffects != null)
            {
                _codexEffects.Clear();
                foreach (var (text, good) in card.Effects)
                {
                    var chip = Text(text, "codex-effect", title: true);
                    chip.EnableInClassList(BadEffectClass, !good);
                    _codexEffects.Add(chip);
                }
            }

            var active = card.Id == _model.SelectedPilotId;
            if (_codexState != null) _codexState.text = card.Locked ? $"UNLOCKS AT LEVEL {card.UnlockLevel}" : active ? "CURRENT PILOT" : "";
            if (_codexState != null && !card.Locked && _model.Profile != null)
            {
                var mastery = _model.Profile.PilotProgress(card.Id, card.CallSign);
                _codexState.text = active ? $"CURRENT PILOT // MASTERY {mastery.LevelText}" : $"MASTERY {mastery.LevelText}";
            }
            if (_codexSelect != null)
            {
                _codexSelect.SetEnabled(!card.Locked && !active);
                _codexSelect.text = active ? "[ ACTIVE ]" : "[ SET AS PILOT ]";
            }

            // Slide in: one frame in the switch state, then the transition runs back.
            if (_feature != null)
            {
                _feature.AddToClassList(SwitchClass);
                _feature.schedule.Execute(() => _feature.RemoveFromClassList(SwitchClass)).StartingIn(16);
            }
        }

        // ---- Actions ----

        private void OpenHangar()
        {
            if (!_context.CanOpenHangar) return;
            Play(_context.Sounds != null ? _context.Sounds.UIClick : null);
            _context.OpenHangar();
        }

        private void StartTraining()
        {
            if (!_model.HasTrainingMap) return;
            Play(_context.Sounds != null ? _context.Sounds.UIClick : null);
            _context.StartTraining(_model.TrainingScene, $"TRAINING // {_model.TrainingMapName}");
        }

        private void OpenCodex() => _model.ShowPage(HomePage.Pilots);

        /// <summary>PLAY: the mode select page; straight to the hangar when no mode catalog is set up.</summary>
        private void OpenModes()
        {
            if (!_model.HasModes)
            {
                OpenHangar();
                return;
            }
            Play(_context.Sounds != null ? _context.Sounds.UIClick : null);
            _model.ShowPage(HomePage.Modes);
        }

        /// <summary>A mode card or DEPLOY: save the mode, then the hangar (its FIND MATCH joins that mode's queue).</summary>
        private void DeployMode()
        {
            if (!_model.PickShownMode()) return;
            OpenHangar();
        }

        private void StepMode(int delta)
        {
            _model.StepMode(delta);
            _modesPage?.FocusShown();
            PlayNavigate();
        }

        private void PlayNavigate() => Play(_context.Sounds != null ? _context.Sounds.UINavigate : null);

        private void FocusNav(string elementName)
        {
            foreach (var (button, _, _) in _nav)
                if (button.name == elementName)
                {
                    button.Focus();
                    return;
                }
        }

        private void OpenProfile() => _model.ShowPage(HomePage.Profile);

        /// <summary>The custom games browser (the social panel's strip, or a friend's game being joined: its status shows there).</summary>
        private void OpenCustomGames() => _model.ShowPage(HomePage.Custom);

        /// <summary>The profile page; without an account avatar, the selected pilot's live portrait stands in.</summary>
        private void ShowProfilePage()
        {
            if (_profilePage == null) return;
            var pilot = _model.SelectedPilot;
            var hasAvatar = _profilePage.Show(_model.Profile, _model.Identity, _model.MasteryTracks(), _model.PilotStats());
            if (!hasAvatar && pilot != null) ShowFace(_profilePage.AvatarPicture, null, pilot.Value);
            if (_profilePage.Scan != null) _profilePage.Scan.tint = pilot?.Accent ?? new Color(0f, 1f, 0.58f);
            _profilePage.Back?.Focus();
        }

        private void OpenOptions()
        {
            if (options == null) return;
            if (options.IsOpen) options.Close();
            else options.Open();
        }

        private void Back()
        {
            if (OptionsOpen)
            {
                options.Close();
                return;
            }
            if (!_ready)
            {
                FinishBoot();
                return;
            }
            var from = _model.Page;
            if (!_model.Back()) return;
            if (from == HomePage.Profile) _profile?.Focus();
            else FocusNav(from == HomePage.Modes ? "nav-play" : from == HomePage.Custom ? "nav-custom" : from == HomePage.Unlocks ? "nav-unlocks"
                : from == HomePage.Controls ? "nav-controls" : "nav-pilots");
        }

        private void PreviousPilot()
        {
            _model.StepPilot(-1);
            FocusShownRow();
        }

        private void NextPilot()
        {
            _model.StepPilot(1);
            FocusShownRow();
        }

        private void FocusShownRow()
        {
            var shown = _model.ShownPilot;
            if (shown < 0 || shown >= _rows.Count) return;
            _codexList?.ScrollTo(_rows[shown]);
        }

        private void SelectPilot()
        {
            if (!_model.SelectShown()) return;
            Play(_context.Sounds != null ? _context.Sounds.UINavigate : null);
            var shown = _model.Shown;
            if (shown == null) return;
            _context.Audio.PlayVoice(shown.Value.SelectLine);
            _context.Notify("Pilot set", $"{shown.Value.CallSign} flies your next sortie.", NoticeKind.Success);
        }

        private static void Quit()
        {
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }

        private void Play(Presentation.Audio.SoundCue cue)
        {
            if (cue != null) _context.Audio.Play(cue);
        }

        private static Label Text(string text, string className, bool title)
        {
            var label = new Label(text) { pickingMode = PickingMode.Ignore };
            label.AddToClassList(className);
            label.AddToClassList(title ? "chopper-title" : "chopper-body");
            return label;
        }
    }
}
