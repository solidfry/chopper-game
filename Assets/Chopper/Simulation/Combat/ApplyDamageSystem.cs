using Chopper.Simulation.Match;
using Chopper.Simulation.Session;
using Unity.Burst;
using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;
using Unity.Physics.Systems;
using Unity.Transforms;

namespace Chopper.Simulation.Combat
{
    /// <summary>
    /// Server only. Applies this tick's <see cref="DamageEvent"/>s to <see cref="Health"/>. Tells each shooter that it
    /// hit (<see cref="HitConfirmRpc"/>), each victim where the hit came from (<see cref="DamageTakenRpc"/>), and
    /// reports kills (<see cref="KillEvent"/>), and tells every client where each victim was hit
    /// (<see cref="ChopperHitRpc"/>: the strongest hit with a point, at most one per victim per tick). No damage after
    /// the match ends. Damage locks the field repair for a cooldown (<see cref="Repair.Interrupt"/>). Pilot traits
    /// (<see cref="PilotTraits"/>): damage taken scales, gun and blast hits start damage over time, kills heal, hits jam.
    /// Death is handled by <see cref="ChopperRespawnSystem"/>.
    /// </summary>
    [BurstCompile]
    [WorldSystemFilter(WorldSystemFilterFlags.ServerSimulation)]
    [UpdateInGroup(typeof(PhysicsSystemGroup), OrderLast = true)]
    [UpdateAfter(typeof(HitscanFireSystem))]
    [UpdateAfter(typeof(RocketSystem))]
    // Set here, not on the missile system: that one also runs on clients, where this system does not exist.
    [UpdateAfter(typeof(GuidedMissileSystem))]
    public partial struct ApplyDamageSystem : ISystem
    {
        private struct KillHeal
        {
            public Entity Healer;
            public float Share;
        }

        private ComponentLookup<ConnectionOwner> _connectionLookup;
        private ComponentLookup<GhostOwner> _ownerLookup;
        /// <summary>A player entity with this is a connection (RPCs can go to it); a server bot has none.</summary>
        private ComponentLookup<NetworkId> _networkIdLookup;
        private ComponentLookup<LastAttacker> _lastAttackerLookup;
        private ComponentLookup<LocalTransform> _transformLookup;
        private ComponentLookup<GhostInstance> _ghostLookup;
        private ComponentLookup<ChopperRepair> _repairLookup;
        private ComponentLookup<RepairConfig> _repairConfigLookup;
        private ComponentLookup<PilotTraits> _traitsLookup;
        private BufferLookup<DamageOverTime> _dotLookup;
        private ComponentLookup<AbilityConfig> _abilityConfigLookup;
        private ComponentLookup<AbilityState> _abilityLookup;
        private ComponentLookup<DeathBlow> _deathBlowLookup;
        private ComponentLookup<TurretConfig> _turretLookup;

        [BurstCompile]
        public void OnCreate(ref SystemState state)
        {
            _connectionLookup = state.GetComponentLookup<ConnectionOwner>(isReadOnly: true);
            _ownerLookup = state.GetComponentLookup<GhostOwner>(isReadOnly: true);
            _networkIdLookup = state.GetComponentLookup<NetworkId>(isReadOnly: true);
            _lastAttackerLookup = state.GetComponentLookup<LastAttacker>();
            _transformLookup = state.GetComponentLookup<LocalTransform>(isReadOnly: true);
            _ghostLookup = state.GetComponentLookup<GhostInstance>(isReadOnly: true);
            _repairLookup = state.GetComponentLookup<ChopperRepair>();
            _repairConfigLookup = state.GetComponentLookup<RepairConfig>(isReadOnly: true);
            _traitsLookup = state.GetComponentLookup<PilotTraits>(isReadOnly: true);
            _dotLookup = state.GetBufferLookup<DamageOverTime>();
            _abilityConfigLookup = state.GetComponentLookup<AbilityConfig>(isReadOnly: true);
            _abilityLookup = state.GetComponentLookup<AbilityState>();
            _deathBlowLookup = state.GetComponentLookup<DeathBlow>();
            _turretLookup = state.GetComponentLookup<TurretConfig>(isReadOnly: true);
        }

