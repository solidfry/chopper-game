using System;
using System.Collections.Generic;
using System.Text;
using Chopper.Simulation.Combat;
using Chopper.Simulation.Match;
using Unity.Properties;
using UnityEngine.UIElements;

namespace Chopper.Presentation.Hud
{
    /// <summary>Whose name it is, for its colour in the kill feed.</summary>
    public enum KillFeedSide : byte
    {
        /// <summary>Nobody's side is known (no team yet in a team mode): plain text.</summary>
        Other,
        You,
        Ally,
        Enemy,
    }

    /// <summary>How a kill was made, as a picture in the kill feed row.</summary>
    public enum KillFeedIcon : byte
    {
        None,
        /// <summary>Bullets: a gun or a turret.</summary>
        Gun,
        /// <summary>A missile, a rocket, a bomb or any other blast.</summary>
        Blast,
        /// <summary>Damage over time: fire or corrosion.</summary>
        Burn,
        /// <summary>Hit the ground, a wall or another chopper.</summary>
        Crash,
        /// <summary>Left the arena.</summary>
        Bounds,
        /// <summary>A building that a pilot brought down.</summary>
        Building,
    }

    /// <summary>
    /// One kill feed row: killer, how, victim. A crash or bounds death with nobody to credit has no killer. Rows are
    /// made once per kill; <see cref="Remaining"/> counts down (the view fades a row out near the end).
    /// </summary>
    public readonly struct KillFeedEntry
    {
        /// <summary>Goes up by one per kill, so the view can tell a new row from one it already shows.</summary>
        public readonly int Id;
        /// <summary>Empty: nobody gets the kill.</summary>
        public readonly string Killer;
        public readonly KillFeedSide KillerSide;
        /// <summary>The weapon ("HOMING MISSILES"), or the way down ("CRASH", "OUT OF BOUNDS"); may be empty.</summary>
        public readonly string How;
        /// <summary>True when <see cref="How"/> is a weapon name, false for a crash or bounds.</summary>
        public readonly bool HowIsWeapon;
        public readonly KillFeedIcon Icon;
        public readonly string Victim;
        public readonly KillFeedSide VictimSide;
        public readonly float Remaining;

        public KillFeedEntry(int id, string killer, KillFeedSide killerSide, string how, bool howIsWeapon, string victim,
            KillFeedSide victimSide, float remaining, KillFeedIcon icon = KillFeedIcon.None)
        {
            Id = id;
            Killer = killer ?? "";
            KillerSide = killerSide;
            How = how ?? "";
            HowIsWeapon = howIsWeapon;
            Victim = victim ?? "";
            VictimSide = victimSide;
            Remaining = remaining;
            Icon = icon;
        }

        public bool HasKiller => Killer.Length > 0;
        /// <summary>You made this kill or died in it: the row stands out.</summary>
        public bool InvolvesYou => KillerSide == KillFeedSide.You || VictimSide == KillFeedSide.You;

        public KillFeedEntry WithRemaining(float remaining) =>
            new(Id, Killer, KillerSide, How, HowIsWeapon, Victim, VictimSide, remaining, Icon);
    }

    /// <summary>One player on the scoreboard. <see cref="MatchHudModel.Scoreboard"/> holds them best first.</summary>
    public readonly struct ScoreboardRow
    {
        public readonly int NetworkId;
        /// <summary>1 = first. Players with the same kills and deaths share a place.</summary>
        public readonly int Place;
        /// <summary>"VIPER 3", or "PILOT 3" without a pilot. Never "YOU": <see cref="IsLocal"/> marks the own row.</summary>
        public readonly string Name;
        /// <summary>Chassis display name ("GUNSHIP"), "" until the chopper is seen.</summary>
        public readonly string Chassis;
        public readonly int Kills;
        public readonly int Deaths;
        public readonly bool IsLocal;
        /// <summary>Team modes: the player's team (0 in Free For All).</summary>
        public readonly byte Team;
        /// <summary>The chassis maker's square mark (Logos/Mark_*); null when unknown.</summary>
        public readonly UnityEngine.Texture2D Mark;

        public ScoreboardRow(int networkId, int place, string name, string chassis, int kills, int deaths, bool isLocal, byte team = 0,
            UnityEngine.Texture2D mark = null)
        {
            Mark = mark;
            NetworkId = networkId;
            Place = place;
            Name = name;
            Chassis = chassis;
            Kills = kills;
            Deaths = deaths;
            IsLocal = isLocal;
            Team = team;
        }
    }

    /// <summary>
    /// View model for the match part of the HUD: timer, scores, kill feed, the scoreboard and the end-of-match banner.
    /// <see cref="Feedback.MatchFeedback"/> fills it from match messages; UI Toolkit reads it through data binding.
    /// </summary>
    public sealed class MatchHudModel : INotifyBindablePropertyChanged
    {
        public const int MaxKillFeedEntries = 5;
        public const float KillFeedEntrySeconds = 5f;
        /// <summary>Your own kills and deaths stay longer: they matter more to you.</summary>
        public const float KillFeedOwnEntrySeconds = 8f;

        private readonly Dictionary<int, (int Kills, int Deaths)> _scores = new();
        private readonly List<KillFeedEntry> _killFeed = new();
        private int _killFeedNextId = 1;
        private int _killFeedVersion;
        private readonly StringBuilder _builder = new();

