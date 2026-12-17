using System.Collections.Generic;
using Chopper.Presentation.Bridge;
using Chopper.Presentation.Hud;
using Chopper.UI.Cockpit;
using Unity.Properties;
using UnityEngine;
using UnityEngine.UIElements;

namespace Chopper.UI.Hud
{
    /// <summary>
    /// Binds the in-flight HUD (<c>ChopperHud.uxml</c>) to the <see cref="ChopperHudModel"/>. Layout and style live in
    /// UXML/USS; this class only sets up bindings and the few class toggles that USS cannot express.
    /// The view models come from the scene's <see cref="PresentationBridge"/>. The tree comes from the <see cref="PanelRenderer"/>
    /// through its reload callback, so the view rebinds when the panel is rebuilt (HUD look, UXML hot reload).
    /// </summary>
    [RequireComponent(typeof(PanelRenderer))]
    public sealed class ChopperHudView : MonoBehaviour
    {
        [SerializeField, Tooltip("Scene presentation bridge; it owns the HUD view models.")]
        private PresentationBridge bridge;

        private const string HiddenClass = "hud--hidden";
        private const string BoostReadyClass = "hud-boost--ready";
        /// <summary>On the chopper layer while boosting: USS drives the HUD's boost look from it.</summary>
        private const string BoostingClass = "hud--boosting";
        private const string HealthLowClass = "hud-readout--low";
        private const string ShieldUpClass = "hud-readout--shield";
        private const string ArcLowClass = "hud-arc--low";
        private const string AimHiddenClass = "hud-aim--hidden";
        private const string HitClass = "hud-aim--hit";
        /// <summary>One short yellow pulse of the reticle per confirmed hit (same size each time, never stacked).</summary>
        private const string PulseClass = "hud-aim--pulse";
        private const long PulseMilliseconds = 110;
        private IVisualElementScheduledItem _pulseOff;
        private const string KillClass = "hud-aim--kill";
        private const string WarningHiddenClass = "hud-warning--hidden";
        private const string BannerHiddenClass = "hud-match__banner--hidden";
        private const string DamageHiddenClass = "hud-damage--hidden";
        private const string LockHiddenClass = "hud-lock--hidden";
        private const string LockedClass = "hud-lock--locked";
        private const string LockLowClass = "hud-lock--low";
        private const string ThreatHiddenClass = "hud-threat--hidden";
        private const string ThreatsDimClass = "hud-threats--dim";
        private const string PylonNeedsLockClass = "hud-pylon--needs-lock";
        private const string FlaresReadyClass = "hud-flares--ready";
        private const string PylonAmmoEmptyClass = "hud-pylon-ammo--empty";
        private const string ReloadHiddenClass = "hud-reload--hidden";
        private const string FlaresEmptyClass = "hud-flares--empty";
        private const string FlaresNoneClass = "hud-flares--none";
        private const string PipClass = "hud-card__pip";
        private const string PipLitClass = "hud-card__pip--lit";
        private const string WeaponEmptyClass = "hud-weapon--empty";
        /// <summary>Most pips on a card (one row; they narrow to fit); a bigger magazine shows only its count.</summary>
        private const int MaxPips = 20;
        private const string HeatNoneClass = "hud-heat--none";
        private const string HeatLabelHotClass = "hud-heat-label--hot";
        private const string AbilityHiddenClass = "hud-ability--hidden";
        private const string AbilityReadyClass = "hud-ability--ready";
        private const string AbilityActiveClass = "hud-ability--active";
        /// <summary>
        /// While the ability is ready its glow breathes (owner 3 Dec: "pulse glow"): this class flips at this period and
        /// the USS opacity transition, as long as the period, makes the smooth rise and fall.
        /// </summary>
        private const string AbilityGlowClass = "hud-ability--glow";
        private const long AbilityGlowMilliseconds = 700;
        private IVisualElementScheduledItem _abilityGlow;
        private const string RepairHiddenClass = "hud-repair--hidden";
        private const string RepairActiveClass = "hud-repair--active";
        private const string RepairLockedClass = "hud-repair--locked";
        private const string HullRepairingClass = "hud-readout--repairing";
        private const string ArcRepairingClass = "hud-arc--repairing";
        /// <summary>Lock bracket size in pixels: wide when the lock starts, tight when locked.</summary>
        private const float LockStartSize = 140f;
        private const float LockEndSize = 56f;
        /// <summary>The square on a target too low to lock: smaller than the locked one, it is only a note.</summary>
        private const float LockLowSize = 28f;
        /// <summary>
        /// How fast the drawn lock size follows the lock progress (per second). The progress comes from the server in
        /// network steps; easing hides them (owner, 3 Dec: the lock box size change was jittery).
        /// </summary>
        private const float LockEase = 18f;