        [BurstCompile]
        public void OnUpdate(ref SystemState state)
        {
            var matchOver = SystemAPI.TryGetSingleton<MatchState>(out var match) && match.Phase != MatchPhase.InProgress;
            var rules = SystemAPI.TryGetSingleton<MatchRules>(out var baked) ? baked : MatchRules.Default;
            var now = SystemAPI.Time.ElapsedTime;

            _connectionLookup.Update(ref state);
            _ownerLookup.Update(ref state);
            _networkIdLookup.Update(ref state);
            _lastAttackerLookup.Update(ref state);
            _turretLookup.Update(ref state);
            _transformLookup.Update(ref state);
            _ghostLookup.Update(ref state);
            _repairLookup.Update(ref state);
            _repairConfigLookup.Update(ref state);
            _traitsLookup.Update(ref state);
            _dotLookup.Update(ref state);
            _abilityConfigLookup.Update(ref state);
            _abilityLookup.Update(ref state);
            _deathBlowLookup.Update(ref state);
            var ecb = new EntityCommandBuffer(Allocator.Temp);
            // Kill heals (SCRAPPER) wait until the loop ends: the healer's health may be in the query too.
            var killHeals = new NativeList<KillHeal>(4, Allocator.Temp);
            var hasLog = SystemAPI.TryGetSingletonBuffer<MatchLogEntry>(out var log);
            var teams = SystemAPI.GetComponentLookup<Match.Team>(isReadOnly: true);

            foreach (var (health, damage, victim) in SystemAPI.Query<RefRW<Health>, DynamicBuffer<DamageEvent>>().WithEntityAccess())
            {
                if (matchOver)
                {
                    damage.Clear();
                    continue;
                }

                var strongest = new DamageEvent();
                var victimTraits = _traitsLookup.TryGetComponent(victim, out var own) ? own : PilotTraits.None;
                var victimTeam = TeamOf(teams, victim);
                foreach (var raw in damage)
                {
                    if (health.ValueRO.IsDead) break;
                    // Pilots: the victim's damage taken (BULWARK, crash resistance); the attacker's damage over time
                    // (VIPER, PYRE) and HUD jam (HEX).
                    var hit = raw;
                    hit.Amount = victimTraits.Taken(raw.Amount, raw.Kind);
                    hit.Amount = VictimAbility(victim, hit.Amount, hit.Kind);
                    // The shooter's chopper is gone (it died while its round or burn was on the way): use what was
                    // saved at fire time, so the kill, the hit marker and the pilot's traits still count.
                    var gone = hit.Attacker.Valid && !_ownerLookup.HasComponent(hit.Source);
                    // A dead shooter's round can reach the same player's respawned chopper: that is self damage.
                    var goneSelf = gone && _ownerLookup.TryGetComponent(victim, out var victimId) && victimId.NetworkId == hit.Attacker.NetworkId;
                    // Team Deathmatch: no friendly fire (the team of a gone shooter is on its player entity).
                    var attackerTeam = TeamOf(teams, gone ? hit.Attacker.Connection : hit.Source);
                    if (Match.TeamRules.BlocksDamage(attackerTeam, victimTeam, hit.Source == victim || goneSelf)) continue;
                    var sourceTraits = goneSelf ? PilotTraits.None
                        : gone ? hit.Attacker.Traits
                        : hit.Source != victim && _traitsLookup.TryGetComponent(hit.Source, out var theirs) ? theirs
                        : PilotTraits.None;
                    var overTime = hit.Kind is DamageKind.Corrosion or DamageKind.Burn;
                    if (sourceTraits.DotFor(hit.Kind, hit.Amount, out var dot) && _dotLookup.HasBuffer(victim))
                    {
                        dot.Source = hit.Source;
                        dot.Weapon = hit.Weapon;
                        dot.Attacker = gone ? hit.Attacker
                            : AttackerSnapshot.Of(hit.Source, _ownerLookup, _connectionLookup, _traitsLookup, _abilityConfigLookup, _abilityLookup);
                        // Venom Belt, Napalm Salvo: the attacker's ability makes it stronger (as it was at fire time when
                        // the shooter is gone).
                        if (gone)
                            dot.Remaining *= hit.Attacker.DotScale(hit.Kind);
                        else if (_abilityConfigLookup.TryGetComponent(hit.Source, out var sourceAbility) &&
                                 _abilityLookup.TryGetComponent(hit.Source, out var sourceAbilityState))
                            dot.Remaining *= Abilities.DotScale(sourceAbility, sourceAbilityState, hit.Kind);
                        DamageOverTimeRules.Add(_dotLookup[victim], dot);
                    }

                    if (hit.HasPoint && hit.Amount > strongest.Amount) strongest = hit;
                    if (hit.Amount > 0f) InterruptRepair(victim);
                    var healthBefore = health.ValueRO.Current;
                    var killed = health.ValueRW.TakeDamage(hit.Amount);
                    // The killing blow picks how the wreck goes down (DeathStyles.Pick, WreckSystem).
                    if (killed && _deathBlowLookup.HasComponent(victim))
                        _deathBlowLookup[victim] = Blow(victim, hit, healthBefore);
                    // A player who left: Netcode gives the id to the next player, so no credit for it.
                    var attacker = gone ? RememberAttacker(victim, ShooterLeft(hit.Attacker) ? 0 : hit.Attacker.NetworkId, now)
                        : RememberAttacker(victim, hit.Source, now);
                    if (killed && sourceTraits.KillHeal > 0f && hit.Source != Entity.Null && !gone)
                        killHeals.Add(new KillHeal { Healer = hit.Source, Share = sourceTraits.KillHeal });

                    if (hasLog && hit.Amount > 0f)
                        log.Add(LogEntry(MatchLogKind.Hit, now, attacker, victim, hit, health.ValueRO.Current, killed));
                    // A turret destroyed: XP for the shooter (XpAwards, owner 25 Nov).
                    if (hasLog && killed && attacker != 0 && _turretLookup.HasComponent(victim))
                        log.Add(LogEntry(MatchLogKind.TurretDown, now, attacker, victim, hit, 0f, true));

                    if (killed && _ownerLookup.TryGetComponent(victim, out var victimOwner))
                    {
                        var killer = attacker != 0 ? attacker : RecentAttacker(victim, now, rules.KillCreditSeconds);
                        // No player gets it and a turret fired the blow: the feed names the turret (coloured by its team).
                        var byTurret = false;
                        byte turretTeam = 0;
                        if (killer == 0 && _turretLookup.TryGetComponent(hit.Source, out var turret))
                        {
                            byTurret = true;
                            turretTeam = turret.Team;
                        }
                        var kill = ecb.CreateEntity();
                        ecb.AddComponent(kill, new KillEvent
                        {
                            KillerNetworkId = killer, VictimNetworkId = victimOwner.NetworkId, Weapon = hit.Weapon, Kind = (byte)hit.Kind,
                            ByNonPlayer = byTurret, NonPlayerTeam = turretTeam,
                        });
                        if (hasLog) log.Add(LogEntry(MatchLogKind.Kill, now, killer, victim, hit, 0f, true));
                    }

                    if (_connectionLookup.TryGetComponent(victim, out var victimConnection) && _networkIdLookup.HasComponent(victimConnection.Value))
                    {
                        var hasSource = _transformLookup.TryGetComponent(hit.Source, out var sourcePose);
                        var sourcePosition = sourcePose.Position;
                        // The shooter is gone: point the damage arrow out of the hull at the hit (the side the round or
                        // blast came from). The HUD uses only the direction.
                        if (!hasSource && gone && !goneSelf && hit.Kind is DamageKind.Bullet or DamageKind.Explosion)
                        {
                            hasSource = true;
                            sourcePosition = hit.Point + hit.Normal * 50f;
                        }
                        var taken = ecb.CreateEntity();
                        ecb.AddComponent(taken, new DamageTakenRpc
                        {
                            Amount = hit.Amount,
                            SourcePosition = sourcePosition,
                            HasSource = hasSource,
                            Kind = (byte)hit.Kind,
                            ImpactSpeed = hit.ImpactSpeed,
                            Jam = sourceTraits.JamOnHit && !overTime,
                        });
                        ecb.AddComponent(taken, new SendRpcCommandRequest { TargetConnection = victimConnection.Value });
                    }

                    var shooterConnection = goneSelf ? Entity.Null
                        : gone ? hit.Attacker.Connection
                        : _connectionLookup.TryGetComponent(hit.Source, out var shooter) ? shooter.Value
                        : Entity.Null;
                    if (shooterConnection == Entity.Null || !_networkIdLookup.HasComponent(shooterConnection)) continue;
                    // Damage over time pulses: no hit marker each half second, only the kill.
                    if (overTime && !killed) continue;
                    var rpc = ecb.CreateEntity();
                    ecb.AddComponent(rpc, new HitConfirmRpc { Damage = hit.Amount, Killed = killed });
                    ecb.AddComponent(rpc, new SendRpcCommandRequest { TargetConnection = shooterConnection });
                }
                damage.Clear();
                if (strongest.HasPoint) BroadcastHit(ecb, victim, strongest);
            }

            foreach (var heal in killHeals)
            {
                if (!SystemAPI.HasComponent<Health>(heal.Healer)) continue;
                var healer = SystemAPI.GetComponentRW<Health>(heal.Healer);
                if (healer.ValueRO.IsDead) continue;
                healer.ValueRW.Current = math.min(healer.ValueRO.Max, healer.ValueRO.Current + healer.ValueRO.Max * heal.Share);
            }
            killHeals.Dispose();
            ecb.Playback(state.EntityManager);
        }

