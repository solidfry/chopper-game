using System;
using System.Collections.Generic;
using Chopper.Presentation.Audio;
using Chopper.Presentation.Camera;
using Chopper.Presentation.Config;
using Chopper.Presentation.Effects;
using Chopper.Presentation.Events;
using Chopper.Presentation.Feedback;
using Chopper.Presentation.Flow;
using Chopper.Presentation.Hangar;
using Chopper.Presentation.Hud;
using Chopper.Presentation.Profile;
using Chopper.Presentation.Results;
using UnityEngine;

namespace Chopper.Presentation.Bridge
{
    /// <summary>
    /// Everything presentation needs, in one object: config, audio, effects, HUD view models and look, camera and the event
    /// channel. Made by the scene's <see cref="PresentationBridge"/>; ECS presentation systems get it through
    /// <see cref="PresentationSystemBase"/>, UI through the bridge. Ticks all of them from one place.
    /// TODO: becomes the match <c>LifetimeScope</c> (VContainer) registrations.
    /// </summary>
    public sealed class PresentationContext : IDisposable
    {
        private readonly AudioService _audio;
        private readonly List<IDisposable> _owned = new();
        private readonly UnityEngine.SceneManagement.Scene _scene;
        private HangarModel _hangar;
        private Menu.HomeModel _home;
        private SceneFlow _flow;
        private MusicLibrary.Set _musicSet;
        private AudioClip _musicOverride;
        private bool _musicStarted;
        private float _musicLevel = -1f;
        /// <summary>Seconds the flying state has differed from the one the music level follows (see UpdateMusicLevel).</summary>
        private float _musicStateFor;
        private bool _musicFlying;
        /// <summary>Seconds of steady flight before the music ducks, and without a chopper before it comes back up.</summary>
        private const float MusicDuckAfter = 2f;
        private const float MusicRiseAfter = 1.5f;
        /// <summary>End of a match (owner, 26 Nov): the world sounds go down to this share in this many seconds, and the music comes up.</summary>
        private const float EndWorldLevel = 0.2f;
        private const float EndFadeSeconds = 3f;
        private SoundLoop _ambience;
        /// <summary>0 = chase view, 1 = cockpit view; moves slowly, so the sound changes with the camera blend.</summary>
        private float _cockpitMuffle;
        /// <summary>The server link closed (notice shown); <see cref="_leftAfterLinkLost"/> once the way out started.</summary>
        private bool _linkLost, _leftAfterLinkLost;
        /// <summary>Only <c>Flight/Scoreboard</c>, <c>Flight/Zoom</c> and <c>Flight/Vision</c> are on here; the flight actions are read by the simulation.</summary>
        private readonly Simulation.Input.PlayerControls _controls = new();

        public PresentationContext(GameConfig config, Transform root, ChopperCameraRig cameraRig)
        {
            Config = config;
            LoadoutChoices.Upgrade(config != null ? config.LoadoutCatalog : null);
            _scene = root != null ? root.gameObject.scene : default;
            WarmBindings();
            CameraRig = cameraRig;
            Events = new PresentationEvents();
            _audio = new AudioService(config != null ? config.Audio : null, root);
            Effects = new CombatEffects(config != null ? config.Effects : null, root);
            // Scene load is under the loading screen: cut the chopper hulls for wreck break-ups now, not at the first wreck.
            if (config != null && config.LoadoutCatalog != null)
            {
                var models = new System.Collections.Generic.List<GameObject>();
                foreach (var chassis in config.LoadoutCatalog.Chassis)
                    if (chassis != null) models.Add(chassis.Prefab);
                Effects.Debris.Prewarm(models);
            }
            var moduleRoot = new GameObject("Module Visuals").transform;
            moduleRoot.SetParent(root, false);
            ModuleVisuals = new EffectPool(moduleRoot);
            HudLook = new HudLook(config != null ? config.HudLook : null, Hud, Events, ScreenGrid);
            PilotPortrait = new Pilots.PilotPortraitRig(config != null && config.HudLook != null ? config.HudLook.PilotPortrait : null);
            var progression = config != null ? config.Progression : null;
            Profile = new ProfileService(PrefsProfileStore.ForThisWindow(), progression);
            Results = new MatchResultsModel(Match, Profile, progression, LocalFlight);
            Lobby = new Lobby.LobbyModel(Match, LobbyCardLook);
            LobbyLoadout = new Lobby.LobbyLoadout(config != null ? config.LoadoutCatalog : null, LoadoutChoices, HangarUnlocks);
            _owned.Add(new Lobby.AvatarRefresh(Avatars, Lobby));
            Social = new Chopper.Presentation.Social.SocialSession(
                new Chopper.Presentation.Social.RecentPlayers(new PlayerPrefsHangarPrefs()), Lobby, () => CustomGames, () => Party,
                _scene.name, Chopper.Presentation.Menu.HomeModel.SceneName, HangarStage.SceneName);
            _owned.Add(Social);
            _owned.Add(_player);
            if (cameraRig != null && config != null) cameraRig.UseSettings(config.Camera);

            _owned.Add(new CombatFeedback(this));
            _owned.Add(new MatchFeedback(this));
            _owned.Add(new TargetingFeedback(this));
            _owned.Add(Events.Subscribe<ConnectionLost>(OnConnectionLost));
            Simulation.Input.ControlOverrides.Load(_controls);
            _controls.Flight.Scoreboard.Enable();
            _controls.Flight.Zoom.Enable();
            _controls.Flight.Vision.Enable();
            Prompts = new InputPrompts(_controls);
            Keys = new KeyBindings(_controls, Prompts);
            _owned.Add(Keys);
            Prompts.Changed += ApplyPromptKeys;
            ApplyPromptKeys();
        }

