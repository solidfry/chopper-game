using System;
using Chopper.Presentation.Bridge;
using Chopper.Presentation.Events;

namespace Chopper.Presentation.Feedback
{
    /// <summary>Fills the <see cref="Hud.MatchHudModel"/> and the results (<see cref="Results.MatchResultsModel"/>) from match messages and plays the match end sound.</summary>
    public sealed class MatchFeedback : IDisposable
    {
        private readonly PresentationContext _context;
        private readonly IDisposable[] _subscriptions;

        public MatchFeedback(PresentationContext context)
        {
            _context = context;
            var events = context.Events;
            _subscriptions = new[]
            {
                events.Subscribe<LocalPlayerIdentified>(m =>
                {
                    context.Match.SetLocalPlayer(m.NetworkId);
                    context.Lobby.SetLocalPlayer(m.NetworkId);
                }),
                events.Subscribe<ScoreChanged>(m =>
                {
                    context.Match.ApplyScore(m.NetworkId, m.Kills, m.Deaths, m.Team);
                    context.Lobby.ApplyPlayer(m.NetworkId, m.Team);
                }),
                events.Subscribe<TeamScoreChanged>(m => context.Match.SetTeamScore(m.Team, m.Score)),
                events.Subscribe<PlayerLeft>(m =>
                {
                    context.Match.RemovePlayer(m.NetworkId);
                    context.Lobby.RemovePlayer(m.NetworkId);
                }),
                events.Subscribe<LobbyChatReceived>(m => context.Lobby.AddLine(m.NetworkId, m.Text)),
                events.Subscribe<PlayerCardReceived>(m =>
                {
                    // A display name (Steam or set) names the player everywhere: feed, scoreboard, lobby.
                    if (!string.IsNullOrEmpty(m.Name)) context.Match.SetPlayerName(m.NetworkId, m.Name);
                    context.Lobby.ApplyCard(m.NetworkId, new Lobby.PlayerCardInfo(m.SteamId, m.PilotId, m.ChassisId, m.AccountXp));
                }),
                events.Subscribe<PlayerKilled>(m => context.Match.AddKill(m.KillerNetworkId, m.VictimNetworkId, m.Weapon, m.Kind, m.ByNonPlayer, m.NonPlayerTeam)),
                events.Subscribe<RespawnCountdown>(m => context.Match.SetRespawnCountdown(m.Seconds)),
                events.Subscribe<MatchStateChanged>(OnMatchState),
                events.Subscribe<MatchStatsReceived>(m => context.Results.ApplyStats(m.NetworkId, m.Stats)),
                events.Subscribe<XpAwarded>(OnXp),
            };
        }

        public void Dispose()
        {
            foreach (var subscription in _subscriptions) subscription.Dispose();
        }

        private void OnXp(XpAwarded xp)
        {
            _context.Match.AddXp(xp.Reason, xp.Amount, xp.OtherNetworkId, xp.DamageXp);
            // Kills already ring the kill confirm; the XP chime sits on top of it, and alone for the support awards.
            var sounds = _context.Sounds;
            if (sounds != null) _context.Audio.Play(sounds.ResultsXp);
        }

        private void OnMatchState(MatchStateChanged state)
        {
            var wasOver = _context.Match.MatchOver;
            _context.Match.SetMatch(state.Phase, state.TimeRemaining, state.WinnerNetworkId, state.Mode, state.TeamCount, state.WinnerTeam,
                state.Round);
            _context.Results.SetMatch(state.Phase, state.WinnerNetworkId);
            _context.Lobby.SetMatch(state.Phase, state.TimeRemaining, state.Mode, state.TeamCount, state.LobbySize, state.Custom,
                state.CreatorNetworkId);

            var sounds = _context.Sounds;
            if (!wasOver && _context.Match.MatchOver && sounds != null)
                _context.Audio.Play(sounds.MatchEnd);
        }
    }
}
