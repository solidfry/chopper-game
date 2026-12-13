using Chopper.Simulation.Match;
using NUnit.Framework;
using Unity.Collections;
using Unity.Entities;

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

namespace Chopper.Tests
{
    public class LobbyModelTests
    {
        private static Chopper.Presentation.Lobby.LobbyModel Model(out Chopper.Presentation.Hud.MatchHudModel match)
        {
            match = new Chopper.Presentation.Hud.MatchHudModel();
            return new Chopper.Presentation.Lobby.LobbyModel(match);
        }

        [Test]
        public void ShowsOnlyInTheLobbyPhase()
        {
            var lobby = Model(out _);
            lobby.SetMatch(MatchPhase.Lobby, 120f, MatchMode.TeamDeathmatch, 2, 8);
            Assert.IsTrue(lobby.Visible);
            lobby.SetMatch(MatchPhase.InProgress, 600f, MatchMode.TeamDeathmatch, 2, 8);
            Assert.IsFalse(lobby.Visible);
        }

        [Test]
        public void EmptyPlaces_PerTeam()
        {
            var lobby = Model(out _);
            lobby.SetMatch(MatchPhase.Lobby, 120f, MatchMode.TeamDeathmatch, 2, 8);
            lobby.ApplyPlayer(1, 1);
            lobby.ApplyPlayer(2, 2);
            lobby.ApplyPlayer(3, 1);
            Assert.AreEqual(2, lobby.EmptyOf(1));
            Assert.AreEqual(3, lobby.EmptyOf(2));
            lobby.RemovePlayer(3);
            Assert.AreEqual(3, lobby.EmptyOf(1));
        }

        [Test]
        public void Chat_QueuesOnlyInTheLobby_AndTrims()
        {
            var lobby = Model(out _);
            lobby.Send("hi");
            Assert.IsFalse(lobby.TakeOutgoing(out _));
            lobby.SetMatch(MatchPhase.Lobby, 120f, MatchMode.FreeForAll, 0, 8);
            lobby.Send("  hello  ");
            Assert.IsTrue(lobby.TakeOutgoing(out var text));
            Assert.AreEqual("hello", text);
        }

        [Test]
        public void Timer_CountsDownBetweenServerUpdates()
        {
            var lobby = Model(out _);
            lobby.SetMatch(MatchPhase.Lobby, 10f, MatchMode.FreeForAll, 0, 8);
            lobby.Tick(2.5f);
            Assert.AreEqual(7.5f, lobby.SecondsLeft, 1e-4f);
        }

        [Test]
        public void CustomLobby_HoldsUntilStart_ThenCountsDownTheShortCountdown()
        {
            var rules = LobbyRules.Default;
            var held = LobbyClock.StepCustom(120f, false, rules, 50f);
            Assert.AreEqual(rules.WaitSeconds, held, 1e-4f, "no wait limit before START");
            var started = LobbyClock.StepCustom(held, true, rules, 1f);
            Assert.AreEqual(rules.FullCountdownSeconds - 1f, started, 1e-4f, "START cuts to the short countdown");
            Assert.Less(LobbyClock.StepCustom(0.5f, true, rules, 1f), 0f, "then the match starts");
        }

        [Test]
        public void CustomLobby_StaysCustomAfterStart_SoTheBotFillLeavesTheBotsAlone()
        {
            using var world = new World("custom lobby test");
            var entities = world.EntityManager;
            entities.AddComponentData(entities.CreateEntity(), new CustomLobby { Mode = MatchMode.CaptureTheNuke, Started = true, CreatorNetworkId = 1 });
            var system = world.CreateSystem<MatchScoreSystem>();
            using var query = entities.CreateEntityQuery(ComponentType.ReadOnly<MatchState>());
            var countdownSeconds = 0;
            for (var second = 1; second <= 30; second++)
            {
                world.SetTime(new Unity.Core.TimeData(second, 1f));
                system.Update(world.Unmanaged);
                if (second == 1) Assert.AreEqual(MatchPhase.Lobby, query.GetSingleton<MatchState>().Phase);
                if (query.GetSingleton<MatchState>().Phase == MatchPhase.Countdown) countdownSeconds++;
            }
            // Everyone waits on the ground first; the match clock starts after it.
            Assert.AreEqual((int)MatchRules.Default.StartCountdown, countdownSeconds);
            var match = query.GetSingleton<MatchState>();
            Assert.AreEqual(MatchPhase.InProgress, match.Phase);
            Assert.AreEqual(MatchMode.CaptureTheNuke, match.Mode);
            Assert.IsTrue(match.Custom);
            Assert.AreEqual(1, match.CreatorNetworkId);
        }
    }
}
