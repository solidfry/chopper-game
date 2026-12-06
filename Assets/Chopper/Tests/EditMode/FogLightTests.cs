using Chopper.Presentation.Visuals;
using NUnit.Framework;
using UnityEngine;

namespace Chopper.Tests
{
    /// <summary>The weather's fog colour is scaled by the light at that time of day (white fog at night, 6 Dec 2026).</summary>
    public sealed class FogLightTests
    {
        private static EnvironmentSettings.TimeOfDayLook Look(Color sky) => new() { AmbientSky = sky };

        [Test]
        public void NightFogGetsLittleLight()
        {
            Assert.Less(EnvironmentSystem.FogLight(Look(new Color(0.06f, 0.065f, 0.09f))), 0.2f);
        }

        [Test]
        public void DayFogGetsAboutFullLight()
        {
            Assert.AreEqual(1f, EnvironmentSystem.FogLight(Look(new Color(0.5f, 0.55f, 0.62f))), 0.15f);
        }

        [Test]
        public void NoLookKeepsTheColour()
        {
            Assert.AreEqual(1f, EnvironmentSystem.FogLight(null));
        }
    }
}
