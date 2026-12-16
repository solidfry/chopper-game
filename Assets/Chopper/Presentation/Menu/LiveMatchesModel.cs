using System;
using System.Collections.Generic;
using System.Threading;
using Chopper.Presentation.Hud;
using Chopper.Services.Sessions;
using Chopper.Simulation.Session;
using Cysharp.Threading.Tasks;
using UnityEngine;

namespace Chopper.Presentation.Menu
{
    /// <summary>
    /// The home screen's LIVE NOW list: asks for the public matches while the main page shows, and joins one as a
    /// spectator (Docs/SpectatorDesign.md, step 3). A list that cannot be read is an empty list: the panel hides, with no
    /// notice, because the player did not ask for anything. Test windows: <c>-watchLive</c> presses the first WATCH.
    /// </summary>
    public sealed class LiveMatchesModel : IDisposable
    {
        public const float RefreshSeconds = 15f;
        /// <summary>Rows on the panel.</summary>
        public const int MaxShown = 3;

        private readonly Bridge.PresentationContext _context;
        private readonly List<LiveMatchListing> _matches = new();
        private readonly CancellationTokenSource _life = new();
        private float _wait;
        private bool _asking;

        public LiveMatchesModel(Bridge.PresentationContext context) => _context = context;

        public IReadOnlyList<LiveMatchListing> Matches => _matches;
        /// <summary>A WATCH is on its way.</summary>
        public bool Joining { get; private set; }

        public event Action Changed;

        /// <summary>Every frame. <paramref name="shown"/>: the main page is open.</summary>
        public void Tick(float deltaTime, bool shown)
        {
            if (!shown || _asking || Joining) return;
            _wait -= deltaTime;
            if (_wait > 0f || _context.LiveMatches == null || !_context.LiveMatches.Ready) return;
            _wait = RefreshSeconds;
            RefreshAsync().Forget();
        }

        public void Watch(int index)
        {
            if (Joining || index < 0 || index >= _matches.Count) return;
            WatchAsync(_matches[index]).Forget();
        }

        /// <summary>"DOWNTOWN // CTN"</summary>
        public string TitleOf(LiveMatchListing match) => $"{_context.MapName(match.map)} // {match.mode.ToUpperInvariant()}";

        /// <summary>"ALPHA 12 - 9 BRAVO  •  6 MIN LEFT"; no score in Free For All. Minutes, because the state is up to 15 s old.</summary>
        public static string DetailOf(LiveMatchListing match)
        {
            var time = $"{Mathf.Max(1, Mathf.CeilToInt(match.secondsLeft / 60f))} MIN LEFT";
            return match.mode == "ffa" ? time
                : $"{MatchHudModel.TeamName(1)} {match.scoreA} - {match.scoreB} {MatchHudModel.TeamName(2)}  •  {time}";
        }

        public static string PlayersOf(LiveMatchListing match) => match.players == 1 ? "1 PILOT" : $"{match.players} PILOTS";

        public void Dispose()
        {
            _life.Cancel();
            _life.Dispose();
        }

        private async UniTaskVoid RefreshAsync()
        {
            var token = _life.Token;
            _asking = true;
            try
            {
                var found = await _context.LiveMatches.ListAsync(token);
                if (token.IsCancellationRequested) return;
                _matches.Clear();
                foreach (var match in found)
                    // A map that this build does not have: a newer server.
                    if (_matches.Count < MaxShown && HasMap(match.map)) _matches.Add(match);
                Changed?.Invoke();
                if (_matches.Count > 0 && ServerArgs.Flag("-watchLive")) Watch(0);
            }
            catch (OperationCanceledException)
            {
            }
            catch (Exception e)
            {
                Debug.LogWarning($"[Live] No list: {e.Message}");
                _matches.Clear();
                if (!token.IsCancellationRequested) Changed?.Invoke();
            }
            finally
            {
                _asking = false;
            }
        }

        private bool HasMap(string scene) => _context.Config != null && _context.Config.Maps != null && _context.Config.Maps.FindScene(scene) != null;

        private async UniTaskVoid WatchAsync(LiveMatchListing match)
        {
            var token = _life.Token;
            Joining = true;
            Changed?.Invoke();
            try
            {
                var address = await _context.LiveMatches.WatchAsync(match.id, token);
                if (token.IsCancellationRequested) return;
                var colon = address.LastIndexOf(':');
                if (colon <= 0 || !ushort.TryParse(address.Substring(colon + 1), out var port))
                {
                    _context.Notify("Match over", "That match has ended.", Flow.NoticeKind.Info, 5f);
                    _matches.Remove(match);
                    return;
                }
                if (!LocalSession.Join(address.Substring(0, colon), port, displayName: _context.Identity?.DisplayName, observe: true))
                    throw new InvalidOperationException("A match is already running.");
                _context.LoadMatch(match.map, false, label: "LIVE // " + _context.MapName(match.map), modeId: match.mode);
            }
            catch (OperationCanceledException)
            {
            }
            catch (Exception e)
            {
                Debug.LogWarning($"[Live] {e}");
                _context.Notify("Cannot watch that match", e.Message, Flow.NoticeKind.Error, 7f);
            }
            finally
            {
                Joining = false;
                if (!token.IsCancellationRequested) Changed?.Invoke();
            }
        }
    }
}
