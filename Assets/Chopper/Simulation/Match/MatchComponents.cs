using Unity.Collections;
using Unity.Entities;
using Unity.NetCode;

namespace Chopper.Simulation.Match
{
    public enum MatchPhase : byte
    {
        InProgress = 0,
        PostGame = 1,
        /// <summary>Before the first match of a public server: players wait and chat (<see cref="LobbyRules"/>).</summary>
        Lobby = 2,
        /// <summary>
        /// Match start: everyone stands on the ground while the rotors spin up (<see cref="StartHold"/>); no damage, bots
        /// wait, and the match clock has not started. <see cref="MatchState.TimeRemaining"/> = seconds to the take-off.
        /// </summary>
        Countdown = 3,
        /// <summary>
        /// Capture the Nuke: the nuke went off and the round is over. Everyone watches the blast; no damage, no respawns, and
        /// the match clock stands still. Then the next round's <see cref="Countdown"/>, or the results.
        /// </summary>
        RoundOver = 4,
    }

    /// <summary>Match rules (both modes). Singleton from <see cref="MatchRulesAuthoring"/>, or <see cref="Default"/>.</summary>
    public struct MatchRules : IComponentData
    {
        public float TimeLimit;
        /// <summary>Free For All: one player's kills that end the match.</summary>
        public int ScoreLimit;
        /// <summary>Team Deathmatch: one team's kills that end the match.</summary>
        public int TeamScoreLimit;
        /// <summary>Team modes: number of teams, 2 to <see cref="TeamRules.MaxTeams"/>.</summary>
        public int TeamCount;
        /// <summary>Seconds the results show before the next match starts.</summary>
        public float PostGameDuration;
        /// <summary>Seconds of <see cref="MatchPhase.Countdown"/> before the take-off; 0 = none.</summary>
        public float StartCountdown;
        /// <summary>A crash or bounds death this soon after a hit counts as the attacker's kill.</summary>
        public float KillCreditSeconds;
        /// <summary>Respawn delay in Free For All.</summary>
        public RespawnRule FreeForAllRespawn;
        /// <summary>Respawn delay in team modes.</summary>
        public RespawnRule TeamRespawn;
        /// <summary>The pre-match lobby (dedicated servers only).</summary>
        public LobbyRules Lobby;

        /// <summary>The respawn rule of <paramref name="mode"/>.</summary>
        public readonly RespawnRule Respawn(MatchMode mode) => mode == MatchMode.FreeForAll ? FreeForAllRespawn : TeamRespawn;

        public static MatchRules Default => new()
        {
            TimeLimit = 600f,
            ScoreLimit = 20,
            TeamScoreLimit = 40,
            TeamCount = 2,
            PostGameDuration = 20f,
            StartCountdown = 10f,
            KillCreditSeconds = 5f,
            FreeForAllRespawn = RespawnRule.FreeForAll,
            TeamRespawn = RespawnRule.Team,
            Lobby = LobbyRules.Default,
        };
    }

    /// <summary>Server only singleton. Clients get it through <see cref="MatchStateRpc"/>.</summary>
    public struct MatchState : IComponentData
    {
        public MatchPhase Phase;
        public float TimeRemaining;
        /// <summary>0 = no winner (draw or match still running).</summary>
        public int WinnerNetworkId;
        /// <summary>Set once at server start (<see cref="MatchModeSource"/>); kept across matches.</summary>
        public MatchMode Mode;
        /// <summary>Team modes: kills of each team ([i] = team i + 1; the length is the team count). Empty in Free For All.</summary>
        public Unity.Collections.FixedList64Bytes<int> TeamScores;
        /// <summary>Team Deathmatch winner; <see cref="TeamRules.None"/> = draw or still running.</summary>
        public byte WinnerTeam;
        /// <summary>Lobby: players a full lobby has (<see cref="LobbyClock.Size"/>).</summary>
        public byte LobbySize;
        /// <summary>A custom lobby (<see cref="CustomLobby"/>): no wait limit, the creator starts it.</summary>
        public bool Custom;
        /// <summary>Custom lobby: the creator's network id (0 = not known yet).</summary>
        public int CreatorNetworkId;
        /// <summary>Capture the Nuke: the round, from 1. 0 = a mode without rounds.</summary>
        public byte Round;
        /// <summary>The match clock while a round change stops it (<see cref="TimeRemaining"/> then counts the change).</summary>
        public float ClockLeft;

