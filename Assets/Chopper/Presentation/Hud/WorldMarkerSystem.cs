using System.Collections.Generic;
using Chopper.Presentation.Bridge;
using Chopper.Presentation.Effects;
using Chopper.Simulation.Combat;
using Unity.Collections;
using Unity.Entities;
using Unity.Jobs;
using Unity.Mathematics;
using Unity.NetCode;
using Unity.Physics;
using Unity.Transforms;

namespace Chopper.Presentation.Hud
{
    /// <summary>
    /// Client only. Fills the <see cref="WorldMarkerModel"/>: a marker on every other chopper and ground target in range
    /// (closest first, edge arrows when off screen, health bar when close), and the lead indicator for the selected
    /// rocket pylon (where to put the nose so the rockets meet the target). With rockets selected the lead is always on:
    /// with no target near the nose it shows where the rockets hit (free aim; hidden when nothing is in range). A gun whose
    /// rounds take time to fly also gets its own lead (a small ring), on the same target with the same intercept step.
    /// No HUD code reads ECS; this is the one place.
    /// Enemy choppers are not always marked (owner, 2 Dec 2026: "the user needs to make use of their map and
    /// equipment"): the HUD marks one only inside the view cone (<see cref="ViewConeDegrees"/>, round the screen centre)
    /// with nothing solid between the camera and it; the radar shows it while in sight or for
    /// <see cref="FiredRadarSeconds"/> after it fires. The own Ping, the lock target, team mates, ground targets and
    /// objectives always show.
    /// </summary>
    [WorldSystemFilter(WorldSystemFilterFlags.ClientSimulation)]
    // After the camera moves: screen points are worked out with this frame's camera, not last frame's (owner, 3 Dec: jitter).
    [UpdateInGroup(typeof(PresentationSystemGroup))]
    [UpdateAfter(typeof(Camera.LocalChopperCameraSystem))]
    public partial class WorldMarkerSystem : PresentationSystemBase
    {
        /// <summary>Targets further than this get no marker.</summary>
        private const float MarkerRange = 2000f;
        /// <summary>Health bars show only this close.</summary>
        private const float HealthBarRange = 400f;
        /// <summary>Without a lock, the lead follows the target closest to the nose inside this cone.</summary>
        private static readonly float LeadConeCos = math.cos(math.radians(15f));
        /// <summary>Ray pieces of a falling rocket's free-aim arc.</summary>
        private const int ArcPieces = 32;

        private readonly List<(float DistanceSq, WorldMarker Marker)> _candidates = new();
        /// <summary>The enemy choppers with a clear line of sight this frame (one Burst batch, not a ray per marker).</summary>
        private readonly HashSet<Entity> _inSight = new();

        /// <summary>The HUD marks an enemy chopper only inside this cone round the screen centre (full angle).</summary>
        public const float ViewConeDegrees = 145f;
        private static readonly float ViewConeCos = math.cos(math.radians(ViewConeDegrees * 0.5f));
        /// <summary>An enemy chopper stays on the radar this long after it fires (gun round, rocket, missile).</summary>
        public const float FiredRadarSeconds = 5f;

        /// <summary>Each enemy's shot counters as last seen, and when it last fired (client clock).</summary>
        private readonly Dictionary<Entity, (uint Shots, int Rounds, double FiredAt)> _fire = new();
        private readonly HashSet<Entity> _fireSeen = new();
        private readonly List<Entity> _fireGone = new();

        protected override void OnCreate()
        {
            base.OnCreate();
            RequireForUpdate<NetworkStreamInGame>();
        }

