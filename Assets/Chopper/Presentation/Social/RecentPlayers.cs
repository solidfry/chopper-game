using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;
using Chopper.Presentation.Hangar;

namespace Chopper.Presentation.Social
{
    /// <summary>A player met in a lobby: Steam id, the name they had, and when (Unix seconds).</summary>
    public readonly struct RecentPlayer
    {
        public readonly ulong SteamId;
        public readonly string Name;
        public readonly long LastSeen;

        public RecentPlayer(ulong steamId, string name, long lastSeen)
        {
            SteamId = steamId;
            Name = name ?? "";
            LastSeen = lastSeen;
        }
    }

    /// <summary>
    /// People this player played with (Home social panel, owner 5 Dec): every person on Steam met in a match lobby, most
    /// recent first, at most <see cref="MaxPlayers"/>. Saved on this PC (prefs), one line per player.
    /// </summary>
    public sealed class RecentPlayers
    {
        public const int MaxPlayers = 20;
        public const string PrefsKey = "chopper.social.recent";

        private readonly IHangarPrefs _prefs;
        private readonly List<RecentPlayer> _players = new();

        public RecentPlayers(IHangarPrefs prefs)
        {
            _prefs = prefs;
            Parse(_prefs?.GetString(PrefsKey, "") ?? "", _players);
        }

        public IReadOnlyList<RecentPlayer> Players => _players;

        /// <summary>Puts a player first (or adds them). Bots and players off Steam (id 0) are not kept. True on a change.</summary>
        public bool Add(ulong steamId, string name, long now)
        {
            if (steamId == 0) return false;
            var at = _players.FindIndex(p => p.SteamId == steamId);
            // Seen this minute under the same name: no change (the lobby sends its cards again on every join and name).
            if (at >= 0 && _players[at].Name == (name ?? "") && now - _players[at].LastSeen < 60) return false;
            if (at >= 0) _players.RemoveAt(at);
            _players.Insert(0, new RecentPlayer(steamId, name, now));
            if (_players.Count > MaxPlayers) _players.RemoveRange(MaxPlayers, _players.Count - MaxPlayers);
            return true;
        }

        public void Save()
        {
            if (_prefs == null) return;
            _prefs.SetString(PrefsKey, Format(_players));
            _prefs.Save();
        }

        /// <summary>"id|time|name" lines (the name last: it may hold any character but a line break).</summary>
        public static string Format(IReadOnlyList<RecentPlayer> players)
        {
            var text = new StringBuilder();
            foreach (var p in players)
            {
                if (text.Length > 0) text.Append('\n');
                text.Append(p.SteamId.ToString(CultureInfo.InvariantCulture)).Append('|')
                    .Append(p.LastSeen.ToString(CultureInfo.InvariantCulture)).Append('|')
                    .Append(p.Name.Replace('\n', ' ').Replace('\r', ' '));
            }
            return text.ToString();
        }

        public static void Parse(string text, List<RecentPlayer> into)
        {
            into.Clear();
            if (string.IsNullOrEmpty(text)) return;
            foreach (var line in text.Split('\n'))
            {
                var first = line.IndexOf('|');
                var second = first < 0 ? -1 : line.IndexOf('|', first + 1);
                if (second < 0) continue;
                if (!ulong.TryParse(line.Substring(0, first), NumberStyles.None, CultureInfo.InvariantCulture, out var id) || id == 0) continue;
                if (!long.TryParse(line.Substring(first + 1, second - first - 1), NumberStyles.Integer, CultureInfo.InvariantCulture, out var seen)) continue;
                if (into.Exists(p => p.SteamId == id)) continue;
                into.Add(new RecentPlayer(id, line.Substring(second + 1), seen));
                if (into.Count >= MaxPlayers) break;
            }
        }

        /// <summary>"NOW", "12M AGO", "3H AGO", "2D AGO", "5W AGO".</summary>
        public static string Ago(long then, long now)
        {
            var seconds = Math.Max(0, now - then);
            if (seconds < 120) return "NOW";
            if (seconds < 3600) return (seconds / 60) + "M AGO";
            if (seconds < 86400) return (seconds / 3600) + "H AGO";
            if (seconds < 86400 * 14) return (seconds / 86400) + "D AGO";
            return (seconds / (86400 * 7)) + "W AGO";
        }
    }
}
