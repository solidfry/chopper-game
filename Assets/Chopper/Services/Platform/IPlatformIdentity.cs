using System;
using System.Threading;
using Cysharp.Threading.Tasks;

namespace Chopper.Services.Platform
{
    /// <summary>A sign-in ticket from the platform (Steam), for Unity Authentication.</summary>
    public readonly struct PlatformTicket
    {
        public string Ticket { get; }
        /// <summary>The identity the ticket was made for; Unity Authentication checks it.</summary>
        public string Identity { get; }

        public PlatformTicket(string ticket, string identity)
        {
            Ticket = ticket;
            Identity = identity;
        }
    }

    /// <summary>The store platform the game runs on (Steam, or none in the editor / dev builds).</summary>
    public interface IPlatformIdentity
    {
        /// <summary>False when the platform is missing (Steam not running): sign in anonymously instead.</summary>
        bool IsAvailable { get; }
        string DisplayName { get; }
        /// <summary>The player's Steam id; 0 off Steam.</summary>
        ulong SteamId { get; }

        /// <summary>
        /// A player's account picture by Steam id (the lobby cards, the profile), or null while it loads or when there is
        /// none; <see cref="AvatarLoaded"/> fires when one arrives.
        /// </summary>
        UnityEngine.Texture2D AvatarOf(ulong steamId);
        event Action<ulong> AvatarLoaded;

        /// <summary>Returns null when <see cref="IsAvailable"/> is false or the platform gives no ticket.</summary>
        UniTask<PlatformTicket?> GetSignInTicketAsync(CancellationToken cancellationToken);
    }

    /// <summary>No store platform. Editor, dev builds and Multiplayer Play Mode clones use this.</summary>
    public sealed class OfflinePlatform : IPlatformIdentity, IPlatformSocial
    {
        public bool IsAvailable => false;
        public string DisplayName => "Pilot";
        public ulong SteamId => 0;
        public UnityEngine.Texture2D AvatarOf(ulong steamId) => null;
        public event Action<ulong> AvatarLoaded { add { } remove { } }

        public UniTask<PlatformTicket?> GetSignInTicketAsync(CancellationToken cancellationToken)
            => UniTask.FromResult<PlatformTicket?>(null);

        public void GetFriends(System.Collections.Generic.List<PlatformFriend> into) => into?.Clear();
        public int FriendsVersion => 0;
        public void SetPresence(string status, PlatformJoin join) { }
        public bool Invite(ulong steamId, PlatformJoin join) => false;
        public void OpenAddFriend(ulong steamId) { }
        public void PlayedWith(ulong steamId) { }
        public PlatformJoin TakeJoinRequest() => PlatformJoin.None;
    }
}