        /// <summary>Locks off (the default while the game is in test): the hangar shows levels but lets you fit everything.</summary>
        private Simulation.Loadout.IPlayerUnlocks HangarUnlocks()
        {
            if (Config.Progression != null && Config.Progression.LocksOn) return new ProfileUnlocks(Profile);
            return new AllUnlocked();
        }

        /// <summary>
        /// A lobby card's look: the pilot's call sign and portrait, the chassis name, the account level, and the Steam
        /// avatar when the player has one (owner, 5 Dec: "what pilots they are" and "their display picture").
        /// </summary>
        private Lobby.CardLook LobbyCardLook(Lobby.PlayerCardInfo card, string name)
        {
            var catalog = Config != null ? Config.LoadoutCatalog : null;
            var pilot = catalog != null ? catalog.FindPilot(card.PilotId) : null;
            var chassis = catalog != null && catalog.TryGetChassis(card.ChassisId, out var spec) ? spec.Name : "";
            var level = card.Known ? Profile.AccountProgress(card.AccountXp).Level : 0;
            var picture = card.SteamId != 0 ? Avatars.AvatarOf(card.SteamId) : null;
            if (picture == null && pilot != null) picture = pilot.Portrait;
            var monogram = pilot != null && !string.IsNullOrEmpty(pilot.CallSign) ? pilot.CallSign.Substring(0, 1)
                : !string.IsNullOrEmpty(name) ? name.Substring(0, 1) : "?";
            return new Lobby.CardLook(pilot != null ? pilot.CallSign : "", chassis, level, picture, monogram);
        }

        /// <summary>
        /// The chassis class and pilot the player chose in the hangar: the whole match's mastery XP goes to them.
        /// Local for now; the server will count the real flight time per chassis and pilot (plan section 6a-1).
        /// </summary>
        private Simulation.Progression.FlightShare LocalFlight()
        {
            var chassisClass = Simulation.Loadout.ChassisClass.None;
            if (Config != null && Config.LoadoutCatalog != null && LoadoutChoices.TryLoad(out var selection, out _) &&
                Config.LoadoutCatalog.TryGetChassis(selection.ChassisId, out var chassis))
                chassisClass = chassis.Class;
            return new Simulation.Progression.FlightShare(chassisClass, LoadoutChoices.Pilot, 1f);
        }

        /// <summary>Key names for on-screen prompts, for the input device in use.</summary>
        public InputPrompts Prompts { get; }

        /// <summary>The player's own keys (options, CONTROLS).</summary>
        public KeyBindings Keys { get; }

        private void ApplyPromptKeys()
        {
            Hud.SetPromptKeys(Prompts.Key("Repair"), Prompts.Key("Ability"), Prompts.Key("Flares"), Prompts.Key("Pylon"),
                Prompts.Key("Zoom"), Prompts.Key("Vision"));
        }

