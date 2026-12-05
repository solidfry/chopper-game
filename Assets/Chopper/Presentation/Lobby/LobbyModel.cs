using System;
using System.Collections.Generic;
using Chopper.Presentation.Hud;
using Chopper.Simulation.Match;

namespace Chopper.Presentation.Lobby
{
    /// <summary>One card in the lobby: a player who is in the lobby.</summary>
    public readonly struct LobbySlot
    {
        public readonly int NetworkId;
        public readonly string Name;
        public readonly byte Team;
        public readonly bool IsLocal;

        public LobbySlot(int networkId, string name, byte team, bool isLocal)
        {
            NetworkId = networkId;
            Name = name;
            Team = team;
            IsLocal = isLocal;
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
        private readonly List<LobbySlot> _slots = new();
        private readonly List<LobbyChatLine> _lines = new();
        private readonly Queue<string> _outgoing = new();
        private int _localNetworkId;

        public LobbyModel(MatchHudModel match) => _match = match;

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
        /// <summary>The lobby is full: the short countdown runs.</summary>
        public bool Full => Size > 0 && _slots.Count >= Size;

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

        public void SetMatch(MatchPhase phase, float timeRemaining, MatchMode mode, int teamCount, int lobbySize)
        {
            Mode = mode;
            TeamCount = teamCount;
            Size = lobbySize;
            SecondsLeft = timeRemaining;
            var visible = phase == MatchPhase.Lobby;
            if (visible == Visible) return;
            Visible = visible;
            if (!visible) _outgoing.Clear();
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
            if (_teams.Remove(networkId)) Rebuild();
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
                _slots.Add(new LobbySlot(pair.Key, _match.PlayerName(pair.Key), pair.Value, pair.Key == _localNetworkId));
            _slots.Sort((a, b) => a.Team != b.Team ? a.Team.CompareTo(b.Team) : a.NetworkId.CompareTo(b.NetworkId));
            SlotsChanged?.Invoke();
        }
    }
}
