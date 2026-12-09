using System;
using System.Collections.Generic;
using Chopper.Services.Platform;
using Steamworks;

namespace Chopper.Services.Steam
{
    /// <summary>
    /// Steam friends for the Home social panel (<see cref="IPlatformSocial"/>): online friends with their state and this
    /// game's status, rich presence ("status" and "connect"), invites, the add-friend overlay, and "Join game" requests.
    /// </summary>
    public sealed partial class SteamPlatform
    {
        private const string StatusKey = "status";
        private const string ConnectKey = "connect";

        private Callback<FriendRichPresenceUpdate_t> _presenceUpdated;
        private Callback<GameRichPresenceJoinRequested_t> _joinRequested;
        /// <summary>Friends in this game whose rich presence was asked for (Steam sends it only when asked).</summary>
        private readonly HashSet<ulong> _presenceAsked = new();
        private int _friendsVersion;
        private PlatformJoin _joinRequest;

        public int FriendsVersion => _friendsVersion;

        private void StartSocial()
        {
            _presenceUpdated = Callback<FriendRichPresenceUpdate_t>.Create(_ => _friendsVersion++);
            _joinRequested = Callback<GameRichPresenceJoinRequested_t>.Create(OnJoinRequested);
            // Started by Steam from a friend's "Join game": the connect value is on the command line.
            _joinRequest = PlatformConnect.Parse(string.Join(" ", Environment.GetCommandLineArgs()));
        }

        private void StopSocial()
        {
            _presenceUpdated?.Dispose();
            _joinRequested?.Dispose();
            if (_initialised) SteamFriends.ClearRichPresence();
        }

        private void OnJoinRequested(GameRichPresenceJoinRequested_t request)
        {
            var join = PlatformConnect.Parse(request.m_rgchConnect);
            if (join.IsSet) _joinRequest = join;
        }

        public PlatformJoin TakeJoinRequest()
        {
            var join = _joinRequest;
            _joinRequest = PlatformJoin.None;
            return join;
        }

        public void GetFriends(List<PlatformFriend> into)
        {
            if (into == null) return;
            into.Clear();
            if (!_initialised) return;
            var app = SteamUtils.GetAppID();
            var count = SteamFriends.GetFriendCount(EFriendFlags.k_EFriendFlagImmediate);
            for (var i = 0; i < count; i++)
            {
                var id = SteamFriends.GetFriendByIndex(i, EFriendFlags.k_EFriendFlagImmediate);
                var persona = SteamFriends.GetFriendPersonaState(id);
                if (persona == EPersonaState.k_EPersonaStateOffline || persona == EPersonaState.k_EPersonaStateInvisible) continue;
                var inGame = SteamFriends.GetFriendGamePlayed(id, out var played) && played.m_gameID.AppID() == app;
                var state = inGame ? FriendState.InGame
                    : persona == EPersonaState.k_EPersonaStateAway || persona == EPersonaState.k_EPersonaStateSnooze ? FriendState.Away
                    : FriendState.Online;
                var status = "";
                var join = PlatformJoin.None;
                if (inGame)
                {
                    if (_presenceAsked.Add(id.m_SteamID)) SteamFriends.RequestFriendRichPresence(id);
                    status = SteamFriends.GetFriendRichPresence(id, StatusKey);
                    join = PlatformConnect.Parse(SteamFriends.GetFriendRichPresence(id, ConnectKey));
                }
                into.Add(new PlatformFriend(id.m_SteamID, SteamFriends.GetFriendPersonaName(id), state, status, join));
            }
        }

        public void SetPresence(string status, PlatformJoin join)
        {
            if (!_initialised) return;
            SteamFriends.SetRichPresence(StatusKey, status ?? "");
            // An empty value removes the key, and with it Steam's "Join game".
            SteamFriends.SetRichPresence(ConnectKey, PlatformConnect.Make(join));
        }

        public bool Invite(ulong steamId, PlatformJoin join)
        {
            if (!_initialised || steamId == 0 || !join.IsSet) return false;
            return SteamFriends.InviteUserToGame(new CSteamID(steamId), PlatformConnect.Make(join));
        }

        public void OpenAddFriend(ulong steamId)
        {
            if (_initialised && steamId != 0) SteamFriends.ActivateGameOverlayToUser("friendadd", new CSteamID(steamId));
        }

        public void PlayedWith(ulong steamId)
        {
            if (_initialised && steamId != 0 && steamId != SteamId) SteamFriends.SetPlayedWith(new CSteamID(steamId));
        }
    }
}
