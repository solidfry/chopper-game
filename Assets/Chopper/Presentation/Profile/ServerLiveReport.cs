using System;
using Chopper.Simulation.Match;
using Chopper.Simulation.Session;
using Cysharp.Threading.Tasks;
using Unity.Entities;
using Unity.NetCode;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace Chopper.Presentation.Profile
{
    /// <summary>
    /// Public match servers: tells the cloud every <see cref="ReportSeconds"/> that this match can be watched, and when
    /// it ends (Docs/SpectatorDesign.md, step 3; Cloud Code <c>LiveMatches.cs</c>). Needs the service account, a match id
    /// from the matchmaker and the public address from Edgegap, so local sessions and custom games report nothing.
    /// </summary>
    [WorldSystemFilter(WorldSystemFilterFlags.ServerSimulation)]
    public partial class ServerLiveReportSystem : SystemBase
    {
        private const double ReportSeconds = 15.0;

        private CloudProgressClient _client;
        private EntityQuery _match, _players;
        private string _address;
        private double _nextReport;
        private bool _sending, _listed;

        protected override void OnCreate()
        {
            var config = ServerCloudConfig.FromEnvironment();
            _address = AddressOf(Environment.GetEnvironmentVariable("ARBITRIUM_PUBLIC_IP"),
                Environment.GetEnvironmentVariable("ARBITRIUM_PORT_GAMEPORT_EXTERNAL"));
            if (!config.IsSet || config.MatchId.Length == 0 || _address.Length == 0)
            {
                if (config.IsSet) Debug.Log($"[Live] Not in the watch list (match id: {config.MatchId.Length > 0}, address: {_address.Length > 0}).");
                Enabled = false;
                return;
            }
            _client = new CloudProgressClient(config);
            _match = GetEntityQuery(ComponentType.ReadOnly<MatchState>());
            // People only: a server bot has no connection, and a spectator has no player id.
            _players = GetEntityQuery(ComponentType.ReadOnly<PlayerId>(), ComponentType.ReadOnly<NetworkStreamConnection>());
            Debug.Log("[Live] This match goes in the watch list.");
        }

        /// <summary>"IP:PORT", or "" when the host did not give both.</summary>
        public static string AddressOf(string ip, string port) =>
            !string.IsNullOrWhiteSpace(ip) && ushort.TryParse(port, out var number) && number > 0 ? $"{ip.Trim()}:{number}" : "";

        protected override void OnUpdate()
        {
            // One call at a time, so an end never arrives before the last report.
            if (_sending || !_match.TryGetSingleton(out MatchState match)) return;
            var players = _players.CalculateEntityCount();
            if (!match.Underway || players == 0)
            {
                if (!_listed) return;
                _listed = false;
                _nextReport = 0.0;
                Send(_client.EndLiveAsync()).Forget();
                return;
            }
            var now = SystemAPI.Time.ElapsedTime;
            if (now < _nextReport) return;
            _nextReport = now + ReportSeconds;
            _listed = true;
            var scores = match.TeamScores;
            Send(_client.ReportLiveAsync(SceneManager.GetActiveScene().name, TeamRules.ModeId(match.Mode),
                scores.Length > 0 ? scores[0] : 0, scores.Length > 1 ? scores[1] : 0, (int)(match.Phase == MatchPhase.InProgress ? match.TimeRemaining : match.ClockLeft), players, _address)).Forget();
        }

        private async UniTaskVoid Send(UniTask<string> call)
        {
            _sending = true;
            try
            {
                await call;
            }
            catch (Exception e)
            {
                // The list only misses one report; the match does not need it.
                Debug.LogWarning($"[Live] The report failed: {e.Message}");
            }
            finally
            {
                _sending = false;
            }
        }
    }
}
