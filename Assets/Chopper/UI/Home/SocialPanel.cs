using System;
using System.Collections.Generic;
using Chopper.Presentation.Profile;
using Chopper.Presentation.Social;
using Chopper.Services.Platform;
using Chopper.Services.Sessions;
using UnityEngine.UIElements;

namespace Chopper.UI.Home
{
    /// <summary>
    /// The Home social panel (owner, 5 and 9 Dec), drawn from <see cref="SocialPanelModel"/>: the party on top (four
    /// seats, LEAVE, a status line), tabs FRIENDS and RECENT, the list, and a strip with the open custom games. FRIENDS
    /// rows have INVITE (into your party) and JOIN (their party or custom game); RECENT rows have ADD (Steam friend).
    /// Rows are rebuilt only when the model changes; late Steam pictures fill in without a rebuild.
    /// </summary>
    internal sealed class SocialPanel : IDisposable
    {
        private const string AvatarClass = "home-social__avatar";
        private const string StatusClass = "home-social__status";
        private const string TabOnClass = "home-social__tab--on";
        private const string PartyEmptyClass = "home-social__party--empty";

        private readonly SocialPanelModel _model;
        private readonly IAvatarSource _avatars;
        private readonly Label _count;
        private readonly VisualElement _party;
        private readonly Label _partyTitle;
        private readonly Button _leave;
        private readonly VisualElement _members;
        private readonly Label _status;
        private readonly Button _tabFriends;
        private readonly Button _tabRecent;
        private readonly ScrollView _list;
        private readonly Button _games;
        private readonly Action _openGames;
        private readonly Action _showFriends;
        private readonly Action _showRecent;
        /// <summary>Picture elements by Steam id, so a late avatar fills in without a rebuild.</summary>
        private readonly Dictionary<ulong, List<VisualElement>> _pictures = new();
        private readonly List<(Button button, Action action)> _actions = new();

        public SocialPanel(VisualElement root, SocialPanelModel model, IAvatarSource avatars, Action openGames)
        {
            _model = model;
            _avatars = avatars;
            _openGames = openGames;
            _count = root.Q<Label>("social-count");
            _party = root.Q("social-party");
            _partyTitle = root.Q<Label>("social-party-title");
            _leave = root.Q<Button>("social-leave");
            _members = root.Q("social-members");
            _status = root.Q<Label>("social-status");
            _tabFriends = root.Q<Button>("social-tab-friends");
            _tabRecent = root.Q<Button>("social-tab-recent");
            _list = root.Q<ScrollView>("social-list");
            _games = root.Q<Button>("social-games");
            _showFriends = () => _model.SetTab(SocialTab.Friends);
            _showRecent = () => _model.SetTab(SocialTab.Recent);
            if (_games != null) _games.clicked += _openGames;
            if (_leave != null) _leave.clicked += _model.LeaveParty;
            if (_tabFriends != null) _tabFriends.clicked += _showFriends;
            if (_tabRecent != null) _tabRecent.clicked += _showRecent;
            _model.Changed += Draw;
            if (_avatars != null) _avatars.Loaded += OnAvatar;
            Draw();
        }

        public void Dispose()
        {
            _model.Changed -= Draw;
            if (_avatars != null) _avatars.Loaded -= OnAvatar;
            if (_games != null) _games.clicked -= _openGames;
            if (_leave != null) _leave.clicked -= _model.LeaveParty;
            if (_tabFriends != null) _tabFriends.clicked -= _showFriends;
            if (_tabRecent != null) _tabRecent.clicked -= _showRecent;
            ClearActions();
        }

        private void Draw()
        {
            ClearActions();
            _pictures.Clear();
            if (_count != null)
                _count.text = !_model.OnPlatform ? "STEAM OFFLINE"
                    : _model.FriendsInGame > 0 ? $"{_model.FriendsInGame} FLYING // {_model.FriendsOnline} ONLINE"
                    : $"{_model.FriendsOnline} ONLINE";
            DrawParty();
            if (_tabFriends != null)
            {
                _tabFriends.text = $"FRIENDS  {_model.FriendsOnline}";
                _tabFriends.EnableInClassList(TabOnClass, _model.Tab == SocialTab.Friends);
            }
            if (_tabRecent != null)
            {
                _tabRecent.text = $"RECENT  {_model.Recent.Count}";
                _tabRecent.EnableInClassList(TabOnClass, _model.Tab == SocialTab.Recent);
            }
            if (_list != null)
            {
                _list.Clear();
                if (_model.Tab == SocialTab.Friends) DrawFriends();
                else DrawRecent();
            }
            if (_games != null)
                _games.text = _model.OpenGames > 0 ? $"{_model.OpenGames} OPEN CUSTOM GAMES" : "CUSTOM GAMES";
        }