        private ChopperHudModel _model;
        private MatchHudModel _match;
        private VisualElement _chopper;
        private VisualElement _boundsWarning;
        private VisualElement _damageRing;
        private VisualElement _frame;
        private VisualElement _lock;
        private LockBox _lockBox;
        /// <summary>Lock progress as drawn (eased); below 0 = not shown yet, so the next lock starts at its own size.</summary>
        private float _lockShown = -1f;
        private Label _lockLabel;
        private VisualElement _threats;
        private Label _missileWarning;
        private Label _lockWarning;
        private VisualElement _missileRing;
        private VisualElement _pylon;
        private VisualElement _pylonAmmo;
        private VisualElement _flares;
        private VisualElement _heatArc;
        private Label _heatLabel;
        private VisualElement _pylonReload;
        private VisualElement _pylonReloadFill;
        private VisualElement _flareReload;
        private VisualElement _flareReloadFill;
        private VisualElement _banner;
        private VisualElement _boost;
        private VisualElement _health;
        private VisualElement _hullArc;
        private VisualElement _repair;
        private VisualElement _repairBar;
        private VisualElement _ability;
        private VisualElement _abilityBarFill;
        private VisualElement _flarePips;
        private VisualElement _pylonPips;
        private VisualElement _weapon;
        private VisualElement _jamWarning;
        private VisualElement _aim;
        private PanelRenderer _renderer;
        private WorldMarkerView _markers;
        private ScoreboardView _scoreboard;
        private VisualElement _matchScores;
        private VisualElement _killFeed;
        private KillFeedView _killFeedView;
        private SpectatorView _spectator;
        private VisualElement _deathTint;
        private VisualElement _deathAlert;
        private TerminalReveal _deathReveal;
        private TerminalReveal _bannerReveal;
        private TerminalReveal _warningReveal;
        private bool _wasOutOfBounds;
        private string _warningText = "";
        private VisualElement _xpPopup;
        private VisualElement _objective;
        private Label _objectiveText;
        private VisualElement _objectiveBar;
        private VisualElement _objectiveFill;
        private Label _nukeTimer;
        private VisualElement _pilot;
        /// <summary>The bottom row: ability, flares, the pilot in the centre, ammo, hull.</summary>
        private VisualElement _dock;
        private VisualElement _pilotPicture;
        private const string PilotHiddenClass = "hud-pilot--hidden";
        private readonly List<(HudGroup Group, VisualElement Element)> _opacityGroups = new();
        private Vector2 _panelInset;
        private TerminalColourBinding _terminal;
        /// <summary>Keeps the content in a centred 16:9 frame on wide screens.</summary>
        private SafeFrameBinding _safeFrame;
        private RadarScope _radar;
        /// <summary>The HUD radar hides in a cockpit view: the cockpit has its own radar screen.</summary>
        private const string RadarHiddenClass = "hud-radar--hidden";
        private bool _subscribed;

        /// <summary>Corner text stays this far (part of the panel) inside the screen corners: about 32 px at 1080p.</summary>
        private static readonly Vector2 CornerMargin = new(0.017f, 0.03f);

        private void OnEnable()
        {
            if (bridge == null)
            {
                Debug.LogError($"{name}: no presentation bridge set. Run Chopper → Setup.", this);
                enabled = false;
                return;
            }
            _model = bridge.Context.Hud;
            _match = bridge.Context.Match;

            // First: the look may move the panel into a render texture, which rebuilds the tree.
            _renderer = GetComponent<PanelRenderer>();
            bridge.Context.HudLook.Attach(_renderer);
            // Called at once if the tree exists, and again after each rebuild (panel change, UXML hot reload).
            _renderer.RegisterUIReloadCallback(OnUIReload);
        }

        private void OnDisable()
        {
            if (_renderer != null) _renderer.UnregisterUIReloadCallback(OnUIReload);
            Unbind();
            if (bridge != null && _renderer != null && !bridge.Context.IsDisposed)
                bridge.Context.HudLook.Detach(_renderer);
        }

        private void OnUIReload(PanelRenderer panelRenderer, VisualElement rootElement, int version)
        {
            Unbind();
            var root = rootElement?.Q("hud");
            if (root == null) return;
            BindTree(root);
        }

        private const string KeyHiddenClass = "hud-key--hidden";
        private const string OpticHiddenClass = "hud-optic--hidden";
        private const string OpticOnClass = "hud-optic--on";

        /// <summary>The two switches of the optics module. Null in a layout without them.</summary>
        private VisualElement _zoom;
        private VisualElement _vision;
        private VisualElement _abilityIcon;
        /// <summary>"HOLD R  REPAIR" on the hull card, only while damaged (<see cref="RefreshRepair"/>).</summary>
        private Label _repairKey;

        /// <summary>A key tab that always shows, unless the action has no key on this device.</summary>
        private void BindKey(string name, string property)
        {
            var label = _chopper.Q<Label>(name);
            if (label == null) return;
            Bind(label, "text", property);
            label.RegisterValueChangedCallback(evt => label.EnableInClassList(KeyHiddenClass, string.IsNullOrEmpty(evt.newValue)));
            label.EnableInClassList(KeyHiddenClass, string.IsNullOrEmpty(label.text));
        }

        private VisualElement _hud;

        /// <summary>The end screen covers everything: no HUD text shows through it (owner, 16 Dec 2026).</summary>
        private void RefreshUnderResults() =>
            _hud.style.display = bridge.Context.Results.Visible ? DisplayStyle.None : DisplayStyle.Flex;

        private void RefreshOptics()
        {
            _zoom?.EnableInClassList(OpticHiddenClass, _model.ZoomText.Length == 0);
            _zoom?.EnableInClassList(OpticOnClass, _model.ZoomOn);
            _vision?.EnableInClassList(OpticHiddenClass, _model.VisionText.Length == 0);
            _vision?.EnableInClassList(OpticOnClass, _model.VisionOn);
        }