        protected override void OnUpdate()
        {
            if (!TryGetContext(out var context)) return;
            var model = context.Markers;
            var camera = UnityEngine.Camera.main;
            if (camera == null)
            {
                model.Clear();
                return;
            }

            foreach (var (pose, velocity, targetLock, selection, self) in SystemAPI
                         .Query<RefRO<LocalToWorld>, RefRO<PhysicsVelocity>, RefRO<TargetLock>, RefRO<PylonSelection>>()
                         .WithAll<GhostOwnerIsLocal>()
                         .WithEntityAccess())
            {
                model.Begin();
                // Ping (pilot OVERWATCH): every enemy chopper at any range, with health.
                var ping = SystemAPI.HasComponent<AbilityConfig>(self) && SystemAPI.HasComponent<AbilityState>(self) &&
                           Abilities.ShowsAllEnemies(SystemAPI.GetComponent<AbilityConfig>(self), SystemAPI.GetComponent<AbilityState>(self));
                var selfTeam = SystemAPI.HasComponent<Simulation.Match.Team>(self) ? SystemAPI.GetComponent<Simulation.Match.Team>(self).Value : (byte)0;
                // Objectives first: they always fit and always show.
                if (context.Match.Mode == Simulation.Match.MatchMode.CaptureTheNuke)
                    AddObjectives(model, camera, pose.ValueRO.Position, pose.ValueRO.Forward, selfTeam,
                        SystemAPI.HasComponent<Simulation.Match.NukeHookConfig>(self)
                            ? SystemAPI.GetComponent<Simulation.Match.NukeHookConfig>(self).Range
                            : Simulation.Match.NukeHookConfig.Base.Range);
                AddMarkers(model, camera, self, pose.ValueRO.Position, pose.ValueRO.Forward, targetLock.ValueRO.Target, ping, selfTeam);
                UpdateLead(model, camera, self, pose.ValueRO, velocity.ValueRO.Linear, targetLock.ValueRO, selection.ValueRO);
                UpdateGunLead(model, camera, self, pose.ValueRO, velocity.ValueRO.Linear, targetLock.ValueRO);
                model.End();
                return;
            }

            model.Clear();
        }

        private void AddMarkers(WorldMarkerModel model, UnityEngine.Camera camera, Entity self, float3 position, float3 forward, Entity lockTarget, bool ping,
            byte selfTeam)
        {
            var heading = math.atan2(forward.x, forward.z);
            _candidates.Clear();
            _fireSeen.Clear();
            var now = SystemAPI.Time.ElapsedTime;
            float3 eye = camera.transform.position;
            float3 look = camera.transform.forward;
            FindInSight(self, position, eye, look, selfTeam);
            foreach (var (targetable, health, pose, entity) in SystemAPI
                         .Query<RefRO<Targetable>, RefRO<Health>, RefRO<LocalToWorld>>()
                         .WithNone<GhostOwnerIsLocal>()
                         .WithEntityAccess())
            {
                if (health.ValueRO.IsDead) continue;
                var distanceSq = math.distancesq(position, pose.ValueRO.Position);
                var air = (targetable.ValueRO.Class & TargetClass.Air) != 0;
                var team = SystemAPI.HasComponent<Simulation.Match.Team>(entity) ? SystemAPI.GetComponent<Simulation.Match.Team>(entity).Value : (byte)0;
                var ally = Simulation.Match.TeamRules.AreAllies(selfTeam, team);
                // Enemy in deep fog (server-decided): not on the HUD or radar at all, not even when pinged (owner, 6 Dec 2026).
                if (!ally && SystemAPI.HasComponent<Simulation.Visuals.FogCover>(entity) &&
                    SystemAPI.GetComponent<Simulation.Visuals.FogCover>(entity).Hidden) continue;
                var pinged = ping && air && !ally;
                if (!pinged && distanceSq > MarkerRange * MarkerRange) continue;

                // Enemy choppers: the HUD marks them only in sight, the radar only in sight or after they fire.
                var hudHidden = false;
                var radarHidden = false;
                if (air && !ally && !pinged)
                {
                    var fired = Fired(entity, now);
                    var inSight = entity == lockTarget || _inSight.Contains(entity);
                    hudHidden = !inSight;
                    radarHidden = !inSight && !fired;
                    if (hudHidden && radarHidden) continue;
                }

                var distance = math.sqrt(distanceSq);
                var onScreen = WorldMarkerModel.Place(camera.WorldToViewportPoint(pose.ValueRO.Position), out var viewport, out var angle);
                var max = health.ValueRO.Max;
                _candidates.Add((distanceSq, new WorldMarker
                {
                    Kind = ally ? WorldMarkerKind.Ally : air ? WorldMarkerKind.Enemy : WorldMarkerKind.Ground,
                    Viewport = viewport,
                    OnScreen = onScreen,
                    EdgeAngleDegrees = angle,
                    BearingDegrees = Bearing(pose.ValueRO.Position - position, heading),
                    Distance = (int)math.round(distance / WorldMarkerModel.DistanceStep) * WorldMarkerModel.DistanceStep,
                    HealthFraction = (pinged || ally || distance <= HealthBarRange) && max > 0f ? math.saturate(health.ValueRO.Current / max) : -1f,
                    IsLockTarget = entity == lockTarget,
                    Pinged = pinged,
                    HudHidden = hudHidden,
                    RadarHidden = radarHidden,
                }));
            }
            ForgetGoneShooters();

            _candidates.Sort((a, b) => a.DistanceSq.CompareTo(b.DistanceSq));
            foreach (var candidate in _candidates)
                if (!model.Add(candidate.Marker)) break;
        }

