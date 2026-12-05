using System;
using System.Collections.Generic;
using Chopper.Presentation.Hud;
using Chopper.Simulation.Match;
using UnityEngine;

namespace Chopper.Presentation.Lobby
{
    /// <summary>What the server tells about a player for the card (<c>PlayerCardRpc</c>).</summary>
    public readonly struct PlayerCardInfo
    {
        /// <summary>0 = no Steam account: the card shows the pilot portrait.</summary>
        public readonly ulong SteamId;
        public readonly ushort PilotId;
        public readonly ushort ChassisId;
        public readonly int AccountXp;
        /// <summary>The card came (false = only the team is known yet).</summary>
        public readonly bool Known;

        public PlayerCardInfo(ulong steamId, ushort pilotId, ushort chassisId, int accountXp)
        {
            SteamId = steamId;
            PilotId = pilotId;
            ChassisId = chassisId;
            AccountXp = accountXp;
            Known = true;
        }
    }

    /// <summary>What a card shows, worked out from <see cref="PlayerCardInfo"/> (catalog, profile curve, avatars).</summary>
    public readonly struct CardLook
    {
        /// <summary>The pilot's call sign ("" = no pilot).</summary>
        public readonly string Pilot;
        /// <summary>The chassis name ("" = not known).</summary>
        public readonly string Chassis;
        /// <summary>Account level (0 = not known).</summary>
        public readonly int Level;
        /// <summary>Steam avatar, else the pilot portrait, else null (the card shows <see cref="Monogram"/>).</summary>
        public readonly Texture2D Picture;
        public readonly string Monogram;

        public CardLook(string pilot, string chassis, int level, Texture2D picture, string monogram)
        {
            Pilot = pilot ?? "";
            Chassis = chassis ?? "";
            Level = level;
            Picture = picture;
            Monogram = monogram ?? "";
        }
    }

    /// <summary>One card in the lobby: a player who is in the lobby.</summary>
    public readonly struct LobbySlot
    {
        public readonly int NetworkId;
        public readonly string Name;
        public readonly byte Team;
        public readonly bool IsLocal;
        public readonly PlayerCardInfo Card;
        public readonly CardLook Look;
        /// <summary>A server bot (the creator of a custom lobby can remove it).</summary>
        public bool IsBot => Chopper.Simulation.Bots.BotIds.IsBot(NetworkId);

        public LobbySlot(int networkId, string name, byte team, bool isLocal, PlayerCardInfo card, CardLook look)
        {
            Look = look;
            NetworkId = networkId;
            Name = name;
            Team = team;
            IsLocal = isLocal;
            Card = card;
        }
    }

    /// <summary>One chat line, with the sender's name as it was when it came.</summary>
    public readonly struct LobbyChatLine
    {
        public readonly string Name;
        public readonly string Text;
        public readonly bool IsLocal;

        public LobbyChatLine(string name, string text, bool isLocal)
        {
            Name = name;
            Text = text;
            IsLocal = isLocal;
        }
    }

    /// <summary>
    /// The pre-match lobby screen's view model (Docs/LobbyDesign.md): shown while the server's phase is
    /// <see cref="MatchPhase.Lobby"/>. Holds the time left (counted down here between server updates), the players by team,
    /// the full size, and the chat. Chat the player types waits in <see cref="TakeOutgoing"/> for the client system that
    /// sends it (<see cref="LobbyChatSendSystem"/>). Names come from the match model (<see cref="MatchHudModel.PlayerName"/>).
    /// </summary>
    public sealed class LobbyModel
    {
        /// <summary>No team (Free For All): <see cref="SlotsOf"/> gives everyone.</summary>
        public const byte NoTeam = TeamRules.None;

        /// <summary>Most chat lines kept.</summary>
        public const int MaxLines = 40;

        private readonly MatchHudModel _match;
        private readonly Dictionary<int, byte> _teams = new();
        private readonly Dictionary<int, PlayerCardInfo> _cards = new();
        private readonly List<LobbySlot> _slots = new();
        private readonly List<LobbyChatLine> _lines = new();
        private readonly Queue<string> _outgoing = new();
        private int _localNetworkId;

        private readonly Func<PlayerCardInfo, string, CardLook> _look;

