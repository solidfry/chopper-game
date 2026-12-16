using Chopper.Presentation.Hud;
using Chopper.Simulation.Match;
using NUnit.Framework;
using System.IO;

namespace Chopper.Tests
{
    /// <summary>Capture the Nuke rounds: the stage after the blast, and what the players read.</summary>
    public sealed class NukeRoundTests
    {
        [TestCase(MatchPhase.InProgress, 1, true)]
        [TestCase(MatchPhase.RoundOver, 1, true)]
        [TestCase(MatchPhase.Countdown, 2, true)]
        [TestCase(MatchPhase.Countdown, 1, false)]
        [TestCase(MatchPhase.Countdown, 0, false)]
        [TestCase(MatchPhase.PostGame, 2, false)]
        [TestCase(MatchPhase.Lobby, 0, false)]
        public void Underway_AlsoBetweenRounds(MatchPhase phase, int round, bool expected) =>
            Assert.AreEqual(expected, new MatchState { Phase = phase, Round = (byte)round }.Underway);

        [Test]
        public void RoundOver_ShowsABanner_ButIsNotTheEndOfTheMatch()
        {
            var model = new MatchHudModel();
            model.SetMatch(MatchPhase.RoundOver, 8f, 0, MatchMode.CaptureTheNuke, 2, winnerTeam: 1, round: 1);
            model.SetTeamScore(1, 1);
            Assert.AreEqual("ALPHA WINS ROUND 1  •  1 - 0", model.BannerText);
            Assert.AreEqual((true, true, false, false), (model.BannerVisible, model.RoundOver, model.MatchOver, model.ScoreboardVisible));
            model.SetMatch(MatchPhase.PostGame, 20f, 0, MatchMode.CaptureTheNuke, 2, winnerTeam: 1, round: 2);
            Assert.AreEqual((false, true), (model.RoundOver, model.MatchOver));
        }

        /// <summary>The display font (Karnivore) draws the middle dot as a 5: "ROUND 1 5 TAKE OFF". Use the bullet.</summary>
        [Test]
        public void Texts_HaveNoMiddleDot()
        {
            foreach (var folder in new[] { "Presentation", "UI" })
                foreach (var file in Directory.GetFiles("Assets/Chopper/" + folder, "*.cs", SearchOption.AllDirectories))
                    foreach (var line in File.ReadAllLines(file))
                        Assert.IsFalse(line.Contains('\u00b7') && !line.TrimStart().StartsWith("//"), file + ": " + line.Trim());
        }

        [Test]
        public void TheBlast_IsOverBeforeTheNextRound()
        {
            var settings = UnityEditor.AssetDatabase.LoadAssetAtPath<Chopper.Presentation.Effects.CombatEffectsSettings>(
                "Assets/Chopper/Data/Effects/CombatEffectsSettings.asset");
            Assert.LessOrEqual(settings.NukeBlastSeconds + settings.NukeFadeSeconds, NukeRounds.OverSeconds, "cloud");
            foreach (var layer in settings.NukeBlastLayers)
                Assert.LessOrEqual(layer.Delay + layer.LifeSeconds, NukeRounds.OverSeconds, "fire and smoke");
        }

        [Test]
        public void NextRound_IsNamed()
        {
            var model = new MatchHudModel();
            model.SetMatch(MatchPhase.Countdown, 10f, 0, MatchMode.CaptureTheNuke, 2, round: 2);
            model.SetStartCountdown(10);
            Assert.AreEqual("ROUND 2  •  TAKE OFF IN", model.StartCaption);
            StringAssert.EndsWith("ROUND 2", model.LeaderText);
            Assert.AreEqual(10f, model.CountdownLeft);
        }
    }
}
