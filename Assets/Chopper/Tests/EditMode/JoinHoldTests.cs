using Chopper.Simulation.Session;
using NUnit.Framework;

namespace Chopper.Tests
{
    /// <summary>A dedicated server opens its port after the navigation grid bake (it stops the server for 2-4 s).</summary>
    public class JoinHoldTests
    {
        [Test]
        public void PortStaysClosed_UntilTheGridIsReadyAndTheServerRunsNormally()
        {
            Assert.That(ListenHold.Waits(false, false, false, 0.0, 1.0), Is.True, "the map still loads");
            Assert.That(ListenHold.Waits(true, true, false, 0.0, 1.0), Is.True, "the grid is not baked");
            Assert.That(ListenHold.Waits(true, true, true, 0.0, 2.0), Is.True, "it still catches up");
            Assert.That(ListenHold.Waits(true, true, true, ListenHold.SettleSeconds, 3.0), Is.False);
        }

        [Test]
        public void NoGridToWaitFor_OpensThePort()
        {
            Assert.That(ListenHold.Waits(true, false, false, ListenHold.SettleSeconds, 2.0), Is.False, "no bots: no grid is baked");
            Assert.That(ListenHold.Waits(true, true, false, 0.0, ListenHold.MaxSeconds), Is.False, "a missing grid must not lock players out");
        }
    }
}
