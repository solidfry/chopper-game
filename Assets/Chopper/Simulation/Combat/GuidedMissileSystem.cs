using Unity.Burst;
using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;
using Unity.Physics;
using Unity.Physics.Systems;
using Unity.Transforms;
using Chopper.Simulation.Session;

namespace Chopper.Simulation.Combat
{
    /// <summary>
    /// Flies guided missiles: lead pursuit (<see cref="Guidance.Steer"/>) at the target once armed; a heat seeker whose
    /// target drops flares loses it and flies straight. Runs predicted on the server and on the shooter's client, so
    /// the shooter's missile moves at once. Only the server detonates: on impact, near the target (proximity fuse) or
    /// at the end of its life; then it applies damage, tells clients where it exploded, and removes the ghost.
    /// A cluster missile does not use the proximity fuse: near the target (or on its timer) the server splits it into
    /// submunition <see cref="Rocket"/>s and sends one <see cref="ClusterSplitRpc"/>.
    /// </summary>
    [BurstCompile]
    [WorldSystemFilter(WorldSystemFilterFlags.ClientSimulation | WorldSystemFilterFlags.ServerSimulation)]
    [UpdateInGroup(typeof(PhysicsSystemGroup), OrderLast = true)]
    [UpdateAfter(typeof(PylonFireSystem))]
    public partial struct GuidedMissileSystem : ISystem
    {
        private ComponentLookup<LocalToWorld> _poses;
        private ComponentLookup<PhysicsVelocity> _velocities;
        private ComponentLookup<CountermeasureState> _countermeasures;
        private BufferLookup<DamageEvent> _damage;
        private ComponentLookup<GhostOwner> _owners;
        private ComponentLookup<LocalTransform> _transforms;
        private ComponentLookup<Flight.ChopperInput> _inputs;
        private ComponentLookup<Health> _health;

        [BurstCompile]
        public void OnCreate(ref SystemState state)
        {
            state.RequireForUpdate<PhysicsWorldSingleton>();
            _poses = state.GetComponentLookup<LocalToWorld>(isReadOnly: true);
            _velocities = state.GetComponentLookup<PhysicsVelocity>(isReadOnly: true);
            _countermeasures = state.GetComponentLookup<CountermeasureState>(isReadOnly: true);
            _damage = state.GetBufferLookup<DamageEvent>();
            _owners = state.GetComponentLookup<GhostOwner>(isReadOnly: true);
            _transforms = state.GetComponentLookup<LocalTransform>(isReadOnly: true);
            _inputs = state.GetComponentLookup<Flight.ChopperInput>(isReadOnly: true);
            _health = state.GetComponentLookup<Health>(isReadOnly: true);
        }

