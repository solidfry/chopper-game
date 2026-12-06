using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;

namespace Chopper.Simulation.Visuals
{
    /// <summary>Deep fog banks of one weather (<see cref="FogFieldSettings"/>).</summary>
    public struct FogBankLook
    {
        /// <summary>Share of the map under deep fog, about (0 = no banks).</summary>
        public float Coverage;
        /// <summary>How soft a bank's edge is (noise units, 0.02..0.5).</summary>
        public float Softness;
        /// <summary>Size of one bank, about (m).</summary>
        public float BankSize;
        /// <summary>Drift of the banks (m/s, world x and z).</summary>
        public float2 Wind;
        /// <summary>Fog top above the map's fog base (m); the core of a bank is up to 1.2 x this deep, its edge 0.6 x.</summary>
        public float Depth;
    }

    /// <summary>
    /// The low cloud deck of one weather (owner, 6 Dec 2026): a layer of cloud that can sit below the tower tops, which
    /// you fly into. Its base is lumpy (lower under a thick cloud), its top rises over a thick cloud.
    /// </summary>
    public struct FogDeckLook
    {
        /// <summary>Share of the sky covered, about (0 = no deck).</summary>
        public float Coverage;
        /// <summary>How soft a cloud's edge is (noise units, 0.02..0.5).</summary>
        public float Softness;
        /// <summary>Size of one cloud, about (m).</summary>
        public float CloudSize;
        /// <summary>Drift (m/s, world x and z).</summary>
        public float2 Wind;
        /// <summary>Deck base above the map's fog base (m), under a thin cloud.</summary>
        public float Base;
        /// <summary>Deck thickness (m) at a cloud's core.</summary>
        public float Thickness;
        /// <summary>How much lower the base hangs under a cloud's core (m).</summary>
        public float Sag;
    }

    /// <summary>One straight piece of a lava line, with the half width of its smoke column.</summary>
    public struct FogSegment
    {
        public float3 A;
        public float3 B;
        public float HalfWidth;
    }

    public struct FogFieldBlob
    {
        /// <summary>Index = <see cref="Weather"/>.</summary>
        public BlobArray<FogBankLook> Weathers;
        /// <summary>Low cloud deck per weather. Index = <see cref="Weather"/>.</summary>
        public BlobArray<FogDeckLook> Decks;
        public BlobArray<FogSegment> Lava;
        /// <summary>Lava smoke top above the lava (m).</summary>
        public float SmokeHeight;
        /// <summary>Fog and smoke thin out over this much height below their top (m).</summary>
        public float TopBlend;
        /// <summary>Deep fog thickness (0..1) at which a chopper is hidden.</summary>
        public float HideAt;
        /// <summary>Lava smoke thickness (0..1) at which a chopper is in the heat.</summary>
        public float HeatAt;
        /// <summary>Noise offset of the map, so two maps do not have the same banks.</summary>
        public float2 Seed;
    }

    /// <summary>
    /// The map's fog field: deep fog banks that drift with the wind, and the smoke column over each lava line. Baked
    /// with the city scene (<see cref="CityTrafficAuthoring"/>), so the server and every client have it. The server
    /// decides hiding and heat from it (<see cref="FogCover"/>); the client draws it (Presentation FogMapSystem).
    /// </summary>
    public struct MapFog : IComponentData
    {
        public BlobAssetReference<FogFieldBlob> Field;
    }

    /// <summary>
    /// Server-written, per chopper. <see cref="Hidden"/>: in deep fog (owner, 6 Dec 2026): not on enemy radar or HUD,
    /// cannot be locked, and cannot lock others; targetable again at once when out. <see cref="InHeat"/>: in a lava
    /// smoke column: no lock on it, and a current lock on it breaks.
    /// </summary>
    public struct FogCover : IComponentData
    {
        [GhostField] public bool Hidden;
        [GhostField] public bool InHeat;
    }

    /// <summary>The fog field maths. Pure and Burst friendly: the server and the client's fog map use the same code.</summary>
    public static class FogField
    {
        /// <summary>The fog clock (s): the server tick, so the server and the clients see the banks in the same place.</summary>
        public static double Seconds(in NetworkTime time, int tickRate)
        {
            if (!time.ServerTick.IsValid || tickRate <= 0) return 0d;
            // A partial tick N at fraction f lies between ticks N-1 and N; the server's fraction is always 1.
            return (time.ServerTick.TickIndexForValidTick - 1d + time.ServerTickFraction) / tickRate;
        }

        /// <summary>Deep fog at a ground point: <paramref name="amount"/> 0..1, and the world height of its top.</summary>
        public static void Banks(float2 xz, double seconds, in FogBankLook look, float2 seed, float baseHeight,
            out float amount, out float top)
        {
            top = baseHeight;
            amount = 0f;
            if (look.Coverage <= 0f || look.BankSize <= 1f || look.Depth <= 0f) return;
            // Wrap the clock so float precision holds in long matches; the jump at the wrap is after 27 hours.
            var drift = look.Wind * (float)(seconds % 100000d);
            var p = (xz + seed - drift) / look.BankSize;
            var n = 0.5f + 0.5f * (0.65f * noise.snoise(p) + 0.35f * noise.snoise(p * 2.3f + 31.7f));
            var edge = 1f - math.saturate(look.Coverage);
            var soft = math.max(0.01f, look.Softness) * 0.5f;
            amount = math.smoothstep(edge - soft, edge + soft, n);
            top = baseHeight + look.Depth * (0.6f + 0.6f * amount);
        }

