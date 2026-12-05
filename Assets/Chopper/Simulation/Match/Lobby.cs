using System;
using Unity.Collections;
using Unity.Mathematics;
using Unity.NetCode;
using UnityEngine;

namespace Chopper.Simulation.Match
{
    /// <summary>
    /// The pre-match lobby of a public (matchmade) server (Docs/LobbyDesign.md, owner 5 Dec): players wait, chat and change
    /// their loadout until the lobby is full (then a short countdown) or the wait time ends; bots then fill the empty
    /// slots and the match starts. Part of <see cref="MatchRules"/>.
    /// </summary>
    [Serializable]
    public struct LobbyRules
    {
        [Tooltip("Seconds the lobby waits from the first player. 0 = no lobby (the match starts at once).")]
        public float WaitSeconds;
        [Tooltip("Seconds of countdown once the lobby is full.")]
        public float FullCountdownSeconds;
        [Tooltip("Free For All: players the lobby waits for.")]
        public int PlayersFreeForAll;
        [Tooltip("Team modes: players on each team the lobby waits for.")]
        public int PlayersPerTeam;
        [Tooltip("Seconds before the start when loadout changes stop.")]
        public float LoadoutLockSeconds;

        public static LobbyRules Default => new()
        {
            WaitSeconds = 120f,
            FullCountdownSeconds = 10f,
            PlayersFreeForAll = 8,
            PlayersPerTeam = 4,
            LoadoutLockSeconds = 3f,
        };

        public readonly bool Enabled => WaitSeconds > 0f;
    }

    /// <summary>The lobby clock: pure rules, shared by the server and the tests.</summary>
    public static class LobbyClock
    {
        /// <summary>Players a full lobby has: <see cref="LobbyRules.PlayersPerTeam"/> per team, or the Free For All count.</summary>
        public static int Size(MatchMode mode, int teamCount, in LobbyRules rules) =>
            TeamRules.IsTeamMode(mode) ? math.max(1, rules.PlayersPerTeam) * math.max(1, teamCount) : math.max(1, rules.PlayersFreeForAll);

        /// <summary>
        /// The seconds left after this step. An empty lobby holds the full wait (it counts from the first player); a full
        /// lobby cuts to the short countdown. At 0 or below the match starts.
        /// </summary>
        public static float Step(float remaining, int humans, int size, in LobbyRules rules, float deltaTime)
        {
            if (humans <= 0) return rules.WaitSeconds;
            if (humans >= size) remaining = math.min(remaining, rules.FullCountdownSeconds);
            return remaining - deltaTime;
        }

        /// <summary>
        /// Custom lobby: the time is held at the full wait until the creator presses Start, then cuts to the short
        /// countdown and runs down.
        /// </summary>
        public static float StepCustom(float remaining, bool started, in LobbyRules rules, float deltaTime)
        {
            if (!started) return math.max(rules.WaitSeconds, rules.FullCountdownSeconds + 1f);
            return math.min(remaining, rules.FullCountdownSeconds) - deltaTime;
        }

        /// <summary>Loadout changes are still taken (not in the last <see cref="LobbyRules.LoadoutLockSeconds"/>).</summary>
        public static bool LoadoutOpen(float remaining, in LobbyRules rules) => remaining > rules.LoadoutLockSeconds;
    }

    /// <summary>Lobby chat rules: length and rate limits the server applies (clients never send to each other).</summary>
    public static class LobbyChat
    {
        /// <summary>Most characters in one message.</summary>
        public const int MaxLength = 120;
        /// <summary>Least seconds between two messages of one player.</summary>
        public const double MinInterval = 1.0;

        /// <summary>The message as sent on: trimmed, control characters out, cut to <see cref="MaxLength"/>; empty = drop.</summary>
        public static FixedString128Bytes Clean(in FixedString128Bytes text)
        {
            var source = text.ToString();
            var builder = new System.Text.StringBuilder(source.Length);
            foreach (var c in source)
                if (!char.IsControl(c)) builder.Append(c);
            var clean = builder.ToString().Trim();
            if (clean.Length > MaxLength) clean = clean.Substring(0, MaxLength);
            var result = new FixedString128Bytes();
            // Multi-byte characters can still pass 128 bytes: the copy cuts at a whole character.
            result.CopyFromTruncated(clean);
            return result;
        }
    }

    /// <summary>Client → server: one chat line in the lobby.</summary>
    public struct LobbyChatSendRpc : IRpcCommand
    {
        public FixedString128Bytes Text;
    }

    /// <summary>Server → all: one chat line, after the server's checks.</summary>
    public struct LobbyChatRpc : IRpcCommand
    {
        public int NetworkId;
        public FixedString128Bytes Text;
    }

    /// <summary>Server only, on a player connection: when it last sent a chat line.</summary>
    public struct LobbyChatTime : Unity.Entities.IComponentData
    {
        public double Last;
    }
}
