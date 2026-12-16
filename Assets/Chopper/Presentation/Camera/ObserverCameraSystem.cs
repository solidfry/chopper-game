using System.Collections.Generic;
using Chopper.Presentation.Bridge;
using Chopper.Simulation.Combat;
using Chopper.Simulation.Flight;
using Chopper.Simulation.Ground;
using Chopper.Simulation.Match;
using Chopper.Simulation.Session;
using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;
using Unity.Physics;
using Unity.Transforms;
using UnityEngine.InputSystem;

namespace Chopper.Presentation.Camera
{
    /// <summary>
    /// A spectator's camera (<see cref="ObserveMatch"/>): follows one chopper or circles one ground vehicle, goes to the
    /// action by itself (<see cref="ObserverDirector"/>), and tells the HUD what is in view
    /// (<see cref="Hud.SpectatorHudModel"/>). Keys: left and right arrow = other subject, V = ground vehicles only, F =
    /// follow or circle a chopper, space = change by itself on or off. Test windows: <c>-watch vehicles</c> starts on
    /// the ground vehicles.
    /// </summary>
    [WorldSystemFilter(WorldSystemFilterFlags.ClientSimulation)]
    [UpdateInGroup(typeof(PresentationSystemGroup))]
    public partial class ObserverCameraSystem : PresentationSystemBase
    {
        private const float ChopperDistance = 24f, ChopperHeight = 7f;
        private const float VehicleDistance = 13f, VehicleHeight = 5f;
        /// <summary>Degrees per second round the subject.</summary>
        private const float CircleSpeed = 8f;
        /// <summary>The view stays this far in front of a wall, metres.</summary>
        private const float WallGap = 0.6f;
        /// <summary>With less than this share of the way to the eye free, the eye climbs over the wall.</summary>
        private const float BlockedShare = 0.6f;
        private const float ClimbHeight = 22f;
        /// <summary>The nuke hangs under its carrier: the nearest chopper of the carrying team, metres.</summary>
        private const float CarryDistance = 40f;

        private struct Activity
        {
            public uint Shots;
            public float Health;
            public double FiredAt, HurtAt;
        }

        private readonly ObserverDirector _director = new();
        private readonly List<ObserverSubject> _subjects = new();
        private readonly Dictionary<Entity, Activity> _activity = new();
        private float _yaw;
        private float _climb;
        private bool _circle;

        protected override void OnCreate()
        {
            base.OnCreate();
            RequireForUpdate<ObserveMatch>();
            RequireForUpdate<NetworkStreamInGame>();
            RequireForUpdate<PhysicsWorldSingleton>();
            _director.VehiclesOnly = ServerArgs.String("-watch") == "vehicles";
        }

        protected override void OnUpdate()
        {
            if (!TryGetContext(out var context) || context.CameraRig == null || !context.CameraRig.enabled) return;
            if (context.BlastShot)
            {
                // No pilot in view: their card would sit over the blast.
                context.Spectator.Clear();
                return;
            }

            var step = ReadKeys(context.MenuOpen);
            Collect(out var carrier);

            var deltaTime = UnityEngine.Time.deltaTime;
            context.Observing = _director.Pick(_subjects, step, deltaTime, out var subject, out var cut);
            if (!context.Observing)
            {
                context.Spectator.Clear();
                return;
            }
            ShowSubject(context, subject, subject.Entity == carrier);

            var vehicle = subject.Kind == ObserverSubjectKind.GroundVehicle;
            var heading = math.forward(SystemAPI.GetComponent<LocalToWorld>(subject.Entity).Rotation);
            var behind = math.atan2(-heading.x, -heading.z);
            if (vehicle || _circle) _yaw += math.radians(CircleSpeed) * deltaTime;
            else if (cut) _yaw = behind;
            else _yaw += Turn(_yaw, behind) * (1f - math.exp(-1.5f * deltaTime));

            var target = subject.Position + new float3(0f, vehicle ? 1.5f : 1f, 0f);
            var offset = math.mul(quaternion.RotateY(_yaw), new float3(0f, 0f, vehicle ? VehicleDistance : ChopperDistance));
            offset.y = vehicle ? VehicleHeight : ChopperHeight;
            // A wall in the way: climb above it, and come down when the way is free.
            var blocked = FreeShare(target, offset) < BlockedShare;
            _climb = cut ? (blocked ? 1f : 0f) : math.saturate(_climb + (blocked ? 1.5f : -0.5f) * deltaTime);
            offset.y += ClimbHeight * math.smoothstep(0f, 1f, _climb);
            context.CameraRig.Watch(target, target + offset * FreeShare(target, offset), cut, deltaTime);
        }

        private int ReadKeys(bool menuOpen)
        {
            var keys = Keyboard.current;
            if (keys == null || menuOpen) return 0;
            var step = 0;
            if (keys.rightArrowKey.wasPressedThisFrame) step = 1;
            if (keys.leftArrowKey.wasPressedThisFrame) step = -1;
            if (step != 0) _director.Auto = false;
            if (keys.spaceKey.wasPressedThisFrame) _director.Auto = !_director.Auto;
            if (keys.vKey.wasPressedThisFrame) _director.VehiclesOnly = !_director.VehiclesOnly;
            if (keys.fKey.wasPressedThisFrame) _circle = !_circle;
            return step;
        }

