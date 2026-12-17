using Chopper.Presentation.Hud;
using Chopper.Simulation.Combat;
using Chopper.Simulation.Match;
using NUnit.Framework;

namespace Chopper.Tests
{
    public sealed class MatchHudModelTests
    {
        [Test]
        public void Tick_FormatsTimerAsMinutesAndSeconds()
        {
            var model = new MatchHudModel();
            model.SetMatch(MatchPhase.InProgress, timeRemaining: 125f, winnerNetworkId: 0);
            Assert.That(model.TimerText, Is.EqualTo("02:05"));

            model.Tick(0.5f);
            Assert.That(model.TimerText, Is.EqualTo("02:05"), "Rounds up, so 0:00 shows only at the end.");

            model.Tick(200f);
            Assert.That(model.TimerText, Is.EqualTo("00:00"));
        }

        [Test]
        public void ApplyScore_ShowsLocalScoreAndLeader()
        {
            var model = new MatchHudModel();
            model.SetLocalPlayer(1);
            model.ApplyScore(1, kills: 2, deaths: 1);
            model.ApplyScore(2, kills: 5, deaths: 0);

            Assert.That(model.LocalScoreText, Is.EqualTo("2 K / 1 D"));
            Assert.That(model.LeaderText, Is.EqualTo("LEAD PILOT 2 5"));

            model.RemovePlayer(2);
            Assert.That(model.LeaderText, Is.EqualTo("LEAD YOU 2"));
        }

        [Test]
        public void AddKill_NamesLocalPlayerAndCrashes()
        {
            var model = new MatchHudModel();
            model.SetLocalPlayer(1);
            model.AddKill(killerNetworkId: 1, victimNetworkId: 3);
            model.AddKill(killerNetworkId: 0, victimNetworkId: 2);

            Assert.That(model.KillFeedText, Is.EqualTo("YOU > PILOT 3\nPILOT 2 CRASHED"));
        }

        [Test]
        public void KillFeed_AFallingBuildingHasItsOwnPicture()
        {
            var model = new MatchHudModel();
            model.SetLocalPlayer(1);
            model.AddKill(1, 2, Chopper.Simulation.City.BuildingHits.FallWeapon, DamageKind.Explosion);
            Assert.That(model.KillFeed[0].Icon, Is.EqualTo(KillFeedIcon.Building));
            Assert.That(model.KillFeed[0].How, Is.EqualTo("FALLING BUILDING"));
            Assert.That(model.KillFeed[0].KillerSide, Is.EqualTo(KillFeedSide.You));
        }

        [Test]
        public void KillFeed_RowsCarryTheWeaponOrTheWayDown()
        {
            var model = new MatchHudModel();
            model.SetLocalPlayer(1);
            model.AddKill(2, 3, "Homing Missiles", DamageKind.Explosion);
            model.AddKill(0, 4, "", DamageKind.Bounds);
            // A crash credited to the last attacker shows as a crash, with the killer.
            model.AddKill(2, 1, "", DamageKind.Impact);

            var feed = model.KillFeed;
            Assert.That(feed, Has.Count.EqualTo(3));
            Assert.That(feed[0].Killer, Is.EqualTo("PILOT 2"));
            Assert.That(feed[0].How, Is.EqualTo("HOMING MISSILES"));
            Assert.That(feed[0].HowIsWeapon, Is.True);
            Assert.That(feed[0].Icon, Is.EqualTo(KillFeedIcon.Blast));
            Assert.That(feed[1].HasKiller, Is.False);
            Assert.That(feed[1].How, Is.EqualTo("OUT OF BOUNDS"));
            Assert.That(feed[1].Icon, Is.EqualTo(KillFeedIcon.Bounds));
            Assert.That(feed[2].How, Is.EqualTo("CRASH"));
            Assert.That(feed[2].Icon, Is.EqualTo(KillFeedIcon.Crash));
            Assert.That(feed[2].HowIsWeapon, Is.False);
            Assert.That(feed[2].VictimSide, Is.EqualTo(KillFeedSide.You));
            Assert.That(feed[2].InvolvesYou, Is.True);
            Assert.That(feed[2].Id, Is.GreaterThan(feed[1].Id));
        }