        private int _localNetworkId;
        private readonly Dictionary<int, string> _callSigns = new();
        /// <summary>Full names that replace "CALLSIGN id" (server bots).</summary>
        private readonly Dictionary<int, string> _names = new();
        private readonly Dictionary<int, string> _chassis = new();
        private readonly Dictionary<int, UnityEngine.Texture2D> _marks = new();
        private readonly List<ScoreboardRow> _rows = new();
        private bool _scoreboardHeld;
        private bool _scoreboardVisible;
        private string _localPilotText = "";
        private MatchPhase _phase;
        private float _timeRemaining;
        private int _winnerNetworkId;
        private MatchMode _mode;
        private int _teamCount;
        private byte _winnerTeam;
        private readonly Dictionary<int, byte> _teams = new();
        private readonly int[] _teamScores = new int[TeamRules.MaxTeams + 1];

        /// <summary>Team names in order (team 1 = ALPHA). Shown on the HUD, the scoreboard and the banner.</summary>
        public static readonly string[] TeamNames = { "", "ALPHA", "BRAVO", "CHARLIE", "DELTA", "ECHO", "FOXTROT", "GOLF", "HOTEL" };

        public static string TeamName(byte team) => team < TeamNames.Length ? TeamNames[team] : $"TEAM {team}";

        public bool IsTeamMode => TeamRules.IsTeamMode(_mode);
        public MatchMode Mode => _mode;
        public byte LocalTeam => _teams.TryGetValue(_localNetworkId, out var team) ? team : TeamRules.None;
        public int TeamCount => IsTeamMode ? _teamCount : 0;
        /// <summary>The match (or the round) was won by the local player or their team.</summary>
        public bool LocalWon => IsTeamMode ? _winnerTeam != TeamRules.None && _winnerTeam == LocalTeam
            : _winnerNetworkId != 0 && _winnerNetworkId == _localNetworkId;
        public bool NobodyWon => IsTeamMode ? _winnerTeam == TeamRules.None : _winnerNetworkId == 0;
        public int TeamScore(byte team) => team < _teamScores.Length ? _teamScores[team] : 0;

        private string _timerText = "00:00";
        private string _localScoreText = "0 K / 0 D";
        private string _leaderText = "";
        private string _killFeedText = "";
        private string _bannerText = "";
        private bool _bannerVisible;
        private string _deathAlertText = "";
        private bool _deathAlertVisible;
        private string _respawnText = "";
        private const float TakeOffShowSeconds = 1.5f;
        private string _startCaption = "";
        private string _startCount = "";
        private float _takeOffLeft;
        /// <summary>Seconds until the next chopper; below 0 = no countdown known.</summary>
        private float _respawnLeft = -1f;
        private Callout _objectiveStatus = Callout.Empty;
        private Callout _objectiveFlash = Callout.Empty;
        private float _flashLeft;
        /// <summary>The objective line on screen now, and how long it has shown (<see cref="ObjectiveShowSeconds"/>).</summary>
        private string _shownLine = "";
        private float _shownFor;
        private string _objectiveText = "";
        private string _nukeTimerText = "";
        private CalloutTone _nukeTimerTone;
        private bool _nukeTimerFinal;
        private float _objectiveProgress = -1f;
        private CalloutTone _objectiveTone;

        public event EventHandler<BindablePropertyChangedEventArgs> propertyChanged;

        /// <summary>A row was added, removed or changed (<see cref="Scoreboard"/>).</summary>
        public event Action ScoreboardChanged;

        /// <summary>All players, best first: most kills, then fewest deaths, then the lowest id.</summary>
        public IReadOnlyList<ScoreboardRow> Scoreboard => _rows;

        /// <summary>Shown while the scoreboard key is held (Tab / gamepad View) and always after the match.</summary>
        [CreateProperty]
        public bool ScoreboardVisible
        {
            get => _scoreboardVisible;
            private set => Set(ref _scoreboardVisible, value, nameof(ScoreboardVisible));
        }

        /// <summary>"FREE FOR ALL // 4 PILOTS".</summary>
        [CreateProperty]
        public string ScoreboardTitle
        {
            get => _scoreboardTitle;
            private set => Set(ref _scoreboardTitle, value, nameof(ScoreboardTitle));
        }

        private string _scoreboardTitle = "FREE FOR ALL";

        /// <summary>The view sets this from the scoreboard action (false while a menu is open).</summary>
        public void SetScoreboardHeld(bool held)
        {
            _scoreboardHeld = held;
            RefreshScoreboardVisible();
        }

        /// <summary>A player's chassis name and maker mark for the scoreboard and results (<see cref="PilotNamesSystem"/>).</summary>
        public void SetChassis(int networkId, string chassis, UnityEngine.Texture2D mark = null)
        {
            chassis ??= "";
            _marks.TryGetValue(networkId, out var knownMark);
            if (_chassis.TryGetValue(networkId, out var known) && known == chassis && knownMark == mark) return;
            _chassis[networkId] = chassis;
            _marks[networkId] = mark;
            RefreshScores();
        }

        [CreateProperty]
        public string TimerText
        {
            get => _timerText;
            private set => Set(ref _timerText, value, nameof(TimerText));
        }

        [CreateProperty]
        public string LocalScoreText
        {
            get => _localScoreText;
            private set => Set(ref _localScoreText, value, nameof(LocalScoreText));
        }

