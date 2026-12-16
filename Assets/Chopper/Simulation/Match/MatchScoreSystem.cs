using Unity.Burst;
using Unity.Collections;
using Unity.Entities;
using Chopper.Simulation.Session;
using Unity.NetCode;

namespace Chopper.Simulation.Match
{
    /// <summary>
    /// Server only. Keeps each player's kills and deaths, runs the match timer, ends the match at the score or time
    /// limit, then starts the next one. Tells clients through RPCs (score, kill feed, match state).
    /// A player is any entity with a <see cref="PlayerId"/>: a connection or a server bot.
    /// Team Deathmatch (<see cref="MatchState.Mode"/>): a new player joins the smaller team (<see cref="Team"/> on the
    /// player entity; the respawn copies it to the chopper), kills of enemies count for the killer's team, and the
    /// team limit or the time-out ends the match (<see cref="TeamRules"/>).
    /// </summary>
    [BurstCompile]
    [WorldSystemFilter(WorldSystemFilterFlags.ServerSimulation)]
    [UpdateInGroup(typeof(SimulationSystemGroup))]
    public partial struct MatchScoreSystem : ISystem
    {
        /// <summary>Seconds between two resends of the match state to everyone.</summary>
        private const double HeartbeatSeconds = 2.0;
        private double _nextHeartbeat;

        // Not Burst: the mode comes from the command line or the environment (managed).
        public void OnCreate(ref SystemState state)
        {
            var rules = MatchRules.Default;
            var mode = MatchModeSource.Read();
            // The lobby is for public (dedicated) servers only; training and editor servers start at once.
            // `-lobby 0` on the command line turns it off.
            var lobby = UnityEngine.Application.isBatchMode && ServerArgs.Float("-lobby", 1f) > 0f;
            state.EntityManager.CreateSingleton(new MatchState
            {
                Phase = lobby ? MatchPhase.Lobby : MatchPhase.InProgress,
                TimeRemaining = lobby ? rules.Lobby.WaitSeconds : rules.TimeLimit,
                Mode = mode,
                Round = FirstRound(mode),
            });
            if (mode != MatchMode.FreeForAll) UnityEngine.Debug.Log($"[Match] Mode: {mode}.");
            if (lobby) UnityEngine.Debug.Log("[Match] Lobby open: the match starts when it is full or its wait time ends.");
        }