        /// <summary>
        /// A match log line for this hit. <paramref name="actor"/> is a network id (0 = environment or self); the
        /// actor's position is the hit's source chopper when it still exists.
        /// </summary>
        private DeathBlow Blow(Entity victim, in DamageEvent hit, float healthBefore)
        {
            var blow = new DeathBlow
            {
                Set = true,
                Kind = hit.Kind,
                HasPoint = hit.HasPoint,
                Overkill = hit.Amount / math.max(healthBefore, 0.01f),
            };
            // Who gets the kills the wreck makes (its blast, its parts): the killer, saved now, as its chopper may die
            // before the wreck lands. None for a self kill or the environment.
            if (hit.Source != Entity.Null && hit.Source != victim)
                blow.Attacker = hit.Attacker.Valid && !_ownerLookup.HasComponent(hit.Source) ? hit.Attacker
                    : AttackerSnapshot.Of(hit.Source, _ownerLookup, _connectionLookup, _traitsLookup, _abilityConfigLookup, _abilityLookup);
            if (hit.HasPoint && _transformLookup.TryGetComponent(victim, out var pose))
                blow.LocalPoint = pose.InverseTransformPoint(hit.Point);
            return blow;
        }

        private MatchLogEntry LogEntry(MatchLogKind kind, double now, int actor, Entity victim, in DamageEvent hit, float healthAfter, bool killed)
        {
            var hasVictim = _transformLookup.TryGetComponent(victim, out var victimPose);
            var sourcePose = default(LocalTransform);
            var hasSource = hit.Source != Entity.Null && _transformLookup.TryGetComponent(hit.Source, out sourcePose);
            return new MatchLogEntry
            {
                Kind = kind,
                Time = now,
                Actor = actor,
                Target = _ownerLookup.TryGetComponent(victim, out var owner) ? owner.NetworkId : 0,
                Weapon = hit.Weapon,
                Damage = hit.Kind,
                Amount = hit.Amount,
                // Gun rounds: the distance flown (the shooter may have moved since it fired).
                Distance = hit.FlightDistance > 0f ? hit.FlightDistance
                    : hasVictim && hasSource ? math.distance(victimPose.Position, sourcePose.Position) : -1f,
                ActorPosition = hasSource ? sourcePose.Position : float3.zero,
                TargetPosition = hasVictim ? victimPose.Position : float3.zero,
                Detail = (byte)(killed ? 1 : 0),
                HealthAfter = healthAfter,
            };
        }