        private void DrawParty()
        {
            if (_party == null) return;
            var inParty = _model.InParty;
            _party.EnableInClassList(PartyEmptyClass, !inParty);
            if (_leave != null)
            {
                _leave.style.display = inParty ? DisplayStyle.Flex : DisplayStyle.None;
                _leave.SetEnabled(!_model.Busy);
            }
            var members = _model.Members;
            var leader = "";
            foreach (var member in members)
                if (member.IsLeader) leader = member.IsLocal ? "YOU LEAD" : "LEADER " + Upper(member.Name);
            if (_partyTitle != null)
                _partyTitle.text = inParty ? $"PARTY {members.Count}/{UnityPartyService.MaxSize} // {leader}" : "PARTY // SOLO";

            _members?.Clear();
            if (inParty && _members != null)
                for (var i = 0; i < UnityPartyService.MaxSize; i++)
                    _members.Add(i < members.Count ? Member(members[i]) : OpenSeat());

            if (_status == null) return;
            var party = _model.Party;
            _status.text = _model.Status.Length > 0 ? _model.Status
                : !inParty ? (_model.CanInvite ? "INVITE FRIENDS TO QUEUE TOGETHER." : "PARTIES NEED STEAM AND A SIGN-IN.")
                : !string.IsNullOrEmpty(party.TicketId) ? "PARTY SEARCHING..."
                : party.IsLeader ? "FIND MATCH IN THE HANGAR: THE PARTY QUEUES WITH YOU."
                : "THE LEADER STARTS THE SEARCH.";
        }

        private VisualElement Member(PartyMember member)
        {
            var seat = new VisualElement { pickingMode = PickingMode.Ignore };
            seat.AddToClassList("home-social__member");
            seat.Add(Picture(member.SteamId, member.Name, "online"));
            seat.Add(Text(member.IsLocal ? "YOU" : Name(member.Name), "home-social__member-name", "chopper-body"));
            var tag = Text(member.IsLeader ? "LEADER" : " ", "home-social__member-tag", "chopper-title");
            if (member.IsLeader)
            {
                tag.AddToClassList("ui-icon-action");
                UiIcon.Show(tag, "", "party-leader");
            }
            seat.Add(tag);
            return seat;
        }

        private VisualElement OpenSeat()
        {
            var seat = new VisualElement { pickingMode = PickingMode.Ignore };
            seat.AddToClassList("home-social__member");
            seat.AddToClassList("home-social__member--open");
            var box = new VisualElement { pickingMode = PickingMode.Ignore };
            box.AddToClassList(AvatarClass);
            box.AddToClassList("ui-icon-button");
            var plus = new VisualElement { pickingMode = PickingMode.Ignore };
            plus.AddToClassList("ui-icon");
            plus.AddToClassList("ui-icon--plus");
            box.Add(plus);
            seat.Add(box);
            seat.Add(Text("OPEN", "home-social__member-name", "chopper-body"));
            seat.Add(Text(" ", "home-social__member-tag", "chopper-title"));
            return seat;
        }

        private void DrawFriends()
        {
            var friends = _model.Friends;
            if (!_model.OnPlatform)
            {
                Note("START STEAM TO SEE YOUR FRIENDS AND INVITE THEM.");
                return;
            }
            if (friends.Count == 0)
            {
                Note("NO FRIENDS ONLINE.");
                return;
            }
            var group = (FriendState)255;
            for (var i = 0; i < friends.Count; i++)
            {
                var friend = friends[i];
                if (friend.State != group)
                {
                    group = friend.State;
                    Group(group == FriendState.InGame ? "IN AIRWING NITRO" : group == FriendState.Online ? "ONLINE" : "AWAY");
                }
                var index = i;
                var (status, kind) = Describe(friend);
                var row = Row(friend.SteamId, friend.Name, status, kind);
                if (friend.CanJoin)
                    Action(row, friend.Join.Kind == JoinKind.Party ? "JOIN PARTY" : "JOIN GAME", "join", () => _model.JoinFriend(index),
                        _model.CanJoin, true);
                if (_model.IsMember(friend.SteamId)) Tag(row, "IN PARTY");
                else Action(row, "INVITE", "invite", () => _model.InviteFriend(index), _model.CanInvite, false);
                _list.Add(row);
            }
        }

