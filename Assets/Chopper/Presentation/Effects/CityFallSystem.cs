using System.Collections.Generic;
using Chopper.Presentation.Bridge;
using Chopper.Simulation.City;
using Chopper.Simulation.Visuals;
using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;
using Unity.Rendering;
using Unity.Transforms;
using UnityEngine;
using UnityEngine.Rendering;

namespace Chopper.Presentation.Effects
{
    /// <summary>The break of a building for the BuildingRuin shader: cut height (world m), damage, heat (see the shader).</summary>
    [MaterialProperty("_Break")]
    public struct CityBreakLook : IComponentData
    {
        public float4 Value;
    }

    // The holes of a tower for the same shader: world position, radius (m), + 100 when it burns; 0 = none.
    [MaterialProperty("_Bite0")] public struct CityBiteLook0 : IComponentData { public float4 Value; }
    [MaterialProperty("_Bite1")] public struct CityBiteLook1 : IComponentData { public float4 Value; }
    [MaterialProperty("_Bite2")] public struct CityBiteLook2 : IComponentData { public float4 Value; }
    [MaterialProperty("_Bite3")] public struct CityBiteLook3 : IComponentData { public float4 Value; }

    /// <summary>
    /// Client only, looks only: damaged buildings, falls and ruins (<see cref="CityBuildingShown"/>,
    /// Docs/BuildingDestructionDesign.md section 7).
    /// <list type="bullet">
    /// <item>Damaged: the building gets the ruin material (dark windows, soot).</item>
    /// <item>Falls: its lights and plumes go off, it leans and sinks into its dust, with a deep crash. Then the model is back
    /// in its place, cut off at the ruin height, with rubble on top (<see cref="RuinRubble"/>).</item>
    /// <item>Holes in towers (<see cref="CityBite"/>): the ruin material with the holes; a new one throws dust, a bad one burns.</item>
    /// <item>A ruin that was there before we joined is put up at once. A new match puts everything back.</item>
    /// </list>
    /// Buildings that are not hit keep their material and cost nothing.
    /// </summary>
    [WorldSystemFilter(WorldSystemFilterFlags.ClientSimulation)]
    [UpdateInGroup(typeof(PresentationSystemGroup))]
    public partial class CityFallSystem : PresentationSystemBase
    {
        /// <summary>This many falls at a time get all their dust, the nearest first; the others get a little.</summary>
        private const int FullClouds = 8;
        private const int FullPuffs = 22;
        private const int FewPuffs = 5;
        private const float PuffSeconds = 0.35f;
        /// <summary>Crashes heard per group of falls: the nearest ones.</summary>
        private const int Crashes = 3;
        /// <summary>Ruins that smoke at a time (the nearest) and how far away they still do (m).</summary>
        private const int SmokingRuins = 6;
        private const int BurningHoles = 8;
        private const float SmokeRange = 1400f;
        private const float SmokeSeconds = 0.3f;
        private const float NoCut = 100000f;
        private const float DamagedLook = 0.7f;
        /// <summary>How long (s) the ruin look is drawn, too small to see, after the city loads.</summary>
        private const float WarmSeconds = 2f;

        private sealed class Broken
        {
            public Entity Building;
            public Entity[] Parts;
            public MaterialMeshInfo[] Whole;
            public float4x4[] Poses;
            public CityBuildingState State;
            public Vector3 Foot;
            public float Radius;
            public float RuinHeight;
            public int Seed;
            public GameObject Rubble;
            public readonly List<Behaviour> Lights = new();
            public readonly List<ParticleSystem> Plumes = new();
            public readonly List<CityBite> Bites = new();
            public bool HadBites;
            // The fall; Seconds 0 = not falling.
            public float Start;
            public float Seconds;
            public float Drop;
            public float Lean;
            public bool Full;
            public float NextPuff;
        }

