using System.Collections.Generic;
using Chopper.Presentation.Hangar;
using Chopper.Presentation.Social;
using Chopper.Services.Platform;
using NUnit.Framework;

namespace Chopper.Tests.EditMode
{
    /// <summary>Home social panel: the recent players list, Steam connect values, and friend order.</summary>
    public sealed class SocialTests
    {
        private sealed class MemoryPrefs : IHangarPrefs
        {
            private readonly Dictionary<string, string> _strings = new();
            public string GetString(string key, string fallback) => _strings.TryGetValue(key, out var value) ? value : fallback;
            public int GetInt(string key, int fallback) => fallback;
            public void SetString(string key, string value) => _strings[key] = value;
            public void SetInt(string key, int value) { }
            public void Save() { }
        }

        [Test]
        public void RecentPlayers_NewestFirst_NoDuplicates_Capped()
        {
            var recent = new RecentPlayers(new MemoryPrefs());
            Assert.IsTrue(recent.Add(1, "A", 100));
            Assert.IsTrue(recent.Add(2, "B", 200));
            Assert.IsTrue(recent.Add(1, "A", 300));
            Assert.AreEqual(2, recent.Players.Count);
            Assert.AreEqual(1UL, recent.Players[0].SteamId);
            Assert.AreEqual(300, recent.Players[0].LastSeen);

            for (ulong id = 10; id < 40; id++) recent.Add(id, "P" + id, 1000 + (long)id);
            Assert.AreEqual(RecentPlayers.MaxPlayers, recent.Players.Count);
            Assert.AreEqual(39UL, recent.Players[0].SteamId);
        }

        [Test]
        public void RecentPlayers_SameMinuteSameName_NoChange_IdZeroIgnored()
        {
            var recent = new RecentPlayers(new MemoryPrefs());
            recent.Add(1, "A", 100);
            recent.Add(2, "B", 100);
            Assert.IsFalse(recent.Add(1, "A", 130), "the lobby sends its cards again: no reorder, no save");
            Assert.AreEqual(2UL, recent.Players[0].SteamId);
            Assert.IsTrue(recent.Add(1, "A2", 130), "a new name is kept");
            Assert.IsFalse(recent.Add(0, "Bot", 100));
        }

        [Test]
        public void RecentPlayers_SaveAndLoad_KeepsNamesWithBars()
        {
            var prefs = new MemoryPrefs();
            var recent = new RecentPlayers(prefs);
            recent.Add(76561198000000001, "Ace|One", 1700000000);
            recent.Add(76561198000000002, "Two", 1700000100);
            recent.Save();

            var loaded = new RecentPlayers(prefs);
            Assert.AreEqual(2, loaded.Players.Count);
            Assert.AreEqual(76561198000000002UL, loaded.Players[0].SteamId);
            Assert.AreEqual("Ace|One", loaded.Players[1].Name);
            Assert.AreEqual(1700000000, loaded.Players[1].LastSeen);
        }

        [Test]
        public void RecentPlayers_BadLinesSkipped()
        {
            var list = new List<RecentPlayer>();
            RecentPlayers.Parse("x|1|A\n5|y|B\n\n7|9|C\n7|10|D", list);
            Assert.AreEqual(1, list.Count);
            Assert.AreEqual("C", list[0].Name);
        }

        [Test]
        public void Ago_Steps()
        {
            Assert.AreEqual("NOW", RecentPlayers.Ago(1000, 1050));
            Assert.AreEqual("5M AGO", RecentPlayers.Ago(0, 300));
            Assert.AreEqual("2H AGO", RecentPlayers.Ago(0, 7200));
            Assert.AreEqual("3D AGO", RecentPlayers.Ago(0, 86400 * 3));
            Assert.AreEqual("4W AGO", RecentPlayers.Ago(0, 86400 * 28));
        }

        [Test]
        public void Connect_RoundTrip_AndCommandLine()
        {
            Assert.AreEqual("", PlatformConnect.Make(PlatformJoin.None));
            var custom = new PlatformJoin(JoinKind.Custom, "abc-123");
            var party = new PlatformJoin(JoinKind.Party, "QX7K2P");
            Assert.AreEqual(custom, PlatformConnect.Parse(PlatformConnect.Make(custom)));
            Assert.AreEqual(party, PlatformConnect.Parse(PlatformConnect.Make(party)));
            Assert.AreEqual(custom, PlatformConnect.Parse("Game.exe -profile p1 +chopper_custom abc-123 -other"));
            Assert.AreEqual(party, PlatformConnect.Parse("Game.exe +chopper_party QX7K2P"));
            Assert.IsFalse(PlatformConnect.Parse("Game.exe -profile p1").IsSet);
            Assert.IsFalse(PlatformConnect.Parse(null).IsSet);
            Assert.IsFalse(new PlatformJoin(JoinKind.Party, "").IsSet, "no id: nothing to join");
        }

        [Test]
        public void Friends_JoinableFirst_ThenInGame_Online_Away_ByName()
        {
            var friends = new List<PlatformFriend>
            {
                new(1, "zed", FriendState.Away, "", PlatformJoin.None),
                new(2, "bob", FriendState.Online, "", PlatformJoin.None),
                new(3, "amy", FriendState.InGame, "In a match", PlatformJoin.None),
                new(4, "cat", FriendState.InGame, "In a custom game", new PlatformJoin(JoinKind.Custom, "g1")),
                new(5, "al", FriendState.Online, "", PlatformJoin.None),
                new(6, "bea", FriendState.InGame, "In the menus // party 1/4", new PlatformJoin(JoinKind.Party, "P1")),
            };
            SocialPanelModel.Sort(friends);
            CollectionAssert.AreEqual(new ulong[] { 6, 4, 3, 5, 2, 1 }, friends.ConvertAll(f => f.SteamId));
        }
    }
}
