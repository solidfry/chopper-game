using System.Collections.Generic;
using Chopper.Presentation.Audio;
using Chopper.Presentation.Bridge;
using Chopper.Simulation.Combat;
using Chopper.Simulation.Ground;
using Chopper.Simulation.Match;
using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;
using Unity.Rendering;
using Unity.Transforms;
using UnityEngine;

namespace Chopper.Presentation.Effects
{
    /// <summary>
    /// Client only. What a ground vehicle (the AA truck) looks and sounds like while it drives: wheels that turn, dust
    /// behind it, an engine, and team lights (blue for a friend, red for an enemy, as in the HUD; off when it is destroyed).
    /// Everything comes from how the replicated hull moves, so it needs no network data.
    /// </summary>
    [WorldSystemFilter(WorldSystemFilterFlags.ClientSimulation)]
    [UpdateInGroup(typeof(PresentationSystemGroup))]
    public partial class GroundVehicleLookSystem : PresentationSystemBase
    {
        /// <summary>How fast the measured speed follows (1/s): the snapshots make it shake.</summary>
        private const float SpeedResponse = 8f;
        /// <summary>The engine follows the speed slowly (1/s), as a heavy one does.</summary>
        private const float EngineResponse = 1.5f;
        /// <summary>Metres per second at which the dust and the engine are at their most.</summary>
        private const float FullSpeed = 8f;
        /// <summary>A bigger step than this in a frame is a jump (placed on its street, a lag spike), not driving.</summary>
        private const float MaxStep = 5f;

        private sealed class Look
        {
            public float3 Position;
            public float3 Forward;
            public float Speed;
            public float YawRate;
            public float Effort;
            public ParticleSystem Dust;
            public SoundLoop Engine;
            public float4 Light = -1f;
        }

        private readonly Dictionary<Entity, Look> _looks = new();
        private readonly HashSet<Entity> _seen = new();
        private readonly List<Entity> _gone = new();
        private PresentationContext _context;
        private Transform _root;

        protected override void OnCreate()
        {
            base.OnCreate();
            RequireForUpdate<NetworkStreamInGame>();
        }

        protected override void OnDestroy() => Clear();

        protected override void OnUpdate()
        {
            if (!TryGetContext(out var context) || context.Effects.Settings == null)
            {
                Clear();
                return;
            }
            if (_context != context)
            {
                Clear();
                _context = context;
            }
            var settings = context.Effects.Settings;
            var deltaTime = SystemAPI.Time.DeltaTime;
            if (deltaTime <= 0f) return;
            var localTeam = TeamRules.None;
            foreach (var team in SystemAPI.Query<RefRO<Team>>().WithAll<GhostOwnerIsLocal>()) localTeam = team.ValueRO.Value;

            _seen.Clear();
            var transforms = SystemAPI.GetComponentLookup<LocalTransform>();
            using var ecb = new EntityCommandBuffer(Allocator.Temp);
            foreach (var (rig, wheels, turret, config, pose, entity) in SystemAPI
                         .Query<RefRO<GroundVehicleRig>, DynamicBuffer<GroundWheel>, RefRO<TurretState>, RefRO<TurretConfig>, RefRO<LocalToWorld>>()
                         .WithEntityAccess())
            {
                _seen.Add(entity);
                var position = pose.ValueRO.Position;
                var forward = pose.ValueRO.Forward;
                if (!_looks.TryGetValue(entity, out var look))
                    _looks[entity] = look = new Look { Position = position, Forward = forward };
                Measure(look, position, forward, deltaTime);

                foreach (var wheel in wheels)
                {
                    if (!transforms.TryGetComponent(wheel.Value, out var local)) continue;
                    var turn = GroundDrive.WheelSpeed(look.Speed, look.YawRate, local.Position.x) / rig.ValueRO.WheelRadius * deltaTime;
                    local.Rotation = math.normalize(math.mul(local.Rotation, quaternion.RotateX(turn)));
                    transforms[wheel.Value] = local;
                }

                var down = turret.ValueRO.Down;
                var light = LightColour(settings, config.ValueRO.Team, localTeam, down);
                if (!light.Equals(look.Light) && EntityManager.HasComponent<MaterialMeshInfo>(rig.ValueRO.Lights))
                {
                    look.Light = light;
                    ecb.AddComponent(rig.ValueRO.Lights, new URPMaterialPropertyEmissionColor { Value = light });
                }

                var moving = math.saturate(math.abs(look.Speed) / FullSpeed);
                DriveDust(look, settings, pose.ValueRO, moving);
                DriveEngine(look, context, position, down, moving, deltaTime);
            }
            ecb.Playback(EntityManager);
            RemoveMissing();
        }