        /// <summary>Inside the view cone round the screen centre.</summary>
        public static bool InViewCone(float3 eye, float3 look, float3 target)
        {
            var toTarget = target - eye;
            var length = math.length(toTarget);
            return length < 1e-3f || math.dot(toTarget / length, look) >= ViewConeCos;
        }

        /// <summary>
        /// Fills <see cref="_inSight"/>: enemy choppers in range and in the view cone with nothing solid (terrain, a building,
        /// another chopper) between the camera and them.
        /// </summary>
        private void FindInSight(Entity self, float3 position, float3 eye, float3 look, byte selfTeam)
        {
            _inSight.Clear();
            var entities = new NativeList<Entity>(16, Allocator.Temp);
            var rays = new NativeList<RaycastInput>(16, Allocator.TempJob);
            foreach (var (targetable, health, pose, entity) in SystemAPI
                         .Query<RefRO<Targetable>, RefRO<Health>, RefRO<LocalToWorld>>()
                         .WithNone<GhostOwnerIsLocal>()
                         .WithEntityAccess())
            {
                if (health.ValueRO.IsDead || (targetable.ValueRO.Class & TargetClass.Air) == 0) continue;
                var target = pose.ValueRO.Position;
                if (math.distancesq(position, target) > MarkerRange * MarkerRange || !InViewCone(eye, look, target)) continue;
                var team = SystemAPI.HasComponent<Simulation.Match.Team>(entity) ? SystemAPI.GetComponent<Simulation.Match.Team>(entity).Value : (byte)0;
                if (Simulation.Match.TeamRules.AreAllies(selfTeam, team)) continue;
                entities.Add(entity);
                rays.Add(new RaycastInput { Start = eye, End = target, Filter = CollisionFilter.Default });
            }
            if (rays.Length > 0)
            {
                var hits = new NativeArray<RaycastHit>(rays.Length, Allocator.TempJob);
                var hasPhysics = SystemAPI.TryGetSingleton<PhysicsWorldSingleton>(out var physics);
                if (hasPhysics) new RayBatchJob { World = physics.CollisionWorld, Rays = rays.AsArray(), Ignore = self, Hits = hits }.Run();
                for (var i = 0; i < hits.Length; i++)
                    if (hits[i].Entity == Entity.Null || hits[i].Entity == entities[i]) _inSight.Add(entities[i]);
                hits.Dispose();
            }
            rays.Dispose();
            entities.Dispose();
        }

        /// <summary>
        /// True while the enemy fired in the last <see cref="FiredRadarSeconds"/>: its gun's shot count or its pylons'
        /// used rounds went up (both are sent to every client).
        /// </summary>
        private bool Fired(Entity entity, double now)
        {
            _fireSeen.Add(entity);
            var shots = SystemAPI.HasComponent<HitscanWeaponState>(entity) ? SystemAPI.GetComponent<HitscanWeaponState>(entity).ShotCount : 0u;
            var rounds = 0;
            if (SystemAPI.HasBuffer<PylonWeaponState>(entity))
                foreach (var pylon in EntityManager.GetBuffer<PylonWeaponState>(entity, true)) rounds += pylon.RoundsUsed;
            if (!_fire.TryGetValue(entity, out var last))
            {
                // First sight: the counters are the start, not a shot.
                _fire[entity] = (shots, rounds, double.NegativeInfinity);
                return false;
            }
            var firedAt = shots > last.Shots || rounds > last.Rounds ? now : last.FiredAt;
            _fire[entity] = (shots, rounds, firedAt);
            return now - firedAt <= FiredRadarSeconds;
        }

        /// <summary>Drops the records of enemies that are gone (dead, left, out of range).</summary>
        private void ForgetGoneShooters()
        {
            if (_fire.Count == _fireSeen.Count) return;
            _fireGone.Clear();
            foreach (var entity in _fire.Keys)
                if (!_fireSeen.Contains(entity)) _fireGone.Add(entity);
            foreach (var entity in _fireGone) _fire.Remove(entity);
        }

