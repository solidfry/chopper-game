using Chopper.Simulation.Flight;
using NUnit.Framework;
using Unity.Mathematics;

namespace Chopper.Tests
{
    /// <summary>The landed state's rules (<see cref="Landed"/>).</summary>
    public sealed class LandedTests
    {
        private static bool Step(bool landed, float height = 0f, float upright = 1f, float speed = 0f, float thrust = 0f, bool boost = false) =>
            Landed.Step(landed, height, upright, speed, thrust, boost);

        [Test]
        public void TouchesDown_OnlyLowSlowAndUpright()
        {
            Assert.IsTrue(Step(false));
            Assert.IsTrue(Step(false, thrust: -1f), "S holds it down");
            Assert.IsFalse(Step(false, height: Landed.TouchHeight + 0.1f), "still in the air");
            Assert.IsFalse(Step(false, speed: Landed.TouchSpeed + 1f), "a fast low pass");
            Assert.IsFalse(Step(false, upright: 0.5f), "on its side");
        }

        [Test]
        public void StaysDown_ThroughSmallBumps()
        {
            var height = (Landed.TouchHeight + Landed.LeaveHeight) * 0.5f;
            var speed = (Landed.TouchSpeed + Landed.LeaveSpeed) * 0.5f;
            Assert.IsTrue(Step(true, height, speed: speed));
            Assert.IsFalse(Step(false, height), "the same height does not land a flying one");
        }

        [Test]
        public void CollectiveOrBoost_TakesOffAtOnce()
        {
            Assert.IsFalse(Step(true, thrust: 1f));
            Assert.IsFalse(Step(true, boost: true));
            Assert.IsFalse(Step(true, height: Landed.LeaveHeight + 0.1f), "rolled off an edge");
        }

        [Test]
        public void Tilt_IsWeak_AndStopsAtTheLimit()
        {
            float3 Nose(float down) => math.mul(quaternion.RotateX(down), math.forward());
            Assert.That(Landed.Tilt(1f, Nose(0f), Landed.MaxNose), Is.EqualTo(Landed.TiltShare).Within(1e-4f), "level");
            Assert.That(Landed.Tilt(1f, Nose(Landed.MaxNose), Landed.MaxNose), Is.EqualTo(0f).Within(1e-3f), "at the limit");
            Assert.That(Landed.Tilt(1f, Nose(Landed.MaxNose * 2f), Landed.MaxNose), Is.EqualTo(0f), "past it, on a slope");
            Assert.That(Landed.Tilt(-1f, Nose(Landed.MaxNose), Landed.MaxNose), Is.EqualTo(-Landed.TiltShare).Within(1e-4f), "back to level");

            var rightDown = math.mul(quaternion.RotateZ(-Landed.MaxBank), math.right());
            Assert.That(Landed.Tilt(1f, rightDown, Landed.MaxBank), Is.EqualTo(0f).Within(1e-3f), "right roll, right side down");
        }

        [Test]
        public void Brake_StopsTheSlide_NotTheFall()
        {
            var velocity = new float3(1f, -2f, 1f);
            for (var i = 0; i < 60; i++) velocity = Landed.Slow(velocity, 1f / 60f);
            Assert.That(math.length(velocity.xz), Is.LessThan(0.02f));
            Assert.That(velocity.y, Is.EqualTo(-2f));
        }
    }
}
