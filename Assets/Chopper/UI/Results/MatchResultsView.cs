using System.Collections.Generic;
using Chopper.Presentation.Audio;
using Chopper.Presentation.Bridge;
using Chopper.Presentation.Hud;
using Chopper.Presentation.Results;
using Chopper.UI.Cockpit;
using Chopper.UI.Home;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace Chopper.UI.Results
{
    /// <summary>
    /// The end-of-match screen (<c>MatchResults.uxml</c>), from <see cref="MatchResultsModel"/>. It plays in steps:
    /// title, then the kill / death / score cards count up, then the XP lines come in one by one and the level bar fills
    /// (with LEVEL UP), then an award card for each pilot. PLAY AGAIN hides it until the next match; HOME leaves.
    /// While it shows, the cursor is free and flight input is off (<see cref="PresentationContext.MenuOpen"/>).
    /// </summary>
    [RequireComponent(typeof(PanelRenderer))]
    public sealed class MatchResultsView : MonoBehaviour
    {
        private const string HiddenClass = "results--hidden";
        private const int TeamColours = 8;
        /// <summary>The UXML names: "tab-summary" opens "view-summary".</summary>
        private static readonly string[] TabNames = { "summary", "board", "awards" };
        private const int SummaryTab = 0, BoardTab = 1;
        private const string StepClass = "results--step-";
        private const float CardsAt = 0.55f;
        private const float CountSeconds = 1.2f;
        private const float XpAt = 1.5f;
        private const float XpLineSeconds = 0.3f;
        private const float BarSeconds = 1.6f;
        private const float AwardsAt = 2.1f;
        private const float AwardStagger = 0.14f;

        [SerializeField, Tooltip("Scene presentation bridge; it owns the results model.")]
        private PresentationBridge bridge;

        private PresentationContext _context;
        private MatchResultsModel _model;
        private PanelRenderer _renderer;
        private VisualElement _root;
        /// <summary>Keeps the content in a centred 16:9 frame on wide screens.</summary>
        private SafeFrameBinding _safeFrame;
        /// <summary>Every list on the screen can be grabbed and dragged (owner, 9 Dec).</summary>
        private DragScrollBinding _dragScroll;
        private Label _banner;
        private Label _mode;
        private VisualElement _teamScores;
        private ScrollView _board;
        private Button[] _tabs;
        private VisualElement[] _views;
        private int _tab;
        private InputPromptLabels _prompts;
        private TerminalColourBinding _terminal;
        private Label _next;
        private Label _kills;
        private Label _deaths;
        private Label _score;
        private Label _pilotName;
        private VisualElement _pilot;
        private VisualElement _pilotPicture;
        private VisualElement _xpLines;
        private Label _xpTotal;
        private Label _level;
        private Label _levelUp;
        private Label _levelNeed;
        private SegmentBar _levelBar;
        /// <summary>Chassis and pilot mastery rows (null with an old layout).</summary>
        private VisualElement _mastery;
        private ScrollView _awards;
        private Button _playAgain;
        private Button _home;
        private CodecScan _scan;
        private readonly List<VisualElement> _lineElements = new();
        private readonly List<VisualElement> _playerElements = new();

        private bool _shown;
        private bool _ownsMenu;
        private float _shownAt;
        private int _step;
        private int _shownLevel;
        private int _barStep;
        private bool _silent;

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
            _model = _context.Results;
            _model.Built += OnBuilt;
            _model.VisibleChanged += RefreshVisible;
            _renderer = GetComponent<PanelRenderer>();
            _renderer.RegisterUIReloadCallback(OnUIReload);
        }

        private void OnDisable()
        {
            if (_renderer != null) _renderer.UnregisterUIReloadCallback(OnUIReload);
            if (_model != null)
            {
                _model.Built -= OnBuilt;
                _model.VisibleChanged -= RefreshVisible;
            }
            Unbind();
            ReleaseMenu();
        }

        private void OnUIReload(PanelRenderer panelRenderer, VisualElement rootElement, int version)
        {
            Unbind();
            _root = rootElement?.Q("results");
            if (_root == null) return;
            _safeFrame = new SafeFrameBinding(_root);
            _dragScroll = new DragScrollBinding(_root);
            _banner = _root.Q<Label>("banner");
            _mode = _root.Q<Label>("mode");
            _teamScores = _root.Q("team-scores");
            _board = _root.Q<ScrollView>("board");
            _tabs = new Button[TabNames.Length];
            _views = new VisualElement[TabNames.Length];
            for (var i = 0; i < TabNames.Length; i++)
            {
                var index = i;
                _tabs[i] = _root.Q<Button>("tab-" + TabNames[i]);
                _views[i] = _root.Q("view-" + TabNames[i]);
                // The buttons go away with the tree, so this needs no removal.
                _tabs[i].clicked += () => ShowTab(index);
            }
            _prompts = new InputPromptLabels(_root, _context.Prompts);
            _terminal = new TerminalColourBinding(_root, _context.TerminalColour);
            _next = _root.Q<Label>("next");
            _kills = _root.Q<Label>("kills");
            _deaths = _root.Q<Label>("deaths");
            _score = _root.Q<Label>("score");
            _pilot = _root.Q("pilot");
            _pilotPicture = _root.Q("pilot-picture");
            _pilotName = _root.Q<Label>("pilot-name");
            _xpLines = _root.Q("xp-lines");
            _xpTotal = _root.Q<Label>("xp-total");
            _level = _root.Q<Label>("level");
            _levelUp = _root.Q<Label>("level-up");
            _levelNeed = _root.Q<Label>("level-need");
            _levelBar = _root.Q<SegmentBar>("level-bar");
            _mastery = _root.Q("mastery");
            _awards = _root.Q<ScrollView>("awards");
            _scan = _root.Q<CodecScan>("scan");
            _playAgain = _root.Q<Button>("play-again");
            _home = _root.Q<Button>("home");
            _playAgain.clicked += OnPlayAgain;
            _home.clicked += OnHome;
            _shown = false;
            if (_model.Ready) Fill();
            RefreshVisible();
        }

        private void Unbind()
        {
            if (_playAgain != null) _playAgain.clicked -= OnPlayAgain;
            if (_home != null) _home.clicked -= OnHome;
            _playAgain = null;
            _home = null;
            _terminal?.Dispose();
            _terminal = null;
            _prompts?.Dispose();
            _prompts = null;
            _safeFrame?.Dispose();
            _dragScroll?.Dispose();
            _dragScroll = null;
            _safeFrame = null;
            _root = null;
        }

        private void OnBuilt()
        {
            if (_root == null) return;
            Fill();
            // A late stats message while it already shows: the new data, no replay.
            if (_shown) Jump();
        }

        private void RefreshVisible()
        {
            if (_root == null) return;
            var visible = _model.Visible;
            _root.EnableInClassList(HiddenClass, !visible);
            if (visible && !_shown) Begin();
            if (!visible && _shown)
            {
                _shown = false;
                ReleaseMenu();
            }
        }

        private void Begin()
        {
            _shown = true;
            _shownAt = Time.unscaledTime;
            _step = -1;
            SetStep(0);
            _scan?.Burst();
            _context.MenuOpen = true;
            _ownsMenu = true;
            if (_context.CameraRig != null) _context.CameraRig.SetCursorFree(true);
            _home.style.display = _context.CanOpenHome || _context.CanOpenHangar ? DisplayStyle.Flex : DisplayStyle.None;
            ShowTab(FirstTab, silent: true);
            _playAgain.Focus();
        }

        /// <summary>A spectator has no summary of their own.</summary>
        private int FirstTab => _model.Local != null ? SummaryTab : BoardTab;

        private void ShowTab(int tab, bool silent = false)
        {
            if (!silent && tab != _tab) Play(Sounds?.ResultsWindow);
            _tab = tab;
            for (var i = 0; i < _tabs.Length; i++)
            {
                _tabs[i].EnableInClassList("results__tab--active", i == tab);
                _views[i].EnableInClassList("results__view--active", i == tab);
            }
        }

        /// <summary>Q / E or the shoulder buttons, as in the hangar shop.</summary>
        private void StepTab(int step)
        {
            var first = FirstTab;
            var count = _tabs.Length - first;
            ShowTab(first + (_tab - first + step + count) % count);
        }

        private void ReadTabKeys()
        {
            var keyboard = Keyboard.current;
            var gamepad = Gamepad.current;
            if ((keyboard != null && keyboard.qKey.wasPressedThisFrame) || (gamepad != null && gamepad.leftShoulder.wasPressedThisFrame)) StepTab(-1);
            if ((keyboard != null && keyboard.eKey.wasPressedThisFrame) || (gamepad != null && gamepad.rightShoulder.wasPressedThisFrame)) StepTab(1);
        }

        private void ReleaseMenu()
        {
            if (!_ownsMenu || _context == null || _context.IsDisposed) return;
            _ownsMenu = false;
            _context.MenuOpen = false;
            if (_context.CameraRig != null) _context.CameraRig.SetCursorFree(false);
        }

        /// <summary>Fills the text and lists from the model; the animation sets the numbers.</summary>
        private void Fill()
        {
            _banner.text = _model.Draw ? "DRAW" : _model.Won ? "VICTORY" : _model.Local != null ? "DEFEAT" : _model.Banner;
            _banner.EnableInClassList("results__banner--long", _banner.text.Length > 8);
            _mode.text = "// " + _context.Match.ScoreboardTitle;
            _tabs[SummaryTab].style.display = _model.Local != null ? DisplayStyle.Flex : DisplayStyle.None;
            FillTeamScores();
            FillBoard();
            _banner.EnableInClassList("results__banner--won", _model.Won);
            _banner.EnableInClassList("results__banner--lost", _model.Local != null && !_model.Won && !_model.Draw);
            _pilotName.text = string.IsNullOrEmpty(_context.Match.LocalPilotText) ? "PILOT" : _context.Match.LocalPilotText;

            _xpLines.Clear();
            _lineElements.Clear();
            foreach (var line in _model.XpLines)
            {
                var row = new VisualElement { pickingMode = PickingMode.Ignore };
                row.AddToClassList("results-xp-line");
                row.Add(NewLabel(line.Label, "results-xp-line__label", "chopper-title"));
                row.Add(NewLabel($"+{line.Amount}", "results-xp-line__amount", "chopper-title"));
                _xpLines.Add(row);
                _lineElements.Add(row);
            }
            FillMastery();

            _awards.Clear();
            _playerElements.Clear();
            // Own card first, then the rest best first.
            if (_model.Local != null) AddPlayer(_model.Local);
            foreach (var player in _model.Players)
                if (player != _model.Local) AddPlayer(player);
            _shownLevel = 0;
            _barStep = 0;
        }

        /// <summary>"ALPHA 2 - 0 BRAVO", your team first; empty in Free For All.</summary>
        private void FillTeamScores()
        {
            _teamScores.Clear();
            foreach (var team in TeamsOwnFirst())
            {
                if (_teamScores.childCount > 0) _teamScores.Add(NewLabel("-", "results-teams__dash", "chopper-title"));
                var box = new VisualElement { pickingMode = PickingMode.Ignore };
                box.AddToClassList("results-teams__team");
                box.AddToClassList(TeamClassOf(team));
                box.Add(NewLabel(MatchHudModel.TeamName(team), "results-teams__name", "chopper-title"));
                box.Add(NewLabel(_context.Match.TeamScore(team).ToString(), "results-teams__score", "chopper-title"));
                _teamScores.Add(box);
            }
        }

        private static string TeamClassOf(byte team) => "results-team--" + (team == 0 ? 0 : (team - 1) % TeamColours + 1);

        private IEnumerable<byte> TeamsOwnFirst()
        {
            var match = _context.Match;
            var own = match.LocalTeam;
            if (own > 0 && own <= match.TeamCount) yield return own;
            for (byte team = 1; team <= match.TeamCount; team++)
                if (team != own) yield return team;
        }

        /// <summary>The SCOREBOARD tab: one column per team, best first; one wide column in Free For All.</summary>
        private void FillBoard()
        {
            _board.Clear();
            if (_context.Match.TeamCount == 0) AddColumn("PILOTS", "", 0);
            else
                foreach (var team in TeamsOwnFirst())
                    AddColumn(MatchHudModel.TeamName(team), _context.Match.TeamScore(team).ToString(), team);
        }

        private void AddColumn(string title, string score, byte team)
        {
            var column = new VisualElement { pickingMode = PickingMode.Ignore };
            column.AddToClassList("results-board__column");
            column.AddToClassList(TeamClassOf(team));
            var head = new VisualElement { pickingMode = PickingMode.Ignore };
            head.AddToClassList("results-board__head");
            head.Add(NewLabel(title, "results-board__title", "chopper-title"));
            head.Add(NewLabel(score, "results-board__score", "chopper-title"));
            column.Add(head);
            column.Add(BoardRow("results-board__names", "#", "PILOT", "CHOPPER", "K", "D", "DAMAGE", "SCORE"));
            var odd = false;
            foreach (var player in _model.Players)
            {
                if (team > 0 && player.Team != team) continue;
                var row = BoardRow("results-board__row", player.Place.ToString(), player.IsLocal ? $"{player.Name} (YOU)" : player.Name,
                    player.Chassis, player.Kills.ToString(), player.Deaths.ToString(), player.Damage.ToString(), player.Score.ToString());
                row.EnableInClassList("results-board__row--odd", odd);
                row.EnableInClassList("results-board__row--local", player.IsLocal);
                odd = !odd;
                column.Add(row);
            }
            _board.Add(column);
        }

        private static VisualElement BoardRow(string rowClass, string place, string name, string chassis, string kills, string deaths,
            string damage, string score)
        {
            var row = new VisualElement { pickingMode = PickingMode.Ignore };
            row.AddToClassList("results-board__line");
            row.AddToClassList(rowClass);
            row.Add(NewLabel(place, "results-board__place", "chopper-title"));
            row.Add(NewLabel(name, "results-board__name", "chopper-title"));
            row.Add(NewLabel(chassis, "results-board__chassis", "chopper-title"));
            row.Add(NewLabel(kills, "results-board__number", "chopper-title"));
            row.Add(NewLabel(deaths, "results-board__number", "chopper-title"));
            row.Add(NewLabel(damage, "results-board__number", "results-board__number--wide", "chopper-title"));
            row.Add(NewLabel(score, "results-board__number", "results-board__number--wide", "chopper-title"));
            return row;
        }

        private void AddPlayer(ResultsPlayer player)
        {
            var card = new VisualElement { pickingMode = PickingMode.Ignore };
            card.AddToClassList("results-player");
            card.EnableInClassList("results-player--local", player.IsLocal);

            var who = new VisualElement { pickingMode = PickingMode.Ignore };
            who.AddToClassList("results-player__who");
            who.Add(NewLabel(Ordinal(player.Place), "results-player__place", "chopper-title"));
            who.Add(NewLabel(player.IsLocal ? $"{player.Name} (YOU)" : player.Name, "results-player__name", "chopper-title"));
            if (!string.IsNullOrEmpty(player.Chassis))
            {
                // The chopper flown, with its maker's mark (owner, 2 Dec: logos outside the hangar too).
                var chassis = NewLabel(player.Chassis, "results-player__chassis", "chopper-title");
                if (player.Mark != null)
                {
                    var mark = new VisualElement { pickingMode = PickingMode.Ignore };
                    mark.AddToClassList("results-player__mark");
                    mark.style.backgroundImage = new StyleBackground(player.Mark);
                    chassis.Add(mark);
                    chassis.AddToClassList("results-player__chassis--mark");
                }
                who.Add(chassis);
            }
            who.Add(NewLabel($"{player.Kills} K  /  {player.Deaths} D", "results-player__kd", "chopper-body"));
            card.Add(who);

            var list = new VisualElement { pickingMode = PickingMode.Ignore };
            list.AddToClassList("results-player__awards");
            foreach (var award in player.Awards)
            {
                var chip = new VisualElement { pickingMode = PickingMode.Ignore };
                chip.AddToClassList("results-award");
                chip.EnableInClassList("results-award--funny", award.Tone == AwardTone.Funny);
                chip.EnableInClassList("results-award--shame", award.Tone == AwardTone.Shame);
                chip.Add(NewLabel(award.Title, "results-award__title", "chopper-title"));
                chip.Add(NewLabel(award.Line, "results-award__line", "chopper-body"));
                list.Add(chip);
            }
            card.Add(list);
            _awards.Add(card);
            _playerElements.Add(card);
        }

        private void Update()
        {
            if (_root == null || _root.panel == null) return;
            if (_model.Visible) _next.text = $"NEXT MATCH {_context.Match.TimerText}";
            if (!_shown) return;
            ReadTabKeys();
            RefreshPilot();
            Animate(Time.unscaledTime - _shownAt);
        }

        /// <summary>Everything at its end state (a rebuild while open).</summary>
        private void Jump()
        {
            _shownAt = Time.unscaledTime - 60f;
            _silent = true;
            Animate(60f);
            _silent = false;
        }

        private void Animate(float t)
        {
            SetStep(t >= AwardsAt ? 4 : t >= XpAt ? 3 : t >= CardsAt ? 2 : 1);

            var local = _model.Local;
            var count = Ease(Mathf.Clamp01((t - CardsAt) / CountSeconds));
            var kills = Count(local != null ? local.Kills : 0, count);
            var deaths = Count(local != null ? local.Deaths : 0, count);
            var score = Count(_model.Score, count);
            // A tick each time a number rolls (the cue's cooldown keeps it a fast clatter, not a buzz).
            if (_kills.text != kills || _deaths.text != deaths || _score.text != score) Play(Sounds?.ResultsTick);
            _kills.text = kills;
            _deaths.text = deaths;
            _score.text = score;

            // XP lines one by one; the total follows them.
            var shownXp = 0;
            var lines = _model.XpLines;
            for (var i = 0; i < _lineElements.Count; i++)
            {
                var on = t >= XpAt + XpLineSeconds * (i + 1);
                if (on && !_lineElements[i].ClassListContains("results-xp-line--in")) Ping(i);
                _lineElements[i].EnableInClassList("results-xp-line--in", on);
                if (on && i < lines.Count) shownXp += lines[i].Amount;
            }
            _xpTotal.text = $"+{shownXp}";

            // Then the level bar fills from the old total to the new one.
            var barStart = XpAt + XpLineSeconds * (_lineElements.Count + 1);
            var fill = Ease(Mathf.Clamp01((t - barStart) / BarSeconds));
            var xp = Mathf.RoundToInt(Mathf.Lerp(_model.XpBefore, _model.XpAfter, fill));
            var account = _context.Profile.AccountProgress(xp);
            var level = account.Level;
            var startLevel = _context.Profile.AccountProgress(_model.XpBefore).Level;
            _level.text = $"LVL {level}";
            _levelNeed.text = account.IsMax ? "MAX" : $"{account.Into} / {account.Needed} XP";
            // The bar climbs on from where the lines stopped, one note per step of the fill.
            var barStep = fill > 0f ? Mathf.Min(BarNotes, Mathf.FloorToInt(fill * BarNotes) + 1) : 0;
            if (barStep > _barStep) Ping(_lineElements.Count + barStep - 1);
            _barStep = barStep;
            _levelBar.value = account.Fill;
            // The mastery rows come in after the account bar is full.
            if (_mastery != null) _mastery.EnableInClassList("results-mastery--in", t >= barStart + BarSeconds);
            if (level != _shownLevel)
            {
                if (_shownLevel != 0 && level > _shownLevel)
                {
                    _scan?.Burst();
                    Play(Sounds?.ResultsLevelUp);
                }
                _shownLevel = level;
            }
            _levelUp.EnableInClassList("results-xp__level-up--on", level > startLevel);

            for (var i = 0; i < _playerElements.Count; i++)
            {
                var on = t >= AwardsAt + AwardStagger * i;
                if (on && !_playerElements[i].ClassListContains("results-player--in")) Play(Sounds?.ResultsAward);
                _playerElements[i].EnableInClassList("results-player--in", on);
            }
        }

        private SoundLibrary Sounds => _context.Sounds;

        /// <summary>Notes the level bar plays as it fills.</summary>
        private const int BarNotes = 4;
        /// <summary>
        /// Major pentatonic, in semitones, an octave and a half: any run of it sounds pleasant, and it stops before the
        /// ping turns shrill (more steps stay on the top note).
        /// </summary>
        private static readonly int[] Ladder = { 0, 2, 4, 7, 9, 12, 14, 16, 19 };

        /// <summary>The XP ping, <paramref name="step"/> notes up the ladder (XP lines first, then the bar).</summary>
        private void Ping(int step)
        {
            if (_silent || Sounds == null || Sounds.ResultsXp == null) return;
            var semitones = Ladder[Mathf.Clamp(step, 0, Ladder.Length - 1)];
            _context.Audio.PlayPitched(Sounds.ResultsXp, Mathf.Pow(2f, semitones / 12f));
        }

        /// <summary>A results sound, unless the screen is jumping to its end state.</summary>
        private void Play(SoundCue cue)
        {
            if (_silent || cue == null) return;
            _context.Audio.Play(cue);
        }

        private void SetStep(int step)
        {
            if (step == _step) return;
            // Each panel that pops in: the window sound (not when the screen hides or resets).
            if (step > _step && step > 0) Play(Sounds?.ResultsWindow);
            _step = step;
            for (var i = 1; i <= 4; i++) _root.EnableInClassList(StepClass + i, step >= i);
        }

        /// <summary>The live portrait (<see cref="Presentation.Hud.LocalPilotPortraitSystem"/> keeps drawing it).</summary>
        private void RefreshPilot()
        {
            var rig = _context.PilotPortrait;
            var show = rig != null && rig.HasPilot;
            _pilot.style.display = show ? DisplayStyle.Flex : DisplayStyle.None;
            if (!show) return;
            // Shot down or no chopper at the end: nothing else draws the portrait, so it idles here.
            if (!_context.Hud.HasChopper)
            {
                rig.UiAccent = _context.TerminalColour.Current.Shades.Mid;
                var camera = UnityEngine.Camera.main;
                rig.Tick(Time.unscaledDeltaTime, new Presentation.Pilots.PilotPortraitInput
                {
                    Facing = camera != null ? Quaternion.LookRotation(-camera.transform.forward, camera.transform.up) : Quaternion.identity,
                    Voice = rig.OwnVoice(_context.Audio),
                });
            }
            if (_pilotPicture.style.backgroundImage.value.renderTexture != rig.Texture)
                _pilotPicture.style.backgroundImage = Background.FromRenderTexture(rig.Texture);
        }

        private void OnPlayAgain() => _model.Dismiss();

        private void OnHome()
        {
            ReleaseMenu();
            if (_context.CanOpenHome) _context.OpenHome();
            else _context.OpenHangar();
        }

        private static float Ease(float t) => 1f - Mathf.Pow(1f - t, 3f);

        private static string Count(int value, float share) => Mathf.RoundToInt(value * share).ToString();

        /// <summary>One row per mastery track that gained XP: name, level, bar, the XP gained.</summary>
        private void FillMastery()
        {
            if (_mastery == null) return;
            _mastery.Clear();
            _mastery.RemoveFromClassList("results-mastery--in");
            foreach (var gain in _model.Mastery)
            {
                var row = new VisualElement { pickingMode = PickingMode.Ignore };
                row.AddToClassList("results-mastery__row");
                var head = new VisualElement { pickingMode = PickingMode.Ignore };
                head.AddToClassList("results-mastery__head");
                head.Add(NewLabel($"{gain.Label} MASTERY", "results-mastery__label", "chopper-title"));
                head.Add(NewLabel(gain.After.LevelText, "results-mastery__level", "chopper-title"));
                if (gain.LevelUp) head.Add(NewLabel("LEVEL UP", "results-mastery__up", "chopper-title"));
                head.Add(NewLabel($"+{gain.Gained}", "results-mastery__gain", "chopper-title"));
                row.Add(head);
                var bar = new SegmentBar { segments = 24, gap = 3f, value = gain.After.Fill, pickingMode = PickingMode.Ignore };
                bar.AddToClassList("results-mastery__bar");
                row.Add(bar);
                _mastery.Add(row);
            }
        }

        private static string Ordinal(int place) => place switch
        {
            1 => "1ST",
            2 => "2ND",
            3 => "3RD",
            _ => $"{place}TH",
        };

        private static Label NewLabel(string text, params string[] classes)
        {
            var label = new Label(text) { pickingMode = PickingMode.Ignore };
            foreach (var c in classes) label.AddToClassList(c);
            return label;
        }
    }
}
