using Chopper.Simulation.Match;
using Unity.Burst;
using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;
using Unity.Physics;
using Unity.Physics.Systems;
using Unity.Transforms;

namespace Chopper.Simulation.Combat
{
    /// <summary>
    /// Server only. The automatic turrets of choppers (<see cref="ChopperTurret"/>): the closest enemy in range, in the
    /// turret's arc and in sight; the barrel turns to its lead point at a limited speed, and fires
    /// <see cref="ActiveBullet"/>s like the nose gun, so hits, damage and kill credit need no new path. It shoots choppers and
    /// ground guns, not what deep fog or smoke hides. The aim rules are the ground turret's (<see cref="TurretRules"/>).
    /// </summary>
    [BurstCompile]
    [WorldSystemFilter(WorldSystemFilterFlags.ServerSimulation)]
    [UpdateInGroup(typeof(PhysicsSystemGroup), OrderLast = true)]
    [UpdateAfter(typeof(ExportPhysicsWorld))]
    [UpdateBefore(typeof(BulletStepSystem))]
    public partial struct ChopperTurretSystem : ISystem
    {
        private struct Candidate
        {
            public Entity Entity;
            public float3 Position;
            public float3 Velocity;
            public byte Team;
        }

        private ComponentLookup<GhostOwner> _owners;
        private ComponentLookup<Session.ConnectionOwner> _connections;
        private ComponentLookup<PilotTraits> _traits;
        private ComponentLookup<AbilityConfig> _abilityConfigs;
        private ComponentLookup<AbilityState> _abilities;

        [BurstCompile]
        public void OnCreate(ref SystemState state)
        {
            _owners = state.GetComponentLookup<GhostOwner>(true);
            _connections = state.GetComponentLookup<Session.ConnectionOwner>(true);
            _traits = state.GetComponentLookup<PilotTraits>(true);
            _abilityConfigs = state.GetComponentLookup<AbilityConfig>(true);
            _abilities = state.GetComponentLookup<AbilityState>(true);
            state.RequireForUpdate<ChopperTurret>();
            state.RequireForUpdate<PhysicsWorldSingleton>();
            state.RequireForUpdate<NetworkTime>();
            state.RequireForUpdate<ActiveBullet>();
        }