        /// <summary>Smoke of one lava piece at a ground point: <paramref name="amount"/> 0..1 and the top's height.</summary>
        public static void Smoke(float2 xz, in FogSegment segment, float smokeHeight, out float amount, out float top)
        {
            var a = segment.A.xz;
            var ab = segment.B.xz - a;
            var t = math.saturate(math.dot(xz - a, ab) / math.max(math.lengthsq(ab), 1e-4f));
            var distance = math.distance(xz, a + ab * t);
            var half = math.max(1f, segment.HalfWidth);
            amount = 1f - math.smoothstep(half * 0.5f, half, distance);
            top = math.lerp(segment.A.y, segment.B.y, t) + smokeHeight;
        }

        /// <summary>The thickest lava smoke of the map at a ground point.</summary>
        public static void Smoke(float2 xz, ref FogFieldBlob field, out float amount, out float top)
        {
            amount = 0f;
            top = 0f;
            for (var i = 0; i < field.Lava.Length; i++)
            {
                Smoke(xz, field.Lava[i], field.SmokeHeight, out var a, out var t);
                if (a <= amount) continue;
                amount = a;
                top = t;
            }
        }

        /// <summary>Cloud deck at a ground point: <paramref name="amount"/> 0..1 (0 = clear sky).</summary>
        public static float Deck(float2 xz, double seconds, in FogDeckLook look, float2 seed)
        {
            if (look.Coverage <= 0f || look.CloudSize <= 1f || look.Thickness <= 0f) return 0f;
            var drift = look.Wind * (float)(seconds % 100000d);
            // Its own part of the noise (offset), so the deck does not copy the banks below.
            var p = (xz + seed + new float2(5171.3f, -2093.9f) - drift) / look.CloudSize;
            var n = 0.5f + 0.5f * (0.6f * noise.snoise(p) + 0.3f * noise.snoise(p * 2.1f + 17.3f) + 0.1f * noise.snoise(p * 4.7f - 9.1f));
            var edge = 1f - math.saturate(look.Coverage);
            var soft = math.max(0.01f, look.Softness) * 0.5f;
            return math.smoothstep(edge - soft, edge + soft, n);
        }

        /// <summary>World heights of the deck's base and top where the deck amount is <paramref name="amount"/>.</summary>
        public static void DeckSpan(float amount, in FogDeckLook look, float baseHeight, out float bottom, out float top)
        {
            bottom = baseHeight + look.Base - look.Sag * amount;
            top = baseHeight + look.Base + look.Thickness * (0.35f + 0.65f * amount);
        }

        /// <summary>Thickness (0..1) of the deck at height <paramref name="y"/>: soft at its base and its top.</summary>
        public static float DeckThickness(float amount, in FogDeckLook look, float baseHeight, float y, float blend)
        {
            if (amount <= 0f) return 0f;
            DeckSpan(amount, look, baseHeight, out var bottom, out var top);
            var b = math.max(blend, 1f);
            return amount * math.saturate((y - bottom) / b) * math.saturate((top - y) / b);
        }

        public static FogDeckLook DeckLook(ref FogFieldBlob field, Weather weather)
        {
            var index = (int)weather;
            return index >= 0 && index < field.Decks.Length ? field.Decks[index] : default;
        }

        /// <summary>Thickness (0..1) at height <paramref name="y"/> of fog with this amount and top.</summary>
        public static float Thickness(float amount, float top, float y, float blend) =>
            amount * math.saturate((top - y) / math.max(blend, 1f));

        public static FogBankLook Look(ref FogFieldBlob field, Weather weather)
        {
            var index = (int)weather;
            return index >= 0 && index < field.Weathers.Length ? field.Weathers[index] : default;
        }

        /// <summary>True when a point is deep enough in a fog bank, or in the low cloud deck, to be hidden.</summary>
        public static bool Hidden(float3 position, double seconds, ref FogFieldBlob field, Weather weather, float baseHeight)
        {
            var deck = DeckLook(ref field, weather);
            var cloud = Deck(position.xz, seconds, deck, field.Seed);
            if (DeckThickness(cloud, deck, baseHeight, position.y, field.TopBlend) >= field.HideAt) return true;
            Banks(position.xz, seconds, Look(ref field, weather), field.Seed, baseHeight, out var amount, out var top);
            if (amount <= 0f) return false;
            Smoke(position.xz, ref field, out var smoke, out _);
            amount = ClearOverLava(amount, smoke);
            return amount > 0f && Thickness(amount, top, position.y, field.TopBlend) >= field.HideAt;
        }

        /// <summary>The lava's heat burns the fog off (owner, 6 Dec 2026): no deep fog where the smoke column stands.</summary>
        public static float ClearOverLava(float bankAmount, float smokeAmount) => bankAmount * (1f - math.saturate(smokeAmount));

        /// <summary>True when a point is in a lava smoke column (the heat breaks locks).</summary>
        public static bool InHeat(float3 position, ref FogFieldBlob field)
        {
            Smoke(position.xz, ref field, out var amount, out var top);
            return amount > 0f && Thickness(amount, top, position.y, field.TopBlend) >= field.HeatAt;
        }
    }
}