        private string _localKillsText = "0";
        private string _localDeathsText = "0";

        /// <summary>Own kills as a number (the top-left kill / death card).</summary>
        [CreateProperty]
        public string LocalKillsText
        {
            get => _localKillsText;
            private set => Set(ref _localKillsText, value, nameof(LocalKillsText));
        }

        /// <summary>Own deaths as a number (the top-left kill / death card).</summary>
        [CreateProperty]
        public string LocalDeathsText
        {
            get => _localDeathsText;
            private set => Set(ref _localDeathsText, value, nameof(LocalDeathsText));
        }

        /// <summary>Player with the most kills, empty before the first kill.</summary>
        [CreateProperty]
        public string LeaderText
        {
            get => _leaderText;
            private set => Set(ref _leaderText, value, nameof(LeaderText));
        }

        /// <summary>HUD bench: kill feed rows do not run out, so they can be styled. Always off in the game.</summary>
        public bool HoldKillFeed { get; set; }

        /// <summary>The kill feed rows, oldest first (newest at the bottom).</summary>
        public IReadOnlyList<KillFeedEntry> KillFeed => _killFeed;

        /// <summary>Changes when a row is added or removed (not on each countdown step): the view rebuilds its rows then.</summary>
        [CreateProperty]
        public int KillFeedVersion
        {
            get => _killFeedVersion;
            private set => Set(ref _killFeedVersion, value, nameof(KillFeedVersion));
        }

        /// <summary>The kill feed as plain text: newest kill at the bottom, one per line ("KILLER > VICTIM", "VICTIM CRASHED").</summary>
        [CreateProperty]
        public string KillFeedText
        {
            get => _killFeedText;
            private set => Set(ref _killFeedText, value, nameof(KillFeedText));
        }

        [CreateProperty]
        public string BannerText
        {
            get => _bannerText;
            private set => Set(ref _bannerText, value, nameof(BannerText));
        }

        [CreateProperty]
        public bool BannerVisible
        {
            get => _bannerVisible;
            private set => Set(ref _bannerVisible, value, nameof(BannerVisible));
        }

        /// <summary>Seconds a nuke change flash (<see cref="FlashObjective"/>) replaces the standing line.</summary>
        public const float ObjectiveFlashSeconds = 2.5f;

        /// <summary>
        /// Each different objective line shows this long, then hides until the line changes (owner, 25 Nov: "only show
        /// for 20 seconds each different prompt").
        /// </summary>
        public const float ObjectiveShowSeconds = 20f;

        /// <summary>Capture the Nuke line at the top, under the nuke timer (<see cref="NukeCallout"/>). Empty = hidden.</summary>
        [CreateProperty]
        public string ObjectiveText
        {
            get => _objectiveText;
            private set => Set(ref _objectiveText, value, nameof(ObjectiveText));
        }

        /// <summary>0..1 bar under the objective line; negative = no bar.</summary>
        [CreateProperty]
        public float ObjectiveProgress
        {
            get => _objectiveProgress;
            private set => Set(ref _objectiveProgress, value, nameof(ObjectiveProgress));
        }

        /// <summary>The line is a nuke change flash now (the view draws it bigger).</summary>
        public bool ObjectiveFlashing => _flashLeft > 0f;

        public CalloutTone ObjectiveTone
        {
            get => _objectiveTone;
            private set => Set(ref _objectiveTone, value, nameof(ObjectiveTone));
        }

        /// <summary>The standing line, every frame (an equal line changes nothing).</summary>
        public void SetObjective(in Callout status)
        {
            _objectiveStatus = status;
            RefreshObjective();
        }

        /// <summary>A short line for a nuke change; the standing line comes back after <see cref="ObjectiveFlashSeconds"/>.</summary>
        public void FlashObjective(in Callout flash)
        {
            if (string.IsNullOrEmpty(flash.Text)) return;
            _objectiveFlash = flash;
            _flashLeft = ObjectiveFlashSeconds;
            RefreshObjective();
        }

        private void RefreshObjective()
        {
            var line = _flashLeft > 0f ? _objectiveFlash : _objectiveStatus;
            var text = line.Text ?? "";
            if (text != _shownLine)
            {
                _shownLine = text;
                _shownFor = 0f;
            }
            // At the end of a round the banner says it all; the old orders are over.
            var expired = RoundOver || _shownFor >= ObjectiveShowSeconds;
            ObjectiveText = expired ? "" : text;
            ObjectiveProgress = _flashLeft > 0f || expired ? -1f : line.Progress;
            ObjectiveTone = line.Tone;
        }

        /// <summary>Capture the Nuke countdown at the top for every player ("ARMING  0:14"); empty = hidden.</summary>
        [CreateProperty]
        public string NukeTimerText
        {
            get => _nukeTimerText;
            private set => Set(ref _nukeTimerText, value, nameof(NukeTimerText));
        }

        public CalloutTone NukeTimerTone
        {
            get => _nukeTimerTone;
            private set => Set(ref _nukeTimerTone, value, nameof(NukeTimerTone));
        }

        /// <summary>The final countdown of a planted nuke (the view makes it stand out).</summary>
        public bool NukeTimerFinal
        {
            get => _nukeTimerFinal;
            private set => Set(ref _nukeTimerFinal, value, nameof(NukeTimerFinal));
        }