        /// <summary>
        /// The victim's ability: Battering Ram takes no crash or ram damage; the Aegis shield takes what it can (not
        /// bounds damage: the arena edge still pushes you back).
        /// </summary>
        private static byte TeamOf(in ComponentLookup<Match.Team> teams, Entity entity) =>
            entity != Entity.Null && teams.TryGetComponent(entity, out var team) ? team.Value : Match.TeamRules.None;

        private float VictimAbility(Entity victim, float amount, DamageKind kind)
        {
            if (amount <= 0f || !_abilityConfigLookup.TryGetComponent(victim, out var config) ||
                !_abilityLookup.TryGetComponent(victim, out var ability))
                return amount;
            if (kind is DamageKind.Impact or DamageKind.Landing && Abilities.CrashImmune(config, ability)) return 0f;
            if (kind is DamageKind.Bounds or DamageKind.Toppled || ability.Shield <= 0f) return amount;
            var through = Abilities.Absorb(ref ability, amount);
            _abilityLookup[victim] = ability;
            return through;
        }

        /// <summary>Shot, hit a wall, out of bounds: no repair for the cooldown, running or not.</summary>
        private void InterruptRepair(Entity victim)
        {
            if (!_repairLookup.HasComponent(victim)) return;
            var config = _repairConfigLookup.TryGetComponent(victim, out var own) ? own : RepairConfig.Default;
            var repair = _repairLookup[victim];
            Repair.Interrupt(ref repair, config);
            _repairLookup[victim] = repair;
        }