        private readonly Dictionary<Entity, Broken> _broken = new();
        private readonly List<Broken> _falls = new();
        private readonly List<Broken> _new = new();
        private readonly List<Broken> _smoking = new();
        private readonly List<(Entity Building, CityBuildingState State, bool Live)> _changes = new();
        private readonly Dictionary<int, Entity> _byId = new();
        private readonly CityBite[] _shownBites = new CityBite[CityBite.Slots];
        private readonly List<CityBite> _burning = new();
        private readonly List<Broken> _healed = new();
        private bool _bitesKnown;
        private bool _bitesStale;
        private EntityQuery _buildingQuery;
        private readonly RuinRubble _rubble = new();
        private readonly List<RuinBox> _boxes = new();
        private EntityQuery _lightQuery;
        private EntityQuery _plumeQuery;
        private Material _material;
        private BatchMaterialID _materialId;
        private Entity _warm;
        private float _warmUntil;
        private float _nextSmoke;
        private float _nextSort;

        protected override void OnCreate()
        {
            base.OnCreate();
            RequireForUpdate<CityState>();
            RequireForUpdate<NetworkStreamInGame>();
            _lightQuery = GetEntityQuery(ComponentType.ReadOnly<Light>(), ComponentType.ReadOnly<LocalToWorld>());
            _buildingQuery = GetEntityQuery(ComponentType.ReadOnly<CityBuilding>(), ComponentType.ReadOnly<CityRuin>());
            _plumeQuery = GetEntityQuery(ComponentType.ReadOnly<ParticleSystem>(), ComponentType.ReadOnly<LocalToWorld>());
        }

        /// <summary>The city is unloaded (or the link is gone): put back what still exists.</summary>
        protected override void OnStopRunning()
        {
            foreach (var broken in _broken.Values) Restore(broken);
            if (EntityManager.Exists(_warm)) EntityManager.DestroyEntity(_warm);
            _warm = Entity.Null;
            _warmUntil = 0f;
            _broken.Clear();
            _falls.Clear();
            _smoking.Clear();
            _burning.Clear();
            _byId.Clear();
            System.Array.Clear(_shownBites, 0, _shownBites.Length);
            _bitesKnown = false;
            if (_material == null) return;
            World.GetExistingSystemManaged<EntitiesGraphicsSystem>()?.UnregisterMaterial(_materialId);
            Object.Destroy(_material);
            _material = null;
        }

        /// <summary>Most lean (degrees): towers lean more, a wide block almost not.</summary>
        public static float LeanAngle(float drop, float radius) => Mathf.Clamp(drop / Mathf.Max(radius, 1f) * 1.2f, 1f, 7f);

        protected override void OnUpdate()
        {
            TryGetContext(out var context);
            var settings = context?.Effects?.Settings;
            var now = UnityEngine.Time.time;
            WarmUp(settings, now);

            _changes.Clear();
            foreach (var (shown, entity) in SystemAPI.Query<RefRO<CityBuildingShown>>()
                         .WithChangeFilter<CityBuildingShown>().WithEntityAccess())
            {
                var before = _broken.TryGetValue(entity, out var broken) ? broken.State : CityBuildingState.Whole;
                if (shown.ValueRO.State != before) _changes.Add((entity, shown.ValueRO.State, shown.ValueRO.Live));
            }
            _new.Clear();
            foreach (var (building, state, live) in _changes) Change(building, state, live, settings, now);
            if (_new.Count > 0) StartFalls(context);
            ShowBites(context, settings);

            if (_falls.Count == 0 && _broken.Count == 0) return;
            var particles = context?.Effects?.Particles;
            if (particles == null) return;
            if (_falls.Count > 0)
            {
                var hasAtmosphere = SystemAPI.TryGetSingleton<CityAtmosphere>(out var atmosphere);
                MoveFalls(particles, DamageParticles.MapDust(settings, hasAtmosphere, atmosphere.Colour), settings, now);
            }
            if (now >= _nextSmoke) Smoke(particles, settings, now);
        }