        /// <summary>Match start: "TAKE OFF IN" over the number, then "TAKE OFF" for a moment. Empty = hidden.</summary>
        [CreateProperty]
        public string StartCaption
        {
            get => _startCaption;
            private set => Set(ref _startCaption, value, nameof(StartCaption));
        }

        /// <summary>The seconds left (empty when it is time to go).</summary>
        [CreateProperty]
        public string StartCount
        {
            get => _startCount;
            private set => Set(ref _startCount, value, nameof(StartCount));
        }

        /// <summary>Whole seconds to the take-off (<see cref="StartCountdownSystem"/>); 0 hides the countdown.</summary>
        public void SetStartCountdown(int seconds)
        {
            _takeOffLeft = 0f;
            StartCount = seconds > 0 ? seconds.ToString() : "";
            StartCaption = seconds > 0 ? RoundPrefix + "TAKE OFF IN" : "";
        }

        /// <summary>The countdown is over: "TAKE OFF" for a moment.</summary>
        public void StartTakeOff()
        {
            StartCount = "";
            StartCaption = RoundPrefix + "TAKE OFF";
            _takeOffLeft = TakeOffShowSeconds;
        }

        /// <summary>Every frame (an equal timer changes nothing).</summary>
        public void SetNukeTimer(in NukeTimer timer)
        {
            NukeTimerText = timer.Shown ? $"{timer.Label}  {timer.Clock}" : "";
            NukeTimerTone = timer.Tone;
            NukeTimerFinal = timer.Final;
        }

        /// <summary>"YOU CRASHED" or "SHOT DOWN BY ...": from your death until you respawn. With a red tint on the screen.</summary>
        [CreateProperty]
        public string DeathAlertText
        {
            get => _deathAlertText;
            private set => Set(ref _deathAlertText, value, nameof(DeathAlertText));
        }

        [CreateProperty]
        public bool DeathAlertVisible
        {
            get => _deathAlertVisible;
            private set => Set(ref _deathAlertVisible, value, nameof(DeathAlertVisible));
        }

        /// <summary>"REDEPLOY IN 4" under the death message, then "REDEPLOYING" (the kill cam can hold a little
        /// longer). Empty when no countdown is known.</summary>
        [CreateProperty]
        public string RespawnText
        {
            get => _respawnText;
            private set => Set(ref _respawnText, value, nameof(RespawnText));
        }

        /// <summary>You have a chopper again.</summary>
        public void ClearDeathAlert()
        {
            DeathAlertVisible = false;
            _respawnLeft = -1f;
            RespawnText = "";
        }

        /// <summary>The server's respawn delay for your death; <see cref="Tick"/> counts it down.</summary>
        public void SetRespawnCountdown(float seconds)
        {
            _respawnLeft = MathF.Max(0f, seconds);
            RefreshRespawn();
        }

        /// <summary>Seconds until you respawn (0 = any moment now), below 0 when no countdown runs.</summary>
        public float RespawnLeft => _respawnLeft;

        /// <summary>Your wreck still falls: the server waits until this long after its blast (the kill cam).</summary>
        public void HoldRespawn(float seconds)
        {
            if (_respawnLeft < 0f || _respawnLeft >= seconds) return;
            _respawnLeft = seconds;
            RefreshRespawn();
        }

        private void RefreshRespawn()
        {
            if (_respawnLeft < 0f) RespawnText = "";
            else if (_respawnLeft <= 0f) RespawnText = "REDEPLOYING";
            else RespawnText = $"REDEPLOY IN {(int)MathF.Ceiling(_respawnLeft)}";
        }

        // ---- XP popup (Battlefield style): a title, the victim, a stack of "+XP" lines and a total that counts up. ----

        /// <summary>Seconds a popup with a kill stays after its last award; a new award in that time adds to it (a combo).</summary>
        public const float XpPopupSeconds = 3.2f;
        /// <summary>Seconds for small awards only (repair, assist, evaded), so a stream of them does not hold the popup up.</summary>
        public const float XpSmallPopupSeconds = 1.8f;
        /// <summary>Lines kept in one popup, newest at the bottom. The same award again joins its line ("EVADED x3  +75").</summary>
        public const int MaxXpLines = 3;
        /// <summary>How fast the shown total counts up to the real one (its share per second, so big jumps roll fast).</summary>
        private const float XpCountRate = 9f;
        private const char Newline = '\n';

        private readonly List<string> _xpLines = new();
        private string _xpLastLabel = "";
        private int _xpLastCount;
        private int _xpLastSum;
        private float _xpRemaining;
        private int _xpTarget;
        private float _xpShown;
        private int _xpTitleRank = -1;
        private string _xpTitle = "";
        private string _xpName = "";
        private string _xpLinesText = "";
        private string _xpTotalText = "";
        private bool _xpVisible;
        private int _xpPulse;
        private bool _xpBig;