        private void BindTree(VisualElement root)
        {
            _chopper = root.Q("chopper");
            _boost = _chopper.Q("boost");
            _health = _chopper.Q("health");
            _hullArc = _chopper.Q("hull-arc");
            _repair = _chopper.Q("repair-line");
            _repairBar = _chopper.Q("repair-bar");
            _ability = _chopper.Q("ability");
            _jamWarning = _chopper.Q("jam-warning");
            _aim = _chopper.Q("aim");
            _boundsWarning = _chopper.Q("bounds-warning");
            var warningText = _boundsWarning?.Q<Label>();
            _warningReveal = new TerminalReveal(warningText, warningText, "#FF4246");
            _warningText = warningText?.text ?? "";
            _wasOutOfBounds = false;
            _damageRing = _chopper.Q("damage-ring");
            _frame = _chopper.Q("frame");
            _lock = _chopper.Q("lock");
            _lockBox = _lock as LockBox;
            _lockLabel = _chopper.Q<Label>("lock-label");
            _threats = _chopper.Q("threats");
            _missileWarning = _chopper.Q<Label>("missile-warning");
            _lockWarning = _chopper.Q<Label>("lock-warning");
            _missileRing = _chopper.Q("missile-ring");
            _pylon = _chopper.Q("pylon");
            _pylonAmmo = _chopper.Q("pylon-ammo");
            _flares = _chopper.Q("flares");
            _heatArc = _chopper.Q("heat-arc");
            _heatLabel = _chopper.Q<Label>("heat-label");
            _pylonReload = _chopper.Q("pylon-reload");
            _pylonReloadFill = _chopper.Q("pylon-reload-fill");
            _flareReload = _chopper.Q("flare-reload");
            _flareReloadFill = _chopper.Q("flare-reload-fill");
            Bind(_chopper.Q<Label>("pylon"), "text", nameof(ChopperHudModel.PylonText));
            // Plain text: fixed-width digits squeeze the letters of RELOAD and FLARES at this size.
            Bind(_chopper.Q<Label>("pylon-ammo"), "text", nameof(ChopperHudModel.PylonAmmoText));
            _flarePips = _chopper.Q("flare-pips");
            _pylonPips = _chopper.Q("pylon-pips");
            _weapon = _chopper.Q("weapon");
            Bind(_chopper.Q<Label>("flare-label"), "text", nameof(ChopperHudModel.DecoyName));
            BindNumber(_chopper.Q<Label>("flare-count"), nameof(ChopperHudModel.FlareCountText));
            Bind(_chopper.Q<ArcGauge>("heat-arc"), nameof(ArcGauge.value), nameof(ChopperHudModel.GunHeat));
            var attitude = _chopper.Q<AttitudeIndicator>("attitude");
            Bind(attitude, nameof(AttitudeIndicator.roll), nameof(ChopperHudModel.RollDegrees));
            Bind(attitude, nameof(AttitudeIndicator.pitch), nameof(ChopperHudModel.PitchDegrees));
            _markers = new WorldMarkerView(bridge.Context.Markers, bridge.Context.HudLook, _chopper.Q("markers"), _chopper.Q("lead"),
                _chopper.Q("gun-lead"));

            _chopper.dataSource = _model;
            BindNumber(_chopper.Q<Label>("health-value"), nameof(ChopperHudModel.HealthText));
            BindLastNumber(_chopper.Q<Label>("repair"), nameof(ChopperHudModel.RepairText));
            _abilityIcon = _chopper.Q("ability-icon");
            BindKey("ability-key", nameof(ChopperHudModel.AbilityKeyText));
            BindKey("flare-key", nameof(ChopperHudModel.FlaresKeyText));
            BindKey("pylon-key", nameof(ChopperHudModel.PylonKeyText));
            BindKey("zoom-key", nameof(ChopperHudModel.ZoomKeyText));
            BindKey("vision-key", nameof(ChopperHudModel.VisionKeyText));
            _repairKey = _chopper.Q<Label>("repair-key");
            Bind(_repairKey, "text", nameof(ChopperHudModel.RepairKeyText));
            Bind(_chopper.Q<Label>("zoom-text"), "text", nameof(ChopperHudModel.ZoomText));
            Bind(_chopper.Q<Label>("vision-text"), "text", nameof(ChopperHudModel.VisionText));
            _zoom = _chopper.Q("zoom");
            _vision = _chopper.Q("vision");
            Bind(_chopper.Q<Label>("ability-name"), "text", nameof(ChopperHudModel.AbilityName));
            BindLastNumber(_chopper.Q<Label>("ability-state"), nameof(ChopperHudModel.AbilityStateText));
            _abilityBarFill = _chopper.Q("ability-bar-fill");
            BindNumber(_chopper.Q<Label>("speed-value"), nameof(ChopperHudModel.SpeedText));
            BindNumber(_chopper.Q<Label>("altitude-value"), nameof(ChopperHudModel.AltitudeText));
            Bind(_chopper.Q<ArcGauge>("boost"), nameof(ArcGauge.value), nameof(ChopperHudModel.BoostEnergy));
            Bind(_chopper.Q<ArcGauge>("hull-arc"), nameof(ArcGauge.value), nameof(ChopperHudModel.HealthFraction));
            Bind(_chopper.Q<SegmentBar>("hull-bar"), nameof(SegmentBar.value), nameof(ChopperHudModel.HealthFraction));
            Bind(_chopper.Q<SegmentBar>("shield-bar"), nameof(SegmentBar.value), nameof(ChopperHudModel.ShieldFraction));
            Bind(_chopper.Q<Label>("shield-value"), "text", nameof(ChopperHudModel.ShieldText));

            var match = root.Q("match");
            _matchScores = match.Q("match-scores");
            _killFeed = match.Q("kill-feed");
            _killFeedView = new KillFeedView(_killFeed, _match);
            _panelInset = Vector2.zero;
            _banner = match.Q("banner");
            match.dataSource = _match;
            BindNumber(match.Q<Label>("timer"), nameof(MatchHudModel.TimerText));
            BindNumber(match.Q<Label>("local-kills"), nameof(MatchHudModel.LocalKillsText));
            BindNumber(match.Q<Label>("local-deaths"), nameof(MatchHudModel.LocalDeathsText));
            // The call sign sits under the pilot portrait (flight layer), but reads the match model.
            var localPilot = _chopper.Q<Label>("local-pilot");
            if (localPilot != null)
            {
                localPilot.dataSource = _match;
                Bind(localPilot, "text", nameof(MatchHudModel.LocalPilotText));
            }
            Bind(match.Q<Label>("leader"), "text", nameof(MatchHudModel.LeaderText));
            _bannerReveal = new TerminalReveal(_banner, _banner as Label, "#00FF94");
            _deathTint = match.Q("death-tint");
            _deathAlert = match.Q("death-alert");
            var deathText = match.Q<Label>("death-alert-text");
            _deathReveal = new TerminalReveal(deathText, deathText, "#FF4246");
            Bind(match.Q<Label>("death-alert-respawn"), "text", nameof(MatchHudModel.RespawnText));
            Bind(match.Q<Label>("start-caption"), "text", nameof(MatchHudModel.StartCaption));
            Bind(match.Q<Label>("start-count"), "text", nameof(MatchHudModel.StartCount));
            _objective = match.Q("objective");
            _objectiveText = match.Q<Label>("objective-text");
            _objectiveBar = match.Q("objective-bar");
            _objectiveFill = match.Q("objective-fill");
            _nukeTimer = match.Q<Label>("nuke-timer");
            _xpPopup = match.Q("xp-popup");
            Bind(match.Q<Label>("xp-title"), "text", nameof(MatchHudModel.XpTitle));
            Bind(match.Q<Label>("xp-name"), "text", nameof(MatchHudModel.XpName));
            Bind(match.Q<Label>("xp-total"), "text", nameof(MatchHudModel.XpTotalText));
            Bind(match.Q<Label>("xp-lines"), "text", nameof(MatchHudModel.XpLinesText));
            _scoreboard = new ScoreboardView(match, _match);
            _spectator = new SpectatorView(root, bridge.Context.Spectator, bridge.Context.Prompts);

            // The same lists as the options menu's HUD preview.
            HudGroups.Collect(root, _opacityGroups);
            _radar = _chopper.Q<RadarScope>("radar");
            _pilot = _chopper.Q("pilot");
            _dock = _chopper.Q("dock");
            _pilotPicture = _pilot?.Q("pilot-picture");
            _panelInset = new Vector2(-1f, -1f);

            _model.propertyChanged += OnModelChanged;
            _match.propertyChanged += OnMatchChanged;
            _hud = root;
            bridge.Context.Results.VisibleChanged += RefreshUnderResults;
            RefreshUnderResults();
            bridge.Context.HudOpacity.Changed += RefreshOpacity;
            bridge.Context.HudColours.Changed += RefreshColours;
            bridge.Context.Markers.Changed += OnRadarMarkers;
            _terminal = new TerminalColourBinding(root, bridge.Context.TerminalColour);
            _safeFrame = new SafeFrameBinding(root);
            _subscribed = true;
            RefreshOpacity();
            RefreshColours();
            RefreshClasses();
            RefreshAim();
            RefreshReticle();
            RefreshDamageDirection();
            RefreshSway();
            RefreshLock();
            RefreshThreats();
            RefreshWeapons();
            RefreshReload();
            RefreshRepair();
            RefreshAbility();
            RefreshBanner();
            RefreshDeathAlert();
            RefreshObjective();
            RefreshNukeTimer();
            RefreshXp();
        }

