using System;
using System.Collections.Generic;

namespace Chopper.Presentation.Profile
{
    /// <summary>
    /// The player's lifetime record: XP, totals over all matches, how often each award was won, achievements, and the
    /// last few matches. Plain serializable data (JsonUtility), so the same shape can live in PlayerPrefs now and in
    /// Cloud Save later (plan section 6: the game server posts match results to Cloud Code, which writes this record;
    /// clients only read it). Field names are the save format: rename only with a <see cref="Version"/> step.
    /// </summary>
    [Serializable]
    public sealed class PlayerProfile
    {
        public const int CurrentVersion = 2;
        /// <summary>Recent matches kept, newest first.</summary>
        public const int RecentLimit = 10;

        public int version = CurrentVersion;
        /// <summary>Account XP: all match XP.</summary>
        public int totalXp;
        /// <summary>Version 2. Mastery XP per chassis class (key = <c>ChassisClass</c> value). Levels are worked out, not saved.</summary>
        public List<TrackXp> chassisXp = new();
        /// <summary>Version 2. Mastery XP per pilot (key = pilot id).</summary>
        public List<TrackXp> pilotXp = new();
        /// <summary>Per pilot: matches, wins, kills, deaths, time (the profile's PILOTS section; owner, 5 Dec).</summary>
        public List<PilotRecord> pilotStats = new();

        public int matches;
        public int wins;
        public int draws;

        public int kills;
        public int deaths;
        public int shots;
        public int hits;
        public int bestStreak;
        public int firstBloods;
        public int crashes;
        public int boundsDeaths;
        public int rams;
        public int missileHits;
        public int missilesDodged;
        public int flares;
        public int repairs;
        public int abilities;
        public float damageDealt;
        public float damageTaken;
        public float repaired;
        public float longestKill;

        public List<AwardCount> awards = new();
        public List<AchievementUnlock> achievements = new();
        public List<MatchRecord> recent = new();

        public float Accuracy => shots > 0 ? Math.Min(1f, (float)hits / shots) : 0f;
        /// <summary>Kills per death; with no deaths, the kills.</summary>
        public float KillDeathRatio => deaths > 0 ? (float)kills / deaths : kills;
        public float WinRate => matches > 0 ? (float)wins / matches : 0f;

        public int ChassisXpOf(int chassisClass) => XpOf(chassisXp, chassisClass);
        public int PilotXpOf(int pilotId) => XpOf(pilotXp, pilotId);

        /// <summary>The pilot's record; an empty one when never flown.</summary>
        public PilotRecord PilotStatsOf(int pilotId)
        {
            if (pilotStats != null)
                foreach (var record in pilotStats)
                    if (record.key == pilotId) return record;
            return new PilotRecord { key = pilotId };
        }

        private static int XpOf(List<TrackXp> list, int key)
        {
            if (list == null) return 0;
            foreach (var entry in list)
                if (entry.key == key) return entry.xp;
            return 0;
        }

        public int AwardCountOf(string title)
        {
            foreach (var award in awards)
                if (award.title == title) return award.count;
            return 0;
        }

        public bool HasAchievement(string id)
        {
            foreach (var unlock in achievements)
                if (unlock.id == id) return true;
            return false;
        }
    }

    /// <summary>XP on one mastery track entry (one chassis class, or one pilot).</summary>
    [Serializable]
    public struct TrackXp
    {
        public int key;
        public int xp;
    }

    /// <summary>
    /// One pilot's record. The match (and its win, kills, deaths) counts for the pilot flown longest in it; the time
    /// counts for every pilot flown.
    /// </summary>
    [Serializable]
    public struct PilotRecord
    {
        public int key;
        public int matches;
        public int wins;
        public int kills;
        public int deaths;
        public float seconds;
    }

    [Serializable]
    public struct AwardCount
    {
        public string title;
        public int count;
    }

    [Serializable]
    public struct AchievementUnlock
    {
        public string id;
        /// <summary>UTC, seconds since 1970.</summary>
        public long unixTime;
    }

    /// <summary>One finished match, for the recent list.</summary>
    [Serializable]
    public sealed class MatchRecord
    {
        public long unixTime;
        public bool won;
        public bool draw;
        /// <summary>1 = first.</summary>
        public int place;
        public int players;
        public int kills;
        public int deaths;
        public int score;
        public int xp;
        /// <summary>Pilot call sign flown ("" without one).</summary>
        public string pilot = "";
        public List<string> awards = new();
    }
}