        /// <summary>
        /// The first draw of a material makes the graphics card prepare it: a long frame, and wrong colours for a moment, in
        /// the middle of the blast. So a copy of one building part is drawn with it while the city loads, too small to see.
        /// </summary>
        private void WarmUp(CombatEffectsSettings settings, float now)
        {
            if (_warmUntil > 0f)
            {
                if (_warm == Entity.Null) return;
                var main = UnityEngine.Camera.main;
                if (now < _warmUntil && EntityManager.Exists(_warm))
                {
                    if (main != null)
                        EntityManager.SetComponentData(_warm, new LocalToWorld
                        {
                            Value = float4x4.TRS(main.transform.position + main.transform.forward * 5f, quaternion.identity, 0.0001f),
                        });
                    return;
                }
                if (EntityManager.Exists(_warm)) EntityManager.DestroyEntity(_warm);
                _warm = Entity.Null;
                return;
            }
            if (settings == null || settings.BuildingRuinMaterial == null || UnityEngine.Camera.main == null) return;
            var graphics = World.GetExistingSystemManaged<EntitiesGraphicsSystem>();
            if (graphics == null) return;
            var part = Entity.Null;
            foreach (var parts in SystemAPI.Query<DynamicBuffer<CityBuildingPart>>())
            {
                if (parts.Length == 0 || !EntityManager.HasComponent<MaterialMeshInfo>(parts[0].Value)) continue;
                part = parts[0].Value;
                break;
            }
            if (part == Entity.Null) return;
            if (!TryMesh(part, EntityManager.GetComponentData<MaterialMeshInfo>(part), out var mesh, out var subMesh, out var material)) return;
            EnsureMaterial(settings, material, graphics);
            _warm = EntityManager.Instantiate(part);
            if (EntityManager.HasComponent<MeshLODComponent>(_warm)) EntityManager.RemoveComponent<MeshLODComponent>(_warm);
            EntityManager.SetComponentData(_warm, new MaterialMeshInfo(_materialId, graphics.RegisterMesh(mesh), (ushort)subMesh));
            EntityManager.AddComponentData(_warm, new CityBreakLook { Value = new float4(NoCut, 1f, 0f, 0f) });
            _warmUntil = now + WarmSeconds;
        }

        // -- states ------------------------------------------------------------------------------------------------------

        private void Change(Entity building, CityBuildingState state, bool live, CombatEffectsSettings settings, float now)
        {
            if (state == CityBuildingState.Whole)
            {
                if (_broken.Remove(building, out var old)) Restore(old);
                _bitesStale = true;   // holes that are still there are put on again
                return;
            }
            if (!_broken.TryGetValue(building, out var broken))
            {
                broken = Take(building, settings);
                _broken.Add(building, broken);
            }
            broken.State = state;
            if (state == CityBuildingState.Damaged)
            {
                Look(broken, new float4(NoCut, DamagedLook, 0f, 0f));
                return;
            }

            var ruin = EntityManager.GetComponentData<CityRuin>(building);
            broken.Drop = ruin.Drop;
            broken.Bites.Clear();
            WriteBites(broken);
            LightsOff(broken);
            Look(broken, new float4(NoCut, 1f, 0f, 0f));
            if (!live)
            {
                Finish(broken, settings);
                return;
            }
            broken.Start = now;
            broken.Seconds = BuildingHits.FallSeconds(ruin.Drop);
            broken.Lean = LeanAngle(ruin.Drop, broken.Radius);
            broken.NextPuff = now;
            _new.Add(broken);
        }

        /// <summary>Remembers the building as it was and gives its parts the ruin material.</summary>
        private Broken Take(Entity building, CombatEffectsSettings settings)
        {
            var ruin = EntityManager.GetComponentData<CityRuin>(building);
            var size = ruin.Ruin.IsCreated ? ruin.Ruin.Value.CalculateAabb().Extents : default;
            var foot = (Vector3)EntityManager.GetComponentData<LocalToWorld>(building).Position;
            var parts = new List<Entity>();
            foreach (var part in EntityManager.GetBuffer<CityBuildingPart>(building, isReadOnly: true))
                if (EntityManager.HasComponent<MaterialMeshInfo>(part.Value)) parts.Add(part.Value);
            var broken = new Broken
            {
                Building = building,
                Parts = parts.ToArray(),
                Whole = new MaterialMeshInfo[parts.Count],
                Poses = new float4x4[parts.Count],
                Foot = foot,
                Radius = Mathf.Max(size.x, size.z) * 0.5f,
                RuinHeight = size.y,
                Seed = EntityManager.GetComponentData<CityBuilding>(building).Id,
            };
            for (var i = 0; i < broken.Parts.Length; i++)
            {
                broken.Whole[i] = EntityManager.GetComponentData<MaterialMeshInfo>(broken.Parts[i]);
                broken.Poses[i] = EntityManager.GetComponentData<LocalToWorld>(broken.Parts[i]).Value;
            }
            if (settings == null || settings.BuildingRuinMaterial == null || broken.Parts.Length == 0) return broken;
            var graphics = World.GetExistingSystemManaged<EntitiesGraphicsSystem>();
            if (graphics == null) return broken;
            for (var i = 0; i < broken.Parts.Length; i++)
            {
                if (!TryMesh(broken.Parts[i], broken.Whole[i], out var mesh, out var subMesh, out var material)) continue;
                EnsureMaterial(settings, material, graphics);
                EntityManager.SetComponentData(broken.Parts[i], new MaterialMeshInfo(_materialId, graphics.RegisterMesh(mesh), (ushort)subMesh));
            }
            return broken;
        }