        [BurstCompile]
        public void OnUpdate(ref SystemState state)
        {
            _owners.Update(ref state);
            _connections.Update(ref state);
            _traits.Update(ref state);
            _abilityConfigs.Update(ref state);
            _abilities.Update(ref state);

            var deltaTime = SystemAPI.Time.DeltaTime;
            var world = SystemAPI.GetSingleton<PhysicsWorldSingleton>().CollisionWorld;
            var tick = SystemAPI.GetSingleton<NetworkTime>().ServerTick;
            var bullets = SystemAPI.GetSingletonBuffer<ActiveBullet>();
            var hasLog = SystemAPI.TryGetSingletonBuffer<Session.MatchLogEntry>(out var log);

            // Everything alive that can be a target this tick; made when the first turret needs it.
            var candidates = new NativeList<Candidate>(16, Allocator.Temp);
            var collected = false;

            foreach (var (turret, turretState, health, pose, velocity, entity) in SystemAPI
                         .Query<RefRO<ChopperTurret>, RefRW<ChopperTurretState>, RefRO<Health>, RefRO<LocalTransform>, RefRO<PhysicsVelocity>>()
                         .WithAll<Simulate>().WithEntityAccess())
            {
                var gun = turret.ValueRO.Gun;
                if (gun.FireInterval <= 0f || health.ValueRO.IsDead) continue;
                // The match start countdown: no weapons yet.
                if (SystemAPI.HasComponent<StartHold>(entity) &&
                    SystemAPI.GetComponent<StartHold>(entity).SecondsLeft(tick, deltaTime) > 0f) continue;
                if (!collected)
                {
                    collected = true;
                    Collect(ref state, ref candidates);
                }

                ref var s = ref turretState.ValueRW;
                if (s.Random.state == 0) s.Random = Random.CreateFromIndex((uint)entity.Index + 1u);
                s.Cooldown = math.max(0f, s.Cooldown - deltaTime);
                s.Aim = math.normalizesafe(s.Aim, math.forward());

                var rotation = pose.ValueRO.Rotation;
                var toLocal = math.inverse(rotation);
                var pivot = pose.ValueRO.Position + math.mul(rotation, gun.MuzzleOffset);
                var team = SystemAPI.HasComponent<Team>(entity) ? SystemAPI.GetComponent<Team>(entity).Value : (byte)0;

                // The closest enemy in range, in the arc and in sight.
                var best = -1;
                var bestDistance = gun.Range;
                for (var i = 0; i < candidates.Length; i++)
                {
                    var c = candidates[i];
                    if (c.Entity == entity || !TurretRules.IsEnemy(team, c.Team)) continue;
                    var distance = math.distance(pivot, c.Position);
                    if (distance >= bestDistance) continue;
                    var direction = math.mul(toLocal, math.normalizesafe(c.Position - pivot, math.down()));
                    if (!ChopperTurretRules.InArc(direction, turret.ValueRO.MaxUp)) continue;
                    if (Explosions.TryRaycast(world, entity, pivot, c.Position, out var block) && block.Entity != c.Entity) continue;
                    best = i;
                    bestDistance = distance;
                }

                var wanted = math.forward();
                if (best >= 0)
                {
                    var target = candidates[best];
                    Ballistics.LeadPoint(pivot, velocity.ValueRO.Linear, target.Position, target.Velocity, gun.BulletSpeed,
                        Ballistics.FlightTime(gun.Range, gun.BulletSpeed), out var aimPoint, out _);
                    wanted = math.mul(toLocal, math.normalizesafe(aimPoint - pivot, math.mul(rotation, s.Aim)));
                }
                s.Aim = TurretRules.Slew(s.Aim, wanted, turret.ValueRO.TurnRate * deltaTime);
                if (best < 0 || !ChopperTurretRules.InArc(s.Aim, turret.ValueRO.MaxUp) ||
                    !TurretRules.CanFire(s.Cooldown, s.Aim, wanted, turret.ValueRO.FireCone)) continue;

                s.Cooldown = gun.FireInterval;
                s.ShotCount++;
                var aim = ChopperTurretRules.WorldAim(rotation, s.Aim);
                Ballistics.AddCapped(bullets, new ActiveBullet
                {
                    Position = ChopperTurretRules.Muzzle(pose.ValueRO.Position, rotation, turret.ValueRO, aim),
                    Velocity = Ballistics.LaunchVelocity(velocity.ValueRO.Linear,
                        TurretRules.Scatter(aim, turret.ValueRO.Spread, ref s.Random), gun.BulletSpeed),
                    TimeLeft = Ballistics.FlightTime(gun.Range, gun.BulletSpeed),
                    Shooter = entity,
                    Gun = gun,
                    Attacker = AttackerSnapshot.Of(entity, _owners, _connections, _traits, _abilityConfigs, _abilities),
                }, Ballistics.MaxRoundsPerShooter);
                if (hasLog)
                    log.Add(new Session.MatchLogEntry
                    {
                        Kind = Session.MatchLogKind.Shot,
                        Time = SystemAPI.Time.ElapsedTime,
                        Actor = _owners.TryGetComponent(entity, out var owner) ? owner.NetworkId : 0,
                        Weapon = gun.Name,
                        ActorPosition = pose.ValueRO.Position,
                        Distance = -1f,
                    });
            }

            candidates.Dispose();
        }

        private void Collect(ref SystemState state, ref NativeList<Candidate> candidates)
        {
            foreach (var (_, health, pose, entity) in SystemAPI
                         .Query<RefRO<Targetable>, RefRO<Health>, RefRO<LocalTransform>>().WithEntityAccess())
            {
                if (health.ValueRO.IsDead) continue;
                if (SystemAPI.HasComponent<Visuals.FogCover>(entity) && SystemAPI.GetComponent<Visuals.FogCover>(entity).Hidden) continue;
                var position = pose.ValueRO.Position;
                byte team = 0;
                if (SystemAPI.HasComponent<Team>(entity)) team = SystemAPI.GetComponent<Team>(entity).Value;
                if (SystemAPI.HasComponent<TurretConfig>(entity))
                {
                    // A ground gun: its origin is on the ground, so aim at the gun itself.
                    var config = SystemAPI.GetComponent<TurretConfig>(entity);
                    team = config.Team;
                    position += math.mul(pose.ValueRO.Rotation, config.Gun.MuzzleOffset * 0.7f);
                }
                candidates.Add(new Candidate
                {
                    Entity = entity,
                    Position = position,
                    Velocity = SystemAPI.HasComponent<PhysicsVelocity>(entity) ? SystemAPI.GetComponent<PhysicsVelocity>(entity).Linear : float3.zero,
                    Team = team,
                });
            }
        }
    }
}