        [BurstCompile]
        public void OnUpdate(ref SystemState state)
        {
            var deltaTime = SystemAPI.Time.DeltaTime;
            var isServer = state.WorldUnmanaged.IsServer();
            var world = SystemAPI.GetSingleton<PhysicsWorldSingleton>().CollisionWorld;
            _poses.Update(ref state);
            _velocities.Update(ref state);
            _countermeasures.Update(ref state);
            _damage.Update(ref state);
            _owners.Update(ref state);
            _transforms.Update(ref state);
            _inputs.Update(ref state);
            _health.Update(ref state);
            var ecb = new EntityCommandBuffer(Allocator.Temp);
            var now = SystemAPI.Time.ElapsedTime;
            var hasLog = SystemAPI.TryGetSingletonBuffer<MatchLogEntry>(out var log) && isServer;

            // Server: what a missile without a target can burst near (GuidedMissile.FreeFuse).
            var fuseTargets = new NativeList<FuseTarget>(16, Allocator.Temp);
            if (isServer)
                foreach (var (targetable, health, targetTransform, target) in SystemAPI
                             .Query<RefRO<Targetable>, RefRO<Health>, RefRO<LocalTransform>>()
                             .WithEntityAccess())
                    if (!health.ValueRO.IsDead)
                        fuseTargets.Add(new FuseTarget { Entity = target, Position = targetTransform.ValueRO.Position, Class = targetable.ValueRO.Class });

            foreach (var (missileRef, transform, entity) in SystemAPI.Query<RefRW<GuidedMissile>, RefRW<LocalTransform>>()
                         .WithAll<Simulate>()
                         .WithEntityAccess())
            {
                ref var missile = ref missileRef.ValueRW;
                ref var pose = ref transform.ValueRW;
                var start = pose.Position;

                missile.Remaining -= deltaTime;
                missile.ArmRemaining = math.max(0f, missile.ArmRemaining - deltaTime);

                // Flares: a heat seeker chasing a target with flares burning goes for the flares instead (once fooled it
                // stays fooled), and loses the target when they burn out. The Ghost ability's decoy window loses it at once.
                var hasFlares = _countermeasures.TryGetComponent(missile.Target, out var flares);
                // Smoke: any seeker loses a target inside a smoke cloud (its own), for good.
                if (hasFlares && SmokeCloud.TryGet(flares, out var smoke) && _poses.TryGetComponent(missile.Target, out var smokedPose) &&
                    smoke.Contains(smokedPose.Position))
                {
                    if (hasLog)
                        log.Add(new MatchLogEntry
                        {
                            Kind = MatchLogKind.MissileDecoyed,
                            Time = now,
                            Actor = _owners.TryGetComponent(entity, out var smokedShooter) ? smokedShooter.NetworkId : 0,
                            Target = _owners.TryGetComponent(missile.Target, out var smokedOwner) ? smokedOwner.NetworkId : 0,
                            Weapon = missile.Weapon,
                            ActorPosition = start,
                            TargetPosition = smokedPose.Position,
                            Distance = math.distance(start, smokedPose.Position),
                        });
                    missile.Target = Entity.Null;
                    missile.Decoyed = false;
                    hasFlares = false;
                }
                var heat = missile.Seeker == SeekerType.Heat && !missile.IgnoresFlares && hasFlares;
                if (missile.Decoyed && !(hasFlares && flares.FlaresInAir))
                {
                    missile.Target = Entity.Null;
                    missile.Decoyed = false;
                }
                else if (!missile.Decoyed && heat && (flares.FlaresInAir || flares.DecoyRemaining > 0f))
                {
                    if (hasLog)
                        log.Add(new MatchLogEntry
                        {
                            Kind = MatchLogKind.MissileDecoyed,
                            Time = now,
                            Actor = _owners.TryGetComponent(entity, out var shooterOwner) ? shooterOwner.NetworkId : 0,
                            Target = _owners.TryGetComponent(missile.Target, out var targetOwner) ? targetOwner.NetworkId : 0,
                            Weapon = missile.Weapon,
                            ActorPosition = start,
                            TargetPosition = _poses.TryGetComponent(missile.Target, out var decoyPose) ? decoyPose.Position : start,
                            Distance = _poses.TryGetComponent(missile.Target, out var decoyAt) ? math.distance(start, decoyAt.Position) : -1f,
                        });
                    if (flares.FlaresInAir) missile.Decoyed = true;
                    else missile.Target = Entity.Null;
                }

                // Where the missile steers: the target, or its flare cloud when fooled.
                LocalToWorld targetPose = default;
                var hasTarget = missile.Target != Entity.Null && _poses.TryGetComponent(missile.Target, out targetPose);
                var aimPoint = targetPose.Position;
                var aimVelocity = _velocities.TryGetComponent(missile.Target, out var v) ? v.Linear : float3.zero;
                if (hasTarget && missile.Decoyed)
                {
                    aimPoint = FlareFlight.Position(flares);
                    aimVelocity = FlareFlight.Velocity(flares);
                }
                // Curving flight (MissileArc): the motor speeds it up from the kick, and it corkscrews round the line to
                // the target until close in. Both follow from the age, so a re-simulated tick gives the same result.
                var age = missile.Lifetime - missile.Remaining;
                if (missile.FullSpeed > 0f)
                {
                    missile.Speed = MissileArcMath.SpeedAt(missile.Arc, missile.FullSpeed, age);
                    missile.Velocity = math.normalizesafe(missile.Velocity, math.forward()) * missile.Speed;
                }
                if (hasTarget && missile.ArmRemaining <= 0f)
                {
                    if (!missile.Decoyed) aimPoint = MissileArcMath.WeaveAim(missile.Arc, start, aimPoint, age, missile.WeavePhase);
                    missile.Velocity = Guidance.Steer(start, missile.Velocity, aimPoint, aimVelocity,
                        missile.Speed, missile.TurnRate, missile.NavigationGain, deltaTime);
                }
                else if (missile.Seeker == SeekerType.Aim && missile.ArmRemaining <= 0f && Guided(missile.Shooter, out var shooterPose))
                {
                    // The shooter's predicted pose and input of this tick, so server and owner steer the same way.
                    var shooterVelocity = _velocities.TryGetComponent(missile.Shooter, out var moving) ? moving.Linear : float3.zero;
                    var line = Guidance.AimLinePoint(shooterPose.Position, math.mul(shooterPose.Rotation, math.forward()), shooterVelocity, start, missile.Speed);
                    missile.Velocity = Guidance.Steer(start, missile.Velocity, line, float3.zero, missile.Speed, missile.TurnRate, 0f, deltaTime);
                }

                var end = start + missile.Velocity * deltaTime;
                pose.Position = end;
                pose.Rotation = quaternion.LookRotationSafe(math.normalizesafe(missile.Velocity, math.forward()), math.up());

                // Clients only fly their copy; the server decides the explosion and removes the ghost.
                if (!isServer) continue;

                var directTarget = Entity.Null;
                var detonateAt = end;
                var detonate = false;
                // Where the direct hit lands on the target, and the direction out of its hull there.
                var directPoint = end;
                var directNormal = -math.normalizesafe(missile.Velocity, math.forward());
                var logTarget = missile.Target;
                var impact = Explosions.TryRaycast(world, missile.Shooter, start, end, out var hit);
                if (!impact && missile.Cluster.IsCluster)
                {
                    missile.SplitRemaining -= deltaTime;
                    var targetDistance = hasTarget ? math.distance(end, aimPoint) : -1f;
                    if (Cluster.ShouldSplit(missile.Cluster, math.min(missile.SplitRemaining, missile.Remaining), targetDistance))
                    {
                        Split(ecb, missile, end, _owners.TryGetComponent(entity, out var owner) ? owner.NetworkId : 0);
                        ecb.DestroyEntity(entity);
                    }
                    continue;
                }

                if (impact)
                {
                    detonate = true;
                    detonateAt = hit.Position;
                    directTarget = hit.Entity;
                    directPoint = hit.Position;
                    directNormal = hit.SurfaceNormal;
                }
                else if (hasTarget && missile.Decoyed && math.distance(end, aimPoint) <= missile.ProximityFuse)
                {
                    // Fooled: it bursts on the flares. Only the splash can still reach the chopper.
                    detonate = true;
                }
                else if (hasTarget && math.distance(end, targetPose.Position) <= missile.ProximityFuse)
                {
                    detonate = true;
                    directTarget = missile.Target;
                    // Proximity fuse: no contact. The hull side that faces the blast, about 1.5 m from the target's centre.
                    var toBlast = end - targetPose.Position;
                    directNormal = Explosions.SafeNormal(toBlast, directNormal);
                    directPoint = targetPose.Position + directNormal * math.min(math.length(toBlast), 1.5f);
                }
                else if (!hasTarget && missile.FreeFuse != TargetClass.None &&
                         FuseTarget.TryFuse(fuseTargets, missile.Shooter, missile.FreeFuse, start, end, missile.ProximityFuse, out var burst, out var fused))
                {
                    detonate = true;
                    detonateAt = burst;
                    directTarget = fused.Entity;
                    logTarget = fused.Entity;
                    var toBurst = burst - fused.Position;
                    directNormal = Explosions.SafeNormal(toBurst, directNormal);
                    directPoint = fused.Position + directNormal * math.min(math.length(toBurst), 1.5f);
                }
                else if (missile.Remaining <= 0f)
                {
                    detonate = true;
                }
                if (!detonate) continue;

                if (directTarget != Entity.Null && _damage.TryGetBuffer(directTarget, out var direct))
                    direct.Add(new DamageEvent
                    {
                        Amount = missile.DirectDamage,
                        Source = missile.Shooter,
                        Point = directPoint,
                        Normal = directNormal,
                        Kind = DamageKind.Explosion,
                        Weapon = missile.Weapon,
                        Attacker = missile.Attacker,
                        Push = -directNormal * Explosions.PushSpeed(missile.DirectDamage * 0.5f),
                    });
                Explosions.Splash(world, ref _damage, detonateAt, missile.SplashRadius, missile.SplashDamage, missile.Shooter, directTarget,
                    missile.Weapon, missile.Attacker);
                if (hasLog)
                    log.Add(new MatchLogEntry
                    {
                        Kind = MatchLogKind.MissileEnd,
                        Time = now,
                        Actor = _owners.TryGetComponent(entity, out var endOwner) ? endOwner.NetworkId : 0,
                        // A decoyed missile was already counted as evaded (MissileDecoyed): target 0, so no second award.
                        Target = !missile.Decoyed && _owners.TryGetComponent(logTarget, out var endTarget) ? endTarget.NetworkId : 0,
                        Weapon = missile.Weapon,
                        ActorPosition = detonateAt,
                        TargetPosition = hasTarget ? targetPose.Position : detonateAt,
                        Distance = hasTarget ? math.distance(detonateAt, targetPose.Position) : -1f,
                        Detail = (byte)(impact ? MissileOutcome.Impact : directTarget != Entity.Null ? MissileOutcome.Proximity : MissileOutcome.Expired),
                    });

                var rpc = ecb.CreateEntity();
                ecb.AddComponent(rpc, new MissileDetonatedRpc { Position = detonateAt });
                ecb.AddComponent<SendRpcCommandRequest>(rpc);
                ecb.DestroyEntity(entity);
            }
            ecb.Playback(state.EntityManager);
            fuseTargets.Dispose();
        }

