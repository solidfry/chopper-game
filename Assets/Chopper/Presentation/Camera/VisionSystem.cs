using System.Collections.Generic;
using Chopper.Presentation.Bridge;
using Chopper.Simulation.Combat;
using Chopper.Simulation.Flight;
using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;
using Unity.Rendering;
using Unity.Transforms;
using UnityEngine;

namespace Chopper.Presentation.Camera
{
    /// <summary>
    /// Client only. While a special view of the optics is on (<see cref="ZoomState.ShownVision"/>), finds what it marks
    /// (<see cref="VisionMath.Signal"/>: live targets other than the player's own chopper, and missiles in flight) and
    /// gives the frame to the camera rig, which draws the picture (<see cref="VisionEffects"/>). A mark with a model (the
    /// target's Entities Graphics renderers) turns blue (<see cref="VisionShape"/>); a mark without one (flares,
    /// rockets, blasts) gets a glow. After the camera and transform systems, so the marks use this frame's poses. The
    /// one place that reads ECS for the views.
    /// </summary>
    [WorldSystemFilter(WorldSystemFilterFlags.ClientSimulation)]
    [UpdateInGroup(typeof(PresentationSystemGroup))]
    [UpdateAfter(typeof(LocalChopperCameraSystem))]
    public partial class VisionSystem : PresentationSystemBase
    {
        /// <summary>Most marks per frame (the pool of glow quads stays small).</summary>
        private const int MaxGlows = 48;
        /// <summary>Most model parts drawn blue per frame.</summary>
        private const int MaxShapes = 512;
        /// <summary>A missile moves at least this fast for the kinetic tracker (its velocity is not sent to every client).</summary>
        private const float MissileSpeed = 100f;

        private readonly List<VisionGlow> _glows = new();
        private readonly List<VisionShape> _shapes = new();
        /// <summary>The meshes of each renderer entity (read once: the shared render mesh array is managed).</summary>
        private readonly Dictionary<Entity, (Mesh Mesh, int SubMesh)[]> _meshes = new();
        private static readonly (Mesh, int)[] NoMeshes = System.Array.Empty<(Mesh, int)>();
        private readonly List<GameObject> _moduleVisuals = new();
        private readonly List<MeshFilter> _filters = new();
        private Chopper.Presentation.Visuals.ModuleVisualSystem _modules;
        private readonly List<HeatMark> _marks = new();
        /// <summary>Speed from the drawn movement: a remote chopper's physics velocity is not on every client.</summary>
        private readonly Dictionary<Entity, MeasuredVelocity> _speeds = new();
        private readonly HashSet<Entity> _seen = new();
        private readonly List<Entity> _gone = new();

        protected override void OnCreate()
        {
            base.OnCreate();
            RequireForUpdate<NetworkStreamInGame>();
        }

        protected override void OnUpdate()
        {
            if (!TryGetContext(out var context) || context.CameraRig == null) return;
            var rig = context.CameraRig;
            var zoom = context.Zoom;
            var mode = zoom.ShownVision;

            _glows.Clear();
            _shapes.Clear();
            // Always read, so marks do not pile up while no view is on.
            _marks.Clear();
            var deltaTime = UnityEngine.Time.deltaTime;
            context.HeatMarks.Collect(_marks, deltaTime);
            if (!VisionMath.MarksTargets(mode))
            {
                _speeds.Clear();
                _meshes.Clear();
            }
            if (VisionMath.MarksTargets(mode))
            {
                float3 eye = rig.transform.position;
                var range = zoom.VisionRange;

                foreach (var (targetable, health, pose, entity) in SystemAPI
                             .Query<RefRO<Targetable>, RefRO<Health>, RefRO<LocalToWorld>>()
                             .WithNone<GhostOwnerIsLocal>()
                             .WithEntityAccess())
                {
                    if (health.ValueRO.IsDead) continue;
                    _seen.Add(entity);
                    _speeds.TryGetValue(entity, out var measured);
                    measured.Update(pose.ValueRO.Position, deltaTime);
                    _speeds[entity] = measured;
                    var speed = measured.Speed;
                    var boosting = SystemAPI.HasComponent<ChopperFlightState>(entity) &&
                                   SystemAPI.GetComponent<ChopperFlightState>(entity).Boosting;
                    Add(mode, pose.ValueRO.Position, Seeker.Heat(targetable.ValueRO, speed, boosting), speed, eye, range, entity);

                    // Burning flares: a second, hotter mark on the flare cloud (thermal sees the decoy too).
                    if (mode == VisionMode.Thermal && SystemAPI.HasComponent<CountermeasureState>(entity))
                    {
                        var flares = SystemAPI.GetComponent<CountermeasureState>(entity);
                        if (flares.FlaresInAir)
                            Add(mode, FlareFlight.Position(flares), VisionMath.FlareHeat, speed, eye, range);
                    }
                }
                ForgetGone();

                foreach (var (pose, entity) in SystemAPI.Query<RefRO<LocalToWorld>>().WithAll<GuidedMissile>().WithEntityAccess())
                    Add(mode, pose.ValueRO.Position, VisionMath.MissileHeat, MissileSpeed, eye, range, entity);

                // Rockets in flight and fresh blasts, from the effect systems. Deep scan marks targets only.
                if (mode != VisionMode.DeepScan)
                    foreach (var mark in _marks)
                        Add(mode, mark.Position, mark.Heat, mark.Speed, eye, range);
            }

            rig.ShowVision(mode, zoom.VisionBlend, _glows, _shapes);
        }

