using System.Collections.Generic;
using Chopper.Presentation.Bridge;
using Chopper.Presentation.Visuals;
using Chopper.Simulation.Combat;
using Chopper.Simulation.Flight;
using Chopper.Simulation.Ground;
using Chopper.Simulation.Loadout;
using Chopper.Simulation.Match;
using Chopper.Simulation.Session;
using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;
using Unity.Physics;
using Unity.Transforms;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.Controls;

namespace Chopper.Presentation.Camera
{
    /// <summary>
    /// A spectator's camera (<see cref="ObserveMatch"/>): goes to the action by itself (<see cref="ObserverDirector"/>) and
    /// tells the HUD what is in view (<see cref="Hud.SpectatorHudModel"/>). Views (<see cref="ObserverView"/>, C): follow one
    /// chopper or circle one ground vehicle, sit in the pilot's seat, or fly freely. The mouse or right stick turns the view
    /// in all three; the wheel sets the distance, or the speed of the free camera. Keys: left and right arrow = other
    /// subject, V = ground vehicles only, F = follow or circle (and drop the viewer's own angle), space = change by itself on
    /// or off; free: W A S D, Q and E = down and up, shift = fast. Pad: the prompts in <see cref="Hud.InputPrompts"/>. Test
    /// windows: <c>-watch vehicles</c> starts on the ground vehicles.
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

        private const float LookDegreesPerPixel = 0.12f, LookDegreesPerSecond = 120f;
        /// <summary>How far a spectator turns their head in a cockpit, degrees.</summary>
        private const float HeadYaw = 110f, HeadPitch = 60f;
        /// <summary>The free camera stays this far from walls and the ground, metres.</summary>
        private const float FreeGap = 1.5f;
        /// <summary>How far outside the combat area the free camera can go, metres.</summary>
        private const float FreeMargin = 250f;

        private struct Input
        {
            /// <summary>+1 next subject, -1 previous.</summary>
            public int Step;
            /// <summary>Degrees: right, up.</summary>
            public float2 Look;
            /// <summary>Right, up, forward.</summary>
            public float3 Move;
            public float Wheel;
            public bool Fast, NextView;
        }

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
        private readonly ChassisIndex _chassis = new();
        private ObserverView _view;
        private ObserverOrbit _orbit;
        private ObserverFreeCamera _free;
        private float2 _head;
        /// <summary>The next view starts with a cut.</summary>
        private bool _jump;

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

            var deltaTime = UnityEngine.Time.deltaTime;
            var input = ReadInput(context.MenuOpen, deltaTime);
            if (input.NextView) ChangeView(context);
            Collect(out var carrier);
            context.CockpitChopper = Entity.Null;

            // The viewer looks about: no cut now.
            if (math.lengthsq(input.Look) > 0f) _director.Hold();
            var free = _view == ObserverView.Free;
            var found = _director.Pick(_subjects, input.Step, deltaTime, out var subject, out var cut);
            if (free)
            {
                context.Observing = true;
                // Another pilot: the camera goes to them, then flies on from there.
                if (found && input.Step != 0) _free.Start(subject.Position + Behind(subject) * ChopperDistance + math.up() * ChopperHeight, -Behind(subject));
                Fly(context, input, deltaTime);
                context.Spectator.ShowFree();
                return;
            }