        private static void Measure(Look look, float3 position, float3 forward, float deltaTime)
        {
            var step = position - look.Position;
            var follow = 1f - math.exp(-SpeedResponse * deltaTime);
            var speed = math.length(step) > MaxStep ? 0f : math.dot(step, forward) / deltaTime;
            var yaw = math.atan2(math.cross(look.Forward, forward).y, math.dot(look.Forward, forward)) / deltaTime;
            look.Speed = math.lerp(look.Speed, speed, follow);
            look.YawRate = math.lerp(look.YawRate, yaw, follow);
            look.Position = position;
            look.Forward = forward;
        }

        private static float4 LightColour(CombatEffectsSettings settings, byte team, byte localTeam, bool down)
        {
            if (down) return new float4(0f, 0f, 0f, 1f);
            var colour = team != TeamRules.None && team == localTeam ? settings.FriendLight : settings.EnemyLight;
            var linear = colour.linear * settings.VehicleLightGlow;
            return new float4(linear.r, linear.g, linear.b, 1f);
        }

        private void DriveEngine(Look look, PresentationContext context, float3 position, bool down, float moving, float deltaTime)
        {
            var audio = context.Audio;
            var cue = context.Sounds != null ? context.Sounds.TruckEngine : null;
            if (audio == null || cue == null) return;
            if (down)
            {
                if (look.Engine != null) audio.StopLoop(look.Engine);
                look.Engine = null;
                return;
            }
            look.Effort = math.lerp(look.Effort, moving, 1f - math.exp(-EngineResponse * deltaTime));
            look.Engine ??= audio.StartLoop(cue, position);
            look.Engine?.Set(position, math.lerp(0.5f, 1f, look.Effort), math.lerp(0.75f, 1.35f, look.Effort));
        }

        private void DriveDust(Look look, CombatEffectsSettings settings, in LocalToWorld pose, float moving)
        {
            if (settings.DownwashMaterial == null) return;
            if (look.Dust == null)
            {
                if (moving < 0.1f) return;
                look.Dust = CreateDust(settings, DustColour(settings));
            }
            // Behind the middle of the wheel base, on the ground.
            look.Dust.transform.SetPositionAndRotation(pose.Position - pose.Forward * 2.2f + pose.Up * 0.35f, pose.Rotation);
            var emission = look.Dust.emission;
            emission.rateOverTime = settings.VehicleDustRate * moving * moving;
            if (moving > 0.05f && !look.Dust.isPlaying) look.Dust.Play();
            else if (moving <= 0.05f && look.Dust.isEmitting) look.Dust.Stop(true, ParticleSystemStopBehavior.StopEmitting);
        }

        /// <summary>The map's dust, as the rotor wash has it: the colour of its height fog (sand, ash).</summary>
        private Color DustColour(CombatEffectsSettings settings)
        {
            var dust = settings.DownwashColour;
            if (!SystemAPI.TryGetSingleton<Chopper.Simulation.Visuals.CityAtmosphere>(out var atmosphere)) return dust;
            var fog = new Color(atmosphere.Colour.x, atmosphere.Colour.y, atmosphere.Colour.z).gamma;
            return new Color(fog.r, fog.g, fog.b, dust.a);
        }