        public GameConfig Config { get; }
        public IAudioService Audio => _audio;
        /// <summary>Street echo and occlusion input for the audio (the place probe writes it).</summary>
        public IAudioPlace AudioPlace => _audio;
        /// <summary>Can be null: cues are then not played.</summary>
        public SoundLibrary Sounds => Config != null ? Config.Audio : null;
        public CombatEffects Effects { get; }
        /// <summary>Pool for module prefabs fitted to chassis sockets (guns, pods, rotors...).</summary>
        public EffectPool ModuleVisuals { get; }
        public ChopperHudModel Hud { get; } = new();
        public MatchHudModel Match { get; } = new();
        public SpectatorHudModel Spectator { get; } = new();
        /// <summary>End-of-match screen: stats, awards, XP (<see cref="Feedback.MatchFeedback"/> fills it).</summary>
        public MatchResultsModel Results { get; }
        /// <summary>Pre-match lobby screen of a public server: players, time left, chat (<see cref="Feedback.MatchFeedback"/> fills it).</summary>
        public Lobby.LobbyModel Lobby { get; }
        /// <summary>The chassis and pilot picker in the lobby.</summary>
        public Lobby.LobbyLoadout LobbyLoadout { get; }
        /// <summary>The player's lifetime record: XP, totals, awards, achievements (local saves until Cloud Save).</summary>
        public ProfileService Profile { get; }
        /// <summary>Name and avatar (local now, Steam later).</summary>
        private readonly PlatformPlayer _player = new();
        /// <summary>The player's name, Steam id and picture from the store platform (Steam), once the root scope gives it.</summary>
        public IPlayerIdentity Identity => _player;
        /// <summary>Other players' Steam avatars (the lobby cards).</summary>
        public IAvatarSource Avatars => _player;

        /// <summary>The root scope's store platform (Steam, or offline). Called when the scene loads.</summary>
        public void UsePlatform(Services.Platform.IPlatformIdentity platform) => _player.Use(platform);

        /// <summary>Friends: status for them, recent players, invites (Home social panel). Offline until the root scope's.</summary>
        public Chopper.Presentation.Social.SocialSession Social { get; }

        /// <summary>The root scope's friends side (Steam, or offline). Called when the scene loads, after the custom games.</summary>
        public void UseSocial(Services.Platform.IPlatformSocial social) => Social.Use(social);
        /// <summary>Screen markers on other choppers and ground targets, and the rocket lead indicator.</summary>
        public WorldMarkerModel Markers { get; } = new();
        /// <summary>Retro HUD look: the HUD view attaches its document; gameplay drives glitches.</summary>
        public HudLook HudLook { get; }
        /// <summary>
        /// The live pilot portrait: the local pilot in a match (<see cref="Hud.LocalPilotPortraitSystem"/>), the shown
        /// pilot on the select screen. Its texture is null without the shader (Setup step 1).
        /// </summary>
        public Pilots.PilotPortraitRig PilotPortrait { get; }
        /// <summary>Can be null (no chase camera in the scene).</summary>
        public ChopperCameraRig CameraRig { get; }
        public PresentationEvents Events { get; }
        /// <summary>A menu (options) is open: flight input is blocked (<see cref="InputSettingsSystem"/>).</summary>
        public bool MenuOpen { get; set; }
        /// <summary>Saved control options (mouse steer, sensitivity, invert).</summary>
        public InputOptions InputOptions { get; } = new();
        /// <summary>The player's UI accent (saved; <c>TerminalColourBinding</c> applies it to each panel).</summary>
        public TerminalColourOption TerminalColour { get; } = new();
        /// <summary>The home screen's LED dot grid: cell size and strength (saved; <c>ScreenGridBinding</c>).</summary>
        public ScreenGridOption ScreenGrid { get; } = new();
        /// <summary>The local player's optics (zoom and special view). The camera system gives it the chopper's optics.</summary>
        public ZoomState Zoom { get; } = new();
        /// <summary>Hot things the special views mark besides targets (rockets, blasts). Effect systems add, the vision system reads.</summary>
        public HeatMarks HeatMarks { get; } = new();

        /// <summary>Player option: how solid each part of the HUD is. Saved.</summary>
        public HudOpacity HudOpacity { get; } = new();
        /// <summary>Each HUD group's colour: follows the terminal colour, a preset or a custom pick (saved).</summary>
        public HudColours HudColours { get; } = new();
        /// <summary>The hangar's saved loadout and skin (read again by the client world when a match starts).</summary>
        public LoadoutChoiceStore LoadoutChoices { get; } = new();
        /// <summary>Hangar view model; made on first use (null without a loadout catalog). Only the hangar scene uses it.</summary>
        public HangarModel Hangar => _hangar ??= Config != null && Config.LoadoutCatalog != null
            ? new HangarModel(Config.LoadoutCatalog, Config.Skins, LoadoutChoices,
                HangarUnlocks(), Config.Maps, Profile)
            : null;
        /// <summary>Home screen view model; made on first use (null without a loadout catalog). Only the home scene uses it.</summary>
        public Menu.HomeModel Home => _home ??= Config != null && Config.LoadoutCatalog != null
            ? new Menu.HomeModel(Config.LoadoutCatalog, LoadoutChoices, Config.Maps, Profile, Identity, Config.Modes)
            : null;
        public bool IsDisposed { get; private set; }

