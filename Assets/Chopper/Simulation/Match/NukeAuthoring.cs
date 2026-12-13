using Chopper.Simulation.Combat;
using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;
using UnityEngine;

namespace Chopper.Simulation.Match
{
    /// <summary>Server only: the chopper that holds the nuke (Entity.Null = nobody).</summary>
    public struct NukeCarrier : IComponentData
    {
        public Entity Chopper;
        /// <summary>The chopper whose hook timer runs (<see cref="NukeRules.TickHook"/>).</summary>
        public Entity Hooking;
    }

    /// <summary>
    /// A chopper's nuke hook, from its loadout (<see cref="Loadout.LoadoutBuilder"/>): seconds to hook a free nuke while
    /// in reach, the reach, and its top speed while carrying. The Heavy Winch (Lifter) makes all three better.
    /// </summary>
    public struct NukeHookConfig : IComponentData
    {
        /// <summary>Without a winch (owner, 20 Nov: 5 to 10 s; the winch gives the 5).</summary>
        public const float BaseSeconds = 10f;
        /// <summary>Owner, 25 Nov: pick-up zone 2x larger (was 12 m).</summary>
        public const float BaseRange = 24f;
        /// <summary>Top speed while carrying without a winch (step 3 applies it).</summary>
        public const float BaseCarrySpeed = 0.75f;

        public float Seconds;
        public float Range;
        public float CarrySpeed;

        public static NukeHookConfig Base => From(1f, 1f, 1f);

        public static NukeHookConfig From(float timeMultiplier, float rangeMultiplier, float carryMultiplier) => new()
        {
            Seconds = BaseSeconds * (timeMultiplier > 0f ? timeMultiplier : 1f),
            Range = BaseRange * (rangeMultiplier > 0f ? rangeMultiplier : 1f),
            CarrySpeed = math.min(1f, BaseCarrySpeed * (carryMultiplier > 0f ? carryMultiplier : 1f)),
        };
    }

    /// <summary>
    /// On every chopper (baked): set by the server while it carries the nuke. A ghost field, so the owner's predicted
    /// flight and pylons agree with the server: the carrier is slower (<see cref="SpeedScale"/>, from its
    /// <see cref="NukeHookConfig.CarrySpeed"/>: the winch keeps more speed) and cannot fire pylon weapons.
    /// </summary>
    public struct NukeCarry : IComponentData
    {
        [Unity.NetCode.GhostField] public bool Carrying;
        /// <summary>Top speed scale while carrying (1 = no change).</summary>
        [Unity.NetCode.GhostField(Quantization = 1000)] public float SpeedScale;

        /// <summary>Forward drag scale for <see cref="SpeedScale"/>: top speed goes with 1 / sqrt(quadratic drag).</summary>
        public static float DragScale(in NukeCarry carry) =>
            carry.Carrying && carry.SpeedScale > 0.05f ? 1f / (carry.SpeedScale * carry.SpeedScale) : 1f;
    }

    /// <summary>A team's base zone (a vertical cylinder): arm the nuke in your own, set it off in the enemy's.</summary>
    public struct NukeBase : IComponentData
    {
        public byte Team;
        public float Radius;
        public float3 Position;
        /// <summary>Where the nuke dock stands (ground point): set down here to arm or plant.</summary>
        public float3 Dock;
        /// <summary>The way the base faces (its gate, towards the city): the landing bays and the dock arms stand in this frame.</summary>
        public float3 Forward;
    }

    /// <summary>
    /// Server only, one entity when everyone starts again together: a new Capture the Nuke round (made by
    /// <see cref="NukeSystem"/>) or a new match (<see cref="MatchScoreSystem"/>). <see cref="Session.ChopperRespawnSystem"/>
    /// takes every chopper away and spawns every player again.
    /// </summary>
    public struct RoundStart : IComponentData
    {
        /// <summary>Seconds until the new choppers spawn.</summary>
        public float Delay;
    }

