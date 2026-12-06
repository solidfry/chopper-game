using Chopper.Presentation.Hud;
using NUnit.Framework;
using UnityEngine;

namespace Chopper.Tests
{
    public sealed class HudSphereFrameTests
    {
        private const float Frame = 16f / 9f;

        [Test]
        public void AtSixteenByNineTheFrameCutIsTheScreenCut()
        {
            var screen = HudSphere.Inset(0.5f, Frame);
            var framed = HudSphere.FrameInset(0.5f, Frame, Frame);
            Assert.AreEqual(screen.y, framed.y, 1e-5f);
        }

        [Test]
        public void OnAVeryWideScreenTheFrameCutIsSmaller()
        {
            var screen = HudSphere.Inset(0.5f, 32f / 9f);
            var framed = HudSphere.FrameInset(0.5f, 32f / 9f, Frame);
            Assert.Greater(framed.y, 0f);
            Assert.Less(framed.y, screen.y);
        }

        [Test]
        public void FlatLookHasNoCut()
        {
            // Only y is used (the dock's lift); x is the frame's own edge, which the safe frame margins handle.
            Assert.AreEqual(0f, HudSphere.FrameInset(0f, 3f, Frame).y, 1e-6f);
        }
    }
}
