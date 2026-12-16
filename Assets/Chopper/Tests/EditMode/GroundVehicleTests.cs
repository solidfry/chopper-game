using Chopper.Simulation.Ground;
using NUnit.Framework;
using Unity.Mathematics;

namespace Chopper.Tests
{
    /// <summary>The ground map, its path search and the driving rules (<see cref="GroundNavRules"/>, <see cref="GroundDrive"/>).</summary>
    public sealed class GroundVehicleTests
    {
        private const float Cell = 4f;

        private static readonly GroundVehicle Vehicle = new()
        {
            MaxSpeed = 8f, Acceleration = 2.5f, Braking = 6f, TurnRate = math.radians(40f), FightSpeed = 0.4f,
        };

        /// <summary>A 40 x 40 map from a height function (cell x, cell z); NaN = no ground.</summary>
        private static byte[] Map(out GroundGrid grid, System.Func<int, int, float> height, System.Func<int, int, bool> lava = null)
        {
            grid = GroundGrid.Over(new float2(-80f), new float2(80f), Cell, 100_000);
            Assert.AreEqual(new int2(40, 40), grid.Size);
            var low = new float[grid.Count];
            var open = new byte[grid.Count];
            for (var i = 0; i < grid.Count; i++)
            {
                var cell = grid.CellOf(i);
                low[i] = height(cell.x, cell.y);
                open[i] = lava != null && lava(cell.x, cell.y) ? (byte)0 : (byte)1;
            }
            var clearance = new byte[grid.Count];
            GroundNavRules.BuildClearance(grid, low, low, open, clearance, new int[grid.Count]);
            return clearance;
        }

        private static float2[] Path(in GroundGrid grid, byte[] clearance, int2 from, int2 to)
        {
            var memory = new GroundSearchMemory
            {
                Cost = new float[grid.Count], Score = new float[grid.Count],
                Parent = new int[grid.Count], Heap = new int[grid.Count], Slot = new int[grid.Count],
            };
            var points = new float2[64];
            var count = GroundNavRules.FindPath(grid, clearance, grid.Index(from), grid.Index(to), memory, points);
            System.Array.Resize(ref points, count);
            return points;
        }

        private static void AssertOpen(in GroundGrid grid, byte[] clearance, int2 from, float2[] path)
        {
            var last = grid.Index(from);
            foreach (var point in path)
            {
                var next = grid.Index(grid.CellAt(point));
                Assert.IsTrue(GroundNavRules.LineClear(grid, clearance, last, next, 1), $"blocked before {point}");
                last = next;
            }
        }

        [Test]
        public void Grid_GrowsItsCellsToStayUnderTheLimit()
        {
            var grid = GroundGrid.Over(float2.zero, new float2(4000f, 4000f), Cell, 10_000);
            Assert.LessOrEqual(grid.Count, 10_000);
            Assert.GreaterOrEqual(grid.Size.x * grid.CellSize, 4000f);
        }

        [Test]
        public void Clearance_WallIsClosedAndCountsUpAwayFromIt()
        {
            var clearance = Map(out var grid, (x, z) => x == 20 ? 12f : 0f);
            Assert.AreEqual(0, clearance[grid.Index(new int2(20, 10))], "wall");
            Assert.AreEqual(0, clearance[grid.Index(new int2(19, 10))], "next to the wall: the step is too high");
            Assert.AreEqual(1, clearance[grid.Index(new int2(18, 10))]);
            Assert.AreEqual(4, clearance[grid.Index(new int2(15, 10))]);
        }

        [Test]
        public void Clearance_SlopeLimit()
        {
            var gentle = Map(out var grid, (x, z) => x * Cell * 0.2f);
            Assert.Greater(gentle[grid.Index(new int2(20, 20))], 0);
            var steep = Map(out grid, (x, z) => x * Cell * 0.6f);
            Assert.AreEqual(0, steep[grid.Index(new int2(20, 20))]);
        }

        [Test]
        public void Clearance_NoGroundAndLavaAreClosed()
        {
            var clearance = Map(out var grid, (x, z) => x < 5 ? float.PositiveInfinity : 0f, (x, z) => x == 30);
            Assert.AreEqual(0, clearance[grid.Index(new int2(2, 20))]);
            Assert.AreEqual(0, clearance[grid.Index(new int2(30, 20))]);
            Assert.AreEqual(1, clearance[grid.Index(new int2(31, 20))]);
        }

        [Test]
        public void Path_OpenGroundIsOneStraightDrive()
        {
            var clearance = Map(out var grid, (x, z) => 0f);
            var path = Path(grid, clearance, new int2(3, 3), new int2(35, 20));
            Assert.AreEqual(1, path.Length);
            Assert.AreEqual(grid.Centre(new int2(35, 20)), path[0]);
        }