        private ParticleSystem CreateDust(CombatEffectsSettings settings, Color colour)
        {
            if (_root == null) _root = new GameObject("Vehicle Dust").transform;
            var go = new GameObject("Dust");
            go.transform.SetParent(_root, false);
            var system = go.AddComponent<ParticleSystem>();
            system.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);

            var main = system.main;
            main.playOnAwake = false;
            main.simulationSpace = ParticleSystemSimulationSpace.World;
            main.maxParticles = 200;
            main.startLifetime = new ParticleSystem.MinMaxCurve(1.6f, 3.2f);
            main.startSpeed = 0f;
            main.startSize = new ParticleSystem.MinMaxCurve(1.8f, 3.4f);
            main.startRotation = new ParticleSystem.MinMaxCurve(0f, Mathf.PI * 2f);
            main.startColor = new ParticleSystem.MinMaxGradient(colour, colour * new Color(0.82f, 0.8f, 0.78f, 1f));

            // Over the rear wheels of both sides.
            var shape = system.shape;
            shape.shapeType = ParticleSystemShapeType.Box;
            shape.scale = new Vector3(2.8f, 0.1f, 2.4f);

            var velocity = system.velocityOverLifetime;
            velocity.enabled = true;
            velocity.space = ParticleSystemSimulationSpace.World;
            velocity.x = new ParticleSystem.MinMaxCurve(-0.6f, 0.6f);
            velocity.y = new ParticleSystem.MinMaxCurve(0.4f, 1.2f);
            velocity.z = new ParticleSystem.MinMaxCurve(-0.6f, 0.6f);

            var size = system.sizeOverLifetime;
            size.enabled = true;
            size.size = new ParticleSystem.MinMaxCurve(1f, new AnimationCurve(new Keyframe(0f, 0.5f), new Keyframe(1f, 2.4f)));

            var fade = new Gradient();
            fade.SetKeys(new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) },
                new[] { new GradientAlphaKey(0f, 0f), new GradientAlphaKey(0.34f, 0.12f), new GradientAlphaKey(0.16f, 0.5f), new GradientAlphaKey(0f, 1f) });
            var colourOverLifetime = system.colorOverLifetime;
            colourOverLifetime.enabled = true;
            colourOverLifetime.color = new ParticleSystem.MinMaxGradient(fade);

            var rotation = system.rotationOverLifetime;
            rotation.enabled = true;
            rotation.z = new ParticleSystem.MinMaxCurve(-0.4f, 0.4f);

            SmokeSheet.Apply(system);
            var renderer = go.GetComponent<ParticleSystemRenderer>();
            renderer.renderMode = ParticleSystemRenderMode.Billboard;
            renderer.sharedMaterial = settings.DownwashMaterial;
            renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            renderer.receiveShadows = false;
            renderer.sortMode = ParticleSystemSortMode.Distance;
            return system;
        }

        private void RemoveMissing()
        {
            _gone.Clear();
            foreach (var entity in _looks.Keys)
                if (!_seen.Contains(entity)) _gone.Add(entity);
            foreach (var entity in _gone)
            {
                var look = _looks[entity];
                if (look.Engine != null) _context.Audio?.StopLoop(look.Engine);
                if (look.Dust != null)
                {
                    // Let the last dust fade, then remove it.
                    look.Dust.Stop(true, ParticleSystemStopBehavior.StopEmitting);
                    Object.Destroy(look.Dust.gameObject, 4f);
                }
                _looks.Remove(entity);
            }
        }

        private void Clear()
        {
            foreach (var look in _looks.Values)
                if (look.Engine != null) _context?.Audio?.StopLoop(look.Engine);
            _looks.Clear();
            if (_root != null) Object.Destroy(_root.gameObject);
            _root = null;
            _context = null;
        }
    }
}
