using System;
using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;

namespace Chopper.Simulation.Ground
{
    /// <summary>A flat grid of square cells seen from above (x, z). Cell (0, 0) starts at <see cref="Origin"/>.</summary>
    public struct GroundGrid
    {
        public float2 Origin;
        public float CellSize;
        public int2 Size;

        public int Count => Size.x * Size.y;

        public bool Contains(int2 cell) => math.all(cell >= 0) && math.all(cell < Size);

        public int Index(int2 cell) => cell.x + Size.x * cell.y;

        public int2 CellOf(int index) => new(index % Size.x, index / Size.x);

        public int2 CellAt(float2 position) => (int2)math.floor((position - Origin) / CellSize);

        public float2 Centre(int2 cell) => Origin + ((float2)cell + 0.5f) * CellSize;

        /// <summary>A grid over a rectangle. When it would hold more than <paramref name="maxCells"/>, the cells get bigger.</summary>
        public static GroundGrid Over(float2 min, float2 max, float cellSize, int maxCells)
        {
            var extent = math.max(max - min, cellSize);
            var size = (int2)math.ceil(extent / cellSize);
            while ((long)size.x * size.y > maxCells)
            {
                cellSize *= 1.25f;
                size = (int2)math.ceil(extent / cellSize);
            }
            return new GroundGrid { Origin = min, CellSize = cellSize, Size = size };
        }
    }

    /// <summary>
    /// Where ground vehicles can drive (singleton, server only). Baked by <see cref="GroundNavBakeSystem"/>, which owns the
    /// array; read-only after that.
    /// </summary>
    public struct GroundNav : IComponentData
    {
        public GroundGrid Grid;
        /// <summary>Distance in cells to the nearest blocked cell: 0 = blocked, 1 = next to a blocked cell.</summary>
        [ReadOnly] public NativeArray<byte> Clearance;
    }

    /// <summary>
    /// The rules of the ground map and its path search. Pure and Burst friendly: it works on spans and the caller gives the
    /// work memory, so there are no allocations and the tests need no world.
    /// </summary>
    public static class GroundNavRules
    {
        /// <summary>The steepest ground a vehicle climbs, as rise over run (0.36 = 20 degrees).</summary>
        public const float MaxSlope = 0.36f;
        /// <summary>Cells closer to a wall than this cost more: paths keep to the middle of the street.</summary>
        public const int PreferredClearance = 3;
        /// <summary>Extra cost at a wall, fading to 0 at <see cref="PreferredClearance"/>. 1 = twice the length.</summary>
        private const float WallCost = 1.5f;
        private const float Diagonal = 1.41421356f;

        /// <summary>
        /// Fills <paramref name="clearance"/> from the ground heights. A cell is blocked when it has no ground (low is not a
        /// finite number), when the ground in it is uneven (a wall, a car), or when the step to a neighbour is too steep.
        /// Cells that are 0 in <paramref name="open"/> (lava) are blocked too. <paramref name="queue"/> = work memory, one
        /// entry per cell.
        /// </summary>
        public static void BuildClearance(in GroundGrid grid, ReadOnlySpan<float> low, ReadOnlySpan<float> high,
            ReadOnlySpan<byte> open, Span<byte> clearance, Span<int> queue)
        {
            var maxStep = grid.CellSize * MaxSlope;
            int head = 0, tail = 0;
            for (var i = 0; i < grid.Count; i++)
            {
                var blocked = open[i] == 0 || !math.isfinite(low[i]) || high[i] - low[i] > maxStep;
                var cell = grid.CellOf(i);
                for (var dz = -1; dz <= 1 && !blocked; dz++)
                for (var dx = -1; dx <= 1 && !blocked; dx++)
                {
                    if (dx == 0 && dz == 0) continue;
                    var next = cell + new int2(dx, dz);
                    // The edge of the map is not a wall; the path search cannot leave the grid.
                    if (!grid.Contains(next)) continue;
                    var other = low[grid.Index(next)];
                    var limit = dx != 0 && dz != 0 ? maxStep * Diagonal : maxStep;
                    blocked = !math.isfinite(other) || math.abs(other - low[i]) > limit;
                }
                clearance[i] = blocked ? (byte)0 : byte.MaxValue;
                if (blocked) queue[tail++] = i;
            }

            // Breadth first from the blocked cells: each cell enters the queue once.
            while (head < tail)
            {
                var i = queue[head++];
                var distance = math.min(clearance[i] + 1, byte.MaxValue);
                var cell = grid.CellOf(i);
                for (var dz = -1; dz <= 1; dz++)
                for (var dx = -1; dx <= 1; dx++)
                {
                    var next = cell + new int2(dx, dz);
                    if (!grid.Contains(next)) continue;
                    var n = grid.Index(next);
                    if (clearance[n] <= distance) continue;
                    clearance[n] = (byte)distance;
                    queue[tail++] = n;
                }
            }
        }