        [Test]
        public void Path_GoesThroughTheGap()
        {
            var clearance = Map(out var grid, (x, z) => x == 20 && (z < 28 || z > 34) ? 12f : 0f);
            var from = new int2(5, 5);
            var path = Path(grid, clearance, from, new int2(35, 5));
            Assert.Greater(path.Length, 1);
            AssertOpen(grid, clearance, from, path);
            Assert.AreEqual(grid.Centre(new int2(35, 5)), path[^1]);
        }

        [Test]
        public void Path_NoneThroughAClosedWall()
        {
            var clearance = Map(out var grid, (x, z) => x == 20 ? 12f : 0f);
            Assert.AreEqual(0, Path(grid, clearance, new int2(5, 5), new int2(35, 5)).Length);
        }

        [Test]
        public void Nearest_FindsTheStreetBesideABuilding()
        {
            var clearance = Map(out var grid, (x, z) => x is >= 10 and <= 14 && z is >= 10 and <= 14 ? math.INFINITY : 0f);
            var cell = GroundNavRules.Nearest(grid, clearance, grid.Centre(new int2(12, 11)), 8);
            Assert.Greater(cell, -1);
            Assert.Greater(clearance[cell], 0);
            Assert.AreEqual(-1, GroundNavRules.Nearest(grid, clearance, grid.Centre(new int2(12, 12)), 1));
        }

        /// <summary>The drive follows a path round a wall: it arrives, stays off closed cells, and does not circle.</summary>
        [TestCase(1f)]
        [TestCase(0.4f)]
        public void Drive_FollowsAPathAndStops(float speedScale)
        {
            var clearance = Map(out var grid, (x, z) => x == 20 && (z < 28 || z > 34) ? 12f : 0f);
            var from = new int2(5, 5);
            var path = Path(grid, clearance, from, new int2(35, 5));
            var position = grid.Centre(from);
            var state = new GroundDriveState { Yaw = math.PI }; // it starts with its back to the path
            const float deltaTime = 1f / 60f;
            var index = 0;
            var time = 0f;
            while (index < path.Length && time < 180f)
            {
                var end = index == path.Length - 1;
                position += GroundDrive.Step(ref state, Vehicle, position, path[index], end, speedScale, deltaTime);
                Assert.Greater(clearance[grid.Index(grid.CellAt(position))], 0, $"on a closed cell at {position}, {time} s");
                Assert.LessOrEqual(state.Speed, Vehicle.MaxSpeed * speedScale + 1e-3f);
                if (math.distance(position, path[index]) < GroundDrive.ReachDistance) index++;
                time += deltaTime;
            }
            Assert.AreEqual(path.Length, index, $"not there after {time} s, at {position}");
            for (var i = 0; i < 120; i++) position += GroundDrive.Roll(ref state, Vehicle, 0f, deltaTime);
            Assert.AreEqual(0f, state.Speed, 1e-4f);
            Assert.Less(math.distance(position, path[^1]), GroundDrive.ReachDistance + 0.5f);
        }

        [Test]
        public void TurnTo_TakesTheShortWay()
        {
            Assert.AreEqual(math.radians(20f), GroundDrive.TurnTo(math.radians(350f), new float2(math.sin(math.radians(10f)), math.cos(math.radians(10f)))), 1e-4f);
            Assert.AreEqual(math.radians(-90f), GroundDrive.TurnTo(0f, new float2(-1f, 0f)), 1e-4f);
        }

        [Test]
        public void Rotation_FollowsTheSlope()
        {
            // Ground that rises 1 m over 4 m along +z.
            var up = GroundDrive.GroundNormal(new float3(0, 1, 2), new float3(0, 0, -2), new float3(-1, 0.5f, 0), new float3(1, 0.5f, 0));
            Assert.Greater(up.y, 0.9f);
            var forward = math.mul(GroundDrive.Rotation(0f, up), new float3(0f, 0f, 1f));
            Assert.AreEqual(0.25f, forward.y / forward.z, 1e-3f);
            Assert.AreEqual(0f, forward.x, 1e-4f);
        }

        [Test]
        public void WheelSpeed_IsSlowerOnTheInsideOfATurn()
        {
            Assert.AreEqual(5f, GroundDrive.WheelSpeed(5f, 0f, 1.25f));
            Assert.Less(GroundDrive.WheelSpeed(5f, 1f, 1.25f), GroundDrive.WheelSpeed(5f, 1f, -1.25f));
            // On the spot the two sides go opposite ways.
            Assert.AreEqual(-GroundDrive.WheelSpeed(0f, 1f, -1.25f), GroundDrive.WheelSpeed(0f, 1f, 1.25f));
        }

        [Test]
        public void RingPoints_AreOnTheRing()
        {
            var centre = new float2(100f, -50f);
            for (var i = 0; i < 8; i++)
                Assert.AreEqual(150f, math.distance(centre, GroundDrive.RingPoint(centre, 150f, i, 8)), 1e-2f);
        }
    }
}
