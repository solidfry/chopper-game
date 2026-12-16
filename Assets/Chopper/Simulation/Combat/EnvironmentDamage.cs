using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;

namespace Chopper.Simulation.Combat
{
    /// <summary>
    /// Crash damage from the impact speed at the contact: how much velocity the physics step took away from the chopper
    /// (walls, roofs, the ground, another chopper). Works from velocity, so colliders do not need "raise collision
    /// events". Landing (a contact from below) has its own safe speed: skids take a firm touchdown.
    /// Damage is a share of the chopper's max health, so every chassis feels the same speeds.
    /// </summary>
    public struct CrashDamageConfig : IComponentData
    {
        /// <summary>Impact speed (m/s) against a wall, a ceiling or another chopper that does no damage.</summary>
        public float SafeImpactSpeed;
        /// <summary>Vertical touchdown speed (m/s) on the ground or a roof that does no damage.</summary>
        public float SafeLandingSpeed;
        /// <summary>Impact speed (m/s) that takes all the health in one hit.</summary>
        public float LethalImpactSpeed;
        /// <summary>Curve between safe and lethal: 1 = straight line, above 1 = bumps are mild, big crashes hard.</summary>
        public float Curve;
        /// <summary>Toppled when the chopper's up axis points up less than this (0.5 = tilted past 60°).</summary>
        public float ToppleUpY;
        /// <summary>Toppled only below this speed (m/s): resting, not flying a roll.</summary>
        public float ToppleMaxSpeed;
        /// <summary>Seconds toppled before the damage starts.</summary>
        public float ToppleGrace;
        /// <summary>Share of max health lost per second while toppled after the grace.</summary>
        public float ToppleDamagePerSecond;
        /// <summary>Upside down when the up axis points up less than this (-0.3 = past about 107°): rotors in the ground.</summary>
        public float InvertedUpY;
        /// <summary>Seconds resting upside down before the damage starts (shorter than <see cref="ToppleGrace"/>).</summary>
        public float InvertedGrace;
        /// <summary>Share of max health lost per second while resting upside down after the grace.</summary>
        public float InvertedDamagePerSecond;
        /// <summary>A hit on the rotor side (pushed against the chopper's up axis) takes at least this share of max health.</summary>
        public float RotorStrikeShare;
        /// <summary>Share of max health lost per second while something touches the rotors from above.</summary>
        public float RotorScrapeDamagePerSecond;

        public static CrashDamageConfig Default => new()
        {
            SafeImpactSpeed = 5f,
            SafeLandingSpeed = 7f,
            LethalImpactSpeed = 32f,
            Curve = 1.7f,
            ToppleUpY = 0.5f,
            ToppleMaxSpeed = 4f,
            ToppleGrace = 1.5f,
            ToppleDamagePerSecond = 0.2f,
            InvertedUpY = -0.3f,
            InvertedGrace = 0.5f,
            InvertedDamagePerSecond = 0.5f,
            RotorStrikeShare = 0.2f,
            RotorScrapeDamagePerSecond = 0.35f,
        };
    }

    /// <summary>Server only: velocity before this tick's physics step (after the flight forces).</summary>
    [GhostComponent(PrefabType = GhostPrefabType.Server)]
    public struct CrashSensor : IComponentData
    {
        public float3 VelocityBefore;
        /// <summary>False until the first snapshot (a new chopper takes no crash damage on its first tick).</summary>
        public bool HasVelocity;
        /// <summary>Velocity the contacts took away since this contact started (see <see cref="CrashDamage.Track"/>).</summary>
        public float3 ContactChange;
        /// <summary>Seconds since this contact started.</summary>
        public float ContactAge;
        /// <summary>Damage this contact already did.</summary>
        public float ContactDealt;
        public bool InContact;
        /// <summary>Seconds this chopper has rested toppled (see <see cref="CrashDamage.Topple"/>); 0 when upright.</summary>
        public float ToppledTime;
    }

    /// <summary>Crash damage maths, shared by the server system and the tests.</summary>
    public static class CrashDamage
    {
        /// <summary>A contact whose normal points up this much (cos 45°) is ground or a roof: a landing.</summary>
        public const float GroundNormalY = 0.7f;
        /// <summary>Physics spreads one hit over a few ticks (21.8 m/s came as 18.4 + 3.4): they count as one impact.</summary>
        public const float ContactWindow = 0.1f;
        /// <summary>A velocity change below this (m/s per tick) is gravity and drag, not a contact.</summary>
        public const float ContactMinChange = 1f;

        /// <summary>
        /// Adds this tick's velocity change to the contact. Returns false when there is no contact this tick. Else
        /// <paramref name="total"/> = the whole impact speed so far, <paramref name="added"/> = the part new this tick
        /// (the camera shake adds up, so it takes only the new part) and <paramref name="normal"/> = the contact normal.
        /// </summary>
        public static bool Track(ref CrashSensor sensor, float3 change, float deltaTime, out float total, out float added, out float3 normal)
        {
            total = added = 0f;
            normal = new float3(0f, 1f, 0f);
            if (sensor.InContact)
            {
                sensor.ContactAge += deltaTime;
                if (sensor.ContactAge > ContactWindow) sensor.InContact = false;
            }
            if (math.length(change) < ContactMinChange) return false;
            if (!sensor.InContact)
            {
                sensor.InContact = true;
                sensor.ContactAge = 0f;
                sensor.ContactChange = float3.zero;
                sensor.ContactDealt = 0f;
            }
            var before = math.length(sensor.ContactChange);
            sensor.ContactChange += change;
            total = math.length(sensor.ContactChange);
            added = math.max(0f, total - before);
            if (total > 1e-4f) normal = sensor.ContactChange / total;
            return true;
        }


