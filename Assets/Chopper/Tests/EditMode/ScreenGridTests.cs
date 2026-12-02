using System.IO;
using Chopper.Presentation.Bridge;
using Chopper.UI;
using NUnit.Framework;
using UnityEngine;

namespace Chopper.Tests
{
    /// <summary>The home dot grid's cell, made in code so the gap can change (<see cref="ScreenGridBinding.Draw"/>).</summary>
    public sealed class ScreenGridTests
    {
        private const string CellPath = "Assets/Chopper/UI/Transitions/LcdCell.png";

        [Test]
        public void TheDefaultGapMakesTheSameCellAsTheTheme()
        {
            var asset = new Texture2D(2, 2);
            var made = new Texture2D(32, 32, TextureFormat.RGBA32, true);
            try
            {
                Assert.That(asset.LoadImage(File.ReadAllBytes(CellPath)), Is.True);
                Assert.That(asset.width, Is.EqualTo(32));
                ScreenGridBinding.Draw(made, ScreenGridOption.DefaultGap);
                var want = asset.GetPixels32();
                var got = made.GetPixels32();
                for (var i = 0; i < want.Length; i++)
                    Assert.That(Mathf.Abs(want[i].a - got[i].a), Is.LessThanOrEqualTo(4), $"pixel {i % 32}, {i / 32}");
            }
            finally
            {
                Object.DestroyImmediate(asset);
                Object.DestroyImmediate(made);
            }
        }

        [Test]
        public void ALargerGapMakesSmallerDots()
        {
            var cell = new Texture2D(32, 32, TextureFormat.RGBA32, true);
            try
            {
                ScreenGridBinding.Draw(cell, 0f);
                var touching = Clear(cell);
                ScreenGridBinding.Draw(cell, 0.5f);
                var half = Clear(cell);
                Assert.That(half, Is.LessThan(touching));
                Assert.That(cell.GetPixel(16, 16).a, Is.EqualTo(0f), "the dot centre shows the picture");
                Assert.That(cell.GetPixel(0, 0).a, Is.EqualTo(1f), "the corner is gap");
            }
            finally
            {
                Object.DestroyImmediate(cell);
            }
        }

        private static int Clear(Texture2D cell)
        {
            var count = 0;
            foreach (var pixel in cell.GetPixels32())
                if (pixel.a < 128) count++;
            return count;
        }
    }
}
