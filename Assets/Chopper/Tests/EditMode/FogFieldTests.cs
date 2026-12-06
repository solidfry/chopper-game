using System.Collections.Generic;
using Chopper.Simulation.Visuals;
using NUnit.Framework;
using Unity.Entities;
using Unity.Mathematics;
using UnityEngine;

namespace Chopper.Tests
{
    public sealed class FogFieldTests
    {
        private static FogBankLook Banks(float coverage) => new()
        {
            Coverage = coverage, Softness = 0.15f, BankSize = 300f, Wind = new float2(2f, 1f), Depth = 60f,
        };

        [Test]
        public void NoCoverageHasNoBanks()
        {
            for (var x = 0; x < 20; x++)
            {
                FogField.Banks(new float2(x * 97f, x * -53f), 12.5, Banks(0f), float2.zero, 10f, out var amount, out _);
                Assert.AreEqual(0f, amount);
            }
        }

        [Test]
        public void MoreCoverageCoversMoreGround()
        {
            float Covered(float coverage)
            {
                var count = 0;
                for (var x = 0; x < 40; x++)
                for (var z = 0; z < 40; z++)
                {
                    FogField.Banks(new float2(x * 61f, z * 61f), 0d, Banks(coverage), float2.zero, 0f, out var amount, out _);
                    if (amount > 0.5f) count++;
                }
                return count / 1600f;
            }

            var low = Covered(0.2f);
            var high = Covered(0.6f);
            Assert.Greater(low, 0f);
            Assert.Greater(high, low);
            Assert.Less(high, 1f);
        }

        [Test]
        public void BanksDriftWithTheWind()
        {
            // The field at (p, t) equals the field at (p + wind * t, 0) shifted back: a point moving with the wind sees no change.
            var look = Banks(0.5f);
            var p = new float2(123f, 456f);
            FogField.Banks(p, 0d, look, float2.zero, 0f, out var before, out _);
            FogField.Banks(p + look.Wind * 30f, 30d, look, float2.zero, 0f, out var after, out _);
            Assert.AreEqual(before, after, 1e-3f);
        }

        [Test]
        public void ThicknessFadesBelowTheTop()
        {
            Assert.AreEqual(1f, FogField.Thickness(1f, 100f, 50f, 15f), 1e-5f);
            Assert.AreEqual(0.5f, FogField.Thickness(1f, 100f, 92.5f, 15f), 1e-5f);
            Assert.AreEqual(0f, FogField.Thickness(1f, 100f, 120f, 15f));
        }

        [Test]
        public void SmokeIsThickOverTheLavaAndGoneToTheSide()
        {
            var segment = new FogSegment { A = new float3(0f, 5f, 0f), B = new float3(100f, 15f, 0f), HalfWidth = 20f };
            FogField.Smoke(new float2(50f, 0f), segment, 60f, out var centre, out var top);
            Assert.AreEqual(1f, centre, 1e-5f);
            Assert.AreEqual(70f, top, 1e-3f);
            FogField.Smoke(new float2(50f, 15f), segment, 60f, out var edge, out _);
            Assert.That(edge, Is.GreaterThan(0f).And.LessThan(1f));
            FogField.Smoke(new float2(50f, 25f), segment, 60f, out var side, out _);
            Assert.AreEqual(0f, side);
        }

        [Test]
        public void HeatAndHidingFromABakedField()
        {
            var settings = ScriptableObject.CreateInstance<FogFieldSettings>();
            var lava = new List<CityTrafficAuthoring.LavaData>
            {
                new() { width = 20f, points = new[] { new Vector3(0f, 0f, 0f), new Vector3(200f, 0f, 0f) } },
            };
            var blob = FogFieldSettings.Build(settings, lava, float2.zero);
            try
            {
                ref var field = ref blob.Value;
                Assert.AreEqual(1, field.Lava.Length);
                // Over the lava, under the smoke top: in the heat. High above, or far to the side: not.
                Assert.IsTrue(FogField.InHeat(new float3(100f, 20f, 0f), ref field));
                Assert.IsFalse(FogField.InHeat(new float3(100f, field.SmokeHeight + 5f, 0f), ref field));
                Assert.IsFalse(FogField.InHeat(new float3(100f, 20f, 300f), ref field));
                // Clear weather has no banks; nobody is hidden anywhere.
                for (var x = 0; x < 30; x++)
                    Assert.IsFalse(FogField.Hidden(new float3(x * 77f, 5f, x * 31f), 10d, ref field, Weather.Clear, 0f));
                // Fog weather hides somewhere low, and never far above the fog top.
                var hiddenLow = false;
                for (var x = 0; x < 40 && !hiddenLow; x++)
                for (var z = 0; z < 40 && !hiddenLow; z++)
                    hiddenLow = FogField.Hidden(new float3(x * 53f, 5f, z * 53f), 0d, ref field, Weather.Fog, 0f);
                Assert.IsTrue(hiddenLow);
                for (var x = 0; x < 30; x++)
                    Assert.IsFalse(FogField.Hidden(new float3(x * 53f, 400f, x * 29f), 0d, ref field, Weather.Fog, 0f));
            }
            finally
            {
                blob.Dispose();
                Object.DestroyImmediate(settings);
            }
        }
    }
}
