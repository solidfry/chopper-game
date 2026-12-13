using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;

namespace Chopper.Simulation.Combat
{
    /// <summary>Flares or smoke, from the countermeasure module's definition.</summary>
    public struct CountermeasureConfig : IComponentData
    {
        public float Cooldown;
        /// <summary>Seconds the flares burn in the air. While they burn, heat seekers see the flares, not the chopper.</summary>
        public float DecoyDuration;
        /// <summary>Drops before a reload. 0 = no limit. See <see cref="Magazine"/>.</summary>
        public byte MagazineSize;
        /// <summary>Seconds after the last drop until the magazine is full again.</summary>
        public float ReloadSeconds;
        /// <summary>Radius of the smoke cloud, metres. 0 = flares, not smoke.</summary>
        public float SmokeRadius;
        /// <summary>When a bot drops them (Auto = shortly before a missile hits).</summary>
        public Bots.BotUse Bot;
    }

    /// <summary>Predicted on the owner, sent to everyone (<see cref="FlareCount"/> drives the flare visuals).</summary>
    public struct CountermeasureState : IComponentData
    {
        [GhostField] public float CooldownRemaining;
        [GhostField] public float DecoyRemaining;
        /// <summary>Times flares were dropped. Clients show a flare burst each time it goes up.</summary>
        [GhostField] public uint FlareCount;
        /// <summary>Drops used from the magazine, so the default is full.</summary>
        [GhostField] public byte RoundsUsed;
        [GhostField] public float ReloadRemaining;

        /// <summary>Seconds the last flares still burn (0 = none in the air). See <see cref="FlareFlight"/>.</summary>
        [GhostField] public float FlareRemaining;
        /// <summary>Seconds since the last drop.</summary>
        [GhostField] public float FlareAge;
        /// <summary>Where and how fast the centre of the last flare cloud left the chopper.</summary>
        [GhostField] public float3 FlareOrigin;
        [GhostField] public float3 FlareVelocity;

        /// <summary>The last drop was smoke of this radius (m); 0 = flares. Smoke uses the same flight and timers.</summary>
        [GhostField] public float SmokeRadius;

        public bool FlaresInAir => FlareRemaining > 0f && SmokeRadius <= 0f;
        public bool SmokeInAir => FlareRemaining > 0f && SmokeRadius > 0f;
    }

    /// <summary>
    /// One path for burning flares: where the centre of the flare cloud is, for the server (locks and heat missiles go
    /// after it) and the client (lock box on the flares; the flare visuals use the same gravity and drag).
    /// </summary>
    public static class FlareFlight
    {
        public const float Gravity = 3f;
        public const float Drag = 1.6f;
        /// <summary>Flares burn far hotter than any engine: a seeker that sees them goes for them.</summary>
        public const float Heat = 1000f;

        /// <summary>Starts a flare cloud under the chopper: it keeps some of the chopper's speed and drifts back.</summary>
        public static void Drop(ref CountermeasureState state, float3 position, quaternion rotation, float3 chopperVelocity, float burnSeconds)
        {
            var up = math.mul(rotation, math.up());
            var back = -math.mul(rotation, math.forward());
            state.FlareOrigin = position - up * 0.8f;
            state.FlareVelocity = chopperVelocity * 0.6f + back * 6f;
            state.FlareAge = 0f;
            // Time left of a smoke cloud does not carry over to flares.
            state.FlareRemaining = state.SmokeRadius > 0f ? burnSeconds : math.max(state.FlareRemaining, burnSeconds);
            state.SmokeRadius = 0f;
        }

        /// <summary>Starts a smoke cloud round the chopper. It slows down and sinks like a flare cloud.</summary>
        public static void DropSmoke(ref CountermeasureState state, float3 position, quaternion rotation, float3 chopperVelocity,
            float seconds, float radius)
        {
            Drop(ref state, position, rotation, chopperVelocity, seconds);
            state.FlareRemaining = seconds;
            state.SmokeRadius = radius;
        }

        /// <summary>Counts the burn down.</summary>
        public static void Tick(ref CountermeasureState state, float deltaTime)
        {
            if (state.FlareRemaining <= 0f) return;
            state.FlareRemaining = math.max(0f, state.FlareRemaining - deltaTime);
            state.FlareAge += deltaTime;
        }

        /// <summary>Centre of the flare cloud now (closed form of gravity with linear drag).</summary>
        public static float3 Position(in CountermeasureState state) => Position(state.FlareOrigin, state.FlareVelocity, state.FlareAge);

        public static float3 Velocity(in CountermeasureState state)
        {
            var terminal = new float3(0f, -Gravity / Drag, 0f);
            return terminal + (state.FlareVelocity - terminal) * math.exp(-Drag * state.FlareAge);
        }

        public static float3 Position(float3 origin, float3 velocity, float age)
        {
            var terminal = new float3(0f, -Gravity / Drag, 0f);
            return origin + terminal * age + (velocity - terminal) * (1f - math.exp(-Drag * age)) / Drag;
        }
    }

    /// <summary>
    /// A smoke cloud in the air (from a <see cref="CountermeasureState"/>). What is inside is hidden like in deep fog
    /// (<see cref="FogCoverSystem"/>): no lock, no marker, no radar, and it cannot lock either. A lock cannot see through it,
    /// and a missile of any seeker type loses a target inside it.
    /// </summary>
    public struct SmokeCloud
    {
        /// <summary>Seconds until the cloud has its full size.</summary>
        public const float GrowSeconds = 0.8f;
        /// <summary>Share of the full radius at the drop: enough to hide the chopper at once.</summary>
        public const float StartShare = 0.4f;

        public float3 Position;
        public float Radius;

        public static bool TryGet(in CountermeasureState state, out SmokeCloud cloud)
        {
            cloud = default;
            if (!state.SmokeInAir) return false;
            cloud.Position = FlareFlight.Position(state);
            cloud.Radius = state.SmokeRadius * math.lerp(StartShare, 1f, math.saturate(state.FlareAge / GrowSeconds));
            return true;
        }

        public bool Contains(float3 point) => math.distancesq(point, Position) <= Radius * Radius;

        /// <summary>The line from a to b goes through the cloud.</summary>
        public bool Blocks(float3 a, float3 b)
        {
            var line = b - a;
            var t = math.saturate(math.dot(Position - a, line) / math.max(math.lengthsq(line), 1e-6f));
            return Contains(a + line * t);
        }
    }
}