        /// <summary>To every client: where the victim was hit, in the victim's own space.</summary>
        private void BroadcastHit(EntityCommandBuffer ecb, Entity victim, in DamageEvent hit)
        {
            if (!_ghostLookup.TryGetComponent(victim, out var ghost) || !_transformLookup.TryGetComponent(victim, out var pose)) return;
            var rpc = ecb.CreateEntity();
            ecb.AddComponent(rpc, new ChopperHitRpc
            {
                GhostId = ghost.ghostId,
                LocalPoint = pose.InverseTransformPoint(hit.Point),
                LocalNormal = pose.InverseTransformDirection(hit.Normal),
                Amount = hit.Amount,
                Kind = (byte)hit.Kind,
            });
            // No target connection: sent to every client.
            ecb.AddComponent<SendRpcCommandRequest>(rpc);
        }

        /// <summary>Returns the attacker's network id, or 0 for environment damage and self damage.</summary>
        private int RememberAttacker(Entity victim, Entity source, double now)
        {
            if (source == victim || !_ownerLookup.TryGetComponent(source, out var owner)) return 0;
            if (_lastAttackerLookup.HasComponent(victim))
                _lastAttackerLookup[victim] = new LastAttacker { NetworkId = owner.NetworkId, Time = now };
            return owner.NetworkId;
        }

        /// <summary>
        /// The shooter of a saved snapshot has disconnected: its connection no longer has the saved id. Netcode uses a
        /// freed id again, so a later player could get the credit. Server bots (ids from <see cref="Bots.BotIds.First"/>)
        /// have no connection and always count.
        /// </summary>
        private bool ShooterLeft(in AttackerSnapshot attacker) =>
            attacker.NetworkId > 0 && attacker.NetworkId < Bots.BotIds.First &&
            !(_networkIdLookup.TryGetComponent(attacker.Connection, out var id) && id.Value == attacker.NetworkId);

        /// <summary>The same, for an attacker whose chopper is gone: its saved network id (0 = none).</summary>
        private int RememberAttacker(Entity victim, int attackerNetworkId, double now)
        {
            if (attackerNetworkId == 0 || (_ownerLookup.TryGetComponent(victim, out var self) && self.NetworkId == attackerNetworkId)) return 0;
            if (_lastAttackerLookup.HasComponent(victim))
                _lastAttackerLookup[victim] = new LastAttacker { NetworkId = attackerNetworkId, Time = now };
            return attackerNetworkId;
        }

        private int RecentAttacker(Entity victim, double now, float creditSeconds)
        {
            return _lastAttackerLookup.TryGetComponent(victim, out var last) && last.NetworkId != 0 && now - last.Time <= creditSeconds
                ? last.NetworkId
                : 0;
        }
    }
}
