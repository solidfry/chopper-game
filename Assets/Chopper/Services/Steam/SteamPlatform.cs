using System;
using System.Collections.Generic;
using System.Threading;
using Chopper.Services.Platform;
using Cysharp.Threading.Tasks;
using Steamworks;
using UnityEngine;
using VContainer.Unity;

namespace Chopper.Services.Steam
{
    /// <summary>
    /// Steam through Steamworks.NET. Gives a Web API ticket for the Unity Authentication Steam provider.
    /// Only compiles when the Steamworks.NET package is installed (define <c>CHOPPER_STEAM</c>).
    /// Register as a singleton in the root scope; VContainer calls <see cref="Tick"/> (Steam callbacks) and
    /// <see cref="Dispose"/> (shutdown).
    /// </summary>
    public sealed partial class SteamPlatform : IPlatformIdentity, IPlatformSocial, ITickable, IDisposable
    {
        /// <summary>Must match the identity set for the Steam provider in the Unity Dashboard.</summary>
        public const string UnityAuthIdentity = "unityauthenticationservice";
        /// <summary>Valve's public test app ("Spacewar"), used until the game has its own App ID (<c>steam_appid.txt</c>).</summary>
        private const uint SpacewarAppId = 480;

        private readonly bool _initialised;
        /// <summary>Loaded avatars by Steam id (Steam keeps the image; this keeps one texture per player).</summary>
        private readonly Dictionary<ulong, Texture2D> _avatars = new();
        /// <summary>Players whose user information was asked for (Steam loads names and avatars of non-friends late).</summary>
        private readonly HashSet<ulong> _asked = new();
        private Callback<AvatarImageLoaded_t> _avatarLoaded;
        private Callback<PersonaStateChange_t> _personaChanged;

        public SteamPlatform()
        {
            try
            {
                _initialised = SteamAPI.Init();
            }
            catch (DllNotFoundException e)
            {
                Debug.LogWarning($"Steam not available: {e.Message}");
            }
            if (!_initialised)
            {
                Debug.LogWarning("Steam is not running. Signing in without Steam.");
                return;
            }
            _avatarLoaded = Callback<AvatarImageLoaded_t>.Create(OnAvatarLoaded);
            _personaChanged = Callback<PersonaStateChange_t>.Create(OnPersonaChanged);
            StartSocial();
        }

        public ulong SteamId => _initialised ? SteamUser.GetSteamID().m_SteamID : 0;

        public event Action<ulong> AvatarLoaded;

        /// <summary>The large (184 px) Steam avatar; null while Steam loads it (then <see cref="AvatarLoaded"/>).</summary>
        public Texture2D AvatarOf(ulong steamId)
        {
            if (!_initialised || steamId == 0) return null;
            if (_avatars.TryGetValue(steamId, out var known)) return known;
            var id = new CSteamID(steamId);
            // Not a friend: ask Steam for the user's name and avatar first (it calls back with PersonaStateChange).
            if (_asked.Add(steamId) && SteamFriends.RequestUserInformation(id, false)) return null;
            var handle = SteamFriends.GetLargeFriendAvatar(id);
            if (handle <= 0) return null; // -1: loading (AvatarImageLoaded follows); 0: no avatar
            var texture = ToTexture(handle);
            if (texture != null) _avatars[steamId] = texture;
            return texture;
        }

        private void OnAvatarLoaded(AvatarImageLoaded_t loaded)
        {
            var steamId = loaded.m_steamID.m_SteamID;
            var texture = ToTexture(loaded.m_iImage);
            if (texture == null) return;
            _avatars[steamId] = texture;
            AvatarLoaded?.Invoke(steamId);
        }

        private void OnPersonaChanged(PersonaStateChange_t change)
        {
            _friendsVersion++;
            if ((change.m_nChangeFlags & EPersonaChange.k_EPersonaChangeAvatar) == 0 && !_asked.Contains(change.m_ulSteamID)) return;
            _avatars.Remove(change.m_ulSteamID);
            AvatarLoaded?.Invoke(change.m_ulSteamID);
        }

        /// <summary>Steam's RGBA image (top row first) as a texture (bottom row first).</summary>
        private static Texture2D ToTexture(int handle)
        {
            if (handle <= 0 || !SteamUtils.GetImageSize(handle, out var width, out var height) || width == 0 || height == 0) return null;
            var size = (int)(width * height * 4);
            var rgba = new byte[size];
            if (!SteamUtils.GetImageRGBA(handle, rgba, size)) return null;
            var flipped = new byte[size];
            var row = (int)width * 4;
            for (var y = 0; y < height; y++)
                Buffer.BlockCopy(rgba, y * row, flipped, ((int)height - 1 - y) * row, row);
            var texture = new Texture2D((int)width, (int)height, TextureFormat.RGBA32, false) { name = "SteamAvatar" };
            texture.LoadRawTextureData(flipped);
            texture.Apply(false, true);
            return texture;
        }

        public bool IsAvailable => _initialised;
        public string DisplayName => _initialised ? SteamFriends.GetPersonaName() : "Pilot";

        public async UniTask<PlatformTicket?> GetSignInTicketAsync(CancellationToken cancellationToken)
        {
            if (!_initialised) return null;
            if (SteamUtils.GetAppID().m_AppId == SpacewarAppId)
            {
                // Valve's test app: the Unity Steam provider needs the game's own App ID and Web API key, so a ticket
                // for 480 is always refused (and the SDK logs an error). Sign in anonymously without asking.
                Debug.Log("Steam test App ID 480: Unity sign-in needs the game's own App ID. Signing in anonymously.");
                return null;
            }

            var completion = new UniTaskCompletionSource<PlatformTicket?>();
            using var callback = Callback<GetTicketForWebApiResponse_t>.Create(response =>
            {
                if (response.m_eResult != EResult.k_EResultOK)
                {
                    Debug.LogWarning($"Steam ticket failed: {response.m_eResult}");
                    completion.TrySetResult(null);
                    return;
                }

                var bytes = new byte[response.m_cubTicket];
                Array.Copy(response.m_rgubTicket, bytes, bytes.Length);
                completion.TrySetResult(new PlatformTicket(BitConverter.ToString(bytes).Replace("-", string.Empty), UnityAuthIdentity));
            });

            SteamUser.GetAuthTicketForWebApi(UnityAuthIdentity);
            using (cancellationToken.Register(() => completion.TrySetCanceled()))
                return await completion.Task;
        }

        public void Tick()
        {
            if (_initialised)
                SteamAPI.RunCallbacks();
        }

        public void Dispose()
        {
            _avatarLoaded?.Dispose();
            _personaChanged?.Dispose();
            StopSocial();
            foreach (var texture in _avatars.Values)
                if (texture != null) UnityEngine.Object.Destroy(texture);
            _avatars.Clear();
            if (_initialised)
                SteamAPI.Shutdown();
        }
    }
}