        /// <summary>Drops the old tree's elements and model events (before a rebuild, or on disable).</summary>
        private void Unbind()
        {
            _abilityGlow?.Pause();
            _abilityGlow = null;
            _markers?.Dispose();
            _markers = null;
            _scoreboard?.Dispose();
            _scoreboard = null;
            _killFeedView = null;
            if (_subscribed)
            {
                _model.propertyChanged -= OnModelChanged;
                _match.propertyChanged -= OnMatchChanged;
                bridge.Context.Results.VisibleChanged -= RefreshUnderResults;
                _spectator?.Dispose();
                _spectator = null;
                bridge.Context.HudOpacity.Changed -= RefreshOpacity;
                bridge.Context.HudColours.Changed -= RefreshColours;
                bridge.Context.Markers.Changed -= OnRadarMarkers;
                _terminal?.Dispose();
                _terminal = null;
                _safeFrame?.Dispose();
                _safeFrame = null;
                _subscribed = false;
            }
            _chopper = null;
        }

        private void RefreshOpacity() => HudGroups.Apply(_opacityGroups, bridge.Context.HudOpacity);

        private void RefreshColours() => HudGroups.ApplyColours(_opacityGroups, bridge.Context.HudColours);

        /// <summary>The radar's contacts: the world markers (as the cockpit tactical page).</summary>
        private void OnRadarMarkers()
        {
            if (_radar != null && _radar.panel != null) _radar.SetContacts(bridge.Context.Markers.Markers);
        }

        /// <summary>Editor only: used by the setup tool.</summary>
        public void SetBridge(PresentationBridge value) => bridge = value;

        private static void Bind(VisualElement element, string targetProperty, string modelProperty)
        {
            element.SetBinding(targetProperty, new DataBinding
            {
                dataSourcePath = new PropertyPath(modelProperty),
                bindingMode = BindingMode.ToTarget,
            });
        }

        /// <summary>Text binding with fixed-width digits (<see cref="TabularText"/>), so changing numbers do not move the HUD.</summary>
        private static void BindNumber(Label label, string modelProperty)
        {
            var binding = new DataBinding
            {
                dataSourcePath = new PropertyPath(modelProperty),
                bindingMode = BindingMode.ToTarget,
            };
            binding.sourceToUiConverters.AddConverter((ref string value) => TabularText.Wrap(value));
            label.SetBinding("text", binding);
        }

