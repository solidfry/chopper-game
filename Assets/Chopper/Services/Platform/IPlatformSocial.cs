using System.Collections.Generic;

namespace Chopper.Services.Platform
{
    /// <summary>Where a friend is, as the Home social panel sorts them.</summary>
    public enum FriendState : byte
    {
        /// <summary>On Steam, not in this game.</summary>
        Online,
        /// <summary>On Steam, away or snoozing.</summary>
        Away,
        /// <summary>Playing this game.</summary>
        InGame,
    }

    /// <summary>A Steam friend who is online, as the platform gives them. Plain data for the Home social panel.</summary>
    public readonly struct PlatformFriend
    {
        public readonly ulong SteamId;
        public readonly string Name;
        public readonly FriendState State;
        /// <summary>The friend's own status line in this game ("In the menus", "In a match"); "" when not in it.</summary>
        public readonly string Status;
        /// <summary>What they are in that can be joined: their party or custom game (<see cref="PlatformJoin.None"/> = nothing).</summary>
        public readonly PlatformJoin Join;

        public PlatformFriend(ulong steamId, string name, FriendState state, string status, PlatformJoin join)
        {
            SteamId = steamId;
            Name = name ?? "";
            State = state;
            Status = status ?? "";
            Join = join;
        }

        public bool CanJoin => Join.IsSet;
    }

    public enum JoinKind : byte
    {
        None,
        /// <summary>A custom game (Relay session id).</summary>
        Custom,
        /// <summary>A party, to queue together (party join code).</summary>
        Party,
    }

    /// <summary>Something a friend can join: a custom game or a party, by its id or code.</summary>
    public readonly struct PlatformJoin : System.IEquatable<PlatformJoin>
    {
        public readonly JoinKind Kind;
        public readonly string Id;

        public PlatformJoin(JoinKind kind, string id)
        {
            Kind = string.IsNullOrEmpty(id) ? JoinKind.None : kind;
            Id = Kind == JoinKind.None ? "" : id;
        }

        public static PlatformJoin None => default;
        public bool IsSet => Kind != JoinKind.None;
        public bool Equals(PlatformJoin other) => Kind == other.Kind && (Id ?? "") == (other.Id ?? "");
        public override bool Equals(object obj) => obj is PlatformJoin other && Equals(other);
        public override int GetHashCode() => ((int)Kind * 397) ^ (Id ?? "").GetHashCode();
    }

    /// <summary>
    /// The store platform's friends side (Steam): online friends, this player's status for them, invites, the
    /// "add friend" overlay, and join requests (a friend's "Join game" in Steam). Off Steam every call does nothing and
    /// the lists are empty. Owner, 5 Dec: the Home social panel.
    /// </summary>
    public interface IPlatformSocial
    {
        bool IsAvailable { get; }

        /// <summary>Fills <paramref name="into"/> (cleared first) with the friends who are online now.</summary>
        void GetFriends(List<PlatformFriend> into);

        /// <summary>
        /// A number that goes up when a friend's state, name or status changes, so a panel rebuilds only then.
        /// </summary>
        int FriendsVersion { get; }

        /// <summary>
        /// This player's status for friends: a short line, and what they may join (Steam's "Join game"), or none.
        /// </summary>
        void SetPresence(string status, PlatformJoin join);

        /// <summary>Asks a friend to join (a party or custom game) through the platform. False off Steam.</summary>
        bool Invite(ulong steamId, PlatformJoin join);

        /// <summary>Opens the platform's "add friend" page for a player (the overlay).</summary>
        void OpenAddFriend(ulong steamId);

        /// <summary>Tells the platform this player played with another (Steam's "recent games" list).</summary>
        void PlayedWith(ulong steamId);

        /// <summary>
        /// What the player asked to join from the platform (Steam "Join game" or an accepted invite, or the launch from
        /// one), once; <see cref="PlatformJoin.None"/> = none. Kept until taken, so a request made in a match waits for Home.
        /// </summary>
        PlatformJoin TakeJoinRequest();
    }

    /// <summary>Steam "connect" values: "+chopper_custom ID" or "+chopper_party CODE" (also on the command line).</summary>
    public static class PlatformConnect
    {
        public const string CustomPrefix = "+chopper_custom";
        public const string PartyPrefix = "+chopper_party";

        public static string Make(PlatformJoin join) => join.Kind switch
        {
            JoinKind.Custom => CustomPrefix + " " + join.Id,
            JoinKind.Party => PartyPrefix + " " + join.Id,
            _ => "",
        };

        /// <summary>The join in a connect value or command line; <see cref="PlatformJoin.None"/> when there is none.</summary>
        public static PlatformJoin Parse(string connect)
        {
            if (string.IsNullOrEmpty(connect)) return PlatformJoin.None;
            var custom = After(connect, CustomPrefix);
            if (custom.Length > 0) return new PlatformJoin(JoinKind.Custom, custom);
            var party = After(connect, PartyPrefix);
            return party.Length > 0 ? new PlatformJoin(JoinKind.Party, party) : PlatformJoin.None;
        }

        private static string After(string text, string prefix)
        {
            var at = text.IndexOf(prefix + " ", System.StringComparison.Ordinal);
            if (at < 0) return "";
            var rest = text.Substring(at + prefix.Length).Trim();
            var end = rest.IndexOf(' ');
            return end < 0 ? rest : rest.Substring(0, end);
        }
    }
}
