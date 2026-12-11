using Unity.Burst;
using Unity.Collections;
using Unity.Entities;
using Unity.Jobs;
using Unity.Mathematics;

namespace Chopper.Simulation.Bots
{
    /// <summary>
    /// Runs the bots' path searches on a worker thread, one at a time: a long search in a city is up to 12 ms, too much for
    /// the main thread (profiled 11 Dec 2026). A bot asks (<see cref="Request"/>), flies its old path, and takes the result a
    /// tick or two later (<see cref="TryTake"/>). One per bot system; it travels in <see cref="BotFrame"/>.
    /// <para>Each update: <see cref="Begin"/>, the bots, <see cref="End"/>. The grid's owner waits for a running search
    /// before it frees the grid (<see cref="NavGridReader"/>).</para>
    /// </summary>
    public struct BotPathPlanner
    {
        private NativeList<float3> _path;
        private NativeReference<NavPathStatus> _status;
        private JobHandle _job;
        private Entity _bot;
        private float3 _goal;
        private bool _running;
        private bool _ready;

        public static BotPathPlanner Create() => new()
        {
            _path = new NativeList<float3>(32, Allocator.Persistent),
            _status = new NativeReference<NavPathStatus>(Allocator.Persistent),
        };

        public void Dispose()
        {
            _job.Complete();
            if (_path.IsCreated) _path.Dispose();
            if (_status.IsCreated) _status.Dispose();
        }

        /// <summary>The running search (default when none): the grid must outlive it.</summary>
        public JobHandle Running => _running ? _job : default;

        /// <summary>Start of an update: a search that is done becomes ready to take.</summary>
        public void Begin()
        {
            if (!_running || !_job.IsCompleted) return;
            _job.Complete();
            _running = false;
            _ready = true;
        }

        /// <summary>End of an update: a result nobody took (its bot died or left) is dropped, so the next bot can ask.</summary>
        public void End() => _ready = false;

        /// <summary>Starts a search when none is running and no result waits. False = busy: ask again next update.</summary>
        public bool Request(Entity bot, BlobAssetReference<NavGridBlob> grid, float3 start, float3 goal, in NavQuery query)
        {
            if (_running || _ready) return false;
            _bot = bot;
            _goal = goal;
            _running = true;
            _job = new SearchJob { Grid = grid, Start = start, Goal = goal, Query = query, Path = _path, Status = _status }.Schedule();
            JobHandle.ScheduleBatchedJobs();
            return true;
        }

        /// <summary>The result for this bot, once. <paramref name="path"/> is valid until the next request.</summary>
        public bool TryTake(Entity bot, out NavPathStatus status, out float3 goal, out NativeArray<float3> path)
        {
            status = NavPathStatus.None;
            goal = _goal;
            path = default;
            if (!_ready || _bot != bot) return false;
            _ready = false;
            status = _status.Value;
            path = _path.AsArray();
            return true;
        }

        [BurstCompile]
        private struct SearchJob : IJob
        {
            [ReadOnly] public BlobAssetReference<NavGridBlob> Grid;
            public float3 Start;
            public float3 Goal;
            public NavQuery Query;
            public NativeList<float3> Path;
            public NativeReference<NavPathStatus> Status;

            public void Execute() => Status.Value = NavPathfinder.FindPath(ref Grid.Value, Start, Goal, Query, ref Path);
        }
    }

    /// <summary>On the <see cref="NavGrid"/> entity: the search that reads the grid now. Wait for it before the grid is freed.</summary>
    public struct NavGridReader : IComponentData
    {
        public JobHandle Job;
    }
}