        /// <summary>Words with a number at the end: only the number has fixed-width digits, so the words keep their letter-spacing.</summary>
        private static void BindLastNumber(Label label, string modelProperty)
        {
            var binding = new DataBinding
            {
                dataSourcePath = new PropertyPath(modelProperty),
                bindingMode = BindingMode.ToTarget,
            };
            binding.sourceToUiConverters.AddConverter((ref string value) => TabularText.WrapLastNumber(value));
            label.SetBinding("text", binding);
        }

        /// <summary>
        /// Yellow and a little bigger for a moment. A hit during a pulse restarts it (off for one frame, then on), so
        /// a fast gun gives a pulse per hit and the size never grows past the one step.
        /// </summary>
        private void PulseReticle()
        {
            if (_aim == null) return;
            _pulseOff?.Pause();
            if (_aim.ClassListContains(PulseClass))
            {
                _aim.RemoveFromClassList(PulseClass);
                _aim.schedule.Execute(() => _aim.AddToClassList(PulseClass)).StartingIn(16);
            }
            else
                _aim.AddToClassList(PulseClass);
            _pulseOff = _aim.schedule.Execute(() => _aim.RemoveFromClassList(PulseClass)).StartingIn(PulseMilliseconds);
        }

        /// <summary>One reticle shape class on the aim element for the selected weapon type (<see cref="Reticles"/>).</summary>
        private void RefreshReticle()
        {
            if (_aim == null) return;
            for (var kind = ReticleKind.Gun; kind <= ReticleKind.Drone; kind++)
            {
                var name = Reticles.ClassOf(kind);
                if (name.Length > 0) _aim.EnableInClassList(name, kind == _model.Reticle);
            }
        }

        private void OnModelChanged(object sender, BindablePropertyChangedEventArgs args)
        {
            // Also when the panel dropped the tree (rebuild) before the reload callback rebinds: no styles on dead elements.
            if (_chopper == null || _chopper.panel == null) return;
            // Respawned. This event fires only on a change, so a kill that arrives just before the chopper goes stays shown.
            if (args.propertyName == nameof(ChopperHudModel.HasChopper) && _model.HasChopper) _match.ClearDeathAlert();
            if (args.propertyName == nameof(ChopperHudModel.ZoomText) || args.propertyName == nameof(ChopperHudModel.ZoomOn) ||
                args.propertyName == nameof(ChopperHudModel.VisionText) || args.propertyName == nameof(ChopperHudModel.VisionOn))
                RefreshOptics();
            else if (args.propertyName == nameof(ChopperHudModel.AimViewport))
                RefreshAim();
            else if (args.propertyName == nameof(ChopperHudModel.Reticle))
                RefreshReticle();
            else if (args.propertyName == nameof(ChopperHudModel.HitCount))
                PulseReticle();
            else if (args.propertyName == nameof(ChopperHudModel.Sway))
                RefreshSway();
            else if (args.propertyName == nameof(ChopperHudModel.LockViewport) ||
                     args.propertyName == nameof(ChopperHudModel.LockProgress) ||
                     args.propertyName == nameof(ChopperHudModel.LockVisible) ||
                     args.propertyName == nameof(ChopperHudModel.Locked) ||
                     args.propertyName == nameof(ChopperHudModel.LockTooLow))
                RefreshLock();
            else if (args.propertyName == nameof(ChopperHudModel.MissileInbound) ||
                     args.propertyName == nameof(ChopperHudModel.MissileDirectionDegrees) ||
                     args.propertyName == nameof(ChopperHudModel.ThreatLocking) ||
                     args.propertyName == nameof(ChopperHudModel.ThreatLocked) ||
                     args.propertyName == nameof(ChopperHudModel.WarningBlink))
                RefreshThreats();
            else if (args.propertyName == nameof(ChopperHudModel.PylonNeedsLock) ||
                     args.propertyName == nameof(ChopperHudModel.FlaresReady) ||
                     args.propertyName == nameof(ChopperHudModel.PylonEmpty) ||
                     args.propertyName == nameof(ChopperHudModel.GunHasHeat) ||
                     args.propertyName == nameof(ChopperHudModel.GunOverheated))
                RefreshWeapons();
            else if (args.propertyName == nameof(ChopperHudModel.PylonReload) ||
                     args.propertyName == nameof(ChopperHudModel.FlareReload))
                RefreshReload();
            else if (args.propertyName == nameof(ChopperHudModel.Repair))
                RefreshRepair();
            else if (args.propertyName == nameof(ChopperHudModel.RepairLockProgress))
                RefreshRepairLock();
            else if (args.propertyName == nameof(ChopperHudModel.Ability) || args.propertyName == nameof(ChopperHudModel.Jammed) ||
                     args.propertyName == nameof(ChopperHudModel.AbilityBar) || args.propertyName == nameof(ChopperHudModel.AbilityName))
                RefreshAbility();
            else if (args.propertyName == nameof(ChopperHudModel.FlareRounds) || args.propertyName == nameof(ChopperHudModel.FlareMagazine))
                RefreshFlares();
            else if (args.propertyName == nameof(ChopperHudModel.PylonRounds) || args.propertyName == nameof(ChopperHudModel.PylonMagazine))
                SetPips(_pylonPips, _model.PylonMagazine, _model.PylonRounds);
            else if (args.propertyName == nameof(ChopperHudModel.DamageDirectionDegrees))
                RefreshDamageDirection();
            else if (args.propertyName == nameof(ChopperHudModel.HasChopper) ||
                     args.propertyName == nameof(ChopperHudModel.BoostReady) ||
                     args.propertyName == nameof(ChopperHudModel.Boosting) ||
                     args.propertyName == nameof(ChopperHudModel.HealthLow) ||
                     args.propertyName == nameof(ChopperHudModel.ShieldUp) ||
                     args.propertyName == nameof(ChopperHudModel.OutOfBounds) ||
                     args.propertyName == nameof(ChopperHudModel.DamageIndicatorVisible) ||
                     args.propertyName == nameof(ChopperHudModel.AimVisible) ||
                     args.propertyName == nameof(ChopperHudModel.HitMarkerVisible) ||
                     args.propertyName == nameof(ChopperHudModel.KillMarkerVisible))
                RefreshClasses();
        }

