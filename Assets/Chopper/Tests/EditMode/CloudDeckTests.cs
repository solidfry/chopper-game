using Chopper.Simulation.Visuals;
using NUnit.Framework;
using Unity.Mathematics;

namespace Chopper.Tests
{
    /// <summary>The low cloud deck (6 Dec 2026): shape, and hiding like deep fog.</summary>
    public sealed class CloudDeckTests
    {
        private static FogDeckLook Look => new()
        {
            Coverage = 0.6f, Softness = 0.2f, CloudSize = 600f, Wind = new float2(3f, 0f),
            Base = 150f, Thickness = 120f, Sag = 40f,
        };

        [Test]
        public void NoCoverageNoDeck()
        {
            var look = Look;
            look.Coverage = 0f;
            Assert.AreEqual(0f, FogField.Deck(new float2(100f, 200f), 10d, look, float2.zero));
        }

        [Test]
        public void ThickInsideTheDeckClearAboveAndBelow()
        {
            var look = Look;
            FogField.DeckSpan(1f, look, 0f, out var bottom, out var top);
            Assert.AreEqual(110f, bottom, 1e-3f);
            Assert.AreEqual(270f, top, 1e-3f);
            Assert.Greater(FogField.DeckThickness(1f, look, 0f, 190f, 15f), 0.99f);
            Assert.AreEqual(0f, FogField.DeckThickness(1f, look, 0f, 100f, 15f));
            Assert.AreEqual(0f, FogField.DeckThickness(1f, look, 0f, 280f, 15f));
        }

        [Test]
        public void DeckCoversAboutItsShareOfTheSky()
        {
            var look = Look;
            var covered = 0;
            const int n = 60;
            for (var x = 0; x < n; x++)
            for (var z = 0; z < n; z++)
                if (FogField.Deck(new float2(x * 97f, z * 89f), 0d, look, float2.zero) > 0.5f) covered++;
            var share = covered / (float)(n * n);
            Assert.That(share, Is.InRange(0.3f, 0.9f));
        }
    }
}