        [CreateProperty] public string XpTitle { get => _xpTitle; private set => Set(ref _xpTitle, value, nameof(XpTitle)); }
        /// <summary>The victim's name (kills and assists), else "".</summary>
        [CreateProperty] public string XpName { get => _xpName; private set => Set(ref _xpName, value, nameof(XpName)); }
        /// <summary>"KILL  +100" lines, one per award part.</summary>
        [CreateProperty] public string XpLinesText { get => _xpLinesText; private set => Set(ref _xpLinesText, value, nameof(XpLinesText)); }
        /// <summary>"+124", counting up.</summary>
        [CreateProperty] public string XpTotalText { get => _xpTotalText; private set => Set(ref _xpTotalText, value, nameof(XpTotalText)); }
        [CreateProperty] public bool XpVisible { get => _xpVisible; private set => Set(ref _xpVisible, value, nameof(XpVisible)); }
        /// <summary>Goes up at each award: the view plays the punch animation again.</summary>
        [CreateProperty] public int XpPulse { get => _xpPulse; private set => Set(ref _xpPulse, value, nameof(XpPulse)); }
        /// <summary>The popup holds a kill: the big, hot style.</summary>
        [CreateProperty] public bool XpBig { get => _xpBig; private set => Set(ref _xpBig, value, nameof(XpBig)); }

        /// <summary>Adds an award to the popup (or starts one). <paramref name="otherNetworkId"/>: the victim, 0 = none.</summary>
        public void AddXp(XpReason reason, int amount, int otherNetworkId, int damageXp)
        {
            if (amount <= 0 && damageXp <= 0) return;
            if (!_xpVisible) ClearXp();

            var (title, line, rank) = reason switch
            {
                XpReason.Kill => ("ENEMY DOWN", "KILL", 4),
                XpReason.BotKill => ("BOT DOWN", "BOT KILL", 3),
                XpReason.Assist => ("ASSIST", "ASSIST", 2),
                XpReason.TurretDown => ("TURRET DOWN", "TURRET", 2),
                XpReason.MissileEvaded => ("EVADED", "EVADED", 1),
                _ => ("REPAIRED", "REPAIR", 0),
            };
            // The best event of the combo keeps the title (a kill outranks the repair after it).
            if (rank >= _xpTitleRank)
            {
                _xpTitleRank = rank;
                XpTitle = title;
                XpName = otherNetworkId != 0 && reason is XpReason.Kill or XpReason.BotKill or XpReason.Assist ? PlayerName(otherNetworkId) : "";
            }
            if (amount > 0) AddXpLine(line, amount);
            if (damageXp > 0) AddXpLine("DAMAGE", damageXp);
            _xpTarget += amount + damageXp;
            _xpRemaining = _xpTitleRank >= 3 ? XpPopupSeconds : XpSmallPopupSeconds;
            XpBig = _xpTitleRank >= 3;
            XpVisible = true;
            XpPulse = _xpPulse + 1;
        }

        private void AddXpLine(string label, int amount)
        {
            if (_xpLines.Count > 0 && label == _xpLastLabel)
            {
                _xpLastCount++;
                _xpLastSum += amount;
                _xpLines[^1] = $"{label} x{_xpLastCount}  +{_xpLastSum}";
                XpLinesText = string.Join(Newline, _xpLines);
                return;
            }
            _xpLastLabel = label;
            _xpLastCount = 1;
            _xpLastSum = amount;
            _xpLines.Add($"{label}  +{amount}");
            if (_xpLines.Count > MaxXpLines) _xpLines.RemoveAt(0);
            XpLinesText = string.Join(Newline, _xpLines);
        }

        private void ClearXp()
        {
            _xpLines.Clear();
            _xpLastLabel = "";
            _xpTarget = 0;
            _xpShown = 0f;
            _xpTitleRank = -1;
            XpLinesText = "";
            XpTotalText = "";
        }

        private void TickXp(float deltaTime)
        {
            if (!_xpVisible) return;
            if (_xpShown < _xpTarget)
            {
                var step = MathF.Max((_xpTarget - _xpShown) * XpCountRate * deltaTime, 60f * deltaTime);
                _xpShown = MathF.Min(_xpTarget, _xpShown + step);
                XpTotalText = $"+{(int)_xpShown}";
            }
            _xpRemaining -= deltaTime;
            if (_xpRemaining <= 0f) XpVisible = false;
        }

        public void SetLocalPlayer(int networkId)
        {
            if (_localNetworkId == networkId) return;
            _localNetworkId = networkId;
            LocalPilotText = _callSigns.TryGetValue(networkId, out var sign) ? sign : "";
            RefreshScores();
            RefreshBanner();
        }

        public void ApplyScore(int networkId, int kills, int deaths, byte team = 0)
        {
            _scores[networkId] = (kills, deaths);
            _teams[networkId] = team;
            RefreshScores();
            RefreshBanner();
        }

        /// <summary>Team modes: one team's kills (from the server).</summary>
        public void SetTeamScore(byte team, int score)
        {
            if (team == TeamRules.None || team >= _teamScores.Length) return;
            _teamScores[team] = score;
            RefreshScores();
            RefreshBanner();
        }

        public void RemovePlayer(int networkId)
        {
            // Call signs and chassis stay: PilotNamesSystem sends only changes, and the rows come from the scores.
            _teams.Remove(networkId);
            if (_scores.Remove(networkId))
                RefreshScores();
        }