        /// <summary>True while the shooter lives and holds the pylon trigger: its aim-guided missiles follow its nose.</summary>
        private bool Guided(Entity shooter, out LocalTransform pose)
        {
            pose = default;
            if (!_inputs.TryGetComponent(shooter, out var input) || !input.FireSecondary) return false;
            if (_health.TryGetComponent(shooter, out var health) && health.IsDead) return false;
            return _transforms.TryGetComponent(shooter, out pose);
        }

        /// <summary>Server: the submunitions (straight rockets, flown and damaged by <see cref="RocketSystem"/>) and one RPC for clients.</summary>
        private static void Split(EntityCommandBuffer ecb, in GuidedMissile missile, float3 position, int shooterId)
        {
            var cluster = missile.Cluster;
            var count = math.min((int)cluster.Count, Cluster.MaxCount);
            var forward = math.normalizesafe(missile.Velocity, math.forward());
            var seed = math.hash(new float4(position, missile.Remaining));

            for (var i = 0; i < count; i++)
            {
                var rocket = ecb.CreateEntity();
                ecb.AddComponent(rocket, new Rocket
                {
                    Position = position,
                    Velocity = Cluster.Direction(forward, cluster.ConeCos, seed, i) * cluster.Speed,
                    Remaining = cluster.Lifetime,
                    Shooter = missile.Shooter,
                    Attacker = missile.Attacker,
                    DirectDamage = cluster.DirectDamage,
                    SplashDamage = cluster.SplashDamage,
                    SplashRadius = cluster.SplashRadius,
                    Weapon = missile.Weapon,
                });
            }

            var rpc = ecb.CreateEntity();
            ecb.AddComponent(rpc, new ClusterSplitRpc
            {
                Position = position,
                Forward = forward,
                Speed = cluster.Speed,
                ConeCos = cluster.ConeCos,
                Lifetime = cluster.Lifetime,
                SplashRadius = cluster.SplashRadius,
                Seed = seed,
                Count = (byte)count,
                ShooterNetworkId = shooterId,
                ModuleId = missile.ModuleId,
            });
            ecb.AddComponent<SendRpcCommandRequest>(rpc);
        }
    }
}