    /// <summary>
    /// Server to all clients: the nuke went off here (the nuke blast, the round flash). Needed because the server puts a
    /// new nuke on the pad in the same tick, so clients never see the Detonated phase in <see cref="NukeState"/>.
    /// </summary>
    public struct NukeDetonatedRpc : Unity.NetCode.IRpcCommand
    {
        public float3 Position;
        public byte Team;
    }

    /// <summary>Server only, one entity per round win. Made by <see cref="NukeSystem"/>, used by <see cref="MatchScoreSystem"/>.</summary>
    public struct NukeRoundWon : IComponentData
    {
        public byte Team;
    }

    /// <summary>
    /// The Capture the Nuke nuke: a pre-spawned ghost in the gameplay subscene (Chopper → Setup step 4 puts it on the
    /// pad). The server moves it (pad, under its carrier, on the ground where it falls); clients interpolate it.
    /// </summary>
    [DisallowMultipleComponent]
    public sealed class NukeAuthoring : MonoBehaviour
    {
        private sealed class Baker : Baker<NukeAuthoring>
        {
            public override void Bake(NukeAuthoring authoring)
            {
                var entity = GetEntity(TransformUsageFlags.Dynamic);
                AddComponent(entity, NukeRules.AtSpawn);
                AddComponent<NukeCarrier>(entity);
                // Not Targetable (owner, 26 Nov): it takes no damage, so a seeker lock on it only wasted missiles and
                // stole the lock from the carrier. Shoot the carrier to drop it; its HUD marker comes from NukeState.
            }
        }
    }

    /// <summary>
    /// Capture the Nuke spawns (owner, 20 Nov: "located at their base and all grouped together ... all take off
    /// together"; 25 Nov: "spawn in the base, but not right on the nuke ... a facility with landing bays"): landing bays
    /// in two curved wings left and right of the dock (the base centre): an inner and an outer ring of three bays a wing.
    /// The bays follow the base's own direction (its gate), so each base can fit its site (owner, 11 Dec: "designed into
    /// the map"); everyone faces the nuke pad. The same numbers draw the bays: BAY_RINGS in Tools/CityForge/cityforge/bases.py.
    /// </summary>
    public static class NukeBaseSpawn
    {
        public const int MaxSlots = 12;
        /// <summary>
        /// While a nuke is planted in a team's base, that team respawns at the map's spawn points at least this far from
        /// its base, metres (owner, 28 Nov 2026: "the spawn point for each team should be further away from the base after
        /// the plant").
        /// </summary>
        public const float PlantedAwayDistance = 350f;
        /// <summary>Bays a ring has in one wing.</summary>
        public const int RingBays = 3;
        /// <summary>Least metres between two bays: rotors (up to about 14 m across on the Lifter) stay well apart.</summary>
        public const float Spacing = 24f;
        /// <summary>Metres from the dock to the inner and the outer ring (clear of the dock and its arms).</summary>
        public const float InnerRadius = 50f, OuterRadius = 76f;
        /// <summary>Degrees from the gate direction to a ring's first bay, and from bay to bay.</summary>
        public const float InnerStart = 62f, OuterStart = 76f, BayStep = 28f;
        /// <summary>Spawn this far above the bay (on the gear, a short settle).</summary>
        public const float Height = 3f;
        /// <summary>Seconds from a new round to the take-off (everyone spawns at once).</summary>
        public const float RoundStartDelay = 3f;

        /// <summary>Bay <paramref name="index"/>: even = left wing, odd = right wing; the inner ring fills first, each ring from
        /// the gate side back. <paramref name="baseForward"/> = <see cref="NukeBase.Forward"/>.</summary>
        public static void Slot(float3 basePosition, float3 baseForward, float3 towardsPad, int index, out float3 position, out quaternion rotation)
        {
            var forward = math.normalizesafe(new float3(baseForward.x, 0f, baseForward.z), new float3(0f, 0f, 1f));
            var right = math.cross(math.up(), forward);
            var side = index % 2 == 0 ? -1f : 1f;
            var k = index / 2;
            var outer = k >= RingBays;
            var radius = outer ? OuterRadius : InnerRadius;
            var angle = math.radians((outer ? OuterStart : InnerStart) + k % RingBays * BayStep);
            position = basePosition + right * (side * math.sin(angle) * radius) + forward * (math.cos(angle) * radius) +
                       new float3(0f, Height, 0f);
            rotation = quaternion.LookRotationSafe(
                math.normalizesafe(new float3(towardsPad.x, 0f, towardsPad.z), forward), math.up());
        }