        /// <summary>One ruin material per city: the ruin shader with the textures and values of the city's own material.</summary>
        private void EnsureMaterial(CombatEffectsSettings settings, Material building, EntitiesGraphicsSystem graphics)
        {
            if (_material != null) return;
            _material = new Material(settings.BuildingRuinMaterial) { name = "City Ruins", hideFlags = HideFlags.DontSave };
            if (building != null) _material.CopyMatchingPropertiesFromMaterial(building);
            _materialId = graphics.RegisterMaterial(_material);
        }

        private bool TryMesh(Entity part, MaterialMeshInfo info, out Mesh mesh, out int subMesh, out Material material)
        {
            mesh = null;
            material = null;
            subMesh = info.SubMesh;
            if (!EntityManager.HasComponent<RenderMeshArray>(part)) return false;
            // The same managed read as VisionSystem.MeshesOf: the package has no unmanaged way yet.
#pragma warning disable CS0618
            var array = EntityManager.GetSharedComponentManaged<RenderMeshArray>(part);
#pragma warning restore CS0618
            if (info.HasMaterialMeshIndexRange)
            {
                // City buildings have one material, so the range has one entry.
                var index = array.MaterialMeshIndices[info.MaterialMeshIndexRange.start];
                mesh = array.MeshReferences[index.MeshIndex].Value;
                material = array.MaterialReferences[index.MaterialIndex].Value;
                subMesh = index.SubMeshIndex;
            }
            else
            {
                mesh = array.GetMesh(info);
                material = array.GetMaterial(info);
            }
            return mesh != null;
        }

        private void Look(Broken broken, float4 value)
        {
            foreach (var part in broken.Parts)
            {
                if (!EntityManager.Exists(part)) continue;
                if (!EntityManager.HasComponent<CityBreakLook>(part)) EntityManager.AddComponent<CityBreakLook>(part);
                EntityManager.SetComponentData(part, new CityBreakLook { Value = value });
            }
        }

        private void Restore(Broken broken)
        {
            broken.Bites.Clear();
            WriteBites(broken);
            for (var i = 0; i < broken.Parts.Length; i++)
            {
                var part = broken.Parts[i];
                if (!EntityManager.Exists(part) || !EntityManager.HasComponent<MaterialMeshInfo>(part)) continue;
                EntityManager.SetComponentData(part, broken.Whole[i]);
                EntityManager.SetComponentData(part, new LocalToWorld { Value = broken.Poses[i] });
            }
            foreach (var light in broken.Lights)
                if (light != null) light.enabled = true;
            foreach (var plume in broken.Plumes)
                if (plume != null) plume.Play(true);
            DropRubble(broken);
            _falls.Remove(broken);
            _smoking.Remove(broken);
        }

        // -- holes -------------------------------------------------------------------------------------------------------

