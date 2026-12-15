using Chopper.Simulation.Combat;
using NUnit.Framework;
using Unity.Mathematics;

namespace Chopper.Tests
{
    /// <summary>The automatic turret of a chopper (<see cref="ChopperTurretRules"/>).</summary>
    public sealed class ChopperTurretTests
    {
        private static readonly float MaxUp = math.radians(10f);

        private static float3 Up(float degrees)
        {
            math.sincos(math.radians(degrees), out var s, out var c);
            return new float3(0f, s, c);
        }

        [TestCase(0f, true)]
        [TestCase(-89f, true)]
        [TestCase(9f, true)]
        [TestCase(11f, false)]
        [TestCase(90f, false)]
        public void InArc_NotUpThroughItsOwnHull(float degreesUp, bool expected) =>
            Assert.AreEqual(expected, ChopperTurretRules.InArc(Up(degreesUp), MaxUp));

        [Test]
        public void WorldAim_TurnsWithTheChopper()
        {
            var aim = ChopperTurretRules.WorldAim(quaternion.RotateY(math.radians(90f)), math.forward());
            Assert.AreEqual(1f, aim.x, 1e-4f);
            Assert.AreEqual(math.forward(), ChopperTurretRules.WorldAim(quaternion.identity, float3.zero), "no aim yet = forward");
        }

        [Test]
        public void Muzzle_IsAtTheBarrelTip()
        {
            var turret = new ChopperTurret { Gun = new HitscanWeaponConfig { MuzzleOffset = new float3(0f, -1f, 0f) }, BarrelLength = 1.1f };
            var muzzle = ChopperTurretRules.Muzzle(new float3(10f, 50f, 0f), quaternion.identity, turret, math.down());
            Assert.AreEqual(0f, math.distance(new float3(10f, 47.9f, 0f), muzzle), 1e-4f);
        }

        [Test]
        public void ModelTurn_TurnsFullyButTiltsALittle()
        {
            var tilt = math.radians(15f);
            var side = math.mul(ChopperTurretRules.ModelTurn(new float3(1f, 0f, 0f), tilt), math.forward());
            Assert.AreEqual(1f, side.x, 1e-4f);
            var steep = math.mul(ChopperTurretRules.ModelTurn(Up(-60f), tilt), math.forward());
            Assert.AreEqual(-math.sin(tilt), steep.y, 1e-4f);
            var small = math.mul(ChopperTurretRules.ModelTurn(Up(-5f), tilt), math.forward());
            Assert.AreEqual(-math.sin(math.radians(5f)), small.y, 1e-4f);
        }

        /// <summary>A target behind the chopper takes time: the barrel turns at its rate, then is on it.</summary>
        [Test]
        public void Slew_TakesTwoSecondsToTurnRound()
        {
            var aim = math.forward();
            var rate = math.radians(90f);
            var time = 0f;
            while (TurretRules.Angle(aim, new float3(0f, 0f, -1f)) > 1e-3f && time < 5f)
            {
                aim = TurretRules.Slew(aim, new float3(0f, 0f, -1f), rate / 60f);
                time += 1f / 60f;
            }
            Assert.AreEqual(2f, time, 0.1f);
        }
    }
}
