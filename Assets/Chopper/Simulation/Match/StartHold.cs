using Chopper.Simulation.Flight;
using Unity.Burst;
using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;
using Unity.Physics;

namespace Chopper.Simulation.Match
{
    /// <summary>
    /// On every chopper: the match start countdown (<see cref="MatchPhase.Countdown"/>; owner, 13 Dec 2026). Until
    /// <see cref="Until"/> the chopper cannot fly, fire or use items (<see cref="StartHoldSystem"/>) while its rotor spins
    /// up. The server sets it once at spawn as a tick, so the owner's prediction lets go on the same tick as the server.
    /// </summary>
    public struct StartHold : IComponentData
    {
        /// <summary>The rotor spins up in <see cref="SpinSeconds"/> and is at flight speed this long before the end.</summary>
        public const float SpinSeconds = 7f, FullSpeedBefore = 1f;

        /// <summary>The first free tick. Invalid (default) = no hold.</summary>
        [GhostField] public NetworkTick Until;
        /// <summary>Stands on its gear: the rotor starts from rest. False: no flat ground at the spawn, it hovers.</summary>
        [GhostField] public bool OnGround;

        /// <summary>Seconds left at <paramref name="now"/>; 0 = free.</summary>
        public readonly float SecondsLeft(NetworkTick now, float tickSeconds)
        {
            if (!Until.IsValid || !now.IsValid || !Until.IsNewerThan(now)) return 0f;
            return Until.TicksSince(now) * tickSeconds;
        }

        /// <summary>Rotor speed, 0 (still) to 1 (flight speed), with <paramref name="secondsLeft"/> on the countdown.</summary>
        public readonly float RotorSpeed(float secondsLeft)
        {
            if (!OnGround || secondsLeft <= FullSpeedBefore) return 1f;
            return math.smoothstep(0f, 1f, math.saturate((SpinSeconds + FullSpeedBefore - secondsLeft) / SpinSeconds));
        }

        /// <summary>What a held pilot may still do: lights and the choice of the pylon weapon.</summary>
        public static ChopperInput Held(in ChopperInput input) => new()
        {
            CyclePylon = input.CyclePylon,
            SelectPylon = input.SelectPylon,
            Lights = input.Lights,
        };
    }

    /// <summary>Seconds and ticks of the match start countdown.</summary>
    public static class StartClock
    {
        /// <summary>Seconds of one simulation tick (<paramref name="rate"/> not set: netcode's default rate).</summary>
        public static float TickSeconds(ClientServerTickRate rate)
        {
            rate.ResolveDefaults();
            return 1f / rate.SimulationTickRate;
        }

        /// <summary>The tick <paramref name="seconds"/> after <paramref name="now"/>.</summary>
        public static NetworkTick After(NetworkTick now, float seconds, float tickSeconds)
        {
            if (!now.IsValid || seconds <= 0f) return NetworkTick.Invalid;
            now.Add((uint)math.ceil(seconds / tickSeconds));
            return now;
        }
    }

    /// <summary>
    /// Server and owner prediction: clears the flight and weapon input of a chopper on <see cref="StartHold"/>, after the
    /// commands (or the bot: <see cref="Bots.ServerBotSystem"/> runs before this) wrote it and before the fixed step reads it.
    /// </summary>
    [BurstCompile]
    [WorldSystemFilter(WorldSystemFilterFlags.ClientSimulation | WorldSystemFilterFlags.ServerSimulation)]
    [UpdateInGroup(typeof(PredictedSimulationSystemGroup), OrderFirst = true)]
    [UpdateAfter(typeof(CopyCommandBufferToInputSystemGroup))]
    [UpdateBefore(typeof(PredictedFixedStepSimulationSystemGroup))]
    public partial struct StartHoldSystem : ISystem
    {
        [BurstCompile]
        public void OnCreate(ref SystemState state)
        {
            state.RequireForUpdate<NetworkTime>();
        }

        [BurstCompile]
        public void OnUpdate(ref SystemState state)
        {
            var now = SystemAPI.GetSingleton<NetworkTime>().ServerTick;
            foreach (var (input, hold) in SystemAPI.Query<RefRW<ChopperInput>, RefRO<StartHold>>().WithAll<Simulate>())
                if (hold.ValueRO.SecondsLeft(now, 1f) > 0f) input.ValueRW = StartHold.Held(input.ValueRO);
        }
    }

    /// <summary>One piece of a lava centre line (<see cref="Visuals.LavaPath"/>), seen from above.</summary>
    public struct LavaSegment
    {
        public float2 A, B;
        public float HalfWidth;

        public readonly bool Near(float2 point, float margin)
        {
            var line = B - A;
            var along = math.saturate(math.dot(point - A, line) / math.max(math.lengthsq(line), 1e-6f));
            return math.distance(point, A + line * along) < HalfWidth + margin;
        }
    }