        [BurstCompile]
        public void OnUpdate(ref SystemState state)
        {
            var rules = SystemAPI.TryGetSingleton<MatchRules>(out var baked) ? baked : MatchRules.Default;
            var matchEntity = SystemAPI.GetSingletonEntity<MatchState>();
            var match = SystemAPI.GetComponent<MatchState>(matchEntity);
            var previousPhase = match.Phase;
            ApplyCustomLobby(ref state, ref match, rules);
            // Team modes: one score per team (a baked rules singleton can arrive after OnCreate).
            var teamCount = TeamRules.IsTeamMode(match.Mode) ? TeamRules.ClampTeamCount(rules.TeamCount) : 0;
            if (match.TeamScores.Length != teamCount) match.TeamScores = TeamRules.Zeros(teamCount);

            AddJoinedPlayers(ref state, match);
            RemoveLeftPlayers(ref state);

            var ecb = new EntityCommandBuffer(Allocator.Temp);
            var connections = new NativeHashMap<int, Entity>(16, Allocator.Temp);
            foreach (var (networkId, connection) in SystemAPI.Query<RefRO<PlayerId>>().WithAll<PlayerScore>().WithEntityAccess())
                connections[networkId.ValueRO.Value] = connection;

            foreach (var (kill, killEntity) in SystemAPI.Query<RefRO<KillEvent>>().WithEntityAccess())
            {
                ecb.DestroyEntity(killEntity);
                if (match.Phase != MatchPhase.InProgress) continue;

                var killer = kill.ValueRO.KillerNetworkId;
                var victim = kill.ValueRO.VictimNetworkId;
                Broadcast(ecb, new KillFeedRpc
                {
                    KillerNetworkId = killer, VictimNetworkId = victim, Weapon = kill.ValueRO.Weapon, Kind = kill.ValueRO.Kind,
                    ByNonPlayer = kill.ValueRO.ByNonPlayer, NonPlayerTeam = kill.ValueRO.NonPlayerTeam,
                });

                if (connections.TryGetValue(victim, out var victimConnection))
                    ChangeScore(ref state, ecb, victimConnection, victim, kills: 0, deaths: 1);

                if (killer == 0 || killer == victim || !connections.TryGetValue(killer, out var killerConnection))
                    continue;

                var killerTeam = TeamOf(ref state, killerConnection);
                var victimTeam = victimConnection != Entity.Null ? TeamOf(ref state, victimConnection) : TeamRules.None;
                // A kill of a team mate (a crash credited to a team mate) gives nothing.
                if (TeamRules.AreAllies(killerTeam, victimTeam)) continue;

                var killerScore = ChangeScore(ref state, ecb, killerConnection, killer, kills: 1, deaths: 0);
                if (TeamRules.ScoresForTeam(match.Mode, killerTeam, victimTeam))
                {
                    if (killerTeam > match.TeamScores.Length) continue;
                    var teamScore = ++match.TeamScores[killerTeam - 1];
                    Broadcast(ecb, new TeamScoreRpc { Team = killerTeam, Score = teamScore });
                    if (rules.TeamScoreLimit > 0 && teamScore >= rules.TeamScoreLimit)
                        EndMatch(ref match, rules, 0, killerTeam);
                }
                else if (!TeamRules.IsTeamMode(match.Mode) && killerScore.Kills >= rules.ScoreLimit)
                {
                    EndMatch(ref match, rules, killer, TeamRules.None);
                }
            }

            // Capture the Nuke: a round won is a team point; first to NukeRounds.RoundsToWin wins the match.
            foreach (var (won, wonEntity) in SystemAPI.Query<RefRO<NukeRoundWon>>().WithEntityAccess())
            {
                ecb.DestroyEntity(wonEntity);
                var team = won.ValueRO.Team;
                if (match.Phase != MatchPhase.InProgress || team == TeamRules.None || team > match.TeamScores.Length) continue;
                var rounds = ++match.TeamScores[team - 1];
                Broadcast(ecb, new TeamScoreRpc { Team = team, Score = rounds });
                // The blast first; then the next round or the results (below).
                match.Phase = MatchPhase.RoundOver;
                match.WinnerTeam = team;
                match.ClockLeft = match.TimeRemaining;
                match.TimeRemaining = NukeRounds.OverSeconds;
                break;
            }

            if (match.Phase == MatchPhase.Lobby)
            {
                // Lobby: wait for a full lobby (then the short countdown) or the end of the wait time.
                var humans = SystemAPI.QueryBuilder().WithAll<PlayerId, NetworkId>().Build().CalculateEntityCount();
                var size = LobbyClock.Size(match.Mode, teamCount, rules.Lobby);
                match.LobbySize = (byte)System.Math.Min(size, 255);
                if (match.Custom)
                {
                    // Custom: no wait limit; the creator's Start (LobbyStartSystem) begins the countdown.
                    var started = SystemAPI.GetSingleton<CustomLobby>().Started;
                    match.TimeRemaining = LobbyClock.StepCustom(match.TimeRemaining, started, rules.Lobby, SystemAPI.Time.DeltaTime);
                }
                else match.TimeRemaining = rules.Lobby.Enabled
                    ? LobbyClock.Step(match.TimeRemaining, humans, size, rules.Lobby, SystemAPI.Time.DeltaTime)
                    : 0f;
                if (match.TimeRemaining <= 0f) StartMatch(ref state, ref match, rules, teamCount, ecb);
            }
            else
            {
                match.TimeRemaining -= SystemAPI.Time.DeltaTime;
                if (match.TimeRemaining <= 0f)
                {
                    if (match.Phase == MatchPhase.InProgress)
                    {
                        if (TeamRules.IsTeamMode(match.Mode)) EndMatch(ref match, rules, 0, TeamRules.Leader(match.TeamScores));
                        else EndMatch(ref match, rules, TopScorer(ref state), TeamRules.None);
                    }
                    else if (match.Phase == MatchPhase.Countdown)
                    {
                        // Take-off: the match clock starts now, or goes on in a later round.
                        match.Phase = MatchPhase.InProgress;
                        match.TimeRemaining = match.Round > 1 ? match.ClockLeft : rules.TimeLimit;
                    }
                    else if (match.Phase == MatchPhase.RoundOver)
                    {
                        var winner = NukeRounds.Winner(match.TeamScores);
                        if (winner != TeamRules.None) EndMatch(ref match, rules, 0, winner);
                        else
                        {
                            // The next round starts as a match does: everyone on the ground at their base, then take-off.
                            match.Round++;
                            match.WinnerTeam = TeamRules.None;
                            match.Phase = rules.StartCountdown > 0f ? MatchPhase.Countdown : MatchPhase.InProgress;
                            match.TimeRemaining = rules.StartCountdown > 0f ? rules.StartCountdown : match.ClockLeft;
                            ecb.AddComponent(ecb.CreateEntity(), new RoundStart());
                            UnityEngine.Debug.Log($"[Match] Round {match.Round}.");
                        }
                    }
                    else
                    {
                        StartMatch(ref state, ref match, rules, teamCount, ecb);
                        // The choppers of the last match go back to a start place.
                        ecb.AddComponent(ecb.CreateEntity(), new RoundStart());
                    }
                }
            }

            // On a phase change, and as a heartbeat: a client that was still loading its map when it joined missed the
            // state sent then (seen 18 Nov 2026: a TDM match showed FREE FOR ALL on the HUD). Small RPC, every 2 s.
            var now = SystemAPI.Time.ElapsedTime;
            // Only with someone to send to: Netcode warns when it broadcasts with no connection (server start).
            var anyone = !SystemAPI.QueryBuilder().WithAll<NetworkStreamConnection>().Build().IsEmpty;
            if (anyone && (match.Phase != previousPhase || now >= _nextHeartbeat))
            {
                _nextHeartbeat = now + HeartbeatSeconds;
                Broadcast(ecb, ToRpc(match));
            }

            SystemAPI.SetComponent(matchEntity, match);
            ecb.Playback(state.EntityManager);
        }