        /// <summary>Puts the holes of the city's list on their buildings, when the list changed.</summary>
        private void ShowBites(PresentationContext context, CombatEffectsSettings settings)
        {
            if (!SystemAPI.TryGetSingletonBuffer<CityBite>(out var bites, isReadOnly: true) || settings == null) return;
            if (SystemAPI.GetSingleton<CityState>().Ready == 0) return;
            var changed = _bitesStale;
            _bitesStale = false;
            var count = Mathf.Min(bites.Length, _shownBites.Length);
            for (var i = 0; i < count && !changed; i++) changed = !Same(bites[i], _shownBites[i]);
            if (!changed)
            {
                _bitesKnown = true;
                return;
            }

            // Copy first: giving a building the ruin material changes entities, and then the list is not valid.
            var before = (CityBite[])_shownBites.Clone();
            for (var i = 0; i < count; i++) _shownBites[i] = bites[i];
            if (_byId.Count != _buildingQuery.CalculateEntityCount())
            {
                _byId.Clear();
                using var buildings = _buildingQuery.ToEntityArray(Unity.Collections.Allocator.Temp);
                foreach (var building in buildings) _byId[EntityManager.GetComponentData<CityBuilding>(building).Id] = building;
            }

            foreach (var broken in _broken.Values)
            {
                broken.HadBites = broken.Bites.Count > 0;
                broken.Bites.Clear();
            }
            _burning.Clear();
            var particles = context?.Effects?.Particles;
            var hasAtmosphere = SystemAPI.TryGetSingleton<CityAtmosphere>(out var atmosphere);
            var dust = DamageParticles.MapDust(settings, hasAtmosphere, atmosphere.Colour);
            for (var i = 0; i < count; i++)
            {
                var bite = _shownBites[i];
                if (bite.Radius <= 0f || !_byId.TryGetValue(bite.Building, out var building)) continue;
                if (!_broken.TryGetValue(building, out var broken))
                {
                    broken = Take(building, settings);
                    _broken.Add(building, broken);
                    Look(broken, new float4(NoCut, 0f, 0f, 0f));
                }
                if (broken.State == CityBuildingState.Ruin) continue;
                broken.Bites.Add(bite);
                if (bite.Burning != 0) _burning.Add(bite);
                // New, or clearly larger: a burst of dust and pieces.
                var isNew = before[i].Building != bite.Building || before[i].Radius <= 0f || math.distancesq(before[i].Position, bite.Position) > 1f;
                if (!_bitesKnown || particles == null || (!isNew && bite.Radius < before[i].Radius + 0.4f)) continue;
                particles.EmitCollapse((Vector3)bite.Position - Vector3.up * (bite.Radius * 1.5f), bite.Radius * 0.6f, bite.Radius * 2f, dust, isNew ? 10 : 4);
                particles.EmitSparks(bite.Position, Vector3.up, 12);
            }
            _bitesKnown = true;

            _healed.Clear();
            foreach (var broken in _broken.Values)
            {
                if (broken.HadBites || broken.Bites.Count > 0) WriteBites(broken);
                if (broken.State == CityBuildingState.Whole && broken.Bites.Count == 0) _healed.Add(broken);
            }
            foreach (var broken in _healed)
            {
                _broken.Remove(broken.Building);
                Restore(broken);
            }
        }

        private static bool Same(in CityBite a, in CityBite b) =>
            a.Building == b.Building && a.Radius == b.Radius && a.Burning == b.Burning && math.all(a.Position == b.Position);

        private static readonly ComponentTypeSet BiteLooks = new(ComponentType.ReadWrite<CityBiteLook0>(),
            ComponentType.ReadWrite<CityBiteLook1>(), ComponentType.ReadWrite<CityBiteLook2>(), ComponentType.ReadWrite<CityBiteLook3>());

        private void WriteBites(Broken broken)
        {
            foreach (var part in broken.Parts)
            {
                if (!EntityManager.Exists(part)) continue;
                if (!EntityManager.HasComponent<CityBiteLook0>(part))
                {
                    if (broken.Bites.Count == 0) continue;
                    EntityManager.AddComponent(part, BiteLooks);
                }
                EntityManager.SetComponentData(part, new CityBiteLook0 { Value = Hole(broken, 0) });
                EntityManager.SetComponentData(part, new CityBiteLook1 { Value = Hole(broken, 1) });
                EntityManager.SetComponentData(part, new CityBiteLook2 { Value = Hole(broken, 2) });
                EntityManager.SetComponentData(part, new CityBiteLook3 { Value = Hole(broken, 3) });
            }
        }

        private static float4 Hole(Broken broken, int index)
        {
            if (index >= broken.Bites.Count) return float4.zero;
            var bite = broken.Bites[index];
            return new float4(bite.Position, bite.Radius + (bite.Burning != 0 ? 100f : 0f));
        }

        private static void DropRubble(Broken broken)
        {
            if (broken.Rubble == null) return;
            Object.Destroy(broken.Rubble.GetComponent<MeshFilter>().sharedMesh);
            Object.Destroy(broken.Rubble);
        }