        private void RefreshClasses()
        {
            _chopper.EnableInClassList(HiddenClass, !_model.HasChopper || _match.RoundOver);
            RefreshOptics();
            _boundsWarning.EnableInClassList(WarningHiddenClass, !_model.OutOfBounds);
            if (_model.OutOfBounds != _wasOutOfBounds)
            {
                _wasOutOfBounds = _model.OutOfBounds;
                if (_wasOutOfBounds) _warningReveal?.Play(_warningText);
                else _warningReveal?.Stop();
            }
            _damageRing.EnableInClassList(DamageHiddenClass, !_model.DamageIndicatorVisible);
            _boost.EnableInClassList(BoostReadyClass, _model.BoostReady);
            _chopper.EnableInClassList(BoostingClass, _model.Boosting);
            _health.EnableInClassList(HealthLowClass, _model.HealthLow);
            _health.EnableInClassList(ShieldUpClass, _model.ShieldUp);
            _hullArc.EnableInClassList(ArcLowClass, _model.HealthLow);
            _aim.EnableInClassList(AimHiddenClass, !_model.AimVisible);
            _aim.EnableInClassList(HitClass, _model.HitMarkerVisible);
            _aim.EnableInClassList(KillClass, _model.KillMarkerVisible);
        }

        private void RefreshAbility()
        {
            if (_ability == null) return;
            var state = _model.Ability;
            _ability.EnableInClassList(AbilityHiddenClass, state == HudAbility.Hidden);
            UiIcon.Show(_abilityIcon, "ability-", _model.AbilityName);
            _ability.EnableInClassList(AbilityReadyClass, state == HudAbility.Ready);
            _ability.EnableInClassList(AbilityActiveClass, state == HudAbility.Active);
            if (state == HudAbility.Ready)
            {
                var card = _ability;
                _abilityGlow ??= card.schedule.Execute(() => card.ToggleInClassList(AbilityGlowClass)).Every(AbilityGlowMilliseconds);
                _abilityGlow.Resume();
            }
            else
            {
                _abilityGlow?.Pause();
                _ability.RemoveFromClassList(AbilityGlowClass);
            }
            if (_abilityBarFill != null) _abilityBarFill.style.width = Length.Percent(_model.AbilityBar * 100f);
            _jamWarning?.EnableInClassList(ThreatHiddenClass, !_model.Jammed);
        }

        /// <summary>The flare card: one pip per flare in the magazine (made when the size changes), lit while loaded.</summary>
        private void RefreshFlares()
        {
            if (_flares == null) return;
            var magazine = _model.FlareMagazine;
            var rounds = _model.FlareRounds;
            _flares.EnableInClassList(FlaresReadyClass, _model.FlaresReady);
            _flares.EnableInClassList(FlaresNoneClass, magazine < 0);
            _flares.EnableInClassList(FlaresEmptyClass, magazine > 0 && rounds <= 0);
            SetPips(_flarePips, magazine, rounds);
        }

        /// <summary>
        /// A card's magazine pips (flares, pylon rounds): one per round, made when the size changes, lit while loaded. No
        /// magazine, or one bigger than <see cref="MaxPips"/>: none.
        /// </summary>
        private static void SetPips(VisualElement row, int magazine, int rounds)
        {
            if (row == null) return;
            var pips = magazine > 0 && magazine <= MaxPips ? magazine : 0;
            while (row.childCount < pips)
            {
                var pip = new VisualElement { pickingMode = PickingMode.Ignore };
                pip.AddToClassList(PipClass);
                row.Add(pip);
            }
            while (row.childCount > pips) row.RemoveAt(row.childCount - 1);
            for (var i = 0; i < pips; i++) row[i].EnableInClassList(PipLitClass, i < rounds);
        }

        private void RefreshRepair()
        {
            if (_repair == null) return;
            var state = _model.Repair;
            // The hint is the key tab on the hull card; the line is for progress and the lock.
            _repair.EnableInClassList(RepairHiddenClass, state == HudRepair.Hidden || state == HudRepair.Hint);
            _repairKey?.EnableInClassList(KeyHiddenClass, state != HudRepair.Hint);
            _repair.EnableInClassList(RepairActiveClass, state == HudRepair.Active);
            _repair.EnableInClassList(RepairLockedClass, state == HudRepair.Locked);
            _health.EnableInClassList(HullRepairingClass, state == HudRepair.Active);
            _hullArc.EnableInClassList(ArcRepairingClass, state == HudRepair.Active);
            RefreshRepairLock();
        }

        private void RefreshRepairLock()
        {
            if (_repairBar != null) _repairBar.style.width = Length.Percent(_model.RepairLockProgress * 100f);
        }

        private void RefreshLock()
        {
            RefreshWeapons();
            _lock.EnableInClassList(LockHiddenClass, !_model.LockVisible);
            _lock.EnableInClassList(LockedClass, _model.Locked);
            _lock.EnableInClassList(LockLowClass, _model.LockTooLow);
            if (_lockLabel != null) _lockLabel.text = _model.LockTooLow ? "TOO LOW" : "LOCK";
            if (!_model.LockVisible) return;

            var viewport = bridge.Context.HudLook.ToHud(_model.LockViewport);
            _lock.style.left = Length.Percent(viewport.x * 100f);
            _lock.style.top = Length.Percent((1f - viewport.y) * 100f);
        }

