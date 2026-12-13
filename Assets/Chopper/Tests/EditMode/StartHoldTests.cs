using Chopper.Presentation.Hud;
using Chopper.Simulation.Flight;
using Chopper.Simulation.Match;
using NUnit.Framework;
using Unity.Mathematics;
using Unity.NetCode;

namespace Chopper.Tests
{
    /// <summary>The match start countdown: hold time in ticks, rotor spin-up, held input, HUD text.</summary>
    public sealed class StartHoldTests
    {
        private const float Tick = 1f / 60f;

        [Test]
        public void Hold_EndsOnItsTick()
        {
            var start = new NetworkTick(100);
            var hold = new StartHold { Until = StartClock.After(start, 10f, Tick), OnGround = true };
            Assert.AreEqual(10f, hold.SecondsLeft(start, Tick), 0.05f);
            var last = hold.Until;
            last.Decrement();
            Assert.Greater(hold.SecondsLeft(last, Tick), 0f);
            Assert.AreEqual(0f, hold.SecondsLeft(hold.Until, Tick));
            Assert.AreEqual(0f, default(StartHold).SecondsLeft(start, Tick));
        }

        [Test]
        public void Rotor_SpinsUpFromRest_AndIsReadyBeforeTheTakeOff()
        {
            var hold = new StartHold { OnGround = true };
            Assert.AreEqual(0f, hold.RotorSpeed(10f));
            Assert.That(hold.RotorSpeed(4.5f), Is.InRange(0.4f, 0.6f));
            Assert.AreEqual(1f, hold.RotorSpeed(1f));
            Assert.AreEqual(1f, hold.RotorSpeed(0f));
            // No ground at the spawn: it hovers, so the rotor turns.
            Assert.AreEqual(1f, default(StartHold).RotorSpeed(10f));
        }

        [Test]
        public void HeldInput_KeepsOnlyLightsAndWeaponChoice()
        {
            var input = new ChopperInput { Thrust = 1f, Yaw = 1f, Boost = true, Fire = true, FireSecondary = true, Repair = true, SelectPylon = 2 };
            input.Lights.Set();
            input.Ability.Set();
            input.Countermeasure.Set();
            var held = StartHold.Held(input);
            Assert.AreEqual(0f, held.Thrust);
            Assert.AreEqual(0f, held.Yaw);
            Assert.IsFalse(held.Boost || held.Fire || held.FireSecondary || held.Repair);
            Assert.IsFalse(held.Ability.IsSet || held.Countermeasure.IsSet);
            Assert.IsTrue(held.Lights.IsSet);
            Assert.AreEqual(2, held.SelectPylon);
        }

        [Test]
        public void Lava_IsNearAlongItsWholeWidth()
        {
            var lava = new LavaSegment { A = new float2(0f, 0f), B = new float2(100f, 0f), HalfWidth = 20f };
            Assert.IsTrue(lava.Near(new float2(50f, 30f), 15f));
            Assert.IsFalse(lava.Near(new float2(50f, 36f), 15f));
            Assert.IsFalse(lava.Near(new float2(140f, 0f), 15f));
        }

        [Test]
        public void Hud_CountsThenShowsTakeOffForAMoment()
        {
            var model = new MatchHudModel();
            model.SetStartCountdown(10);
            Assert.AreEqual("TAKE OFF IN", model.StartCaption);
            Assert.AreEqual("10", model.StartCount);
            model.StartTakeOff();
            Assert.AreEqual("TAKE OFF", model.StartCaption);
            Assert.AreEqual("", model.StartCount);
            model.Tick(5f);
            Assert.AreEqual("", model.StartCaption);
        }
    }
}