        /// <summary>New players get a score entry, the current scoreboard and the match state.</summary>
        private void AddJoinedPlayers(ref SystemState state, in MatchState match)
        {
            var ecb = new EntityCommandBuffer(Allocator.Temp);
            var members = TeamRules.Zeros(match.TeamScores.Length);
            foreach (var team in SystemAPI.Query<RefRO<Team>>().WithAll<PlayerId, PlayerScore>())
            {
                var value = team.ValueRO.Value;
                if (value != TeamRules.None && value <= members.Length) members[value - 1]++;
            }
            foreach (var (networkId, connection) in SystemAPI.Query<RefRO<PlayerId>>().WithNone<PlayerScore>().WithEntityAccess())
            {
                var id = networkId.ValueRO.Value;
                // A bot the creator put on a team (custom lobby) goes there; anyone else to the smallest team.
                var joined = SystemAPI.HasComponent<TeamWish>(connection) && TeamRules.IsTeamMode(match.Mode)
                    ? SystemAPI.GetComponent<TeamWish>(connection).Value
                    : TeamRules.JoinTeam(match.Mode, members);
                if (joined > members.Length) joined = TeamRules.JoinTeam(match.Mode, members);
                if (joined != TeamRules.None) members[joined - 1]++;
                ecb.AddComponent<PlayerScore>(connection);
                ecb.AddComponent(connection, new PlayerScoreCleanup { NetworkId = id });
                ecb.AddComponent(connection, new Team { Value = joined });
                Broadcast(ecb, new ScoreRpc { NetworkId = id, Team = joined });
                // A server bot has no connection to send the scoreboard to.
                if (!SystemAPI.HasComponent<NetworkId>(connection)) continue;
                SendScoreboard(ref state, ecb, connection, match);
            }
            foreach (var (_, connection) in SystemAPI.Query<RefRO<Session.Observer>>().WithNone<Session.ObserverGreeted>().WithEntityAccess())
            {
                ecb.AddComponent<Session.ObserverGreeted>(connection);
                SendScoreboard(ref state, ecb, connection, match);
            }
            ecb.Playback(state.EntityManager);
        }