        /// <summary>Each frame: the drawn lock square eases toward the lock progress; a drop (new target, lost lock) snaps.</summary>
        private void EaseLockSize(float deltaTime)
        {
            if (_lockBox == null) return;
            if (!_model.LockVisible)
            {
                _lockShown = -1f;
                return;
            }
            if (_model.LockTooLow)
            {
                _lockShown = -1f; // a lock that starts from here starts wide
                _lockBox.size = LockLowSize;
                return;
            }
            var target = _model.LockProgress;
            _lockShown = _lockShown < 0f || target < _lockShown - 0.25f
                ? target
                : Mathf.Lerp(_lockShown, target, 1f - Mathf.Exp(-LockEase * deltaTime));
            _lockBox.size = Mathf.Lerp(LockStartSize, LockEndSize, _lockShown);
        }

        private void RefreshThreats()
        {
            _radar?.SetMissile(_model.MissileInbound, _model.MissileDirectionDegrees);
            var lockThreat = !_model.MissileInbound && (_model.ThreatLocking || _model.ThreatLocked);
            _missileWarning.EnableInClassList(ThreatHiddenClass, !_model.MissileInbound);
            _lockWarning.EnableInClassList(ThreatHiddenClass, !lockThreat);
            _lockWarning.text = _model.ThreatLocked ? "LOCKED ON" : "LOCK WARNING";
            _threats.EnableInClassList(ThreatsDimClass, _model.WarningBlink);

            _missileRing.EnableInClassList(DamageHiddenClass, !_model.MissileInbound);
            _missileRing.style.rotate = new Rotate(Angle.Degrees(_model.MissileDirectionDegrees));
        }

        private void RefreshWeapons()
        {
            _pylon.EnableInClassList(PylonNeedsLockClass, _model.PylonNeedsLock && !_model.Locked);
            RefreshFlares();
            _pylonAmmo.EnableInClassList(PylonAmmoEmptyClass, _model.PylonEmpty);
            _weapon?.EnableInClassList(WeaponEmptyClass, _model.PylonEmpty);
            SetPips(_pylonPips, _model.PylonMagazine, _model.PylonRounds);
            _heatArc.EnableInClassList(HeatNoneClass, !_model.GunHasHeat);
            _heatArc.EnableInClassList(ArcLowClass, _model.GunOverheated);
            _heatLabel.EnableInClassList(HeatNoneClass, !_model.GunHasHeat);
            _heatLabel.EnableInClassList(HeatLabelHotClass, _model.GunOverheated);
            _heatLabel.text = _model.GunOverheated ? "OVERHEAT" : "GUN";
        }

        private void RefreshReload()
        {
            SetReload(_pylonReload, _pylonReloadFill, _model.PylonReload);
            SetReload(_flareReload, _flareReloadFill, _model.FlareReload);
        }

        /// <summary>A full magazine (1) shows no bar.</summary>
        private static void SetReload(VisualElement bar, VisualElement fill, float progress)
        {
            bar.EnableInClassList(ReloadHiddenClass, progress >= 1f);
            fill.style.width = Length.Percent(progress * 100f);
        }

        private void RefreshSway()
        {
            var sway = _model.Sway;
            _frame.style.translate = new Translate(sway.x, sway.y);
        }

        private void RefreshDamageDirection()
        {
            _damageRing.style.rotate = new Rotate(Angle.Degrees(_model.DamageDirectionDegrees));
        }

        private void OnMatchChanged(object sender, BindablePropertyChangedEventArgs args)
        {
            // Also when the panel dropped the tree (rebuild) before the reload callback rebinds: no styles on dead elements.
            if (_chopper == null || _chopper.panel == null) return;
            if (args.propertyName == nameof(MatchHudModel.BannerVisible) || args.propertyName == nameof(MatchHudModel.BannerText))
                RefreshBanner();
            else if (args.propertyName == nameof(MatchHudModel.DeathAlertVisible) || args.propertyName == nameof(MatchHudModel.DeathAlertText))
                RefreshDeathAlert();
            else if (args.propertyName == nameof(MatchHudModel.XpVisible) || args.propertyName == nameof(MatchHudModel.XpBig))
                RefreshXp();
            else if (args.propertyName == nameof(MatchHudModel.XpPulse))
                PunchXp();
            else if (args.propertyName == nameof(MatchHudModel.ObjectiveText) || args.propertyName == nameof(MatchHudModel.ObjectiveProgress) ||
                     args.propertyName == nameof(MatchHudModel.ObjectiveTone))
                RefreshObjective(args.propertyName == nameof(MatchHudModel.ObjectiveText));
            else if (args.propertyName == nameof(MatchHudModel.KillFeedVersion))
                _killFeedView?.Refresh();
            else if (args.propertyName == nameof(MatchHudModel.NukeTimerText) || args.propertyName == nameof(MatchHudModel.NukeTimerTone) ||
                     args.propertyName == nameof(MatchHudModel.NukeTimerFinal))
                RefreshNukeTimer();
            else if (args.propertyName == nameof(MatchHudModel.RoundOver))
                RefreshClasses();
        }

        /// <summary>The nuke countdown pill at the top (every player sees it).</summary>
        private void RefreshNukeTimer()
        {
            if (_nukeTimer == null) return;
            var text = _match.NukeTimerText;
            _nukeTimer.text = text;
            _nukeTimer.EnableInClassList("hud-nuke-timer--hidden", string.IsNullOrEmpty(text));
            _nukeTimer.EnableInClassList("hud-nuke-timer--good", _match.NukeTimerTone == CalloutTone.Good);
            _nukeTimer.EnableInClassList("hud-nuke-timer--alert", _match.NukeTimerTone == CalloutTone.Alert);
            _nukeTimer.EnableInClassList("hud-nuke-timer--final", _match.NukeTimerFinal);
        }

