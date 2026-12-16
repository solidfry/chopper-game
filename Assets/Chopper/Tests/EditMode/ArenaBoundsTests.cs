using Chopper.Simulation.Combat;
using NUnit.Framework;
using Unity.Mathematics;

namespace Chopper.Tests
{
    /// <summary>The combat area. The numbers are the city maps' box: street level is the bottom of it.</summary>
    public sealed class ArenaBoundsTests
    {
        private static readonly ArenaBounds City = new() { Center = new float3(0f, 450f, 0f), HalfExtents = new float3(1336f, 450f, 1336f) };

        [TestCase(70f, -0.4f, 580f, true, TestName = "A chopper on the ground at the nuke pad is inside")]
        [TestCase(70f, 899f, 580f, true, TestName = "Just under the top is inside")]
        [TestCase(70f, 901f, 580f, false, TestName = "Over the top is outside")]
        [TestCase(1337f, 100f, 0f, false, TestName = "Past the side is outside")]
        [TestCase(0f, -60f, 0f, false, TestName = "Fallen through the world is outside")]
        public void Contains(float x, float y, float z, bool inside) =>
            Assert.That(City.Contains(new float3(x, y, z)), Is.EqualTo(inside));
    }
}