        // Baked lights and particle systems are companion objects, which the package gives only through the managed call.
#pragma warning disable CS0618
        /// <summary>The lights and plumes on the part that falls go off.</summary>
        private void LightsOff(Broken broken)
        {
            var ruin = EntityManager.GetComponentData<CityRuin>(broken.Building);
            if (!ruin.Whole.IsCreated) return;
            var box = ruin.Whole.Value.CalculateAabb();
            var toLocal = math.fastinverse(EntityManager.GetComponentData<LocalToWorld>(broken.Building).Value);
            using (var lights = _lightQuery.ToEntityArray(Unity.Collections.Allocator.Temp))
                foreach (var entity in lights)
                {
                    if (!OnBuilding(entity)) continue;
                    var light = EntityManager.GetComponentObject<Light>(entity);
                    if (light == null || !light.enabled) continue;
                    light.enabled = false;
                    broken.Lights.Add(light);
                }
            using (var plumes = _plumeQuery.ToEntityArray(Unity.Collections.Allocator.Temp))
                foreach (var entity in plumes)
                {
                    if (!OnBuilding(entity)) continue;
                    var plume = EntityManager.GetComponentObject<ParticleSystem>(entity);
                    if (plume == null || !plume.isPlaying) continue;
                    plume.Stop(true, ParticleSystemStopBehavior.StopEmitting);
                    broken.Plumes.Add(plume);
                }

            bool OnBuilding(Entity entity)
            {
                var at = math.transform(toLocal, EntityManager.GetComponentData<LocalToWorld>(entity).Position);
                return at.y > broken.RuinHeight - 2f && at.y < box.Max.y + 8f &&
                       math.all(at.xz > box.Min.xz - 2f) && math.all(at.xz < box.Max.xz + 2f);
            }
        }

#pragma warning restore CS0618

        // -- falls -------------------------------------------------------------------------------------------------------

        private void StartFalls(PresentationContext context)
        {
            var eye = Eye();
            _new.Sort((a, b) => (a.Foot - eye).sqrMagnitude.CompareTo((b.Foot - eye).sqrMagnitude));
            var full = 0;
            foreach (var fall in _falls)
                if (fall.Full) full++;
            var crashes = 0;
            var cue = context?.Sounds != null ? context.Sounds.BuildingCollapse : null;
            foreach (var fall in _new)
            {
                fall.Full = full < FullClouds;
                if (fall.Full) full++;
                _falls.Add(fall);
                if (cue == null || context.Audio == null || crashes++ >= Crashes) continue;
                // A tower is louder than a block.
                context.Audio.Play(cue, fall.Foot, Mathf.Lerp(0.6f, 1f, Mathf.InverseLerp(15f, 200f, fall.Drop)));
            }
        }

        private void MoveFalls(DamageParticles particles, Color dust, CombatEffectsSettings settings, float now)
        {
            for (var i = _falls.Count - 1; i >= 0; i--)
            {
                var fall = _falls[i];
                var share = (now - fall.Start) / fall.Seconds;
                if (now >= fall.NextPuff)
                {
                    // More dust towards the end: it must hide the change to the ruin.
                    var puffs = fall.Full ? Mathf.RoundToInt(FullPuffs * (0.6f + share)) : FewPuffs;
                    particles.EmitCollapse(fall.Foot, fall.Radius, fall.RuinHeight * 1.3f, dust, puffs);
                    fall.NextPuff = now + (fall.Full ? PuffSeconds : PuffSeconds * 3f);
                }
                if (share < 1f)
                {
                    Pose(fall, BuildingHits.FallCurve(share));
                    continue;
                }
                _falls.RemoveAt(i);
                particles.EmitCollapse(fall.Foot, fall.Radius, fall.RuinHeight * 1.5f, dust, fall.Full ? FullPuffs * 2 : FewPuffs * 2);
                Finish(fall, settings);
            }
        }

