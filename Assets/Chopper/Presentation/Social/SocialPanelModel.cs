using System;
using System.Collections.Generic;
using System.Threading;
using Chopper.Presentation.Menu;
using Chopper.Presentation.Profile;
using Chopper.Services.Platform;
using Chopper.Services.Sessions;
using Cysharp.Threading.Tasks;
using UnityEngine;

namespace Chopper.Presentation.Social
{
    /// <summary>The social panel's tabs.</summary>
    public enum SocialTab : byte
    {
        Friends,
        Recent,
    }

    /// <summary>
    /// View model of the Home social panel (owner, 5 and 9 Dec): the party on top (members, LEAVE), then tabs. FRIENDS:
    /// Steam friends online, those in this game first; INVITE asks one into your party (made on the first invite), JOIN
    /// joins their party or custom game. RECENT: people from past lobbies; ADD opens Steam's add-friend page. A strip
    /// shows the open custom games. Steam's "Join game" and accepted invites join here too.
    /// </summary>
    public sealed class SocialPanelModel
    {
        /// <summary>Friends are read again at least this often, seconds (Steam also says when one changes).</summary>
        public const float FriendsPollSeconds = 10f;
        /// <summary>Most rows a tab lists.</summary>
        public const int MaxRows = 40;

        private readonly SocialSession _session;
        private readonly CustomGamesModel _games;
        private readonly IPlayerIdentity _identity;
        private readonly List<PlatformFriend> _friends = new();
        private readonly List<PlatformFriend> _read = new();
        private readonly CancellationTokenSource _life = new();
        private int _version = -1;
        private float _poll;
        private string _followedTicket = "";
        /// <summary>The party whose changes this listens to (the root scope gives it on scene load, maybe after this is made).</summary>
        private IPartyService _listened;

        public SocialPanelModel(SocialSession session, CustomGamesModel games, IPlayerIdentity identity)
        {
            _session = session;
            _games = games;
            _identity = identity;
            if (_games != null) _games.Changed += OnChanged;
            Listen();
        }

        private void Listen()
        {
            var party = Party;
            if (party == _listened) return;
            if (_listened != null) _listened.Changed -= OnPartyChanged;
            _listened = party;
            if (_listened != null) _listened.Changed += OnPartyChanged;
        }

        public SocialTab Tab { get; private set; } = SocialTab.Friends;
        public IReadOnlyList<PlatformFriend> Friends => _friends;
        public IReadOnlyList<RecentPlayer> Recent => _session?.Recent != null ? _session.Recent.Players : Array.Empty<RecentPlayer>();
        /// <summary>False off Steam: the panel says so instead of an empty friends list.</summary>
        public bool OnPlatform => _session != null && _session.Platform.IsAvailable;
        public int OpenGames => _games != null ? _games.Games.Count : 0;
        public bool CanJoin => _games != null && _games.Available && !_games.Busy && !Busy;
        public int FriendsInGame { get; private set; }
        public int FriendsOnline => _read.Count;

        public IPartyService Party => _session?.Party;
        public bool InParty => Party != null && Party.InParty;
        public IReadOnlyList<PartyMember> Members => InParty ? Party.Members : Array.Empty<PartyMember>();
        /// <summary>Parties need Steam (the invite) and Unity services (the party); off them INVITE is off.</summary>
        public bool CanInvite => OnPlatform && Party != null && _games != null && _games.SignedIn && !Busy &&
                                 (!InParty || Party.Members.Count < UnityPartyService.MaxSize);
        /// <summary>A party call is running (making, joining, leaving).</summary>
        public bool Busy { get; private set; }
        /// <summary>One line under the party ("" = nothing to say).</summary>
        public string Status { get; private set; } = "";

        /// <summary>Lists changed: rebuild the panel.</summary>
        public event Action Changed;
        /// <summary>A custom game join started: Home shows the custom games page for its status.</summary>
        public event Action Joining;
        /// <summary>The party leader started a search: a member's Home goes to the hangar, which follows the ticket.</summary>
        public event Action LeaderSearching;

        public void Dispose()
        {
            if (_games != null) _games.Changed -= OnChanged;
            if (_listened != null) _listened.Changed -= OnPartyChanged;
            _listened = null;
            _life.Cancel();
            _life.Dispose();
        }

        /// <summary>The Home main page is showing: read friends now and list the open games.</summary>
        public void Open()
        {
            _version = -1;
            _poll = 0f;
            if (_games != null && _games.SignedIn) _games.Refresh();
            // Back on Home while the leader still searches: follow.
            if (InParty && !Party.IsLeader && !string.IsNullOrEmpty(Party.TicketId)) LeaderSearching?.Invoke();
        }

        public void SetTab(SocialTab tab)
        {
            if (Tab == tab) return;
            Tab = tab;
            Changed?.Invoke();
        }

        public void Tick(float unscaledDeltaTime)
        {
            if (_session == null) return;
            Listen();
            var request = _session.Platform.TakeJoinRequest();
            if (request.IsSet) Join(request);

            _poll -= unscaledDeltaTime;
            var version = _session.Platform.FriendsVersion;
            if (version == _version && _poll > 0f) return;
            _version = version;
            _poll = FriendsPollSeconds;
            var before = _read.Count;
            _session.Platform.GetFriends(_read);
            Sort(_read);
            if (Same(_read, _friends) && _read.Count == before) return;
            _friends.Clear();
            for (var i = 0; i < _read.Count && i < MaxRows; i++) _friends.Add(_read[i]);
            var inGame = 0;
            foreach (var friend in _read)
                if (friend.State == FriendState.InGame) inGame++;
            FriendsInGame = inGame;
            Changed?.Invoke();
        }

