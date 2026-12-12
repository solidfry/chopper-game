using Chopper.Simulation.Session;
using NUnit.Framework;

namespace Chopper.Tests
{
    /// <summary>Joins wait for the navigation grid on a dedicated server (the bake stops it for 2-4 s, 12 Dec).</summary>
    public class JoinHoldTests
    {
        [Test]
        public void DedicatedServer_HoldsJoins_UntilTheGridIsReadyAndTheServerRunsNormally()
        {
            Assert.That(JoinHold.Waits(true, true, false, 0.0, 0.0), Is.True);
            Assert.That(JoinHold.Waits(true, true, true, 0.0, 1.0), Is.True, "it still catches up");
            Assert.That(JoinHold.Waits(true, true, true, JoinHold.SettleSeconds, 3.0), Is.False);
        }

        [Test]
        public void NoGridToWaitFor_LetsPlayersIn()
        {
            Assert.That(JoinHold.Waits(false, true, false, 0.0, 0.0), Is.False, "local play must not wait");
            Assert.That(JoinHold.Waits(true, false, false, 0.0, 0.0), Is.False, "no bots: no grid is baked");
            Assert.That(JoinHold.Waits(true, true, false, 0.0, JoinHold.MaxSeconds), Is.False, "a missing grid must not lock players out");
        }
    }
}