        /// <summary>Everything a new connection missed: each player's score, the match state, the team scores.</summary>
        private void SendScoreboard(ref SystemState state, EntityCommandBuffer ecb, Entity connection, in MatchState match)
        {
            foreach (var (score, id, player) in SystemAPI.Query<RefRO<PlayerScore>, RefRO<PlayerId>>().WithEntityAccess())
            {
                Send(ecb, connection, new ScoreRpc
                {
                    NetworkId = id.ValueRO.Value,
                    Kills = score.ValueRO.Kills,
                    Deaths = score.ValueRO.Deaths,
                    Team = TeamOf(ref state, player),
                });
            }
            Send(ecb, connection, ToRpc(match));
            for (var team = 0; team < match.TeamScores.Length; team++)
                Send(ecb, connection, new TeamScoreRpc { Team = (byte)(team + 1), Score = match.TeamScores[team] });
        }

        private void RemoveLeftPlayers(ref SystemState state)
        {
            var ecb = new EntityCommandBuffer(Allocator.Temp);
            foreach (var (cleanup, entity) in SystemAPI.Query<RefRO<PlayerScoreCleanup>>().WithNone<PlayerId>().WithEntityAccess())
            {
                Broadcast(ecb, new PlayerLeftRpc { NetworkId = cleanup.ValueRO.NetworkId });
                ecb.RemoveComponent<PlayerScoreCleanup>(entity);
            }
            ecb.Playback(state.EntityManager);
        }

        private PlayerScore ChangeScore(ref SystemState state, EntityCommandBuffer ecb, Entity connection, int networkId, int kills, int deaths)
        {
            var score = SystemAPI.GetComponent<PlayerScore>(connection);
            score.Kills += kills;
            score.Deaths += deaths;
            SystemAPI.SetComponent(connection, score);
            Broadcast(ecb, new ScoreRpc { NetworkId = networkId, Kills = score.Kills, Deaths = score.Deaths, Team = TeamOf(ref state, connection) });
            return score;
        }

        private byte TeamOf(ref SystemState state, Entity player) =>
            SystemAPI.HasComponent<Team>(player) ? SystemAPI.GetComponent<Team>(player).Value : TeamRules.None;

        /// <summary>Most kills wins; a tie at the top is a draw (0).</summary>
        private int TopScorer(ref SystemState state)
        {
            var best = 0;
            var bestKills = 0;
            var tie = false;
            foreach (var (score, networkId) in SystemAPI.Query<RefRO<PlayerScore>, RefRO<PlayerId>>())
            {
                var kills = score.ValueRO.Kills;
                if (kills > bestKills)
                {
                    best = networkId.ValueRO.Value;
                    bestKills = kills;
                    tie = false;
                }
                else if (kills == bestKills && kills > 0)
                {
                    tie = true;
                }
            }
            return tie ? 0 : best;
        }