        /// <summary>The nearest cell a vehicle can stand on, within <paramref name="radius"/> cells. -1 = none.</summary>
        public static int Nearest(in GroundGrid grid, ReadOnlySpan<byte> clearance, float2 position, int radius)
        {
            var centre = grid.CellAt(position);
            var best = -1;
            var bestDistance = float.MaxValue;
            for (var dz = -radius; dz <= radius; dz++)
            for (var dx = -radius; dx <= radius; dx++)
            {
                var cell = centre + new int2(dx, dz);
                if (!grid.Contains(cell)) continue;
                var index = grid.Index(cell);
                if (clearance[index] == 0) continue;
                var distance = math.distancesq(grid.Centre(cell), position);
                if (distance >= bestDistance) continue;
                bestDistance = distance;
                best = index;
            }
            return best;
        }

        /// <summary>
        /// A* between two open cells (8 neighbours, no cutting of corners). On success <paramref name="path"/> holds the
        /// waypoints after the start, the goal last, without those a straight drive can skip.
        /// </summary>
        /// <returns>The number of waypoints; 0 = no way there, or more waypoints than <paramref name="path"/> can hold.</returns>
        public static int FindPath(in GroundGrid grid, ReadOnlySpan<byte> clearance, int start, int goal,
            in GroundSearchMemory memory, Span<float2> path)
        {
            if (start < 0 || goal < 0 || clearance[start] == 0 || clearance[goal] == 0) return 0;
            if (start == goal)
            {
                path[0] = grid.Centre(grid.CellOf(goal));
                return 1;
            }

            var cost = memory.Cost;
            var parent = memory.Parent;
            var open = new OpenList(memory.Heap, memory.Slot, memory.Score);
            for (var i = 0; i < grid.Count; i++) cost[i] = float.MaxValue;
            open.Clear(grid.Count);

            var goalCell = grid.CellOf(goal);
            cost[start] = 0f;
            parent[start] = -1;
            open.Push(start, Heuristic(grid.CellOf(start), goalCell));

            while (open.Count > 0)
            {
                var current = open.Pop();
                if (current == goal) return Simplify(grid, clearance, goal, parent, memory.Heap, path);
                var cell = grid.CellOf(current);
                for (var dz = -1; dz <= 1; dz++)
                for (var dx = -1; dx <= 1; dx++)
                {
                    if (dx == 0 && dz == 0) continue;
                    var next = cell + new int2(dx, dz);
                    if (!grid.Contains(next)) continue;
                    var n = grid.Index(next);
                    if (clearance[n] == 0) continue;
                    var diagonal = dx != 0 && dz != 0;
                    if (diagonal && (clearance[grid.Index(new int2(next.x, cell.y))] == 0 ||
                                     clearance[grid.Index(new int2(cell.x, next.y))] == 0)) continue;

                    var crowd = math.saturate((PreferredClearance - clearance[n]) / (PreferredClearance - 1f));
                    var total = cost[current] + (diagonal ? Diagonal : 1f) * (1f + WallCost * crowd);
                    if (total >= cost[n]) continue;
                    cost[n] = total;
                    parent[n] = current;
                    open.Push(n, total + Heuristic(next, goalCell));
                }
            }
            return 0;
        }