        /// <param name="killerNetworkId">0 when nobody gets the kill (crash, bounds).</param>
        /// <param name="weapon">The killing blow's weapon module name; empty for a crash.</param>
        /// <param name="kind">The killing blow's kind: a crash or bounds shows as such, even when someone gets the kill.</param>
        /// <param name="byNonPlayer">A non-player (a pad turret) made the kill: it is the killer, named by <paramref name="weapon"/>.</param>
        /// <param name="nonPlayerTeam">That killer's team (0 = neutral, hostile to all): its colour.</param>
        public void AddKill(int killerNetworkId, int victimNetworkId, string weapon = "", DamageKind kind = DamageKind.None,
            bool byNonPlayer = false, byte nonPlayerTeam = 0)
        {
            byNonPlayer &= !string.IsNullOrEmpty(weapon);
            var victim = PilotName(victimNetworkId);
            var crashed = !byNonPlayer && (killerNetworkId == 0 || killerNetworkId == victimNetworkId);
            var killer = byNonPlayer ? weapon.ToUpperInvariant() : crashed ? "" : PilotName(killerNetworkId);
            if (victimNetworkId == _localNetworkId && _phase != MatchPhase.PostGame)
            {
                DeathAlertText = crashed ? "YOU CRASHED" : $"SHOT DOWN BY {killer}";
                DeathAlertVisible = true;
            }

            // A non-player killer is named by its weapon, so the row has no weapon tag ("TURRET > VICTIM").
            var how = HowText(crashed, weapon, kind, out var howIsWeapon);
            if (byNonPlayer)
            {
                how = "";
                howIsWeapon = false;
            }
            var victimSide = SideOf(victimNetworkId);
            var killerSide = byNonPlayer ? NonPlayerSide(nonPlayerTeam) : crashed ? KillFeedSide.Other : SideOf(killerNetworkId);
            var own = victimSide == KillFeedSide.You || killerSide == KillFeedSide.You;
            _killFeed.Add(new KillFeedEntry(_killFeedNextId++, killer, killerSide, how, howIsWeapon,
                victim, victimSide, own ? KillFeedOwnEntrySeconds : KillFeedEntrySeconds, weapon == Simulation.City.BuildingHits.FallWeapon ? KillFeedIcon.Building : IconOf(crashed, kind)));
            if (_killFeed.Count > MaxKillFeedEntries)
                _killFeed.RemoveAt(0);
            RefreshKillFeed();
        }

        private static KillFeedIcon IconOf(bool crashed, DamageKind kind) => kind switch
        {
            DamageKind.Bullet => KillFeedIcon.Gun,
            DamageKind.Explosion => KillFeedIcon.Blast,
            DamageKind.Burn or DamageKind.Corrosion => KillFeedIcon.Burn,
            DamageKind.Bounds => KillFeedIcon.Bounds,
            DamageKind.Impact or DamageKind.Landing or DamageKind.Toppled => KillFeedIcon.Crash,
            _ => crashed ? KillFeedIcon.Crash : KillFeedIcon.Gun,
        };

        /// <summary>The middle of a kill feed row: the way down for a crash or bounds, else the weapon.</summary>
        private static string HowText(bool crashed, string weapon, DamageKind kind, out bool isWeapon)
        {
            isWeapon = false;
            if (kind == DamageKind.Bounds) return "OUT OF BOUNDS";
            if (kind is DamageKind.Impact or DamageKind.Landing) return "CRASH";
            if (!string.IsNullOrEmpty(weapon))
            {
                isWeapon = true;
                return weapon.ToUpperInvariant();
            }
            return crashed ? "CRASH" : "";
        }

        /// <summary>You, a team mate or an enemy. In Free For All everyone else is an enemy (owner, 3 Dec: you green, enemies red).</summary>
        private KillFeedSide SideOf(int networkId)
        {
            if (networkId == _localNetworkId) return KillFeedSide.You;
            if (!IsTeamMode) return KillFeedSide.Enemy;
            var local = LocalTeam;
            if (local == TeamRules.None || !_teams.TryGetValue(networkId, out var team) || team == TeamRules.None) return KillFeedSide.Other;
            return TeamRules.AreAllies(local, team) ? KillFeedSide.Ally : KillFeedSide.Enemy;
        }

        /// <summary>A turret or other non-player (owner, 3 Dec): your team's is an ally; a neutral or other team's is an enemy.</summary>
        private KillFeedSide NonPlayerSide(byte team) =>
            IsTeamMode && TeamRules.AreAllies(LocalTeam, team) ? KillFeedSide.Ally : KillFeedSide.Enemy;

        public void SetMatch(MatchPhase phase, float timeRemaining, int winnerNetworkId, MatchMode mode = MatchMode.FreeForAll,
            int teamCount = 0, byte winnerTeam = 0, int round = 0)
        {
            _phase = phase;
            _round = round;
            RoundOver = phase == MatchPhase.RoundOver;
            if (phase != MatchPhase.PostGame) _endBoard = false;
            MatchOver = phase == MatchPhase.PostGame;
            _timeRemaining = timeRemaining;
            _winnerNetworkId = winnerNetworkId;
            _mode = mode;
            _teamCount = Math.Min(teamCount, TeamRules.MaxTeams);
            _winnerTeam = winnerTeam;
            RefreshScores();
            RefreshTimer();
            RefreshBanner();
            RefreshObjective();
        }

