using Chopper.Presentation.Visuals;
using NUnit.Framework;
using UnityEngine;

namespace Chopper.Tests
{
    /// <summary>Cockpit light: the maker's colours, and the reactions to locks, hits and "reduce effects".</summary>
    public sealed class CockpitLightTests
    {
        private CockpitLightSettings _settings;
        private CockpitLightMood _mood;

        [SetUp]
        public void SetUp()
        {
            _settings = ScriptableObject.CreateInstance<CockpitLightSettings>();
            _mood = new CockpitLightMood(_settings);
        }

        [TearDown]
        public void TearDown() => Object.DestroyImmediate(_settings);

        private static CockpitLightState Calm => new() { Health = 1f };

        private void Run(CockpitLightState state, float seconds, out float low, out float high)
        {
            low = float.MaxValue;
            high = float.MinValue;
            for (var t = 0f; t < seconds; t += 1f / 60f)
            {
                _mood.Tick(1f / 60f, state);
                low = Mathf.Min(low, _mood.Level);
                high = Mathf.Max(high, _mood.Level);
            }
        }

        [Test]
        public void Calm_IsSteadyInTheMakersColour()
        {
            Run(Calm, 2f, out var low, out var high);
            Assert.That(low, Is.EqualTo(1f));
            Assert.That(high, Is.EqualTo(1f));
            Assert.That(_mood.Warning, Is.Zero);
        }

        [Test]
        public void Locked_PulsesInTheWarningColour()
        {
            var state = Calm;
            state.Locked = true;
            Run(state, 2f, out var low, out var high);
            Assert.That(_mood.Warning, Is.EqualTo(_settings.Locked).Within(1e-4f));
            Assert.That(high, Is.GreaterThan(1.5f));
            Assert.That(low, Is.LessThan(0.7f));
            Run(Calm, 1f, out _, out _);
            Assert.That(_mood.Warning, Is.Zero);
            Assert.That(_mood.Level, Is.EqualTo(1f));
        }

        [Test]
        public void AHit_DropsTheLight_ThenItComesBack_ARepairDoesNot()
        {
            Run(Calm, 0.1f, out _, out _);
            var hit = Calm;
            hit.Health = 0.6f;
            Run(hit, _settings.HitSeconds, out var low, out _);
            Assert.That(low, Is.LessThan(0.8f));
            Run(hit, 0.2f, out low, out _);
            Assert.That(low, Is.EqualTo(1f));
            Run(Calm, 0.5f, out low, out _);
            Assert.That(low, Is.EqualTo(1f));
        }

        [Test]
        public void ReduceEffects_KeepsTheLightSteady_ButShowsTheWarningColour()
        {
            var state = new CockpitLightState { Health = 0.1f, HealthLow = true, Jammed = true, Locked = true, Steady = true };
            Run(state, 2f, out var low, out var high);
            Assert.That(low, Is.EqualTo(1f));
            Assert.That(high, Is.EqualTo(1f));
            Assert.That(_mood.Warning, Is.GreaterThan(0.5f));
        }

        [Test]
        public void EachMakerHasItsOwnScheme_AnUnknownMakerGetsTheFirst()
        {
            Assert.That(_settings.SchemeOf("Arcus Aerodyne").Maker, Is.EqualTo("Arcus Aerodyne"));
            Assert.That(_settings.SchemeOf("Nobody"), Is.SameAs(_settings.Schemes[0]));
        }
    }
}