        /// <summary>The home scene is in the build and not the open one.</summary>
        public bool CanOpenHome => UnityEngine.SceneManagement.SceneManager.GetActiveScene().name != Menu.HomeModel.SceneName &&
                                   Application.CanStreamedLevelBeLoaded(Menu.HomeModel.SceneName);

        /// <summary>Back to the main menu (stops a local match once the screen is covered).</summary>
        public void OpenHome()
        {
            if (!CanOpenHome) return;
            MenuOpen = false;
            LoadScene(Menu.HomeModel.SceneName, StopSession, "HOME");
        }

        /// <summary>Starts a local training match on <paramref name="scene"/> (worlds start once the screen is covered).</summary>
        public bool StartTraining(string scene, string label = null) =>
            !string.IsNullOrEmpty(scene) && LoadMatch(scene, true, null, label, Simulation.Session.LocalSession.StartInSteps());

        /// <summary>
        /// Loads a match scene with a briefing on the load screen (map, mode, rules, a tip; the time and weather follow
        /// when the server announces them, see <c>BriefingConditionsSystem</c>). Training: the local training rules;
        /// otherwise the mode saved in <see cref="LoadoutChoices"/>.
        /// </summary>
        /// <param name="prepare">Set-up split over frames under the cover (<see cref="SceneFlow.Load"/>).</param>
        /// <param name="modeId">The mode for the briefing when it is not the saved one (a match to watch).</param>
        public bool LoadMatch(string scene, bool training, Action whenCovered = null, string label = null, Func<bool> prepare = null,
            string modeId = null)
        {
            if (_flow == null || _flow.IsDisposed)
            {
                if (prepare == null) return LoadScene(scene, whenCovered, label);
                return LoadScene(scene, () => { whenCovered?.Invoke(); RunAll(prepare); }, label);
            }
            if (_flow.Busy) return false;
            if (_flow.Load(scene, whenCovered, label, MakeBriefing(scene, training, modeId), prepare)) return true;
            whenCovered?.Invoke();
            RunAll(prepare);
            UnityEngine.SceneManagement.SceneManager.LoadScene(scene);
            return true;
        }

        /// <summary>Leaving this scene and the load screen covers at least <paramref name="share"/> of the view.</summary>
        public bool ScreenCovered(float share = 1f) => _flow != null && !_flow.IsDisposed && _flow.Leaving && _flow.Model.Cover >= share;

        /// <summary>
        /// Builds the UI data-binding property bags of the HUD models now (cheap after the first time). The cockpit
        /// screens' first binding cost 144 ms in the match-load frame (profiled 27 Nov); this moves it to Home start.
        /// </summary>
        private static void WarmBindings()
        {
            Unity.Properties.PropertyBag.GetPropertyBag(typeof(Hud.ChopperHudModel));
            Unity.Properties.PropertyBag.GetPropertyBag(typeof(Hud.MatchHudModel));
        }

        /// <summary>No flow to spread it over frames: all steps now.</summary>
        private static void RunAll(Func<bool> prepare)
        {
            if (prepare == null) return;
            for (var i = 0; i < 16 && !prepare(); i++) { }
        }

        /// <summary>The match's time and weather on the load screen's briefing (client, once the server says).</summary>
        public void SetBriefingConditions(string conditions)
        {
            if (_flow != null && !_flow.IsDisposed) _flow.SetBriefingConditions(conditions);
        }

        /// <summary>The map's name for the screen, in capitals: its catalogue name, else the scene name made readable.</summary>
        public string MapName(string scene)
        {
            var map = Config != null && Config.Maps != null ? Config.Maps.FindScene(scene) : null;
            return map != null && !string.IsNullOrEmpty(map.DisplayName) ? map.DisplayName.ToUpperInvariant() : SceneFlow.Pretty(scene);
        }