        /// <summary>Counts down the timer and the kill feed. Call once per frame.</summary>
        public void Tick(float deltaTime)
        {
            _timeRemaining = MathF.Max(0f, _timeRemaining - deltaTime);
            RefreshTimer();
            TickXp(deltaTime);
            if (_takeOffLeft > 0f)
            {
                _takeOffLeft -= deltaTime;
                if (_takeOffLeft <= 0f) StartCaption = "";
            }
            if (_flashLeft > 0f)
            {
                _flashLeft = MathF.Max(0f, _flashLeft - deltaTime);
                if (_flashLeft <= 0f) RefreshObjective();
            }
            if (_shownLine.Length > 0 && _shownFor < ObjectiveShowSeconds)
            {
                _shownFor += deltaTime;
                if (_shownFor >= ObjectiveShowSeconds) RefreshObjective();
            }
            if (_respawnLeft > 0f)
            {
                _respawnLeft = MathF.Max(0f, _respawnLeft - deltaTime);
                RefreshRespawn();
            }

            var removed = false;
            for (var i = _killFeed.Count - 1; i >= 0 && !HoldKillFeed; i--)
            {
                var remaining = _killFeed[i].Remaining - deltaTime;
                if (remaining <= 0f)
                {
                    _killFeed.RemoveAt(i);
                    removed = true;
                }
                else
                {
                    _killFeed[i] = _killFeed[i].WithRemaining(remaining);
                }
            }
            if (removed) RefreshKillFeed();
        }

        /// <summary>"YOU" for the local player; else <see cref="PlayerName"/>.</summary>
        private string PilotName(int networkId) => networkId == _localNetworkId ? "YOU" : PlayerName(networkId);

        /// <summary>
        /// "VIPER 3" with a pilot (several players may fly the same pilot); else "PILOT 3". The one place names are made:
        /// Steam names come in here later (plan section 6, "NAME [VIPER]").
        /// </summary>
        public string PlayerName(int networkId) =>
            _names.TryGetValue(networkId, out var name) && !string.IsNullOrEmpty(name) ? name
            : _callSigns.TryGetValue(networkId, out var sign) && !string.IsNullOrEmpty(sign) ? $"{sign} {networkId}"
            : $"PILOT {networkId}";

        /// <summary>
        /// A full name for a player, used in place of the call sign and id (a server bot: "[BOT] RAZOR";
        /// <see cref="PilotNamesSystem"/>). Empty = back to the call sign.
        /// </summary>
        public void SetPlayerName(int networkId, string name)
        {
            name ??= "";
            if (_names.TryGetValue(networkId, out var known) && known == name) return;
            _names[networkId] = name;
            RefreshScores();
        }

        /// <summary>
        /// A player's pilot call sign (from their chopper's loadout; <see cref="PilotNamesSystem"/>). Empty = no pilot.
        /// The local player's own call sign shows under the score.
        /// </summary>
        public void SetCallSign(int networkId, string callSign)
        {
            callSign ??= "";
            if (_callSigns.TryGetValue(networkId, out var known) && known == callSign) return;
            _callSigns[networkId] = callSign;
            if (networkId == _localNetworkId) LocalPilotText = callSign;
            RefreshScores();
        }

        /// <summary>The local player's call sign ("" without a pilot).</summary>
        [CreateProperty]
        public string LocalPilotText
        {
            get => _localPilotText;
            private set => Set(ref _localPilotText, value, nameof(LocalPilotText));
        }

        private void RefreshTimer()
        {
            var seconds = (int)MathF.Ceiling(_timeRemaining);
            TimerText = $"{seconds / 60:00}:{seconds % 60:00}";
        }

        private void RefreshScores()
        {
            _scores.TryGetValue(_localNetworkId, out var local);
            LocalScoreText = $"{local.Kills} K / {local.Deaths} D";
            LocalKillsText = local.Kills.ToString();
            LocalDeathsText = local.Deaths.ToString();

            var leader = 0;
            var leaderKills = 0;
            foreach (var (networkId, score) in _scores)
            {
                // Lowest id wins a tie, so the text does not flicker between players.
                if (score.Kills > leaderKills || (score.Kills == leaderKills && score.Kills > 0 && networkId < leader))
                {
                    leader = networkId;
                    leaderKills = score.Kills;
                }
            }
            LeaderText = IsTeamMode ? TeamScoresText() : leaderKills > 0 ? $"LEAD {PilotName(leader)} {leaderKills}" : "";
            RefreshScoreboard();
        }

        /// <summary>"ALPHA 12  BRAVO 9" (your team first).</summary>
        private string TeamScoresText()
        {
            _builder.Clear();
            var own = LocalTeam;
            if (own != TeamRules.None && own <= _teamCount) _builder.Append(TeamName(own)).Append(' ').Append(_teamScores[own]);
            for (byte team = 1; team <= _teamCount; team++)
            {
                if (team == own) continue;
                if (_builder.Length > 0) _builder.Append("  ");
                _builder.Append(TeamName(team)).Append(' ').Append(_teamScores[team]);
            }
            if (_round > 0) _builder.Append("  //  ROUND ").Append(_round);
            return _builder.ToString();
        }

