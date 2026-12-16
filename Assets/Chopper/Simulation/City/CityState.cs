using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;
using Unity.Physics;

namespace Chopper.Simulation.City
{
    /// <summary>The state of one building (two bits in <see cref="CityStateBits"/>). It only goes up during a match.</summary>
    public enum CityBuildingState : byte
    {
        Whole = 0,
        Damaged = 1,
        Ruin = 2,
    }

    /// <summary>
    /// The one ghost of a city: the state of every building (Docs/BuildingDestructionDesign.md, section 5). A ghost and not
    /// messages, so a late joiner and a spectator get the city as it is now. Placed in the city scene by the city import.
    /// </summary>
    public struct CityState : IComponentData
    {
        /// <summary>1 from the server's first tick. A client's copy has 0 until the first real snapshot is in.</summary>
        [GhostField] public byte Ready;
    }

    /// <summary>The states of 16 buildings, two bits each, in <see cref="CityBuilding.Id"/> order.</summary>
    [InternalBufferCapacity(0)]
    public struct CityStateBits : IBufferElementData
    {
        [GhostField] public uint Value;
    }

    /// <summary>The breaking rules (<see cref="CityDamageSettings"/>), on the <see cref="CityState"/> entity.</summary>
    public struct CityDamageRules : IComponentData
    {
        /// <summary>Distance from the nuke (m, flat) within which buildings fall.</summary>
        public float NukeFallRadius;
        /// <summary>Distance from the nuke (m, flat) within which the other buildings are damaged.</summary>
        public float NukeDamageRadius;
        /// <summary>Falls are changed in groups this far apart (s): each group rebuilds the tree of static bodies once.</summary>
        public float BatchSeconds;
        /// <summary>A ruin keeps this share of the building's height, within the two limits (m).</summary>
        public float RuinShare;
        public float RuinMinHeight;
        public float RuinMaxHeight;
        /// <summary>Health of the lowest and of the highest building that weapons can bring down.</summary>
        public float LowHealth;
        public float HighHealth;
        /// <summary>Bullets do this share of their damage to a building; explosions do all.</summary>
        public float BulletScale;
        /// <summary>Under this share of its health a building looks damaged.</summary>
        public float DamagedShare;
        /// <summary>Damage at one place of a tower that makes a hole, sets it on fire, and makes it full size.</summary>
        public float BiteDamage;
        public float BiteBurnDamage;
        public float BiteFullDamage;
        /// <summary>Radius (m) of a new and of a full hole.</summary>
        public float BiteMinRadius;
        public float BiteMaxRadius;
        /// <summary>Damage to a chopper that a falling building hits, and how far beside the walls it still hits (m).</summary>
        public float FallDamage;
        public float FallMargin;

        public static CityDamageRules Default => new()
        {
            NukeFallRadius = 300f,
            NukeDamageRadius = 600f,
            BatchSeconds = 0.1f,
            RuinShare = 0.25f,
            RuinMinHeight = 6f,
            RuinMaxHeight = 25f,
            LowHealth = 250f,
            HighHealth = 400f,
            BulletScale = 0.25f,
            DamagedShare = 0.5f,
            BiteDamage = 60f,
            BiteBurnDamage = 240f,
            BiteFullDamage = 360f,
            BiteMinRadius = 5f,
            BiteMaxRadius = 7.5f,
            FallDamage = 90f,
            FallMargin = 4f,
        };

        /// <summary>Height (m) at which a building <paramref name="top"/> m high is cut.</summary>
        public readonly float CutHeight(float top) =>
            math.min(math.clamp(top * RuinShare, RuinMinHeight, RuinMaxHeight), math.max(top, 0f));
    }

    /// <summary>Both collision shapes of a building, made in the bake, and how far its roof comes down. Never made in a match.</summary>
    public struct CityRuin : IComponentData
    {
        public BlobAssetReference<Collider> Whole;
        public BlobAssetReference<Collider> Ruin;
        /// <summary>Roof height minus ruin height (m).</summary>
        public float Drop;
    }

    /// <summary>The state this world shows for the building now (<see cref="CityRuinSystem"/>).</summary>
    public struct CityBuildingShown : IComponentData
    {
        public CityBuildingState State;
        /// <summary>The first state is in. A ruin in the first state was there before we came: it does not fall again.</summary>
        public bool Known;
        /// <summary>The last change was seen live, so the look may play the fall.</summary>
        public bool Live;
    }

    /// <summary>The render entities of a building (every LOD and material): the look moves them.</summary>
    [InternalBufferCapacity(0)]
    public struct CityBuildingPart : IBufferElementData
    {
        public Entity Value;
    }

    /// <summary>Pure rules: the two bits per building and what a blast does. Tests.</summary>
    public static class CityStates
    {
        /// <summary>Room for this many buildings in the ghost (the largest city has 621).</summary>
        public const int MaxBuildings = 1024;
        private const int PerWord = 16;
        public const int Words = MaxBuildings / PerWord;

        public static CityBuildingState Get(in DynamicBuffer<CityStateBits> bits, int id)
        {
            var word = id / PerWord;
            return word < bits.Length ? Read(bits[word].Value, id) : CityBuildingState.Whole;
        }

        public static void Set(DynamicBuffer<CityStateBits> bits, int id, CityBuildingState state)
        {
            var word = id / PerWord;
            if (word < bits.Length) bits[word] = new CityStateBits { Value = Write(bits[word].Value, id, state) };
        }

        public static CityBuildingState Read(uint word, int id) => (CityBuildingState)((word >> (id % PerWord * 2)) & 3u);

        public static uint Write(uint word, int id, CityBuildingState state)
        {
            var shift = id % PerWord * 2;
            return (word & ~(3u << shift)) | ((uint)state << shift);
        }

        /// <summary>
        /// A building's state after the shock front passed it at <paramref name="distance"/>. Landmarks never fall, and a
        /// building that <paramref name="holds"/> a spawn point or an objective does not fall. A state never goes back.
        /// </summary>
        public static CityBuildingState AfterNuke(CityBuildingState now, CityBuildingKind kind, float distance, bool holds, in CityDamageRules rules)
        {
            var next = distance < rules.NukeFallRadius && kind != CityBuildingKind.Landmark && !holds ? CityBuildingState.Ruin
                : distance < rules.NukeDamageRadius ? CityBuildingState.Damaged
                : CityBuildingState.Whole;
            return next > now ? next : now;
        }
    }
}