            context.Observing = found;
            if (!found)
            {
                context.Spectator.Clear();
                return;
            }
            cut |= _jump;
            _jump = false;
            if (cut) _head = float2.zero;
            ShowSubject(context, subject, subject.Entity == carrier);
            if (_view != ObserverView.Cockpit || !Sit(context, subject, input.Look)) Follow(context, subject, input, cut, deltaTime);
        }

        private void ChangeView(PresentationContext context)
        {
            _view = _view == ObserverView.Free ? ObserverView.Follow : _view + 1;
            _head = float2.zero;
            _jump = true;
            if (_view != ObserverView.Free) return;
            var eye = context.CameraRig.transform;
            _free.Start(eye.position, eye.forward);
        }

        /// <summary>Behind or round the subject.</summary>
        private void Follow(PresentationContext context, in ObserverSubject subject, in Input input, bool cut, float deltaTime)
        {
            var vehicle = subject.Kind == ObserverSubjectKind.GroundVehicle;
            var back = Behind(subject);
            var behind = math.atan2(back.x, back.z);
            if (vehicle || _circle) _yaw += math.radians(CircleSpeed) * deltaTime;
            else if (cut) _yaw = behind;
            else _yaw += Turn(_yaw, behind) * (1f - math.exp(-1.5f * deltaTime));

            var target = subject.Position + new float3(0f, vehicle ? 1.5f : 1f, 0f);
            var offset = math.mul(quaternion.RotateY(_yaw), new float3(0f, 0f, vehicle ? VehicleDistance : ChopperDistance));
            offset.y = vehicle ? VehicleHeight : ChopperHeight;
            _orbit.Zoom(input.Wheel);
            _orbit.Turn(input.Look, (float3)context.CameraRig.transform.position - target, deltaTime);
            if (_orbit.Held)
            {
                // The viewer's own angle: a wall brings the eye nearer, it does not lift it.
                offset = _orbit.Offset(math.length(offset) * _orbit.Scale);
                _climb = 0f;
            }
            else
            {
                offset *= _orbit.Scale;
                // A wall in the way: climb above it, and come down when the way is free.
                var blocked = FreeShare(target, offset) < BlockedShare;
                _climb = cut ? (blocked ? 1f : 0f) : math.saturate(_climb + (blocked ? 1.5f : -0.5f) * deltaTime);
                offset.y += ClimbHeight * math.smoothstep(0f, 1f, _climb);
            }
            context.CameraRig.Watch(target, target + offset * FreeShare(target, offset), cut, deltaTime);
        }

        /// <summary>In the pilot's seat; the viewer turns their head. False for a subject without a seat.</summary>
        private bool Sit(PresentationContext context, in ObserverSubject subject, float2 look)
        {
            var catalog = context.Config != null ? context.Config.LoadoutCatalog : null;
            if (subject.Kind != ObserverSubjectKind.Chopper || !SystemAPI.HasComponent<ChopperLoadout>(subject.Entity) ||
                !_chassis.TryGet(catalog, SystemAPI.GetComponent<ChopperLoadout>(subject.Entity).ChassisId, out var chassis) ||
                chassis.Cockpit == null) return false;
            _head = math.clamp(_head + new float2(look.x, -look.y), new float2(-HeadYaw, -HeadPitch), new float2(HeadYaw, HeadPitch));
            var pose = SystemAPI.GetComponent<LocalToWorld>(subject.Entity);
            var target = new CameraTarget { Position = pose.Position, Rotation = pose.Rotation, HasEye = true, Eye = chassis.CockpitEye };
            if (!context.CameraRig.WatchCockpit(target, UnityEngine.Quaternion.Euler(_head.y, _head.x, 0f))) return false;
            context.CockpitChopper = subject.Entity;
            return true;
        }

        private void Fly(PresentationContext context, in Input input, float deltaTime)
        {
            if (input.Wheel != 0f) _free.ChangeSpeed(input.Wheel);
            var way = _free.Step(input.Look, input.Move, input.Fast, deltaTime);
            // Walls and the ground stop it: along the wall it slides on. Two tries: a corner has two walls.
            for (var i = 0; i < 2 && Wall(_free.Position, way, out var normal); i++)
            {
                way -= normal * math.min(0f, math.dot(way, normal));
                _free.Velocity -= normal * math.min(0f, math.dot(_free.Velocity, normal));
                if (i == 1 && Wall(_free.Position, way, out _)) way = float3.zero;
            }
            _free.Position += way;
            if (SystemAPI.TryGetSingleton<ArenaBounds>(out var arena))
                _free.Position = math.clamp(_free.Position, arena.Center - arena.HalfExtents - FreeMargin, arena.Center + arena.HalfExtents + FreeMargin);
            context.CameraRig.WatchFrom(_free.Position, _free.Rotation);
        }

        /// <summary>Level direction from the subject to the place behind it.</summary>
        private float3 Behind(in ObserverSubject subject)
        {
            var heading = math.forward(SystemAPI.GetComponent<LocalToWorld>(subject.Entity).Rotation);
            return math.normalizesafe(new float3(-heading.x, 0f, -heading.z), new float3(0f, 0f, -1f));
        }

        private Input ReadInput(bool menuOpen, float deltaTime)
        {
            var input = new Input();
            if (menuOpen) return input;
            var keys = Keyboard.current;
            var pad = Gamepad.current;
            if (Pressed(keys?.rightArrowKey) || Pressed(pad?.dpad.right)) input.Step = 1;
            if (Pressed(keys?.leftArrowKey) || Pressed(pad?.dpad.left)) input.Step = -1;
            if (input.Step != 0) _director.Auto = false;
            input.NextView = Pressed(keys?.cKey) || Pressed(pad?.buttonNorth);
            if (_view != ObserverView.Free)
            {
                if (Pressed(keys?.spaceKey) || Pressed(pad?.buttonSouth)) _director.Auto = !_director.Auto;
                if (Pressed(keys?.vKey) || Pressed(pad?.dpad.up)) _director.VehiclesOnly = !_director.VehiclesOnly;
                if (Pressed(keys?.fKey) || Pressed(pad?.buttonWest))
                {
                    // With the viewer's own angle: back to the camera's. Else follow or circle.
                    if (_orbit.Held) _orbit.Release();
                    else _circle = !_circle;
                }
            }

            var mouse = Mouse.current;
            if (mouse != null)
            {
                input.Look = (float2)mouse.delta.ReadValue() * LookDegreesPerPixel;
                input.Wheel = math.clamp(mouse.scroll.ReadValue().y, -1f, 1f);
            }
            if (keys != null)
            {
                input.Move = new float3(Axis(keys.dKey, keys.aKey), Axis(keys.eKey, keys.qKey), Axis(keys.wKey, keys.sKey));
                input.Fast = keys.leftShiftKey.isPressed;
            }
            if (pad != null)
            {
                input.Look += (float2)pad.rightStick.ReadValue() * (LookDegreesPerSecond * deltaTime);
                var stick = pad.leftStick.ReadValue();
                input.Move += new float3(stick.x, pad.rightTrigger.ReadValue() - pad.leftTrigger.ReadValue(), stick.y);
                input.Fast |= pad.leftShoulder.isPressed;
            }
            return input;
        }

        private static bool Pressed(ButtonControl button) => button != null && button.wasPressedThisFrame;

        private static float Axis(ButtonControl plus, ButtonControl minus) => (plus.isPressed ? 1f : 0f) - (minus.isPressed ? 1f : 0f);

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
            context.Spectator.Show(name, context.Match.IsTeamMode ? team : TeamRules.None, health.Current, health.Max, carriesNuke, _director.Auto, _view);
        }

        /// <summary>The shortest turn from one heading to another, radians.</summary>
        private static float Turn(float from, float to) => math.atan2(math.sin(to - from), math.cos(to - from));

        /// <summary>A wall or the ground on this way, <see cref="FreeGap"/> ahead included.</summary>
        private bool Wall(float3 from, float3 way, out float3 normal)
        {
            normal = default;
            var length = math.length(way);
            if (length < 1e-5f) return false;
            var world = SystemAPI.GetSingleton<PhysicsWorldSingleton>().PhysicsWorld;
            var ray = new RaycastInput { Start = from, End = from + way * ((length + FreeGap) / length), Filter = CollisionFilter.Default };
            var hits = new NativeList<RaycastHit>(8, Allocator.Temp);
            var nearest = 2f;
            if (world.CastRay(ray, ref hits))
                foreach (var hit in hits)
                    if (hit.RigidBodyIndex >= world.NumDynamicBodies && hit.Fraction < nearest)
                    {
                        nearest = hit.Fraction;
                        normal = hit.SurfaceNormal;
                    }
            hits.Dispose();
            return nearest <= 1f;
        }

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
