using System;
using System.Collections.Generic;
using System.Threading;
using Cysharp.Threading.Tasks;
using Unity.Services.Authentication;
using Unity.Services.CloudCode;
using Unity.Services.Core;
using UnityEngine;

namespace Chopper.Services.Sessions
{
    /// <summary>A public match that can be watched. It has no address: <see cref="ILiveMatchService.WatchAsync"/> gives that.</summary>
    [Serializable]
    public sealed class LiveMatchListing
    {
        public string id = "";
        /// <summary>Scene name.</summary>
        public string map = "";
        /// <summary>"ffa", "tdm" or "ctn".</summary>
        public string mode = "";
        public int scoreA, scoreB, secondsLeft;
        /// <summary>People, without bots and spectators.</summary>
        public int players;
    }

    /// <summary>The public matches of the moment (Docs/SpectatorDesign.md, step 3).</summary>
    public interface ILiveMatchService
    {
        /// <summary>Signed in, so the calls can work.</summary>
        bool Ready { get; }
        UniTask<IReadOnlyList<LiveMatchListing>> ListAsync(CancellationToken cancellationToken);
        /// <summary>"IP:PORT" of the match's server, or "" when the match is over.</summary>
        UniTask<string> WatchAsync(string id, CancellationToken cancellationToken);
    }

    /// <summary>Calls the Cloud Code module (<c>CloudCode/ChopperAllocator/Project/LiveMatches.cs</c>).</summary>
    public sealed class UnityLiveMatchService : ILiveMatchService
    {
        private const string Module = "ChopperAllocator";

        [Serializable] private sealed class Reply { public LiveMatchListing[] items; }

        public bool Ready => UnityServices.State == ServicesInitializationState.Initialized && AuthenticationService.Instance.IsSignedIn;

        public async UniTask<IReadOnlyList<LiveMatchListing>> ListAsync(CancellationToken cancellationToken) =>
            Parse(await CloudCodeService.Instance.CallModuleEndpointAsync<string>(Module, "Live_List", null)
                .AsUniTask().AttachExternalCancellation(cancellationToken));

        public async UniTask<string> WatchAsync(string id, CancellationToken cancellationToken) =>
            await CloudCodeService.Instance.CallModuleEndpointAsync<string>(Module, "Live_Watch", new Dictionary<string, object> { ["matchId"] = id })
                .AsUniTask().AttachExternalCancellation(cancellationToken) ?? "";

        /// <summary>The module's JSON array.</summary>
        public static IReadOnlyList<LiveMatchListing> Parse(string json) =>
            string.IsNullOrEmpty(json) ? Array.Empty<LiveMatchListing>()
                : JsonUtility.FromJson<Reply>("{\"items\":" + json + "}").items ?? Array.Empty<LiveMatchListing>();
    }
}