        /// <summary>
        /// Speed change the physics step made (after minus before). The contact pushed the chopper along its normal,
        /// so the change is the impact speed and its direction is the surface normal. Gravity and drag in the step
        /// are far below the safe speeds.
        /// </summary>
        public static float ImpactSpeed(float3 velocityBefore, float3 velocityAfter, out float3 normal)
        {
            var change = velocityAfter - velocityBefore;
            var speed = math.length(change);
            normal = speed > 1e-4f ? change / speed : new float3(0f, 1f, 0f);
            return speed;
        }

        public static bool IsLanding(float3 normal) => normal.y >= GroundNormalY;

        /// <summary>
        /// Tilted too far to fly and slow: a candidate for resting toppled (the caller also checks it touches
        /// something). <paramref name="up"/> is the chopper's up axis in world space.
        /// </summary>
        public static bool IsTilted(in CrashDamageConfig config, float3 up, float speed) =>
            up.y < config.ToppleUpY && speed < config.ToppleMaxSpeed;

        /// <summary>
        /// A chopper must not rest on its side, roof, nose or tail. Counts the time it rests toppled; after the grace
        /// it loses <see cref="CrashDamageConfig.ToppleDamagePerSecond"/> of max health per second until it is upright
        /// or dead. Returns this tick's damage. Upright (or flying) resets the count.
        /// </summary>
        public static float Topple(ref float toppledTime, bool toppled, float deltaTime, in CrashDamageConfig config, float maxHealth,
            bool inverted = false)
        {
            if (!toppled)
            {
                toppledTime = 0f;
                return 0f;
            }
            // Upside down: rotors in the ground, so a short grace and fast damage (owner, 19 Nov 2026).
            var grace = inverted ? math.min(config.InvertedGrace, config.ToppleGrace) : config.ToppleGrace;
            var rate = inverted ? math.max(config.InvertedDamagePerSecond, config.ToppleDamagePerSecond) : config.ToppleDamagePerSecond;
            var before = toppledTime;
            toppledTime += deltaTime;
            var hurting = toppledTime - math.max(before, grace);
            return hurting > 0f ? hurting * rate * maxHealth : 0f;
        }

        /// <summary>Up axis points down past <see cref="CrashDamageConfig.InvertedUpY"/>.</summary>
        public static bool IsInverted(in CrashDamageConfig config, float3 up) => up.y < config.InvertedUpY;

        /// <summary>The push came against the chopper's up axis: the hit was on the rotor side (a ceiling, an overhang,
        /// the ground when upside down). <paramref name="normal"/> = push direction.</summary>
        public static bool IsRotorSide(float3 normal, float3 up) => math.dot(normal, up) < -0.5f;

        /// <summary>Impact damage, raised to at least <see cref="CrashDamageConfig.RotorStrikeShare"/> for a rotor-side hit.</summary>
        public static float WithRotorStrike(in CrashDamageConfig config, float impactDamage, bool rotorSide, float maxHealth) =>
            rotorSide ? math.max(impactDamage, config.RotorStrikeShare * maxHealth) : impactDamage;

        /// <summary>Damage for one impact: 0 at the safe speed, <paramref name="maxHealth"/> at the lethal speed.</summary>
        public static float Damage(in CrashDamageConfig config, float impactSpeed, bool landing, float maxHealth)
        {
            var safe = landing ? config.SafeLandingSpeed : config.SafeImpactSpeed;
            var range = math.max(0.1f, config.LethalImpactSpeed - safe);
            var share = math.saturate((impactSpeed - safe) / range);
            if (share <= 0f) return 0f;
            return maxHealth * math.pow(share, math.max(0.1f, config.Curve));
        }
    }

    /// <summary>
    /// The playable area (a box). Outside it a chopper takes damage every second and the HUD warns the player.
    /// Singleton, baked from <see cref="ArenaBoundsAuthoring"/> in the gameplay subscene (client and server).
    /// </summary>
    public struct ArenaBounds : IComponentData
    {
        public float3 Center;
        public float3 HalfExtents;
        public float DamagePerSecond;

        /// <summary>
        /// How far below the box still counts as inside. The city boxes start at street level (y = 0), and a landed chopper's
        /// origin is a little under that: it was "out of the combat area" when it touched down at the nuke pad.
        /// </summary>
        public const float BelowFloor = 50f;

        public bool Contains(float3 position)
        {
            var offset = position - Center;
            return math.all(math.abs(offset.xz) <= HalfExtents.xz) && offset.y <= HalfExtents.y && offset.y >= -HalfExtents.y - BelowFloor;
        }
    }

    /// <summary>
    /// Server only: who last hit this chopper, so a crash or bounds death soon after still counts as their kill.
    /// </summary>
    [GhostComponent(PrefabType = GhostPrefabType.Server)]
    public struct LastAttacker : IComponentData
    {
        /// <summary>Network id of the attacker, 0 = none.</summary>
        public int NetworkId;
        public double Time;
    }
}