        private MatchBriefing MakeBriefing(string scene, bool training, string modeId)
        {
            var briefing = new MatchBriefing { Map = MapName(scene), Training = training };
            if (training)
            {
                briefing.Mode = "TRAINING";
                briefing.Tagline = "LOCAL FLIGHT // NO SCORE";
                briefing.Rules = "TARGETS AND BOTS ON THE RANGE\nOPEN THE MENU TO LEAVE";
                return briefing;
            }
            var mode = Config != null && Config.Modes != null ? Config.Modes.Resolve(string.IsNullOrEmpty(modeId) ? LoadoutChoices.MatchMode : modeId) : null;
            briefing.Mode = mode != null && !string.IsNullOrEmpty(mode.DisplayName) ? mode.DisplayName.ToUpperInvariant() : "MATCH";
            briefing.Tagline = mode?.Tagline?.ToUpperInvariant() ?? "";
            briefing.Rules = mode?.Rules?.ToUpperInvariant() ?? "";
            briefing.Players = mode?.Players?.ToUpperInvariant() ?? "";
            return briefing;
        }

        /// <summary>The hangar scene is in the build, so a match can go back to it.</summary>
        /// <summary>This client watches the match and has something in view (<see cref="Camera.ObserverCameraSystem"/>).</summary>
        public bool Observing { get; set; }

        /// <summary>
        /// The chopper whose cockpit the camera can be in: your own, or the one a spectator sits in (else Null). Its hull
        /// hides while <see cref="ChopperCameraRig.HidesOwnChopper"/>.
        /// </summary>
        public Unity.Entities.Entity CockpitChopper { get; set; }

        /// <summary>The camera shows the nuke going off (<see cref="Camera.NukeCameraSystem"/>); no other camera moves it.</summary>
        public bool BlastShot { get; set; }

        public bool CanOpenHangar => UnityEngine.SceneManagement.SceneManager.GetActiveScene().name != HangarStage.SceneName &&
                                     Application.CanStreamedLevelBeLoaded(HangarStage.SceneName);

        /// <summary>
        /// Test windows (<c>-autoMatch</c> or <c>-join IP:PORT</c>): the home screen goes straight on to the hangar,
        /// where <see cref="HangarStage"/> starts the search or the join.
        /// </summary>
        public bool TestAutoStart => Simulation.Session.ServerArgs.Flag("-autoMatch") ||
                                     !string.IsNullOrEmpty(Simulation.Session.ServerArgs.String("-join"));

        /// <summary>Leaves the match (<see cref="Simulation.Session.LocalSession.Stop"/>) and loads the hangar.</summary>
        public void OpenHangar()
        {
            if (!CanOpenHangar) return;
            MenuOpen = false;
            // Stopped once the screen is covered, so the match does not vanish before the transition.
            LoadScene(HangarStage.SceneName, StopSession);
        }

        /// <summary>A scene of the match pool or training list: the hangar is the only menu scene so far.</summary>
        public bool IsMatchScene => _musicSet == MusicLibrary.Set.Match;

        /// <summary>
        /// Every scene change goes through here: with the scene flow, the screen breaks up into blocks, then
        /// <paramref name="whenCovered"/> runs and the scene loads; without it (no root scope) both happen at once.
        /// False when a transition already runs.
        /// </summary>
        /// <param name="label">Shown on the transition; empty = the scene name.</param>
        public bool LoadScene(string scene, Action whenCovered = null, string label = null)
        {
            if (_flow != null && !_flow.IsDisposed)
            {
                if (_flow.Busy) return false;
                if (_flow.Load(scene, whenCovered, label)) return true;
            }
            whenCovered?.Invoke();
            UnityEngine.SceneManagement.SceneManager.LoadScene(scene);
            return true;
        }

        /// <summary>Shows why the link closed, then leaves (<see cref="LeaveAfterLinkLost"/>, from <see cref="Tick"/>).</summary>
        private void OnConnectionLost(ConnectionLost message)
        {
            if (_linkLost) return;
            _linkLost = true;
            Debug.LogWarning($"Server link closed: {message.Reason} (was connected: {message.WasConnected}).");
            Notify(ConnectionNotice.Title(message.WasConnected), ConnectionNotice.Text(message.Reason, message.WasConnected),
                NoticeKind.Error, 8f);
        }

        /// <summary>
        /// Not done in <see cref="OnConnectionLost"/>: that runs inside the client world's update, which must not
        /// dispose itself. A match goes back to the home screen (the hangar without one), worlds stopped once the screen
        /// is covered. A menu scene (the hangar joining a server) stops the dead worlds at once and stays, ready for the
        /// next join; the hangar sees the worlds are gone and stops waiting. False while a transition runs (try again).
        /// </summary>
        private bool LeaveAfterLinkLost()
        {
            if (!IsMatchScene)
            {
                StopSession();
                _linkLost = false;
                return false;
            }
            MenuOpen = false;
            if (CanOpenHome) return LoadScene(Menu.HomeModel.SceneName, StopSession, "LINK LOST");
            if (CanOpenHangar) return LoadScene(HangarStage.SceneName, StopSession, "LINK LOST");
            StopSession();
            return true;
        }