        /// <summary>Everything to watch, with how much happens there.</summary>
        private void Collect(out Entity carrier)
        {
            _subjects.Clear();
            foreach (var (pose, wreck, weapon, health, entity) in SystemAPI
                         .Query<RefRO<LocalToWorld>, RefRO<Wreck>, RefRO<HitscanWeaponState>, RefRO<Health>>()
                         .WithAll<ChopperFlightState>().WithEntityAccess())
                if (!wreck.ValueRO.Active)
                    Add(entity, ObserverSubjectKind.Chopper, pose.ValueRO.Position, weapon.ValueRO.ShotCount, health.ValueRO.Current);
            foreach (var (pose, turret, health, entity) in SystemAPI
                         .Query<RefRO<LocalToWorld>, RefRO<TurretState>, RefRO<Health>>()
                         .WithAll<GroundVehicleRig>().WithEntityAccess())
                if (health.ValueRO.Current > 0f)
                    Add(entity, ObserverSubjectKind.GroundVehicle, pose.ValueRO.Position, turret.ValueRO.ShotCount, health.ValueRO.Current);
            if (_activity.Count > _subjects.Count * 4 + 16) _activity.Clear();

            carrier = Entity.Null;
            foreach (var (nuke, pose) in SystemAPI.Query<RefRO<NukeState>, RefRO<LocalToWorld>>())
            {
                if (nuke.ValueRO.Phase != NukePhase.Carried) continue;
                var at = -1;
                var nearest = CarryDistance;
                for (var i = 0; i < _subjects.Count; i++)
                {
                    var subject = _subjects[i];
                    if (subject.Kind != ObserverSubjectKind.Chopper || TeamOf(subject.Entity) != nuke.ValueRO.CarrierTeam) continue;
                    var distance = math.distance(subject.Position, pose.ValueRO.Position);
                    if (distance >= nearest) continue;
                    nearest = distance;
                    at = i;
                }
                if (at < 0) continue;
                var found = _subjects[at];
                found.Interest += ObserverInterest.CarriesNuke;
                _subjects[at] = found;
                carrier = found.Entity;
            }
        }

        private void Add(Entity entity, ObserverSubjectKind kind, float3 position, uint shots, float health)
        {
            var now = SystemAPI.Time.ElapsedTime;
            if (!_activity.TryGetValue(entity, out var seen))
                seen = new Activity { Shots = shots, Health = health, FiredAt = double.MinValue, HurtAt = double.MinValue };
            if (shots > seen.Shots) seen.FiredAt = now;
            if (health < seen.Health) seen.HurtAt = now;
            seen.Shots = shots;
            seen.Health = health;
            _activity[entity] = seen;
            _subjects.Add(new ObserverSubject
            {
                Entity = entity,
                Kind = kind,
                Position = position,
                Interest = (now - seen.FiredAt < ObserverInterest.Seconds ? ObserverInterest.Fires : 0f) +
                           (now - seen.HurtAt < ObserverInterest.Seconds ? ObserverInterest.Hurt : 0f),
            });
        }

        private byte TeamOf(Entity entity) =>
            SystemAPI.HasComponent<Team>(entity) ? SystemAPI.GetComponent<Team>(entity).Value : TeamRules.None;

        private void ShowSubject(PresentationContext context, in ObserverSubject subject, bool carriesNuke)
        {
            var vehicle = subject.Kind == ObserverSubjectKind.GroundVehicle;
            var name = vehicle ? "MOBILE AA"
                : SystemAPI.HasComponent<GhostOwner>(subject.Entity) ? context.Match.PlayerName(SystemAPI.GetComponent<GhostOwner>(subject.Entity).NetworkId)
                : "";
            var team = vehicle && SystemAPI.HasComponent<TurretConfig>(subject.Entity)
                ? SystemAPI.GetComponent<TurretConfig>(subject.Entity).Team
                : TeamOf(subject.Entity);
            var health = SystemAPI.GetComponent<Health>(subject.Entity);
            context.Spectator.Show(name, context.Match.IsTeamMode ? team : TeamRules.None, health.Current, health.Max, carriesNuke, _director.Auto);
        }

        /// <summary>The shortest turn from one heading to another, radians.</summary>
        private static float Turn(float from, float to) => math.atan2(math.sin(to - from), math.cos(to - from));

        /// <summary>How much of the way to the eye is free of walls, 0.1 to 1. Choppers and vehicles do not block it.</summary>
        private float FreeShare(float3 target, float3 offset)
        {
            var world = SystemAPI.GetSingleton<PhysicsWorldSingleton>().PhysicsWorld;
            var ray = new RaycastInput { Start = target, End = target + offset, Filter = CollisionFilter.Default };
            var hits = new NativeList<RaycastHit>(8, Allocator.Temp);
            var share = 1f;
            if (world.CastRay(ray, ref hits))
                foreach (var hit in hits)
                    if (hit.RigidBodyIndex >= world.NumDynamicBodies) share = math.min(share, hit.Fraction);
            hits.Dispose();
            return share < 1f ? math.max(0.1f, share - WallGap / math.length(offset)) : 1f;
        }
    }
}