        /// <param name="look">Works out a card's look from its info and the player's name (null = name only).</param>
        public LobbyModel(MatchHudModel match, Func<PlayerCardInfo, string, CardLook> look = null)
        {
            _match = match;
            _look = look;
        }

        /// <summary>The lobby is on (the server is in its lobby phase).</summary>
        public bool Visible { get; private set; }
        public float SecondsLeft { get; private set; }
        public MatchMode Mode { get; private set; }
        public int TeamCount { get; private set; }
        /// <summary>A team mode with at least two teams: the columns are teams.</summary>
        public bool IsTeamMode => TeamRules.IsTeamMode(Mode) && TeamCount >= 2;
        /// <summary>Players a full lobby has.</summary>
        public int Size { get; private set; }
        public int PlayerCount => _slots.Count;
        /// <summary>The players: sorted by team, then join order (network id).</summary>
        public IReadOnlyList<LobbySlot> Slots => _slots;
        public IReadOnlyList<LobbyChatLine> Lines => _lines;
        /// <summary>The server still takes a loadout change (not in the last seconds before the start).</summary>
        public bool LoadoutOpen => Visible && LobbyClock.LoadoutOpen(SecondsLeft, MatchRules.Default.Lobby);
        /// <summary>The lobby is full: the short countdown runs.</summary>
        public bool Full => Size > 0 && _slots.Count >= Size;
        /// <summary>A custom lobby: no wait limit, the creator starts it and adds bots (lobby step 6).</summary>
        public bool IsCustom { get; private set; }
        public int CreatorNetworkId { get; private set; }
        /// <summary>This player made the custom lobby: they see START and can click slots to add or remove bots.</summary>
        public bool IsCreator => IsCustom && CreatorNetworkId != 0 && CreatorNetworkId == _localNetworkId;
        /// <summary>Custom lobby and the creator has not pressed START (the server holds the full wait time).</summary>
        public bool WaitingForCreator => IsCustom && SecondsLeft > MatchRules.Default.Lobby.FullCountdownSeconds + 0.5f;

        private readonly Queue<LobbyBotRpc> _botChanges = new();
        private bool _startPending;

        /// <summary>The creator presses START.</summary>
        public void RequestStart()
        {
            if (IsCreator && WaitingForCreator) _startPending = true;
        }

        /// <summary>The creator clicked an empty slot of <paramref name="team"/>: add a bot there.</summary>
        public void RequestBot(byte team)
        {
            if (IsCreator && WaitingForCreator) _botChanges.Enqueue(new LobbyBotRpc { Team = team });
        }

        /// <summary>The creator clicked a bot's card: remove it.</summary>
        public void RequestRemoveBot(int networkId)
        {
            if (IsCreator && WaitingForCreator && Chopper.Simulation.Bots.BotIds.IsBot(networkId))
                _botChanges.Enqueue(new LobbyBotRpc { RemoveNetworkId = networkId });
        }

        public bool TakeStart()
        {
            var pending = _startPending;
            _startPending = false;
            return pending;
        }

        public bool TakeBotChange(out LobbyBotRpc change) => _botChanges.TryDequeue(out change);

        /// <summary>Visible on or off.</summary>
        public event Action VisibleChanged;
        /// <summary>The players changed.</summary>
        public event Action SlotsChanged;
        /// <summary>A chat line came.</summary>
        public event Action LinesChanged;

        public void SetLocalPlayer(int networkId)
        {
            if (_localNetworkId == networkId) return;
            _localNetworkId = networkId;
            Rebuild();
        }

        public void SetMatch(MatchPhase phase, float timeRemaining, MatchMode mode, int teamCount, int lobbySize,
            bool custom = false, int creatorNetworkId = 0)
        {
            var wasCreator = IsCreator;
            IsCustom = custom;
            CreatorNetworkId = creatorNetworkId;
            if (IsCreator != wasCreator) SlotsChanged?.Invoke();
            Mode = mode;
            TeamCount = teamCount;
            Size = lobbySize;
            SecondsLeft = timeRemaining;
            var visible = phase == MatchPhase.Lobby;
            if (visible == Visible) return;
            Visible = visible;
            if (!visible)
            {
                _outgoing.Clear();
                _botChanges.Clear();
                _startPending = false;
            }
            VisibleChanged?.Invoke();
        }