        /// <summary>Editor tuning: runs the transition with no scene change. False with no scene flow or while one runs.</summary>
        public bool PreviewTransition() => _flow != null && !_flow.IsDisposed && _flow.Preview();

        /// <summary>
        /// Shows a toast notice (<see cref="NotificationFeed"/> on the scene flow, so it outlives this scene). Without a
        /// scene flow (no root scope) it goes to the log only.
        /// </summary>
        public void Notify(string title, string text = null, NoticeKind kind = NoticeKind.Info, float seconds = 0f)
        {
            if (_flow != null && !_flow.IsDisposed) _flow.Notices.Post(title, text, kind, seconds);
            else Debug.Log($"Notice ({kind}): {title} {text}");
        }

        /// <summary>
        /// The game's scene flow (root scope; it outlives this scene): music and volumes move to it, and this scene tells
        /// it when it is ready to show. Called when the scene loads; music already started moves over.
        /// </summary>
        /// <summary>Custom games (Relay host and join, the server browser); from the root scope. Null without services.</summary>
        public Services.Sessions.ICustomGameService CustomGames { get; private set; }

        /// <summary>The root scope's custom game service (it outlives this scene). Called when the scene loads.</summary>
        public void UseCustomGames(Services.Sessions.ICustomGameService service) => CustomGames = service;

        /// <summary>Public matches to watch; from the root scope. Null without services.</summary>
        public Services.Sessions.ILiveMatchService LiveMatches { get; private set; }

        /// <summary>The root scope's live match service (it outlives this scene). Called when the scene loads.</summary>
        public void UseLiveMatches(Services.Sessions.ILiveMatchService matches) => LiveMatches = matches;

        /// <summary>The party (friends who queue together); from the root scope. Null without services.</summary>
        public Services.Sessions.IPartyService Party { get; private set; }

        /// <summary>The root scope's party service (it outlives this scene). Called when the scene loads.</summary>
        public void UseParty(Services.Sessions.IPartyService party) => Party = party;

        /// <summary>Stops the netcode worlds and leaves a custom game (the host's leave closes it for everyone).</summary>
        public void StopSession()
        {
            if (CustomGames == null || !CustomGames.InGame)
            {
                Simulation.Session.LocalSession.Stop();
                return;
            }
            // Custom game: leave the session first. Its Relay handler cleans up the drivers in the worlds, so the worlds
            // must still exist ("LeaveModule NetworkModule failed: The World has already been Disposed" otherwise).
            Cysharp.Threading.Tasks.UniTaskExtensions.Forget(LeaveThenStop(CustomGames));
        }

        /// <summary>Most seconds to wait for the session to close before the worlds stop anyway.</summary>
        private const float LeaveTimeoutSeconds = 3f;

        private static async Cysharp.Threading.Tasks.UniTask LeaveThenStop(Services.Sessions.ICustomGameService games)
        {
            try
            {
                await Cysharp.Threading.Tasks.UniTaskExtensions.Timeout(games.LeaveAsync(),
                    TimeSpan.FromSeconds(LeaveTimeoutSeconds), Cysharp.Threading.Tasks.DelayType.Realtime);
            }
            catch (Exception e)
            {
                Debug.LogWarning($"[Custom] Leaving the session took too long or failed ({e.Message}); stopping anyway.");
            }
            Simulation.Session.LocalSession.Stop();
        }

        /// <summary>
        /// Keeps the loading screen up while <paramref name="holder"/> still sets up something heavy that the first view
        /// shows (the Home city). Call <see cref="ReleaseReady"/> when it is done; the flow's hold time is the limit.
        /// </summary>
        public void HoldReady(object holder) => _readyHolds.Add(holder);
        public void ReleaseReady(object holder) => _readyHolds.Remove(holder);
        private readonly System.Collections.Generic.HashSet<object> _readyHolds = new();

        public void UseSceneFlow(SceneFlow flow)
        {
            if (flow == null || flow == _flow || flow.IsDisposed) return;
            _flow = flow;
            flow.Attach(Sounds);
            _audio.UseShared(flow.Music, flow.Volumes);
            if (_musicStarted) StartMusic();
        }