        /// <summary>Base markers float this high over the zone centre, metres.</summary>
        private const float BaseMarkerHeight = 30f;

        /// <summary>
        /// Capture the Nuke: the nuke (any range; bar = hook, then arm, then defuse progress) and both base zones.
        /// </summary>
        private void AddObjectives(WorldMarkerModel model, UnityEngine.Camera camera, float3 position, float3 forward, byte selfTeam,
            float hookRange)
        {
            var heading = math.atan2(forward.x, forward.z);
            foreach (var (nuke, pose) in SystemAPI.Query<RefRO<Simulation.Match.NukeState>, RefRO<LocalToWorld>>())
            {
                var s = nuke.ValueRO;
                if (s.Phase == Simulation.Match.NukePhase.Detonated) continue;
                var planted = s.Phase == Simulation.Match.NukePhase.Planted;
                var bar = planted ? (s.DefuseProgress > 0f ? s.DefuseProgress : -1f)
                    : s.HookTeam != 0 ? s.HookProgress
                    : s.Phase == Simulation.Match.NukePhase.Docked && s.ArmedBy == 0 ? s.ArmProgress
                    : -1f;
                var marker = Objective(WorldMarkerKind.Nuke, camera, pose.ValueRO.Position, position, heading, bar);
                marker.InRange = Simulation.Match.NukeRules.CanHook(s, selfTeam) &&
                                 math.distance(pose.ValueRO.Position, position) <= hookRange;
                model.Add(marker);
            }
            foreach (var zone in SystemAPI.Query<RefRO<Simulation.Match.NukeBase>>())
            {
                var at = zone.ValueRO.Position + new float3(0f, BaseMarkerHeight, 0f);
                var kind = zone.ValueRO.Team == selfTeam ? WorldMarkerKind.HomeBase : WorldMarkerKind.EnemyBase;
                model.Add(Objective(kind, camera, at, position, heading, -1f));
            }
        }

        private static WorldMarker Objective(WorldMarkerKind kind, UnityEngine.Camera camera, float3 at, float3 self, float heading, float bar)
        {
            var onScreen = WorldMarkerModel.Place(camera.WorldToViewportPoint(at), out var viewport, out var angle);
            return new WorldMarker
            {
                Kind = kind,
                Viewport = viewport,
                OnScreen = onScreen,
                EdgeAngleDegrees = angle,
                BearingDegrees = Bearing(at - self, heading),
                Distance = (int)math.round(math.distance(at, self) / WorldMarkerModel.DistanceStep) * WorldMarkerModel.DistanceStep,
                HealthFraction = bar,
            };
        }

        /// <summary>Clockwise from the nose in the horizontal plane, degrees -180..180.</summary>
        private static float Bearing(float3 offset, float heading)
        {
            var angle = math.degrees(math.atan2(offset.x, offset.z) - heading);
            return (angle % 360f + 540f) % 360f - 180f;
        }

        private void UpdateLead(WorldMarkerModel model, UnityEngine.Camera camera, Entity self, in LocalToWorld pose, float3 velocity,
            in TargetLock targetLock, in PylonSelection selection)
        {
            if (!SystemAPI.HasBuffer<PylonWeapon>(self)) return;
            var weapons = SystemAPI.GetBuffer<PylonWeapon>(self);
            if (selection.Selected >= weapons.Length) return;
            var weapon = weapons[selection.Selected];
            if (weapon.Behaviour != PylonBehaviour.Rocket || weapon.Speed <= 0f) return;
            // An air mine stops and hangs: it has no aim point.
            if (weapon.Drag > 0f) return;

            var muzzle = math.transform(pose.Value, weapon.MuzzleOffset);
            var range = weapon.Speed * weapon.Lifetime;
            // Gravity pulls the rocket down on the way: the lead aims that much higher (close enough for the reticle).
            if (TryLead(self, targetLock, muzzle, pose.Forward, velocity, weapon.Speed, weapon.Gravity, weapon.Lifetime, range, out var point))
            {
                model.SetLead(camera.WorldToViewportPoint(point), onTarget: true);
                return;
            }

            // Free aim: the rocket path (launch velocity as in PylonFireSystem) to the first hit. Nothing in range (open
            // sky): no reticle, so it never points at empty air.
            if (!SystemAPI.TryGetSingleton<PhysicsWorldSingleton>(out var physics)) return;
            var launch = velocity + pose.Forward * weapon.Speed;
            // Straight: one ray. With gravity (bombs, heavy rockets): the arc in short pieces, so it shows the impact point.
            var pieces = weapon.Gravity > 0f ? ArcPieces : 1;
            var from = muzzle;
            var rays = new NativeArray<RaycastInput>(pieces, Allocator.TempJob);
            var hits = new NativeArray<RaycastHit>(pieces, Allocator.TempJob);
            for (var i = 1; i <= pieces; i++)
            {
                var time = weapon.Lifetime * i / pieces;
                var to = muzzle + launch * time - new float3(0f, 0.5f * weapon.Gravity * time * time, 0f);
                rays[i - 1] = new RaycastInput { Start = from, End = to, Filter = CollisionFilter.Default };
                from = to;
            }
            new RayBatchJob { World = physics.CollisionWorld, Rays = rays, Ignore = self, StopAtFirstHit = true, Hits = hits }.Run();
            foreach (var hit in hits)
            {
                if (hit.Entity == Entity.Null) continue;
                model.SetLead(camera.WorldToViewportPoint(hit.Position), onTarget: false);
                break;
            }
            rays.Dispose();
            hits.Dispose();
        }