        private void RefreshXp()
        {
            if (_xpPopup == null) return;
            _xpPopup.EnableInClassList("hud-xp--hidden", !_match.XpVisible);
            _xpPopup.EnableInClassList("hud-xp--big", _match.XpBig);
        }

        /// <summary>Each award slams the popup in big for one frame; the transition settles it back with an overshoot.</summary>
        private void PunchXp()
        {
            if (_xpPopup == null) return;
            RefreshXp();
            _xpPopup.AddToClassList("hud-xp--punch");
            _xpPopup.schedule.Execute(() => _xpPopup?.RemoveFromClassList("hud-xp--punch")).StartingIn(30);
        }

        /// <summary>Capture the Nuke line: text, tone colour, bar. A flash (hooked, armed ...) punches in bigger.</summary>
        private void RefreshObjective(bool newText = false)
        {
            if (_objective == null) return;
            var text = _match.ObjectiveText;
            _objective.EnableInClassList("hud-objective--hidden", string.IsNullOrEmpty(text));
            _objective.EnableInClassList("hud-objective--good", _match.ObjectiveTone == CalloutTone.Good);
            _objective.EnableInClassList("hud-objective--alert", _match.ObjectiveTone == CalloutTone.Alert);
            if (_objectiveText != null) _objectiveText.text = text;
            var progress = _match.ObjectiveProgress;
            _objectiveBar?.EnableInClassList("hud-objective__bar--hidden", progress < 0f);
            if (_objectiveFill != null) _objectiveFill.style.width = Length.Percent(Mathf.Clamp01(progress) * 100f);
            if (newText) _objective.EnableInClassList("hud-objective--flash", _match.ObjectiveFlashing);
        }

        private void RefreshBanner()
        {
            _banner.EnableInClassList(BannerHiddenClass, !_match.BannerVisible);
            _banner.EnableInClassList("hud-match__banner--round", _match.RoundOver);
            _banner.EnableInClassList("hud-match__banner--lost", _match.BannerLost);
            Reveal(_bannerReveal, _match.BannerVisible, _match.BannerText);
        }

        /// <summary>The red goes out while the view closes, so the switch to the new chopper is from dark to dark.</summary>
        private void RefreshDeathTint() =>
            _deathTint.EnableInClassList("hud-death-tint--hidden", !_match.DeathAlertVisible || bridge.Context.HudLook.FeedClosing);

        private void RefreshDeathAlert()
        {
            RefreshDeathTint();
            _deathAlert.EnableInClassList("hud-death-alert--hidden", !_match.DeathAlertVisible);
            Reveal(_deathReveal, _match.DeathAlertVisible, _match.DeathAlertText);
        }

        /// <summary>Types the pill in when it shows or its text changes; stops when it hides.</summary>
        private static void Reveal(TerminalReveal reveal, bool visible, string text)
        {
            if (reveal == null) return;
            if (!visible) reveal.Stop();
            else if (!reveal.Playing || reveal.Source != (text ?? "")) reveal.Play(text);
        }

        /// <summary>Viewport y goes up, panel top goes down.</summary>
        private void RefreshAim()
        {
            var viewport = bridge.Context.HudLook.ToHud(_model.AimViewport);
            _aim.style.left = Length.Percent(viewport.x * 100f);
            _aim.style.top = Length.Percent((1f - viewport.y) * 100f);
        }

        /// <summary>The pilot portrait shows while the rig has a pilot with art (its texture is drawn by <see cref="LocalPilotPortraitSystem"/>).</summary>
        private void RefreshPilot()
        {
            if (_pilot == null) return;
            var rig = bridge.Context.PilotPortrait;
            var show = rig.HasPilot;
            _pilot.EnableInClassList(PilotHiddenClass, !show);
            if (!show || _pilotPicture == null) return;
            var texture = _pilotPicture.style.backgroundImage.value.renderTexture;
            if (texture != rig.Texture) _pilotPicture.style.backgroundImage = Background.FromRenderTexture(rig.Texture);
        }

        /// <summary>
        /// The sphere look cuts off the panel's corners: the edge elements (scores, kill feed, the dock, radar) move in by
        /// that much, for any bend and window shape. Each frame, so tuning the angle in the inspector and changing the
        /// window work at once. Writes only on a change.
        /// </summary>
        private void Update()
        {
            if (_matchScores == null || _matchScores.panel == null) return;
            RefreshPilot();
            _killFeedView?.Tick();
            EaseLockSize(Time.unscaledDeltaTime);
            var look = bridge.Context.HudLook;
            _radar?.EnableInClassList(RadarHiddenClass, look.CockpitView);
            RefreshDeathTint();
            var inset = look.PanelInset;
            if (inset == _panelInset) return;
            _panelInset = inset;

            var sideways = inset.x > 0f ? Length.Percent((inset.x + CornerMargin.x) * 100f) : new StyleLength(StyleKeyword.Null);
            // Top and bottom content sits in the 16:9 safe frame: the cut at the frame's corners, not the screen's.
            var framed = look.FramedPanelInset;
            var down = framed.y > 0f ? Length.Percent((framed.y + CornerMargin.y) * 100f) : new StyleLength(StyleKeyword.Null);
            _matchScores.style.left = sideways;
            _matchScores.style.top = down;
            _killFeed.style.right = sideways;
            _killFeed.style.top = down;
            if (_dock != null) _dock.style.bottom = down;
            if (_radar != null)
            {
                _radar.style.right = sideways;
                _radar.style.bottom = down;
            }

            RefreshAim();
            RefreshLock();
        }
    }
}