        private void DrawRecent()
        {
            var recent = _model.Recent;
            if (recent.Count == 0)
            {
                Note("PEOPLE YOU FLY WITH IN ONLINE MATCHES SHOW HERE.");
                return;
            }
            var now = DateTimeOffset.UtcNow.ToUnixTimeSeconds();
            for (var i = 0; i < recent.Count && i < SocialPanelModel.MaxRows; i++)
            {
                var player = recent[i];
                var index = i;
                var row = Row(player.SteamId, player.Name, "FLEW WITH YOU " + RecentPlayers.Ago(player.LastSeen, now), null);
                if (_model.IsFriend(player.SteamId)) Tag(row, "FRIEND");
                else if (_model.OnPlatform) Action(row, "ADD", "invite", () => _model.AddFriend(index), true, false);
                _list.Add(row);
            }
        }

        /// <summary>Their own status in this game (green), "ONLINE" (blue), "AWAY" (dim).</summary>
        private static (string text, string kind) Describe(PlatformFriend friend)
        {
            switch (friend.State)
            {
                case FriendState.InGame:
                    return (string.IsNullOrEmpty(friend.Status) ? "AIRWING NITRO" : friend.Status.ToUpperInvariant(), "game");
                case FriendState.Online:
                    return ("ONLINE", "online");
                default:
                    return ("AWAY", "away");
            }
        }

        private void Group(string text) => _list.Add(Text(text, "home-social__group", "chopper-title"));

        private void Note(string text) => _list.Add(Text(text, "home-social__note", "chopper-body"));

        private VisualElement Row(ulong steamId, string name, string status, string kind)
        {
            var row = new VisualElement();
            row.AddToClassList("home-social__row");
            row.Add(Picture(steamId, name, kind));
            var text = new VisualElement { pickingMode = PickingMode.Ignore };
            text.AddToClassList("home-social__text");
            text.Add(Text(Name(name), "home-social__name", "chopper-body"));
            var statusLabel = Text(status, StatusClass, "chopper-body");
            if (kind != null) statusLabel.AddToClassList(StatusClass + "--" + kind);
            text.Add(statusLabel);
            row.Add(text);
            return row;
        }

        private void Action(VisualElement row, string text, string icon, Action action, bool enabled, bool strong)
        {
            var button = new Button { text = text };
            button.AddToClassList("home-social__action");
            button.AddToClassList("ui-icon-action");
            UiIcon.Show(button, "", icon);
            if (strong) button.AddToClassList("home-social__action--strong");
            button.AddToClassList("chopper-title");
            button.SetEnabled(enabled);
            button.clicked += action;
            _actions.Add((button, action));
            row.Add(button);
        }

        private static void Tag(VisualElement row, string text) => row.Add(Text(text, "home-social__tag", "chopper-title"));

        private VisualElement Picture(ulong steamId, string name, string kind)
        {
            var picture = new VisualElement { pickingMode = PickingMode.Ignore };
            picture.AddToClassList(AvatarClass);
            if (kind != null) picture.AddToClassList(AvatarClass + "--" + kind);
            picture.Add(Text(Monogram(name), "home-social__mono", "chopper-title"));
            if (steamId != 0)
            {
                if (!_pictures.TryGetValue(steamId, out var list)) _pictures[steamId] = list = new List<VisualElement>();
                list.Add(picture);
                ShowAvatar(picture, steamId);
            }
            return picture;
        }

        private static Label Text(string text, string className, string font)
        {
            var label = new Label(text) { pickingMode = PickingMode.Ignore };
            label.AddToClassList(className);
            label.AddToClassList(font);
            return label;
        }

        private void ShowAvatar(VisualElement picture, ulong steamId)
        {
            var avatar = _avatars?.AvatarOf(steamId);
            picture.style.backgroundImage = avatar != null ? new StyleBackground(avatar) : new StyleBackground(StyleKeyword.Null);
            if (picture.childCount > 0) picture[0].style.display = avatar != null ? DisplayStyle.None : DisplayStyle.Flex;
        }

        private void OnAvatar(ulong steamId)
        {
            if (!_pictures.TryGetValue(steamId, out var list)) return;
            foreach (var picture in list)
                if (picture.panel != null) ShowAvatar(picture, steamId);
        }

        private void ClearActions()
        {
            foreach (var (button, action) in _actions) button.clicked -= action;
            _actions.Clear();
        }

        private static string Name(string name) => string.IsNullOrEmpty(name) ? "PILOT" : name;
        private static string Upper(string name) => Name(name).ToUpperInvariant();

        private static string Monogram(string name)
        {
            if (string.IsNullOrEmpty(name)) return "?";
            foreach (var c in name)
                if (char.IsLetterOrDigit(c)) return char.ToUpperInvariant(c).ToString();
            return "?";
        }
    }
}