        [Test]
        public void KillFeed_SidesFollowTeams_AndOwnRowsStayLonger()
        {
            var model = new MatchHudModel();
            model.SetLocalPlayer(1);
            model.SetMatch(MatchPhase.InProgress, 100f, 0, MatchMode.TeamDeathmatch, teamCount: 2);
            model.ApplyScore(1, 0, 0, team: 1);
            model.ApplyScore(2, 0, 0, team: 1);
            model.ApplyScore(3, 0, 0, team: 2);
            model.AddKill(2, 3, "Railgun", DamageKind.Bullet);
            model.AddKill(1, 3, "Railgun", DamageKind.Bullet);

            Assert.That(model.KillFeed[0].KillerSide, Is.EqualTo(KillFeedSide.Ally));
            Assert.That(model.KillFeed[0].VictimSide, Is.EqualTo(KillFeedSide.Enemy));
            Assert.That(model.KillFeed[1].KillerSide, Is.EqualTo(KillFeedSide.You));

            var version = model.KillFeedVersion;
            model.Tick(MatchHudModel.KillFeedEntrySeconds + 0.1f);
            Assert.That(model.KillFeed, Has.Count.EqualTo(1), "your own kill stays longer");
            Assert.That(model.KillFeedVersion, Is.Not.EqualTo(version), "a removed row changes the version");

            model.HoldKillFeed = true;
            model.Tick(60f);
            Assert.That(model.KillFeed, Has.Count.EqualTo(1), "held rows do not run out");
        }

        [Test]
        public void KillFeed_FreeForAllOthersAreEnemies()
        {
            var model = new MatchHudModel();
            model.SetLocalPlayer(1);
            model.AddKill(2, 3, "Rocket Pod", DamageKind.Explosion);
            Assert.That(model.KillFeed[0].KillerSide, Is.EqualTo(KillFeedSide.Enemy));
            Assert.That(model.KillFeed[0].VictimSide, Is.EqualTo(KillFeedSide.Enemy));
        }

        [Test]
        public void KillFeed_TurretIsTheKiller_ColouredByItsTeam()
        {
            var model = new MatchHudModel();
            model.SetLocalPlayer(1);
            model.SetMatch(MatchPhase.InProgress, 100f, 0, MatchMode.CaptureTheNuke, teamCount: 2);
            model.ApplyScore(1, 0, 0, team: 1);
            model.ApplyScore(2, 0, 0, team: 2);
            model.AddKill(0, 2, "Turret", DamageKind.Bullet, byNonPlayer: true, nonPlayerTeam: 1);
            model.AddKill(0, 1, "Turret", DamageKind.Bullet, byNonPlayer: true, nonPlayerTeam: 2);
            model.AddKill(0, 2, "Turret", DamageKind.Bullet, byNonPlayer: true, nonPlayerTeam: 0);

            var feed = model.KillFeed;
            Assert.That(feed[0].Killer, Is.EqualTo("TURRET"));
            Assert.That(feed[0].How, Is.Empty, "the turret is named once, as the killer");
            Assert.That(feed[0].KillerSide, Is.EqualTo(KillFeedSide.Ally));
            Assert.That(feed[1].KillerSide, Is.EqualTo(KillFeedSide.Enemy));
            Assert.That(feed[2].KillerSide, Is.EqualTo(KillFeedSide.Enemy), "a neutral turret shoots everyone");
            Assert.That(model.DeathAlertText, Is.EqualTo("SHOT DOWN BY TURRET"), "not a crash");
        }

        [Test]
        public void DeathAlert_ShowsOnlyForYourOwnDeath_UntilCleared()
        {
            var model = new MatchHudModel();
            model.SetLocalPlayer(1);
            model.SetMatch(MatchPhase.InProgress, 100f, 0);

            model.AddKill(killerNetworkId: 0, victimNetworkId: 2);
            Assert.That(model.DeathAlertVisible, Is.False, "someone else");

            model.AddKill(killerNetworkId: 0, victimNetworkId: 1);
            Assert.That(model.DeathAlertVisible, Is.True);
            Assert.That(model.DeathAlertText, Is.EqualTo("YOU CRASHED"));

            model.ClearDeathAlert();
            Assert.That(model.DeathAlertVisible, Is.False);

            model.AddKill(killerNetworkId: 2, victimNetworkId: 1);
            Assert.That(model.DeathAlertText, Is.EqualTo("SHOT DOWN BY PILOT 2"));

            model.SetMatch(MatchPhase.PostGame, 0f, 2);
            Assert.That(model.DeathAlertVisible, Is.False, "the results take over");
        }

        [Test]
        public void KillFeed_KeepsNewestEntriesAndExpires()
        {
            var model = new MatchHudModel();
            for (var i = 1; i <= MatchHudModel.MaxKillFeedEntries + 1; i++)
                model.AddKill(0, i);

            Assert.That(model.KillFeedText.Split('\n'), Has.Length.EqualTo(MatchHudModel.MaxKillFeedEntries));
            Assert.That(model.KillFeedText, Does.Not.Contain("PILOT 1 "));

            model.Tick(MatchHudModel.KillFeedEntrySeconds + 0.1f);
            Assert.That(model.KillFeedText, Is.Empty);
        }

        [Test]
        public void SetMatch_ShowsBannerOnlyAfterTheMatch()
        {
            var model = new MatchHudModel();
            model.SetLocalPlayer(1);

            model.SetMatch(MatchPhase.PostGame, 10f, winnerNetworkId: 1);
            Assert.That(model.BannerVisible, Is.True);
            Assert.That(model.BannerText, Is.EqualTo("VICTORY"));

            model.SetMatch(MatchPhase.PostGame, 10f, winnerNetworkId: 0);
            Assert.That(model.BannerText, Is.EqualTo("DRAW"));

            model.SetMatch(MatchPhase.InProgress, 600f, winnerNetworkId: 0);
            Assert.That(model.BannerVisible, Is.False);
        }