        /// <summary>The first slot with no chopper within half a spacing (or the last slot when all are taken).</summary>
        public static int FreeSlot(float3 basePosition, float3 baseForward, NativeArray<float3> occupied)
        {
            const float clear = 8f;
            for (var i = 0; i < MaxSlots; i++)
            {
                Slot(basePosition, baseForward, baseForward, i, out var position, out _);
                var free = true;
                for (var k = 0; k < occupied.Length && free; k++)
                    free = math.distancesq(occupied[k].xz, position.xz) >= clear * clear || math.abs(occupied[k].y - position.y) > Spacing;
                if (free) return i;
            }
            return MaxSlots - 1;
        }
    }

    /// <summary>Pure zone and hook maths for <see cref="NukeSystem"/> (EditMode tests).</summary>
    public static class NukeZones
    {
        /// <summary>The nuke hangs this far under its carrier, metres.</summary>
        public const float HangBelow = 6f;

        /// <summary>The team whose zone holds <paramref name="position"/> (horizontal distance; any height), or 0.</summary>
        public static byte ZoneOf(float3 position, NativeArray<NukeBase> bases)
        {
            for (var i = 0; i < bases.Length; i++)
                if (Inside(position, bases[i])) return bases[i].Team;
            return TeamRules.None;
        }

        public static bool Inside(float3 position, in NukeBase zone) =>
            math.distancesq(position.xz, zone.Position.xz) <= zone.Radius * zone.Radius;

        /// <summary>The model's origin is the hook eye: this far above the ground the body rests on it, metres.</summary>
        public const float RestHeight = 1.4f;

        /// <summary>Where a nuke resting on <paramref name="ground"/> has its origin.</summary>
        public static float3 Resting(float3 ground) => ground + new float3(0f, RestHeight, 0f);

        /// <summary>Set down at a dock: the hang point this close sideways to the dock, metres.</summary>
        public const float DockRadius = 10f;
        /// <summary>... and at most this high over the dock ground (hover low to set it down), metres.</summary>
        public const float DockHeight = 12f;

        /// <summary>Index of the base whose dock <paramref name="hang"/> (a carried nuke) is over, low enough; or -1.</summary>
        /// <summary>
        /// The enemy base's plant zone: much larger than the home dock, so an armed carrier plants on arrival (owner, 28 Nov
        /// 2026: "the plant zone should be quite large so that it's easier to plant"). Flat radius and height over the dock, m.
        /// </summary>
        public const float PlantRadius = 40f;
        public const float PlantHeight = 30f;

        /// <summary>
        /// The base whose zone holds <paramref name="hang"/>: the home dock (<see cref="DockRadius"/>) for the carrier's own
        /// team, the larger plant zone (<see cref="PlantRadius"/>) for the other base. <paramref name="carrierTeam"/> 0 = dock
        /// size for every base.
        /// </summary>
        public static int DockOf(float3 hang, NativeArray<NukeBase> bases, byte carrierTeam = 0)
        {
            for (var i = 0; i < bases.Length; i++)
            {
                var dock = bases[i].Dock;
                var plant = carrierTeam != 0 && bases[i].Team != carrierTeam;
                var radius = plant ? PlantRadius : DockRadius;
                var height = plant ? PlantHeight : DockHeight;
                if (math.distancesq(hang.xz, dock.xz) <= radius * radius && hang.y - dock.y <= height) return i;
            }
            return -1;
        }

        /// <summary>Where a carried nuke hangs.</summary>
        public static float3 HangPoint(float3 carrier) => carrier - new float3(0f, HangBelow, 0f);
    }
}