        /// <summary>
        /// Call from Start or later: the mixer ignores volume changes during Awake. Music: <paramref name="musicOverride"/>
        /// if set, else the config's <see cref="MusicLibrary"/> set (menu identity track, or the match playlist).
        /// </summary>
        public void Start(MusicLibrary.Set musicSet, AudioClip musicOverride)
        {
            _musicSet = musicSet;
            _musicOverride = musicOverride;
            _musicStarted = true;
            _audio.ApplySavedVolumes();
            StartMusic();
            StartAmbience();
        }

        /// <summary>City maps (<c>Map_*</c> scenes): the city's sound under everything, on the Ambient channel. Every scene: its place's reverb.</summary>
        private void StartAmbience()
        {
            if (Sounds == null) return;
            var city = _scene.name.StartsWith("Map_", StringComparison.Ordinal);
            // The place's reverb and distance rules (AudioSpace): city echo, or open ground.
            _audio.SetSpace(Sounds.Space(city));
            if (_ambience != null || !city) return;
            _ambience = _audio.StartLoop(Sounds.CityAmbience, Vector3.zero);
        }

        /// <summary>
        /// Menus: the match search started or stopped. Searching plays the queue track (it carries on through the
        /// loading screen into the match scene); stopping goes back to the menu track.
        /// </summary>
        public void SetSearching(bool searching)
        {
            var music = Config != null ? Config.Music : null;
            if (music == null || music.Queue == null || _musicSet != MusicLibrary.Set.Menu || _musicOverride != null) return;
            _audio.PlayMusic(searching ? music.Queue : music.Menu, music.CrossFadeSeconds);
        }

        /// <summary>True while a match scene holds its playlist back for the queue track to finish the loading screen.</summary>
        private bool _playlistAfterCover;

        private void StartMusic()
        {
            _musicLevel = -1f;
            _musicFlying = false;
            _musicStateFor = 0f;
            var music = Config != null ? Config.Music : null;
            // Across a scene change the old scene's music is still playing: cross-fade into this scene's set.
            var fade = music != null && _flow != null ? music.SceneCrossFadeSeconds : 1.5f;
            if (_musicOverride != null) _audio.PlayMusic(_musicOverride, fade);
            else if (music == null || _musicSet == MusicLibrary.Set.None) return;
            else if (_musicSet == MusicLibrary.Set.Menu) _audio.PlayMusic(music.Menu, fade);
            // From a match search: the queue track plays on through the loading screen; the playlist starts after it.
            else if (music.Queue != null && _audio.CurrentMusic == music.Queue && _flow != null) _playlistAfterCover = true;
            else _audio.PlayPlaylist(music.Match, music.CrossFadeSeconds);
            UpdateMusicLevel();
        }

        /// <summary>
        /// Menus: full level. Matches: down while you fly, so the rotors and guns come through; up a little while you
        /// wait to spawn and on the results.
        /// </summary>
        /// <remarks>
        /// Steady (owner, 26 Nov: music should blend after loading screens): the level holds while a transition covers the
        /// screen, ducks only after <see cref="MusicDuckAfter"/> s of flight and rises only after <see cref="MusicRiseAfter"/>
        /// s without a chopper, so a spawn, a respawn or a short gap does not pump it.
        /// </remarks>
        private void UpdateMusicLevel(float deltaTime = 0f)
        {
            var music = Config != null ? Config.Music : null;
            if (music == null || !_musicStarted) return;
            var covered = _flow != null && _flow.Model.Cover > 0.001f;
            var flyingNow = Hud.HasChopper && !Match.BannerVisible && !covered;
            if (flyingNow == _musicFlying) _musicStateFor = 0f;
            else
            {
                _musicStateFor += deltaTime;
                if (_musicStateFor >= (flyingNow ? MusicDuckAfter : MusicRiseAfter))
                {
                    _musicFlying = flyingNow;
                    _musicStateFor = 0f;
                }
            }
            // Results: the music comes up to the menu level.
            var level = _musicSet == MusicLibrary.Set.Menu || Match.MatchOver ? music.MenuLevel
                : _musicFlying ? music.CombatLevel : music.IdleLevel;
            if (Mathf.Approximately(level, _musicLevel)) return;
            _musicLevel = level;
            _audio.SetMusicLevel(level, music.LevelFadeSeconds);
        }