        /// <summary>The model sinks by its share of the drop and leans about its foot.</summary>
        private void Pose(Broken fall, float share)
        {
            var heading = fall.Seed * 2.399963f;   // golden angle: neighbours lean different ways
            var axis = new float3(math.cos(heading), 0f, math.sin(heading));
            var foot = (float3)fall.Foot;
            var move = math.mul(float4x4.Translate(foot - new float3(0f, fall.Drop * share, 0f)),
                math.mul(new float4x4(quaternion.AxisAngle(axis, math.radians(fall.Lean * share)), float3.zero), float4x4.Translate(-foot)));
            for (var i = 0; i < fall.Parts.Length; i++)
                if (EntityManager.Exists(fall.Parts[i]))
                    EntityManager.SetComponentData(fall.Parts[i], new LocalToWorld { Value = math.mul(move, fall.Poses[i]) });
        }

        /// <summary>The ruin as it stays: the model in its place, cut off, with its rubble.</summary>
        private void Finish(Broken broken, CombatEffectsSettings settings)
        {
            Pose(broken, 0f);
            Look(broken, new float4(broken.Foot.y + broken.RuinHeight, 1f, 1f, broken.RuinHeight));
            _smoking.Clear();   // sorted again at the next puff
            _nextSort = 0f;
            if (settings == null || settings.RubbleMaterial == null || broken.Rubble != null) return;
            var ruin = EntityManager.GetComponentData<CityRuin>(broken.Building);
            CityRuinShape.Boxes(ruin.Ruin, _boxes);
            if (_boxes.Count == 0) return;
            broken.Rubble = new GameObject("Ruin Rubble");
            var pose = EntityManager.GetComponentData<LocalToWorld>(broken.Building);
            broken.Rubble.transform.SetPositionAndRotation(pose.Position, pose.Rotation);
            broken.Rubble.AddComponent<MeshFilter>().sharedMesh = _rubble.Build(_boxes, broken.Seed);
            var renderer = broken.Rubble.AddComponent<MeshRenderer>();
            renderer.sharedMaterial = settings.RubbleMaterial;
            renderer.motionVectorGenerationMode = MotionVectorGenerationMode.Camera;
        }

        // -- smoke -------------------------------------------------------------------------------------------------------

        /// <summary>A thin smoke column and small flames on the nearest ruins.</summary>
        private void Smoke(DamageParticles particles, CombatEffectsSettings settings, float now)
        {
            _nextSmoke = now + SmokeSeconds;
            if (now >= _nextSort)
            {
                _nextSort = now + 2f;
                var eye = Eye();
                _smoking.Clear();
                foreach (var broken in _broken.Values)
                    if (broken.Rubble != null && (broken.Foot - eye).sqrMagnitude < SmokeRange * SmokeRange) _smoking.Add(broken);
                _smoking.Sort((a, b) => (a.Foot - eye).sqrMagnitude.CompareTo((b.Foot - eye).sqrMagnitude));
                if (_smoking.Count > SmokingRuins) _smoking.RemoveRange(SmokingRuins, _smoking.Count - SmokingRuins);
                _burning.Sort((a, b) => ((Vector3)a.Position - eye).sqrMagnitude.CompareTo(((Vector3)b.Position - eye).sqrMagnitude));
            }
            for (var i = 0; i < _burning.Count && i < BurningHoles; i++)
            {
                var at = (Vector3)_burning[i].Position;
                particles.EmitRuinSmoke(at + Vector3.up * (_burning[i].Radius * 0.6f), _burning[i].Radius * 0.7f, settings.HeavySmokeColour);
                particles.EmitFlames(at - Vector3.up * (_burning[i].Radius * 0.4f) + UnityEngine.Random.insideUnitSphere * (_burning[i].Radius * 0.4f),
                    Vector3.up, Vector3.up * 2f, 1f, 3);
            }
            foreach (var ruin in _smoking)
            {
                var heading = ruin.Seed * 1.7f;
                var spot = ruin.Foot + new Vector3(Mathf.Cos(heading), 0f, Mathf.Sin(heading)) * (ruin.Radius * 0.35f) +
                           Vector3.up * ruin.RuinHeight;
                particles.EmitRuinSmoke(spot, Mathf.Clamp(ruin.Radius * 0.25f, 2f, 7f), settings.HeavySmokeColour);
                if (ruin.Seed % 2 == 0) particles.EmitFlames(spot - Vector3.up, Vector3.up, Vector3.up * 2f, 1f, 2);
            }
        }

        private static Vector3 Eye()
        {
            var main = UnityEngine.Camera.main;
            return main != null ? main.transform.position : Vector3.zero;
        }
    }
}
