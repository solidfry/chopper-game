using System.Collections.Generic;
using Chopper.Simulation.City;
using UnityEngine;

namespace Chopper.Presentation.Effects
{
    /// <summary>
    /// The rubble of one ruin, one mesh in world size: a broken heap that closes the open top of each of its boxes
    /// (<see cref="CityRuinShape.Boxes"/>, the same boxes as its collision), and blocks on it and round its foot. Looks only.
    /// </summary>
    public sealed class RuinRubble
    {
        /// <summary>Size of a heap cell (m) and the most cells along a side.</summary>
        private const float Cell = 2.2f;
        private const int MaxCells = 26;
        /// <summary>The heap stays between this far under the cut and a little over it (m).</summary>
        private const float Low = 5.5f;
        private const float High = 1.8f;

        private readonly List<Vector3> _points = new();
        private readonly List<Vector2> _uvs = new();
        private readonly List<int> _triangles = new();

        /// <summary><paramref name="boxes"/> in building space.</summary>
        public Mesh Build(IReadOnlyList<RuinBox> boxes, int seed)
        {
            _points.Clear();
            _uvs.Clear();
            _triangles.Clear();
            var random = new System.Random(seed);
            foreach (var box in boxes)
            {
                var shift = new Vector2(Range(random, 0f, 500f), Range(random, 0f, 500f));
                Heap(box, shift, random);
                var area = box.Size.x * box.Size.z;
                var blocks = Mathf.Clamp(Mathf.RoundToInt(area / 22f), 2, 70);
                for (var i = 0; i < blocks; i++)
                {
                    var at = new Vector3(Range(random, -0.42f, 0.42f) * box.Size.x, 0f, Range(random, -0.42f, 0.42f) * box.Size.z);
                    Block(World(box, at) + Vector3.up * (HeapHeight(box, at.x, at.z, shift) + Range(random, -0.4f, 0.5f)), Mathf.Lerp(1f, 6.5f, Mathf.Pow((float)random.NextDouble(), 2.5f)), random);
                }
                // Round the foot: blocks that fell outside.
                if (box.Centre.y - box.Size.y * 0.5f > 1.5f) continue;
                var around = Mathf.Clamp(Mathf.RoundToInt((box.Size.x + box.Size.z) / 5f), 3, 16);
                for (var i = 0; i < around; i++)
                {
                    var alongX = random.NextDouble() < 0.5;
                    var side = random.NextDouble() < 0.5 ? -1f : 1f;
                    var out_ = Range(random, 0.5f, 4.5f);
                    var at = alongX
                        ? new Vector3(Range(random, -0.5f, 0.5f) * box.Size.x, 0f, side * (box.Size.z * 0.5f + out_))
                        : new Vector3(side * (box.Size.x * 0.5f + out_), 0f, Range(random, -0.5f, 0.5f) * box.Size.z);
                    Block(World(box, at) + Vector3.up * 0.2f, Range(random, 0.5f, 2.4f) * (1f - out_ * 0.1f), random);
                }
            }
            var mesh = new Mesh { name = "Ruin Rubble", hideFlags = HideFlags.DontSave };
            if (_points.Count > 65000) mesh.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
            mesh.SetVertices(_points);
            mesh.SetUVs(0, _uvs);
            mesh.SetTriangles(_triangles, 0);
            mesh.RecalculateNormals();
            mesh.RecalculateTangents();
            mesh.UploadMeshData(markNoLongerReadable: true);
            return mesh;
        }

        private static float Range(System.Random random, float min, float max) => min + (max - min) * (float)random.NextDouble();

        private static Vector3 World(in RuinBox box, Vector3 local) =>
            new Vector3(box.Centre.x, 0f, box.Centre.z) + Quaternion.Euler(0f, box.Yaw, 0f) * local;

        /// <summary>Height of the heap (building space) at a place in the box: wide mounds, then smaller ones (even roughness
        /// alone looks like cloth); low along the walls, because the walls are broken to different heights.</summary>
        private static float HeapHeight(in RuinBox box, float x, float z, Vector2 shift)
        {
            var mound = Mathf.PerlinNoise((x + shift.x) / 17f, (z + shift.y) / 17f) * 0.65f +
                        Mathf.PerlinNoise((x + shift.x) / 6f + 40f, (z + shift.y) / 6f) * 0.35f;
            var fromWall = Mathf.Min(box.Size.x * 0.5f - Mathf.Abs(x), box.Size.z * 0.5f - Mathf.Abs(z));
            var rise = Mathf.Clamp01((mound - 0.2f) * 1.6f) * Mathf.Lerp(0.2f, 1f, fromWall / 7f);
            var low = Mathf.Min(Low, box.Size.y * 0.6f);
            return box.Centre.y + box.Size.y * 0.5f - low + (low + High) * rise;
        }

