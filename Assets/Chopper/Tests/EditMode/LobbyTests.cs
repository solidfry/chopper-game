using Chopper.Simulation.Match;
using NUnit.Framework;
using Unity.Collections;

namespace Chopper.Tests
{
    public class LobbyTests
    {
        private static readonly LobbyRules Rules = LobbyRules.Default;

        [Test]
        public void Size_FreeForAllWaitsForEight_TeamModesFourPerTeam()
        {
            Assert.AreEqual(8, LobbyClock.Size(MatchMode.FreeForAll, 0, Rules));
            Assert.AreEqual(8, LobbyClock.Size(MatchMode.TeamDeathmatch, 2, Rules));
            Assert.AreEqual(12, LobbyClock.Size(MatchMode.TeamDeathmatch, 3, Rules));
        }

        [Test]
        public void EmptyLobby_HoldsTheFullWait()
        {
            Assert.AreEqual(Rules.WaitSeconds, LobbyClock.Step(37f, 0, 8, Rules, 0.5f));
        }

        [Test]
        public void SomePlayers_CountDownFromTheWait()
        {
            Assert.AreEqual(119.5f, LobbyClock.Step(120f, 3, 8, Rules, 0.5f), 1e-4f);
        }

        [Test]
        public void FullLobby_CutsToTheShortCountdown_ButNeverAddsTime()
        {
            Assert.AreEqual(9.5f, LobbyClock.Step(80f, 8, 8, Rules, 0.5f), 1e-4f);
            Assert.AreEqual(4.5f, LobbyClock.Step(5f, 8, 8, Rules, 0.5f), 1e-4f);
        }

        [Test]
        public void Loadout_LocksInTheLastSeconds()
        {
            Assert.IsTrue(LobbyClock.LoadoutOpen(10f, Rules));
            Assert.IsFalse(LobbyClock.LoadoutOpen(2.9f, Rules));
        }

        [Test]
        public void Chat_TrimsAndDropsControlCharacters()
        {
            Assert.AreEqual("hi there", LobbyChat.Clean(new FixedString128Bytes("  hi\n there\t ")).ToString());
            Assert.IsTrue(LobbyChat.Clean(new FixedString128Bytes(" \n\t ")).IsEmpty);
        }

        [Test]
        public void Chat_CutsToTheMaxLength()
        {
            var text = new FixedString128Bytes(new string('a', 125));
            Assert.AreEqual(LobbyChat.MaxLength, LobbyChat.Clean(text).Length);
        }
    }
}