        /// <summary>Drops the speed records of targets that are gone (dead, left).</summary>
        private void ForgetGone()
        {
            if (_speeds.Count == _seen.Count)
            {
                _seen.Clear();
                return;
            }
            _gone.Clear();
            foreach (var entity in _speeds.Keys)
                if (!_seen.Contains(entity)) _gone.Add(entity);
            foreach (var entity in _gone) _speeds.Remove(entity);
            _seen.Clear();
        }

        /// <summary>A mark: the model of <paramref name="model"/> turns blue, or a glow when it has none.</summary>
        private void Add(VisionMode mode, float3 position, float heat, float speed, float3 eye, float range, Entity model = default)
        {
            var strength = VisionMath.Signal(mode, heat, speed, math.distance(eye, position), range);
            if (strength <= 0f) return;
            if (model != Entity.Null && AddModel(model, strength)) return;
            if (_glows.Count < MaxGlows) _glows.Add(new VisionGlow { Position = position, Strength = strength });
        }

        /// <summary>Every shown renderer of the entity and its linked children (a chopper's hull, rotors, gear).</summary>
        private bool AddModel(Entity entity, float strength)
        {
            var added = false;
            if (!SystemAPI.HasBuffer<LinkedEntityGroup>(entity)) added = AddPart(entity, strength);
            else
            {
                var group = EntityManager.GetBuffer<LinkedEntityGroup>(entity, true);
                for (var i = 0; i < group.Length; i++) added |= AddPart(group[i].Value, strength);
            }
            // Engine, weapon and other module visuals are GameObjects that follow the chopper: they turn blue too.
            _modules ??= World.GetExistingSystemManaged<Chopper.Presentation.Visuals.ModuleVisualSystem>();
            if (!added || _modules == null) return added;
            _modules.VisualsOf(entity, _moduleVisuals);
            foreach (var visual in _moduleVisuals)
                VisionShapes.AddRenderers(visual.transform, strength, _shapes, _filters, MaxShapes);
            return true;
        }

        private bool AddPart(Entity part, float strength)
        {
            if (!SystemAPI.HasComponent<MaterialMeshInfo>(part) || !SystemAPI.IsComponentEnabled<MaterialMeshInfo>(part)) return false;
            if (SystemAPI.HasComponent<DisableRendering>(part) || !SystemAPI.HasComponent<LocalToWorld>(part)) return false;
            if (!_meshes.TryGetValue(part, out var meshes))
            {
                meshes = MeshesOf(part);
                _meshes[part] = meshes;
            }
            if (meshes.Length == 0) return false;
            Matrix4x4 matrix = SystemAPI.GetComponent<LocalToWorld>(part).Value;
            foreach (var (mesh, subMesh) in meshes)
            {
                if (_shapes.Count >= MaxShapes) break;
                _shapes.Add(new VisionShape { Mesh = mesh, SubMesh = subMesh, LocalToWorld = matrix, Strength = strength });
            }
            return true;
        }

        /// <summary>The meshes a renderer entity draws (one, or a range of meshes and sub-meshes).</summary>
        private (Mesh, int)[] MeshesOf(Entity part)
        {
            if (!EntityManager.HasComponent<RenderMeshArray>(part)) return NoMeshes;
            // RenderMeshArray holds managed arrays, and Entities Graphics (6.6) gives no unmanaged way to read a
            // mesh range. Remove this when the package gives one; the single-mesh case could use
            // MaterialMeshInfo.MeshID with EntitiesGraphicsSystem.GetMesh.
#pragma warning disable CS0618
            var array = EntityManager.GetSharedComponentManaged<RenderMeshArray>(part);
#pragma warning restore CS0618
            var info = EntityManager.GetComponentData<MaterialMeshInfo>(part);
            try
            {
                if (!info.HasMaterialMeshIndexRange)
                {
                    var mesh = array.GetMesh(info);
                    return mesh != null ? new[] { (mesh, (int)info.SubMesh) } : NoMeshes;
                }
                var range = info.MaterialMeshIndexRange;
                var found = new List<(Mesh, int)>();
                for (var i = range.start; i < range.end; i++)
                {
                    var index = array.MaterialMeshIndices[i];
                    var mesh = array.MeshReferences[index.MeshIndex].Value;
                    if (mesh != null) found.Add((mesh, index.SubMeshIndex));
                }
                return found.ToArray();
            }
            catch (System.Exception)
            {
                // A runtime-registered mesh (not in the array): no model, the mark falls back to a glow.
                return NoMeshes;
            }
        }
    }
}
