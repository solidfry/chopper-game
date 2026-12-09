using System;
using Chopper.Presentation.Lobby;
using Chopper.Services.Platform;
using Chopper.Services.Sessions;

namespace Chopper.Presentation.Social
{
    /// <summary>
    /// The friends side of one scene (made by the presentation context): tells friends where this player is (Steam rich
    /// presence: menus, hangar, match, or a custom game they can join), and keeps the people met in the match lobby
    /// (<see cref="RecentPlayers"/>, and Steam's "played with" list). The platform comes from the root scope when the
    /// scene loads (<see cref="Use"/>).
    /// </summary>
    public sealed class SocialSession : IDisposable
    {
        public const string MenuStatus = "In the menus";
        public const string HangarStatus = "In the hangar";
        public const string MatchStatus = "In a match";
        public const string CustomStatus = "In a custom game";
        /// <summary>Added to the status while in a party: "In the menus // party 2/4".</summary>
        public const string PartySuffix = " // party {0}/{1}";

        private readonly LobbyModel _lobby;
        private readonly Func<ICustomGameService> _customGames;
        private readonly Func<IPartyService> _partySource;
        private IPartyService _party;
        private readonly string _status;
        private readonly bool _menu;

        /// <param name="sceneName">This scene: the menus (Home), the hangar, or a match.</param>
        public SocialSession(RecentPlayers recent, LobbyModel lobby, Func<ICustomGameService> customGames,
            Func<IPartyService> party, string sceneName, string homeScene, string hangarScene)
        {
            Recent = recent;
            _lobby = lobby;
            _customGames = customGames;
            _partySource = party;
            _menu = sceneName == homeScene || sceneName == hangarScene;
            _status = sceneName == homeScene ? MenuStatus : sceneName == hangarScene ? HangarStatus : MatchStatus;
            if (_lobby != null) _lobby.SlotsChanged += OnSlots;
        }

        /// <summary>The platform's friends side; an offline one when none is given (editor, dev builds).</summary>
        public IPlatformSocial Platform { get; private set; } = new OfflinePlatform();
        public RecentPlayers Recent { get; }

        /// <summary>The party service (null without Unity services).</summary>
        public IPartyService Party => _party;

        /// <summary>From the root scope on scene load (after the party and custom games). Sets this player's status at once.</summary>
        public void Use(IPlatformSocial platform)
        {
            Platform = platform ?? new OfflinePlatform();
            if (_party != null) _party.Changed -= UpdatePresence;
            _party = _partySource?.Invoke();
            if (_party != null) _party.Changed += UpdatePresence;
            UpdatePresence();
        }

        /// <summary>
        /// Status line and what friends may join: a custom game in one; else the party (in the menus, so a friend's
        /// "Join game" joins the party, also from a match).
        /// </summary>
        private void UpdatePresence()
        {
            var games = _customGames?.Invoke();
            var custom = !_menu && games != null && games.InGame;
            var status = custom ? CustomStatus : _status;
            var join = PlatformJoin.None;
            if (custom) join = new PlatformJoin(JoinKind.Custom, games.GameId);
            if (_party != null && _party.InParty)
            {
                status += string.Format(PartySuffix, _party.Members.Count, UnityPartyService.MaxSize);
                if (!custom && _party.Members.Count < UnityPartyService.MaxSize) join = new PlatformJoin(JoinKind.Party, _party.Code);
            }
            Platform.SetPresence(status, join);
        }

        public void Dispose()
        {
            if (_lobby != null) _lobby.SlotsChanged -= OnSlots;
            if (_party != null) _party.Changed -= UpdatePresence;
        }

        /// <summary>Every person in the lobby (not bots, not this player, Steam only) goes to the top of the recent list.</summary>
        private void OnSlots()
        {
            var now = DateTimeOffset.UtcNow.ToUnixTimeSeconds();
            var changed = false;
            foreach (var slot in _lobby.Slots)
            {
                if (slot.IsLocal || slot.IsBot || slot.Card.SteamId == 0) continue;
                if (Recent.Add(slot.Card.SteamId, slot.Name, now))
                {
                    changed = true;
                    Platform.PlayedWith(slot.Card.SteamId);
                }
            }
            if (changed) Recent.Save();
        }
    }
}