        /// <summary>Distance on the grid (cells) when nothing is in the way: never more than the true cost.</summary>
        private static float Heuristic(int2 from, int2 to)
        {
            var d = math.abs(from - to);
            return math.max(d.x, d.y) + (Diagonal - 1f) * math.min(d.x, d.y);
        }

        /// <summary>
        /// Drops waypoints that a straight drive can skip. A short cut may not go closer to a wall than the searched path
        /// did, so the vehicle still keeps to the middle of the street.
        /// </summary>
        private static int Simplify(in GroundGrid grid, ReadOnlySpan<byte> clearance, int goal, ReadOnlySpan<int> parent,
            Span<int> cells, Span<float2> path)
        {
            var length = 0;
            for (var i = goal; i >= 0; i = parent[i]) cells[length++] = i;
            for (int a = 0, b = length - 1; a < b; a++, b--) (cells[a], cells[b]) = (cells[b], cells[a]);

            var count = 0;
            var anchor = 0;
            while (anchor < length - 1)
            {
                var reach = anchor + 1;
                var tightest = math.min(math.min((int)clearance[cells[anchor]], clearance[cells[reach]]), PreferredClearance);
                for (var i = anchor + 2; i < length; i++)
                {
                    tightest = math.min(tightest, clearance[cells[i]]);
                    if (!LineClear(grid, clearance, cells[anchor], cells[i], tightest)) break;
                    reach = i;
                }
                if (count == path.Length) return 0;
                path[count++] = grid.Centre(grid.CellOf(cells[reach]));
                anchor = reach;
            }
            return count;
        }

        /// <summary>True when every point between two cell centres has at least <paramref name="least"/> clearance.</summary>
        public static bool LineClear(in GroundGrid grid, ReadOnlySpan<byte> clearance, int from, int to, int least)
        {
            var a = grid.Centre(grid.CellOf(from));
            var b = grid.Centre(grid.CellOf(to));
            var steps = math.max((int)math.ceil(math.distance(a, b) / (grid.CellSize * 0.25f)), 1);
            for (var i = 0; i <= steps; i++)
                if (clearance[grid.Index(grid.CellAt(math.lerp(a, b, (float)i / steps)))] < least) return false;
            return true;
        }

        /// <summary>The open cells of a search, cheapest first: a binary heap that holds each cell at most once.</summary>
        private ref struct OpenList
        {
            private readonly Span<int> _heap;
            private readonly Span<int> _slot;
            private readonly Span<float> _score;
            public int Count;

            public OpenList(Span<int> heap, Span<int> slot, Span<float> score)
            {
                _heap = heap;
                _slot = slot;
                _score = score;
                Count = 0;
            }

            public void Clear(int cells)
            {
                for (var i = 0; i < cells; i++) _slot[i] = -1;
            }

            /// <summary>Adds a cell, or moves it forward when it is in the list with a higher score.</summary>
            public void Push(int cell, float score)
            {
                var at = _slot[cell];
                if (at < 0) at = Count++;
                _score[cell] = score;
                while (at > 0)
                {
                    var up = (at - 1) / 2;
                    if (_score[_heap[up]] <= score) break;
                    Place(_heap[up], at);
                    at = up;
                }
                Place(cell, at);
            }

            public int Pop()
            {
                var top = _heap[0];
                _slot[top] = -1;
                Count--;
                if (Count == 0) return top;
                var last = _heap[Count];
                var at = 0;
                while (true)
                {
                    var child = at * 2 + 1;
                    if (child >= Count) break;
                    if (child + 1 < Count && _score[_heap[child + 1]] < _score[_heap[child]]) child++;
                    if (_score[_heap[child]] >= _score[last]) break;
                    Place(_heap[child], at);
                    at = child;
                }
                Place(last, at);
                return top;
            }

            private void Place(int cell, int at)
            {
                _heap[at] = cell;
                _slot[cell] = at;
            }
        }
    }

    /// <summary>Work memory for <see cref="GroundNavRules.FindPath"/>: one entry per cell of the grid in each span.</summary>
    public ref struct GroundSearchMemory
    {
        public Span<float> Cost;
        public Span<float> Score;
        public Span<int> Parent;
        public Span<int> Heap;
        public Span<int> Slot;
    }
}