    /// <summary>
    /// Server: the place on the ground where a chopper waits for the match start. Spawn points are in the air, so this
    /// looks below the point and on rings round it for flat, open ground (or a roof) in the arena and away from lava.
    /// </summary>
    public struct StartGround
    {
        private const int Rings = 12, Directions = 12;
        private const float RingStep = 12f;
        /// <summary>The ground is measured on a square of this half size; its height may differ by <see cref="MaxStep"/>, m.</summary>
        private const float Footprint = 3.5f, MaxStep = 0.4f;
        /// <summary>No wall in this sphere, its centre this high over the ground (rotors are up to 14 m across).</summary>
        private const float ClearRadius = 8f, ClearHeight = 9f;
        /// <summary>Distance to the next chopper, m.</summary>
        private const float Spacing = 24f;
        private const float LavaMargin = 15f;
        private const float Reach = 1000f, Sky = 300f;
        /// <summary>The gear starts this far over the highest ground below it and settles.</summary>
        private const float Settle = 0.1f;
        /// <summary>Free space round the chopper's body, m.</summary>
        private const float BodyMargin = 0.5f;

        public CollisionWorld World;
        public bool HasBounds;
        public Combat.ArenaBounds Bounds;
        public NativeArray<LavaSegment> Lava;
        /// <summary>The other choppers.</summary>
        public NativeArray<float3> Taken;

        /// <summary>
        /// Moves <paramref name="position"/> to the ground. <paramref name="body"/> = the chopper's collider box,
        /// <paramref name="rotation"/> = its level heading. <paramref name="exact"/>: a made landing bay, only the ground
        /// right below is used, with no checks. False = no good ground; the position does not change.
        /// </summary>
        public readonly bool Find(ref float3 position, quaternion rotation, in Aabb body, bool exact)
        {
            for (var ring = 0; ring <= (exact ? 0 : Rings); ring++)
                for (var d = 0; d < (ring == 0 ? 1 : Directions); d++)
                {
                    math.sincos(math.PI2 * d / Directions, out var sin, out var cos);
                    var from = position + new float3(sin, 0f, cos) * (ring * RingStep);
                    if (!exact && !Free(from)) continue;
                    if (!Ground(from, out var low)) continue;
                    var high = low;
                    if (!exact && !Flat(from, ref low, ref high)) continue;
                    var place = new float3(from.x, high - body.Min.y + Settle, from.z);
                    if (!exact && !(InArena(place, low) && Open(place, high) && Fits(place, rotation, body))) continue;
                    position = place;
                    return true;
                }
            return false;
        }

        /// <summary>The whole footprint is inside the arena (its floor is above the lava channels).</summary>
        private readonly bool InArena(float3 place, float low) =>
            !HasBounds || Bounds.Contains(place) && Bounds.Contains(new float3(place.x, low, place.z));

        private readonly bool Ground(float3 from, out float y)
        {
            var distance = Session.SpawnProbe.StaticHit(World, from, from - new float3(0f, Reach, 0f));
            y = from.y - distance;
            return !float.IsPositiveInfinity(distance);
        }

        private readonly bool Flat(float3 from, ref float low, ref float high)
        {
            for (var x = -1; x <= 1; x++)
                for (var z = -1; z <= 1; z++)
                {
                    if (!Ground(from + new float3(x, 0f, z) * Footprint, out var y)) return false;
                    low = math.min(low, y);
                    high = math.max(high, y);
                    if (high - low > MaxStep) return false;
                }
            return true;
        }

        private readonly bool Open(float3 place, float ground)
        {
            var above = new float3(place.x, ground + 1f, place.z);
            var centre = new float3(place.x, ground + ClearHeight, place.z);
            return float.IsPositiveInfinity(Session.SpawnProbe.StaticHit(World, above, above + new float3(0f, Sky, 0f))) &&
                   float.IsPositiveInfinity(Session.SpawnProbe.WallDistance(World, centre, ClearRadius));
        }

        /// <summary>Nothing static in the body's box: physics throws out a chopper that starts inside something.</summary>
        private readonly bool Fits(float3 place, quaternion rotation, in Aabb body)
        {
            var half = body.Extents * 0.5f + new float3(BodyMargin, 0f, BodyMargin);
            var hits = new NativeList<DistanceHit>(8, Allocator.Temp);
            var free = true;
            if (World.OverlapBox(place + math.rotate(rotation, body.Center), rotation, half, ref hits, CollisionFilter.Default))
                foreach (var hit in hits)
                    if (hit.RigidBodyIndex >= World.NumDynamicBodies) free = false;
            hits.Dispose();
            return free;
        }

        private readonly bool Free(float3 place)
        {
            for (var i = 0; i < Taken.Length; i++)
                if (math.distancesq(Taken[i].xz, place.xz) < Spacing * Spacing) return false;
            for (var i = 0; i < Lava.Length; i++)
                if (Lava[i].Near(place.xz, LavaMargin)) return false;
            return true;
        }
    }
}
