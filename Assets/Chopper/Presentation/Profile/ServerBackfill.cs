using System;
using Chopper.Simulation.Match;
using Cysharp.Threading.Tasks;
using Unity.Entities;
using UnityEngine;
using UnityEngine.Networking;

namespace Chopper.Presentation.Profile
{
    /// <summary>
    /// Server only (lobby step 5, Docs/LobbyDesign.md). A matchmade server that is not full gets a backfill ticket from
    /// the matchmaker (the queue has <c>backfillEnabled</c>; the allocator puts the id in <c>BACKFILL_TICKET_ID</c>).
    /// While the lobby waits, this approves the ticket every <see cref="ApproveSeconds"/>, so players who queue later are
    /// sent to this server and fill it (the owner: public lobbies wait for 4 per team, or 8 in FFA). When the match
    /// starts the ticket is deleted: no one joins after the lobby. Off without a ticket or a service account.
    /// Written without the editor (5 Dec 2026); the web addresses are from Unity's Matchmaker backfill API (v2).
    /// </summary>
    [WorldSystemFilter(WorldSystemFilterFlags.ServerSimulation)]
    [UpdateInGroup(typeof(SimulationSystemGroup))]
    public partial class ServerBackfillSystem : SystemBase
    {
        /// <summary>Seconds between approvals. The matchmaker drops a ticket that is not approved for some seconds.</summary>
        public const double ApproveSeconds = 1.0;
        private const string BackfillUrl = "https://matchmaker.services.api.unity.com/v2/backfill/";
        /// <summary>Approvals that fail in a row before the server stops (the ticket is gone).</summary>
        private const int MaxFailures = 5;

        private CloudProgressClient _client;
        private string _ticket;
        private double _nextApprove;
        private bool _busy;
        private bool _closed;
        private int _failures;

        protected override void OnCreate()
        {
            var config = ServerCloudConfig.FromEnvironment();
            if (!config.IsSet || string.IsNullOrEmpty(config.BackfillTicketId))
            {
                Enabled = false;
                return;
            }
            _client = new CloudProgressClient(config);
            _ticket = config.BackfillTicketId;
            RequireForUpdate<MatchState>();
            Debug.Log("[Backfill] Ticket found: free places are filled while the lobby waits.");
        }

        protected override void OnUpdate()
        {
            if (_closed || _busy) return;
            var phase = SystemAPI.GetSingleton<MatchState>().Phase;
            if (phase == MatchPhase.Lobby)
            {
                var now = SystemAPI.Time.ElapsedTime;
                if (now < _nextApprove) return;
                _nextApprove = now + ApproveSeconds;
                ApproveAsync().Forget();
                return;
            }
            // The lobby is over (or there was none): no one else joins this match.
            CloseAsync().Forget();
        }

        private async UniTaskVoid ApproveAsync()
        {
            _busy = true;
            try
            {
                var token = await _client.TokenAsync();
                await CloudProgressClient.Send(UnityWebRequest.kHttpVerbPOST, BackfillUrl + _ticket + "/approvals", "{}",
                    "Bearer " + token);
                _failures = 0;
            }
            catch (Exception e)
            {
                _client.ForgetToken();
                if (++_failures >= MaxFailures)
                {
                    _closed = true;
                    Debug.LogWarning($"[Backfill] Approval failed {MaxFailures} times ({e.Message}); backfill stops.");
                }
            }
            finally
            {
                _busy = false;
            }
        }

        private async UniTaskVoid CloseAsync()
        {
            _closed = true;
            try
            {
                var token = await _client.TokenAsync();
                await CloudProgressClient.Send("DELETE", BackfillUrl + _ticket, "{}", "Bearer " + token);
                Debug.Log("[Backfill] Match started: ticket deleted.");
            }
            catch (Exception e)
            {
                // The matchmaker drops an unapproved ticket by itself; this only makes it quicker.
                Debug.LogWarning($"[Backfill] Could not delete the ticket ({e.Message}); it ends when not approved.");
            }
        }
    }
}