        [Test]
        public void BotName_ReplacesCallSignAndId_InFeedAndScoreboard()
        {
            var model = new MatchHudModel();
            model.SetLocalPlayer(1);
            model.ApplyScore(1, kills: 0, deaths: 0);
            model.ApplyScore(1001, kills: 0, deaths: 0);
            model.SetCallSign(1001, "VIPER");
            model.SetPlayerName(1001, "[BOT] RAZOR");

            model.AddKill(1001, 1);
            Assert.That(model.KillFeedText, Is.EqualTo("[BOT] RAZOR > YOU"));
            Assert.That(model.DeathAlertText, Is.EqualTo("SHOT DOWN BY [BOT] RAZOR"));
            var named = false;
            foreach (var row in model.Scoreboard) named |= row.NetworkId == 1001 && row.Name == "[BOT] RAZOR";
            Assert.That(named, Is.True);
        }

        [Test]
        public void Scoreboard_RowsCarryTheMakerMark_AndAMarkChangeRefreshes()
        {
            var model = new MatchHudModel();
            model.ApplyScore(1, kills: 1, deaths: 0);
            var mark = new UnityEngine.Texture2D(2, 2);
            try
            {
                model.SetChassis(1, "LOCKGATE");
                Assert.That(model.Scoreboard[0].Mark, Is.Null);
                model.SetChassis(1, "LOCKGATE", mark);
                Assert.That(model.Scoreboard[0].Mark, Is.SameAs(mark), "same name, new mark: still applied");
                model.ApplyScore(1, kills: 2, deaths: 0);
                Assert.That(model.Scoreboard[0].Mark, Is.SameAs(mark), "kept through a re-sort");
            }
            finally
            {
                UnityEngine.Object.DestroyImmediate(mark);
            }
        }

        [Test]
        public void Scoreboard_SortsByKillsThenDeaths_AndSharesTiedPlaces()
        {
            var model = new MatchHudModel();
            model.SetLocalPlayer(2);
            model.ApplyScore(1, kills: 3, deaths: 2);
            model.ApplyScore(2, kills: 5, deaths: 1);
            model.ApplyScore(3, kills: 3, deaths: 2);
            model.ApplyScore(4, kills: 3, deaths: 0);
            model.SetCallSign(3, "VIPER");
            model.SetChassis(3, "GUNSHIP");

            var rows = model.Scoreboard;
            Assert.That(rows, Has.Count.EqualTo(4));
            Assert.That(rows[0].NetworkId, Is.EqualTo(2));
            Assert.That(rows[0].IsLocal, Is.True);
            Assert.That(rows[0].Name, Is.EqualTo("PILOT 2"), "the own row keeps its name; the view marks it");
            Assert.That(rows[1].NetworkId, Is.EqualTo(4), "same kills: fewer deaths first");
            Assert.That(rows[2].NetworkId, Is.EqualTo(1), "a full tie: lowest id first");
            Assert.That(rows[2].Place, Is.EqualTo(3));
            Assert.That(rows[3].Place, Is.EqualTo(3), "a full tie shares the place");
            Assert.That(rows[3].Name, Is.EqualTo("VIPER 3"));
            Assert.That(rows[3].Chassis, Is.EqualTo("GUNSHIP"));
            Assert.That(model.ScoreboardTitle, Is.EqualTo("FREE FOR ALL // 4 PILOTS"));

            model.RemovePlayer(4);
            Assert.That(model.Scoreboard, Has.Count.EqualTo(3));
        }

        [Test]
        public void Scoreboard_ShowsWhileHeld_AndOnTheResults()
        {
            var model = new MatchHudModel();
            var changes = 0;
            model.ScoreboardChanged += () => changes++;
            Assert.That(model.ScoreboardVisible, Is.False);

            model.SetScoreboardHeld(true);
            Assert.That(model.ScoreboardVisible, Is.True);
            model.SetScoreboardHeld(false);
            Assert.That(model.ScoreboardVisible, Is.False);

            model.SetMatch(MatchPhase.PostGame, 10f, winnerNetworkId: 0);
            Assert.That(model.ScoreboardVisible, Is.False, "the end screen has its own board");
            model.ShowEndBoard();
            Assert.That(model.ScoreboardVisible, Is.True, "after the end screen closes");
            model.SetMatch(MatchPhase.InProgress, 600f, winnerNetworkId: 0);
            Assert.That(model.ScoreboardVisible, Is.False);

            model.ApplyScore(1, 1, 0);
            Assert.That(changes, Is.GreaterThan(0));
        }
    }
}
