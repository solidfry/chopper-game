using Chopper.Simulation.Combat;
using NUnit.Framework;
using Unity.Mathematics;

namespace Chopper.Tests
{
    public sealed class SmokeCloudTests
    {
        private static CountermeasureState Smoke(float seconds = 7f, float radius = 30f)
        {
            var state = new CountermeasureState();
            FlareFlight.DropSmoke(ref state, new float3(0f, 100f, 0f), quaternion.identity, float3.zero, seconds, radius);
            return state;
        }

        private static void Run(ref CountermeasureState state, float seconds)
        {
            for (var i = 0; i < (int)(seconds * 60f); i++) FlareFlight.Tick(ref state, 1f / 60f);
        }

        [Test]
        public void Drop_HidesTheChopperAtOnce_AndIsNotAFlare()
        {
            var state = Smoke();
            Assert.That(state.FlaresInAir, Is.False);
            Assert.That(SmokeCloud.TryGet(state, out var cloud), Is.True);
            Assert.That(cloud.Contains(new float3(0f, 100f, 0f)), Is.True);
            Assert.That(cloud.Contains(new float3(25f, 100f, 0f)), Is.False, "full size at once");
        }

        [Test]
        public void Cloud_Grows_ThenEnds()
        {
            var state = Smoke();
            Run(ref state, 1f);
            Assert.That(SmokeCloud.TryGet(state, out var cloud), Is.True);
            Assert.That(cloud.Radius, Is.EqualTo(30f).Within(0.01f));
            Run(ref state, 6.2f);
            Assert.That(SmokeCloud.TryGet(state, out _), Is.False);
        }

        [Test]
        public void Cloud_BlocksOnlyLinesThroughIt()
        {
            var cloud = new SmokeCloud { Position = float3.zero, Radius = 30f };
            Assert.That(cloud.Blocks(new float3(-200f, 0f, 0f), new float3(200f, 10f, 0f)), Is.True);
            Assert.That(cloud.Blocks(new float3(-200f, 0f, 60f), new float3(200f, 0f, 60f)), Is.False, "passes beside it");
            Assert.That(cloud.Blocks(new float3(100f, 0f, 0f), new float3(200f, 0f, 0f)), Is.False, "ends before it");
        }

        [Test]
        public void FlaresAfterSmoke_BurnOnlyTheirOwnTime()
        {
            var state = Smoke(seconds: 7f);
            FlareFlight.Drop(ref state, float3.zero, quaternion.identity, float3.zero, 3.5f);
            Assert.That(state.FlaresInAir, Is.True);
            Assert.That(state.SmokeInAir, Is.False);
            Assert.That(state.FlareRemaining, Is.EqualTo(3.5f));
        }
    }
}
