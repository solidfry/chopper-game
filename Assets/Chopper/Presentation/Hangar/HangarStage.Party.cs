using System;
using System.Collections.Generic;
using System.Threading;
using Chopper.Presentation.Flow;
using Chopper.Services.Matchmaking;
using Chopper.Services.Sessions;
using Cysharp.Threading.Tasks;
using Chopper.Simulation.Session;
using UnityEngine;

namespace Chopper.Presentation.Hangar
{
    /// <summary>
    /// The party side of FIND MATCH (owner, 9 Dec: queue together). The leader's ticket lists every member and its id
    /// goes to them through the party; a member's hangar follows that ticket to the same server. A member cannot start
    /// a search of their own. When the leader cancels, the members' searches stop too.
    /// </summary>
    public sealed partial class HangarStage
    {
        /// <summary>Seconds the leader keeps the ticket published after a match is found, so every member reads it.</summary>
        private const float PartyTicketKeepSeconds = 15f;

        /// <summary>The leader's ticket this member follows; "" when not following.</summary>
        private string _followedTicket = "";
        private CancellationTokenSource _follow;

        private IPartyService Party => _context?.Party;
        private bool IsPartyMember => Party != null && Party.InParty && !Party.IsLeader;
        private bool IsPartyLeader => Party != null && Party.InParty && Party.IsLeader;

        /// <summary>The other members for the leader's ticket; none when not leading a party.</summary>
        private IReadOnlyList<PartyTicketPlayer> PartyTicketPlayers()
        {
            if (!IsPartyLeader) return Array.Empty<PartyTicketPlayer>();
            var players = new List<PartyTicketPlayer>();
            foreach (var member in Party.Members)
                if (!member.IsLocal) players.Add(new PartyTicketPlayer(member.PlayerId, member.Ip));
            return players;
        }

        private void PublishPartyTicket(string ticketId)
        {
            if (IsPartyLeader) Party.PublishTicketAsync(ticketId).Forget(LogPartyError);
        }

        private void ClearPartyTicket()
        {
            if (IsPartyLeader && !string.IsNullOrEmpty(Party.TicketId)) Party.PublishTicketAsync("").Forget(LogPartyError);
        }

        /// <summary>After a match is found: members poll every 1.5 s, so the ticket stays a while, then goes.</summary>
        private void ClearPartyTicketLater()
        {
            if (!IsPartyLeader) return;
            var party = Party;
            ClearLaterAsync(party).Forget();
        }

        private static async UniTaskVoid ClearLaterAsync(IPartyService party)
        {
            await UniTask.Delay(TimeSpan.FromSeconds(PartyTicketKeepSeconds), DelayType.Realtime);
            if (party.InParty && party.IsLeader && !string.IsNullOrEmpty(party.TicketId))
                party.PublishTicketAsync("").Forget(LogPartyError);
        }

        private static void LogPartyError(Exception e) => Debug.LogWarning($"[Party] Ticket update failed: {e.Message}");

        /// <summary>Each frame: a member starts or stops following the leader's ticket.</summary>
        private void TickParty()
        {
            if (_model == null || _matchmaking == null) return;
            var ticket = IsPartyMember ? Party.TicketId : "";
            if (ticket == _followedTicket) return;
            // The leader cancelled (or a new search): stop waiting on the old ticket. Once the map loads it goes on.
            if (_follow != null && !_launching) _follow.Cancel();
            _followedTicket = ticket;
            if (!string.IsNullOrEmpty(ticket) && !_launching) FollowAsync(ticket).Forget();
        }

        private async UniTaskVoid FollowAsync(string ticketId)
        {
            _follow?.Dispose();
            _follow = new CancellationTokenSource();
            var token = CancellationTokenSource.CreateLinkedTokenSource(_follow.Token, destroyCancellationToken).Token;
            var progress = new Progress<MatchmakingStatus>(status => _model.SetMatchStatus(status switch
            {
                MatchmakingStatus.ServerStarting => "MATCH FOUND - SERVER STARTING",
                MatchmakingStatus.Connecting => "CONNECTING",
                _ => "PARTY SEARCHING // LEADER",
            }, true));
            try
            {
                var assignment = await _matchmaking.FollowTicketAsync(ticketId, progress, token);
                _model.SaveChoice();
                await JoinAsync(assignment.Address, assignment.Port, destroyCancellationToken, assignment.PlayerId);
            }
            catch (OperationCanceledException)
            {
                if (this != null && !_launching) _model.SetMatchStatus("", false);
            }
            catch (Exception e)
            {
                Debug.LogWarning($"Party search failed: {e}");
                _context.Notify("Party search failed", e.Message, NoticeKind.Error, 7f);
                if (this != null) _model.SetMatchStatus(e.Message.ToUpperInvariant(), false);
            }
        }
    }
}