        public void ApplyPlayer(int networkId, byte team)
        {
            if (_teams.TryGetValue(networkId, out var known) && known == team) return;
            _teams[networkId] = team;
            Rebuild();
        }

        public void RemovePlayer(int networkId)
        {
            _cards.Remove(networkId);
            if (_teams.Remove(networkId)) Rebuild();
        }

        /// <summary>A player's card (name goes through the match model; pilot, chassis, XP, Steam id here).</summary>
        public void ApplyCard(int networkId, PlayerCardInfo card)
        {
            // The server resends every card as a heartbeat: redraw only on a change.
            if (_cards.TryGetValue(networkId, out var known) && known.SteamId == card.SteamId && known.PilotId == card.PilotId &&
                known.ChassisId == card.ChassisId && known.AccountXp == card.AccountXp) return;
            _cards[networkId] = card;
            if (_teams.ContainsKey(networkId)) Rebuild();
        }

        public void AddLine(int networkId, string text)
        {
            if (string.IsNullOrEmpty(text)) return;
            _lines.Add(new LobbyChatLine(_match.PlayerName(networkId), text, networkId == _localNetworkId));
            if (_lines.Count > MaxLines) _lines.RemoveAt(0);
            LinesChanged?.Invoke();
        }

        /// <summary>The player sends a chat line (the server checks length and rate).</summary>
        public void Send(string text)
        {
            text = text?.Trim();
            if (string.IsNullOrEmpty(text) || !Visible) return;
            if (text.Length > LobbyChat.MaxLength) text = text.Substring(0, LobbyChat.MaxLength);
            _outgoing.Enqueue(text);
        }

        /// <summary>The next chat line to send, or false.</summary>
        public bool TakeOutgoing(out string text)
        {
            if (_outgoing.Count == 0)
            {
                text = null;
                return false;
            }
            text = _outgoing.Dequeue();
            return true;
        }

        public void Tick(float deltaTime)
        {
            if (Visible && SecondsLeft > 0f) SecondsLeft = Math.Max(0f, SecondsLeft - deltaTime);
        }

        /// <summary>The players of one team (0 = Free For All: everyone).</summary>
        public void SlotsOf(byte team, List<LobbySlot> into)
        {
            into.Clear();
            foreach (var slot in _slots)
                if (team == TeamRules.None || slot.Team == team) into.Add(slot);
        }

        /// <summary>Empty places of one team: the team's share of <see cref="Size"/> minus its players.</summary>
        public int EmptyOf(byte team)
        {
            if (Size <= 0) return 0;
            if (team == TeamRules.None) return Math.Max(0, Size - _slots.Count);
            var perTeam = TeamCount > 0 ? Size / TeamCount : Size;
            var count = 0;
            foreach (var slot in _slots)
                if (slot.Team == team) count++;
            return Math.Max(0, perTeam - count);
        }

        /// <summary>Names changed (pilot call signs came in): the cards show them.</summary>
        public void RefreshNames() => Rebuild();

        private void Rebuild()
        {
            _slots.Clear();
            foreach (var pair in _teams)
            {
                _cards.TryGetValue(pair.Key, out var card);
                var name = _match.PlayerName(pair.Key);
                var look = _look != null ? _look(card, name) : new CardLook("", "", 0, null, name.Length > 0 ? name.Substring(0, 1) : "");
                _slots.Add(new LobbySlot(pair.Key, name, pair.Value, pair.Key == _localNetworkId, card, look));
            }
            _slots.Sort((a, b) => a.Team != b.Team ? a.Team.CompareTo(b.Team) : a.NetworkId.CompareTo(b.NetworkId));
            SlotsChanged?.Invoke();
        }
    }
}

namespace Chopper.Presentation.Lobby
{
    /// <summary>A Steam avatar that arrives late redraws the lobby cards.</summary>
    public sealed class AvatarRefresh : IDisposable
    {
        private readonly Profile.IAvatarSource _avatars;
        private readonly LobbyModel _lobby;

        public AvatarRefresh(Profile.IAvatarSource avatars, LobbyModel lobby)
        {
            _avatars = avatars;
            _lobby = lobby;
            if (_avatars != null) _avatars.Loaded += OnLoaded;
        }

        public void Dispose()
        {
            if (_avatars != null) _avatars.Loaded -= OnLoaded;
        }

        private void OnLoaded(ulong steamId) => _lobby.RefreshNames();
    }
}