        /// <summary>Keeps the mode and the team scores (the results show them); the next match clears them.</summary>
        /// <summary>A new match: scores to zero (sent to everyone), then the start countdown (or play at once without one).</summary>
        private void StartMatch(ref SystemState state, ref MatchState match, in MatchRules rules, int teamCount, EntityCommandBuffer ecb)
        {
            match = new MatchState
            {
                Phase = rules.StartCountdown > 0f ? MatchPhase.Countdown : MatchPhase.InProgress,
                TimeRemaining = rules.StartCountdown > 0f ? rules.StartCountdown : rules.TimeLimit,
                Mode = match.Mode,
                TeamScores = TeamRules.Zeros(teamCount),
                // Stays a custom game after START: else the automatic bot fill changes the bots the creator chose.
                Custom = match.Custom,
                CreatorNetworkId = match.CreatorNetworkId,
                Round = FirstRound(match.Mode),
            };
            for (var team = 1; team <= teamCount; team++)
                Broadcast(ecb, new TeamScoreRpc { Team = (byte)team, Score = 0 });
            foreach (var (score, networkId, player) in SystemAPI.Query<RefRW<PlayerScore>, RefRO<PlayerId>>().WithEntityAccess())
            {
                score.ValueRW = default;
                Broadcast(ecb, new ScoreRpc { NetworkId = networkId.ValueRO.Value, Team = TeamOf(ref state, player) });
            }
        }

        private static byte FirstRound(MatchMode mode) => (byte)(mode == MatchMode.CaptureTheNuke ? 1 : 0);

        private static void EndMatch(ref MatchState match, in MatchRules rules, int winner, byte winnerTeam)
        {
            match.Phase = MatchPhase.PostGame;
            match.TimeRemaining = rules.PostGameDuration;
            match.WinnerNetworkId = winner;
            match.WinnerTeam = winnerTeam;
        }

        private static MatchStateRpc ToRpc(in MatchState match) => new()
        {
            Phase = (byte)match.Phase,
            TimeRemaining = match.TimeRemaining,
            WinnerNetworkId = match.WinnerNetworkId,
            Mode = (byte)match.Mode,
            TeamCount = (byte)match.TeamScores.Length,
            WinnerTeam = match.WinnerTeam,
            LobbySize = match.LobbySize,
            Custom = (byte)(match.Custom ? 1 : 0),
            CreatorNetworkId = match.CreatorNetworkId,
            Round = match.Round,
        };

        /// <summary>
        /// A custom lobby (a player hosts with Relay, <see cref="CustomLobby"/> made by the host after the world): once,
        /// its mode and the lobby phase; then the creator is the first player who joins (the host's own client).
        /// </summary>
        private void ApplyCustomLobby(ref SystemState state, ref MatchState match, in MatchRules rules)
        {
            if (!SystemAPI.TryGetSingletonRW<CustomLobby>(out var custom)) return;
            if (!custom.ValueRO.Applied)
            {
                custom.ValueRW.Applied = true;
                match.Mode = custom.ValueRO.Mode;
                match.Custom = true;
                match.Phase = MatchPhase.Lobby;
                match.TimeRemaining = rules.Lobby.WaitSeconds;
            }
            if (custom.ValueRO.CreatorNetworkId == 0)
            {
                var first = 0;
                foreach (var id in SystemAPI.Query<RefRO<NetworkId>>().WithAll<PlayerId>())
                    if (first == 0 || id.ValueRO.Value < first) first = id.ValueRO.Value;
                custom.ValueRW.CreatorNetworkId = first;
            }
            match.CreatorNetworkId = custom.ValueRO.CreatorNetworkId;
        }

        private static void Broadcast<T>(EntityCommandBuffer ecb, T rpc) where T : unmanaged, IRpcCommand
            => Send(ecb, Entity.Null, rpc);

        /// <summary><paramref name="connection"/> = <see cref="Entity.Null"/> sends to every connection.</summary>
        private static void Send<T>(EntityCommandBuffer ecb, Entity connection, T rpc) where T : unmanaged, IRpcCommand
        {
            var entity = ecb.CreateEntity();
            ecb.AddComponent(entity, rpc);
            ecb.AddComponent(entity, new SendRpcCommandRequest { TargetConnection = connection });
        }
    }
}