        /// <summary>An uneven floor of slabs over the whole box, with its own vertices per triangle (hard edges).</summary>
        private void Heap(in RuinBox box, Vector2 shift, System.Random random)
        {
            var nx = Mathf.Clamp(Mathf.CeilToInt(box.Size.x / Cell), 1, MaxCells);
            var nz = Mathf.Clamp(Mathf.CeilToInt(box.Size.z / Cell), 1, MaxCells);
            var heights = new float[nx + 1, nz + 1];
            var shifts = new Vector2[nx + 1, nz + 1];
            for (var x = 0; x <= nx; x++)
            for (var z = 0; z <= nz; z++)
            {
                heights[x, z] = HeapHeight(box, (x / (float)nx - 0.5f) * box.Size.x, (z / (float)nz - 0.5f) * box.Size.z, shift) +
                                Range(random, -0.3f, 0.3f);
                // Uneven cells, but the border stays on the walls.
                shifts[x, z] = new Vector2(x == 0 || x == nx ? 0f : Range(random, -0.38f, 0.38f), z == 0 || z == nz ? 0f : Range(random, -0.38f, 0.38f));
            }
            for (var x = 0; x < nx; x++)
            for (var z = 0; z < nz; z++)
            {
                var a = At(box, x, z, nx, nz, heights, shifts);
                var b = At(box, x, z + 1, nx, nz, heights, shifts);
                var c = At(box, x + 1, z + 1, nx, nz, heights, shifts);
                var d = At(box, x + 1, z, nx, nz, heights, shifts);
                Triangle(a, b, c);
                Triangle(a, c, d);
            }
        }

        private static Vector3 At(in RuinBox box, int x, int z, int nx, int nz, float[,] heights, Vector2[,] shifts) =>
            World(box, new Vector3(((x + shifts[x, z].x) / nx - 0.5f) * box.Size.x, 0f, ((z + shifts[x, z].y) / nz - 0.5f) * box.Size.z)) + Vector3.up * heights[x, z];

        /// <summary>A tilted slab or chunk of concrete, about <paramref name="size"/> m long.</summary>
        private void Block(Vector3 at, float size, System.Random random)
        {
            var half = new Vector3(size * 0.5f, size * Range(random, 0.08f, 0.3f), size * Range(random, 0.25f, 0.5f));
            var turn = Quaternion.Euler(Range(random, -35f, 35f), Range(random, 0f, 360f), Range(random, -35f, 35f));
            Vector3 Corner(float x, float y, float z) => at + turn * new Vector3(x * half.x, y * half.y, z * half.z);
            Quad(Corner(-1, 1, -1), Corner(-1, 1, 1), Corner(1, 1, 1), Corner(1, 1, -1));
            Quad(Corner(-1, -1, 1), Corner(-1, -1, -1), Corner(1, -1, -1), Corner(1, -1, 1));
            Quad(Corner(-1, -1, -1), Corner(-1, 1, -1), Corner(1, 1, -1), Corner(1, -1, -1));
            Quad(Corner(1, -1, 1), Corner(1, 1, 1), Corner(-1, 1, 1), Corner(-1, -1, 1));
            Quad(Corner(-1, -1, 1), Corner(-1, 1, 1), Corner(-1, 1, -1), Corner(-1, -1, -1));
            Quad(Corner(1, -1, -1), Corner(1, 1, -1), Corner(1, 1, 1), Corner(1, -1, 1));
        }

        private void Quad(Vector3 a, Vector3 b, Vector3 c, Vector3 d)
        {
            Triangle(a, b, c);
            Triangle(a, c, d);
        }

        private void Triangle(Vector3 a, Vector3 b, Vector3 c)
        {
            var start = _points.Count;
            Point(a);
            Point(b);
            Point(c);
            _triangles.Add(start);
            _triangles.Add(start + 1);
            _triangles.Add(start + 2);
        }

        /// <summary>The texture repeats every 4 m; the height goes into it, so steep sides do not smear.</summary>
        private void Point(Vector3 p)
        {
            _points.Add(p);
            _uvs.Add(new Vector2(p.x + p.y * 0.7f, p.z + p.y * 0.7f) * 0.25f);
        }
    }
}