        /// <summary>A match is on, also between two rounds: its scores and stats still count.</summary>
        public readonly bool Underway => Phase == MatchPhase.InProgress || Phase == MatchPhase.RoundOver ||
                                         (Phase == MatchPhase.Countdown && Round > 1);
    }

    /// <summary>Server only, on a player entity (a connection or a server bot).</summary>
    public struct PlayerScore : IComponentData
    {
        public int Kills;
        public int Deaths;
    }

    /// <summary>Server only. Stays after the connection (or bot) is destroyed, so the server can tell clients who left.</summary>
    public struct PlayerScoreCleanup : ICleanupComponentData
    {
        public int NetworkId;
    }

    /// <summary>Server only, one entity per kill. Made by the damage system, used by <see cref="MatchScoreSystem"/>.</summary>
    public struct KillEvent : IComponentData
    {
        /// <summary>0 = no killer (crash or bounds with no recent attacker).</summary>
        public int KillerNetworkId;
        public int VictimNetworkId;
        /// <summary>The killing blow's weapon module name (empty for a crash or a hit with no weapon).</summary>
        public FixedString32Bytes Weapon;
        /// <summary>The killing blow's <see cref="Combat.DamageKind"/> as a byte (crash, bounds, bullet, ...).</summary>
        public byte Kind;
        /// <summary>
        /// A non-player made the kill (a pad turret) and no player gets it: the kill feed names it by <see cref="Weapon"/>
        /// and colours it by <see cref="NonPlayerTeam"/> (owner, 3 Dec).
        /// </summary>
        public bool ByNonPlayer;
        /// <summary>The non-player killer's team; 0 = neutral (hostile to every chopper).</summary>
        public byte NonPlayerTeam;
    }

    public struct ScoreRpc : IRpcCommand
    {
        public int NetworkId;
        public int Kills;
        public int Deaths;
        /// <summary><see cref="TeamRules"/> team of that player (0 in Free For All).</summary>
        public byte Team;
    }

    public struct PlayerLeftRpc : IRpcCommand
    {
        public int NetworkId;
    }

    public struct KillFeedRpc : IRpcCommand
    {
        public int KillerNetworkId;
        public int VictimNetworkId;
        /// <summary>As <see cref="KillEvent.Weapon"/>: the kill feed shows how the kill was made.</summary>
        public FixedString32Bytes Weapon;
        public byte Kind;
        /// <summary>As <see cref="KillEvent.ByNonPlayer"/> and <see cref="KillEvent.NonPlayerTeam"/>.</summary>
        public bool ByNonPlayer;
        public byte NonPlayerTeam;
    }

    /// <summary>Sent when the phase changes and to players who join. Clients count the time down themselves.</summary>
    public struct MatchStateRpc : IRpcCommand
    {
        /// <summary><see cref="MatchPhase"/> as a byte.</summary>
        public byte Phase;
        public float TimeRemaining;
        public int WinnerNetworkId;
        /// <summary><see cref="MatchMode"/> as a byte.</summary>
        public byte Mode;
        /// <summary>Team modes: number of teams (0 in Free For All). Scores come in <see cref="TeamScoreRpc"/>.</summary>
        public byte TeamCount;
        public byte WinnerTeam;
        /// <summary>As <see cref="MatchState.LobbySize"/>.</summary>
        public byte LobbySize;
        /// <summary>1 = custom lobby (<see cref="MatchState.Custom"/>).</summary>
        public byte Custom;
        public int CreatorNetworkId;
        /// <summary>As <see cref="MatchState.Round"/>.</summary>
        public byte Round;
    }

    /// <summary>One team's kills: sent when it changes, and all of them to a player who joins.</summary>
    public struct TeamScoreRpc : IRpcCommand
    {
        public byte Team;
        public int Score;
    }
}