        /// <summary>Joins the friend's party or custom game. No-op when they are in neither.</summary>
        public void JoinFriend(int index)
        {
            if (index < 0 || index >= _friends.Count) return;
            Join(_friends[index].Join);
        }

        /// <summary>Asks a friend into this player's party; makes the party first when there is none.</summary>
        public void InviteFriend(int index)
        {
            if (index < 0 || index >= _friends.Count || !CanInvite) return;
            var friend = _friends[index];
            RunAsync(async token =>
            {
                SetStatus("OPENING PARTY");
                var code = await Party.EnsureAsync(_identity?.DisplayName, _identity?.SteamId ?? 0, token);
                var sent = _session.Platform.Invite(friend.SteamId, new PlatformJoin(JoinKind.Party, code));
                SetStatus(sent ? $"INVITE SENT TO {friend.Name.ToUpperInvariant()}" : "STEAM DID NOT SEND THE INVITE");
            });
        }

        public void LeaveParty()
        {
            if (!InParty || Busy) return;
            RunAsync(async _ =>
            {
                await Party.LeaveAsync();
                SetStatus("");
            });
        }

        public void AddFriend(int index)
        {
            var recent = Recent;
            if (_session == null || index < 0 || index >= recent.Count) return;
            _session.Platform.OpenAddFriend(recent[index].SteamId);
        }

        /// <summary>True when the player is a Steam friend (online now): the panel hides ADD for them.</summary>
        public bool IsFriend(ulong steamId)
        {
            foreach (var friend in _read)
                if (friend.SteamId == steamId) return true;
            return false;
        }

        /// <summary>True when the player is in this party: the panel shows IN PARTY in place of INVITE.</summary>
        public bool IsMember(ulong steamId)
        {
            if (steamId == 0) return false;
            foreach (var member in Members)
                if (member.SteamId == steamId) return true;
            return false;
        }

        private void Join(PlatformJoin join)
        {
            switch (join.Kind)
            {
                case JoinKind.Custom:
                    if (_games == null || !_games.Available) return;
                    // Join first: the browser page then opens on a busy model and does not start its own list request.
                    _games.JoinById(join.Id);
                    Joining?.Invoke();
                    break;
                case JoinKind.Party:
                    if (Party == null || Busy || (InParty && Party.Code == join.Id)) return;
                    RunAsync(async token =>
                    {
                        SetStatus("JOINING PARTY");
                        await Party.JoinAsync(join.Id, _identity?.DisplayName, _identity?.SteamId ?? 0, token);
                        SetStatus("IN PARTY: THE LEADER STARTS THE SEARCH");
                    });
                    break;
            }
        }

        private void OnPartyChanged()
        {
            // A member: the leader's search started (a new ticket): go and follow it.
            var ticket = InParty && !Party.IsLeader ? Party.TicketId : "";
            if (!string.IsNullOrEmpty(ticket) && ticket != _followedTicket) LeaderSearching?.Invoke();
            _followedTicket = ticket;
            Changed?.Invoke();
        }

        private void OnChanged() => Changed?.Invoke();

        private void SetStatus(string status)
        {
            Status = status ?? "";
            Changed?.Invoke();
        }

        private void RunAsync(Func<CancellationToken, UniTask> work) => RunInner(work).Forget();

        private async UniTaskVoid RunInner(Func<CancellationToken, UniTask> work)
        {
            Busy = true;
            Changed?.Invoke();
            try
            {
                await work(_life.Token);
            }
            catch (OperationCanceledException)
            {
            }
            catch (Exception e)
            {
                Debug.LogWarning($"[Party] {e}");
                SetStatus("PARTY: " + e.Message.ToUpperInvariant());
            }
            finally
            {
                Busy = false;
                if (!_life.IsCancellationRequested) Changed?.Invoke();
            }
        }

        /// <summary>In this game first (something to join before others), then online, then away; by name.</summary>
        public static void Sort(List<PlatformFriend> friends) => friends.Sort(Compare);

        private static int Compare(PlatformFriend a, PlatformFriend b)
        {
            var rank = Rank(a).CompareTo(Rank(b));
            return rank != 0 ? rank : string.Compare(a.Name, b.Name, StringComparison.OrdinalIgnoreCase);
        }

        private static int Rank(PlatformFriend friend) => friend.State switch
        {
            FriendState.InGame => friend.CanJoin ? 0 : 1,
            FriendState.Online => 2,
            _ => 3,
        };

        private static bool Same(List<PlatformFriend> a, List<PlatformFriend> b)
        {
            var count = Math.Min(a.Count, MaxRows);
            if (count != b.Count) return false;
            for (var i = 0; i < count; i++)
                if (a[i].SteamId != b[i].SteamId || a[i].State != b[i].State || a[i].Name != b[i].Name ||
                    a[i].Status != b[i].Status || !a[i].Join.Equals(b[i].Join))
                    return false;
            return true;
        }
    }
}