        /// <summary>The world sounds fade down while the results show, and back up when a match starts again.</summary>
        private void UpdateMatchFade(float deltaTime)
        {
            var target = Match.MatchOver ? EndWorldLevel : 1f;
            _audio.MatchFade = Mathf.MoveTowards(_audio.MatchFade, target, (1f - EndWorldLevel) / EndFadeSeconds * deltaTime);
        }

        /// <summary>In a cockpit view, sounds are heard from inside (<see cref="CueMuffle"/>). Blends in log steps, as hearing does.</summary>
        private void UpdateOutsideSounds(float deltaTime)
        {
            var sounds = Sounds;
            if (sounds == null) return;
            var target = CameraRig != null && CameraRig.HidesOwnChopper ? 1f : 0f;
            _cockpitMuffle = Mathf.Lerp(_cockpitMuffle, target, 1f - Mathf.Exp(-sounds.CutoffSpeed * deltaTime));
            _audio.SetCutoffs(LogLerp(sounds.ChaseCutoff, sounds.CockpitCutoff, _cockpitMuffle),
                LogLerp(sounds.ChaseCutoff, sounds.CabinCutoff, _cockpitMuffle));
        }

        private static float LogLerp(float from, float to, float t) => Mathf.Exp(Mathf.Lerp(Mathf.Log(from), Mathf.Log(to), t));

        public void Tick(float deltaTime, float unscaledDeltaTime)
        {
            _audio.Tick(unscaledDeltaTime);
            if (_linkLost && !_leftAfterLinkLost) _leftAfterLinkLost = LeaveAfterLinkLost();
            UpdateMusicLevel(unscaledDeltaTime);
            if (_playlistAfterCover && _flow != null && _flow.Model.Cover <= 0.001f)
            {
                _playlistAfterCover = false;
                var music = Config != null ? Config.Music : null;
                if (music != null) _audio.PlayPlaylist(music.Match, music.CrossFadeSeconds);
            }
            UpdateMatchFade(unscaledDeltaTime);
            UpdateOutsideSounds(unscaledDeltaTime);
            // The scene flow keeps the screen covered until this scene is ready: a match scene once your chopper spawned.
            if (_flow != null && _readyHolds.Count == 0 && _flow.WaitingFor(_scene) && (!IsMatchScene || Hud.HasChopper || Observing)) _flow.SceneReady(_scene);
            Effects.Tick(deltaTime);
            ModuleVisuals.Tick(deltaTime);
            Hud.Tick(deltaTime);
            Prompts.Tick();
            Match.SetScoreboardHeld(!MenuOpen && _controls.Flight.Scoreboard.IsPressed());
            UpdateOptics(unscaledDeltaTime);
            Match.Tick(deltaTime);
            Results.Tick(unscaledDeltaTime);
            Lobby.Tick(unscaledDeltaTime);
            HudLook.CockpitView = CameraRig != null && CameraRig.HidesOwnChopper;
            HudLook.RespawnLeft = Hud.HasChopper ? -1f : Match.RespawnLeft;
            HudLook.Tick(unscaledDeltaTime);
        }

        /// <summary>The Zoom and Vision keys (a click when they do something), and their two
        /// switches on the HUD.</summary>
        private void UpdateOptics(float deltaTime)
        {
            if (!MenuOpen && Zoom.StepCount > 0 && _controls.Flight.Zoom.WasPressedThisFrame())
            {
                Zoom.Cycle();
                PlayUi();
            }
            if (!MenuOpen && Zoom.Mode != Simulation.Combat.VisionMode.None && _controls.Flight.Vision.WasPressedThisFrame())
            {
                Zoom.ToggleVision();
                PlayUi();
            }
            Zoom.Tick(deltaTime);

            Hud.SetOptics(Zoom.ZoomLabel, Zoom.Zoomed, Zoom.VisionLabel, Zoom.VisionOn);
        }

        private void PlayUi()
        {
            var sounds = Sounds;
            if (sounds != null) _audio.Play(sounds.UINavigate);
        }

        public void Dispose()
        {
            if (IsDisposed) return;
            IsDisposed = true;
            foreach (var owned in _owned) owned.Dispose();
            HudLook.Dispose();
            PilotPortrait.Dispose();
            Events.Dispose();
            Effects.Dispose();
            ModuleVisuals.Dispose();
            // The mixer lives across scenes: the next scene starts with the world at full.
            _audio.MatchFade = 1f;
            _audio.Dispose();
            _controls.Flight.Scoreboard.Disable();
            _controls.Flight.Zoom.Disable();
            _controls.Flight.Vision.Disable();
            _controls.Dispose();
        }
    }
}