        private void RefreshScoreboard()
        {
            _rows.Clear();
            foreach (var (networkId, score) in _scores)
            {
                _chassis.TryGetValue(networkId, out var chassis);
                _teams.TryGetValue(networkId, out var team);
                _marks.TryGetValue(networkId, out var mark);
                _rows.Add(new ScoreboardRow(networkId, 0, PlayerName(networkId), chassis ?? "", score.Kills, score.Deaths,
                    networkId == _localNetworkId, team, mark));
            }
            // Team modes: grouped by team (team 1 first), then by kills.
            _rows.Sort(static (a, b) =>
                a.Team != b.Team ? a.Team.CompareTo(b.Team)
                : a.Kills != b.Kills ? b.Kills.CompareTo(a.Kills)
                : a.Deaths != b.Deaths ? a.Deaths.CompareTo(b.Deaths)
                : a.NetworkId.CompareTo(b.NetworkId));

            var place = 0;
            for (var i = 0; i < _rows.Count; i++)
            {
                var row = _rows[i];
                var newTeam = i == 0 || _rows[i - 1].Team != row.Team;
                if (newTeam) place = 0;
                var tied = !newTeam && _rows[i - 1].Kills == row.Kills && _rows[i - 1].Deaths == row.Deaths;
                if (!tied) place = newTeam ? 1 : i + 1 - FirstOfTeam(i);
                _rows[i] = new ScoreboardRow(row.NetworkId, place, row.Name, row.Chassis, row.Kills, row.Deaths, row.IsLocal, row.Team, row.Mark);
            }

            var mode = _mode == MatchMode.CaptureTheNuke ? "CAPTURE THE NUKE" : IsTeamMode ? "TEAM DEATHMATCH" : "FREE FOR ALL";
            ScoreboardTitle = _rows.Count == 1 ? $"{mode} // 1 PILOT" : $"{mode} // {_rows.Count} PILOTS";
            ScoreboardChanged?.Invoke();
        }

        /// <summary>Index of the first row of row <paramref name="index"/>'s team (rows are sorted by team).</summary>
        private int FirstOfTeam(int index)
        {
            var first = index;
            while (first > 0 && _rows[first - 1].Team == _rows[index].Team) first--;
            return first;
        }

        private void RefreshScoreboardVisible() =>
            ScoreboardVisible = _scoreboardHeld || (_endBoard && _phase == MatchPhase.PostGame);

        private bool _endBoard;

        /// <summary>The player closed the end screen: the board stays up until the next match.</summary>
        public void ShowEndBoard()
        {
            _endBoard = true;
            RefreshScoreboardVisible();
        }

        private void RefreshKillFeed()
        {
            _builder.Clear();
            foreach (var entry in _killFeed)
            {
                if (_builder.Length > 0) _builder.Append('\n');
                if (entry.HasKiller) _builder.Append(entry.Killer).Append(" > ").Append(entry.Victim);
                else _builder.Append(entry.Victim).Append(" CRASHED");
            }
            KillFeedText = _builder.ToString();
            KillFeedVersion++;
        }

        private int _round;
        private bool _roundOver, _matchOver;

        /// <summary>The results of the match show. (<see cref="BannerVisible"/> is also true at the end of a round.)</summary>
        [CreateProperty]
        public bool MatchOver
        {
            get => _matchOver;
            private set => Set(ref _matchOver, value, nameof(MatchOver));
        }

        /// <summary>The nuke went off: everyone watches the blast (<see cref="Camera.NukeCameraSystem"/>), so the cockpit HUD hides.</summary>
        [CreateProperty]
        public bool RoundOver
        {
            get => _roundOver;
            private set => Set(ref _roundOver, value, nameof(RoundOver));
        }

        /// <summary>Seconds to the take-off from the match state, for a spectator (no chopper to read it from); 0 = no countdown.</summary>
        public float CountdownLeft => _phase == MatchPhase.Countdown ? _timeRemaining : 0f;

        private string RoundPrefix => _round > 0 ? $"ROUND {_round}  •  " : "";

        /// <summary>"ROUND 1 WON  •  1 - 0": your team's score first (a spectator: the winner's).</summary>
        private string RoundOverText()
        {
            var own = LocalTeam == TeamRules.None ? _winnerTeam : LocalTeam;
            var score = 0;
            var others = 0;
            for (byte team = 1; team <= _teamCount; team++)
                if (team == own) score = _teamScores[team];
                else others = Math.Max(others, _teamScores[team]);
            var text = LocalTeam == TeamRules.None ? $"{TeamName(_winnerTeam)} WINS ROUND {_round}"
                : _winnerTeam == LocalTeam ? $"ROUND {_round} WON"
                : $"ROUND {_round} LOST";
            return $"{text}  •  {score} - {others}";
        }

        /// <summary>The banner is bad news for the local team (red).</summary>
        public bool BannerLost => RoundOver && LocalTeam != TeamRules.None && _winnerTeam != LocalTeam;

        private void RefreshBanner()
        {
            RefreshScoreboardVisible();
            BannerVisible = _phase is MatchPhase.PostGame or MatchPhase.RoundOver;
            if (BannerVisible) DeathAlertVisible = false;
            BannerText = !BannerVisible ? ""
                : RoundOver ? RoundOverText()
                : IsTeamMode ? (_winnerTeam == TeamRules.None ? "DRAW"
                    : _winnerTeam == LocalTeam ? "VICTORY"
                    : $"{TeamName(_winnerTeam)} WINS")
                : _winnerNetworkId == 0 ? "DRAW"
                : _winnerNetworkId == _localNetworkId ? "VICTORY"
                : $"{PilotName(_winnerNetworkId)} WINS";
        }

        private void Set<T>(ref T field, T value, string propertyName)
        {
            if (EqualityComparer<T>.Default.Equals(field, value)) return;
            field = value;
            propertyChanged?.Invoke(this, new BindablePropertyChangedEventArgs(propertyName));
        }
    }
}