        /// <summary>
        /// Gun lead: where to put the gun reticle so the rounds meet the locked target, else the one closest to the nose.
        /// Shown whenever there is such a target in range, with or without rockets selected. Instant guns get none.
        /// </summary>
        private void UpdateGunLead(WorldMarkerModel model, UnityEngine.Camera camera, Entity self, in LocalToWorld pose, float3 velocity,
            in TargetLock targetLock)
        {
            if (!SystemAPI.HasComponent<HitscanWeaponConfig>(self)) return;
            var gun = SystemAPI.GetComponent<HitscanWeaponConfig>(self);
            if (gun.FireInterval <= 0f || Ballistics.IsInstant(gun.BulletSpeed)) return;
            var muzzle = math.transform(pose.Value, gun.MuzzleOffset);
            if (TryLead(self, targetLock, muzzle, pose.Forward, velocity, gun.BulletSpeed, 0f, Ballistics.FlightTime(gun.Range, gun.BulletSpeed),
                    gun.Range, out var point))
                model.SetGunLead(camera.WorldToViewportPoint(point));
        }

        /// <summary>
        /// The one intercept step of both leads: the locked target, else the target closest to the nose (within
        /// <paramref name="range"/>), then the shared lead solution (<see cref="Ballistics"/>, with the drop for rockets).
        /// Rockets and rounds keep the chopper's velocity, so it works relative to the chopper.
        /// </summary>
        private bool TryLead(Entity self, in TargetLock targetLock, float3 muzzle, float3 forward, float3 velocity, float speed, float gravity,
            float maxTime, float range, out float3 point)
        {
            point = default;
            var target = targetLock.Target != Entity.Null && SystemAPI.HasComponent<LocalToWorld>(targetLock.Target)
                ? targetLock.Target
                : TargetNearestTheNose(self, muzzle, forward, range);
            if (target == Entity.Null) return false;
            var targetPosition = SystemAPI.GetComponent<LocalToWorld>(target).Position;
            // Interpolated ghosts read 0 physics velocity on the client: use the velocity seen on screen.
            var targetVelocity = ObservedVelocity.Of(target, SystemAPI.GetComponentLookup<ObservedVelocity>(true), SystemAPI.GetComponentLookup<PhysicsVelocity>(true));
            return Ballistics.LeadPoint(muzzle, velocity, targetPosition, targetVelocity, speed, gravity, maxTime, out point, out _);
        }

        private Entity TargetNearestTheNose(Entity self, float3 muzzle, float3 forward, float range)
        {
            var best = Entity.Null;
            var bestAlignment = LeadConeCos;
            foreach (var (health, pose, entity) in SystemAPI.Query<RefRO<Health>, RefRO<LocalToWorld>>()
                         .WithAll<Targetable>()
                         .WithEntityAccess())
            {
                if (entity == self || health.ValueRO.IsDead) continue;
                if (SystemAPI.HasComponent<Simulation.Visuals.FogCover>(entity) &&
                    SystemAPI.GetComponent<Simulation.Visuals.FogCover>(entity).Hidden) continue;
                if (!Seeker.InCone(muzzle, forward, pose.ValueRO.Position, bestAlignment, range, out _, out var alignment)) continue;
                bestAlignment = alignment;
                best = entity;
            }
            return best;
        }
    }
}
