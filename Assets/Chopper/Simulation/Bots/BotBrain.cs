using Chopper.Simulation.Combat;
using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;
using Random = Unity.Mathematics.Random;

namespace Chopper.Simulation.Bots
{
    public enum BotMode : byte
    {
        /// <summary>No enemy known: wander (mostly the city).</summary>
        Patrol,
        /// <summary>Go after the target: approach on a path, then circle it and shoot.</summary>
        Attack,
        /// <summary>A missile is coming or a seeker has a lock: break turn, flares, abilities.</summary>
        Evade,
        /// <summary>Low health: run away from enemies, on a path.</summary>
        Retreat,
        /// <summary>Safe and low on health: hover and hold repair.</summary>
        Repair,
    }

    /// <summary>An enemy chopper the bot knows about this tick.</summary>
    public struct BotContact
    {
        public Entity Entity;
        public float3 Position;
        public float Health01;
        public float Distance;
        /// <summary>A clear line from the bot (within vision range).</summary>
        public bool InSight;
        /// <summary>A ground target (a turret): scored below a chopper at the same distance.</summary>
        public bool Ground;
        /// <summary>A ground target's gun range, metres (0 = not known): the bot circles it from outside this.</summary>
        public float Reach;
        /// <summary>It carries the nuke or hovers to hook it (<see cref="BotObjective.OnObjective"/>): scored first.</summary>
        public bool Objective;
    }

    /// <summary>What the bot knows about itself and the threats on it this tick (gathered by <see cref="BotPilotSystem"/>).</summary>
    public struct BotSituation
    {
        public Entity Self;
        public float3 Position;
        public float3 Velocity;
        public float3 Forward;
        public float Health01;

        public bool HasGun;
        public float GunRange;
        /// <summary>Round speed, m/s (<see cref="HitscanWeaponConfig.BulletSpeed"/>). 0 = instant: no lead.</summary>
        public float GunBulletSpeed;
        public float GunHeat;
        public bool GunOverheated;

        public int SelectedPylon;
        /// <summary>Index of a straight rocket pylon with rounds, or -1.</summary>
        public int RocketPylon;
        public float RocketSpeed;
        /// <summary>Downward acceleration of those rockets, m/s² (0 = straight).</summary>
        public float RocketGravity;
        /// <summary>Flight time of those rockets, seconds (0 = unknown: no limit on the lead).</summary>
        public float RocketLifetime;
        /// <summary>Index of a seeker pylon with rounds that can lock air targets, or -1.</summary>
        public int SeekerPylon;
        public float SeekerLockRange;
        /// <summary>Missiles used from all air seeker pylons: goes up at each shot (a pause starts), down at a reload.</summary>
        public int SeekerRoundsUsed;
        public bool Locked;
        public Entity LockTarget;
        /// <summary>Index of the repair drone pylon when the drone is docked and has a round, or -1.</summary>
        public int DronePylon;

        public bool MissileIncoming;
        public float MissileTimeToImpact;
        /// <summary>Direction the nearest incoming missile travels (towards the bot).</summary>
        public float3 MissileDirection;
        public byte Locking;
        public byte LockedBy;

        public bool FlaresReady;
        public BotUse FlareUse;
        public bool AbilityReady;
        public bool AbilityActive;
        public AbilityKind AbilityKind;
        public BotUse AbilityUse;
        public float AbilityRadius;
        public bool CanRepair;
    }

    /// <summary>Button presses the brain wants this frame, on top of the pilot's sticks.</summary>
    public struct BotActions
    {
        public bool Ability;
        public bool Countermeasure;
        public bool CyclePylon;
        public bool Repair;
        public bool Dive;
    }

    /// <summary>The brain's wish for the navigator: a goal, on a path or straight.</summary>
    public struct BotIntent
    {
        /// <summary>Let <see cref="BotWander"/> pick the goal (patrol).</summary>
        public bool Wander;
        public float3 Goal;
        /// <summary>Plan a path on the grid to <see cref="Goal"/>; else fly straight (the eyes still avoid walls).</summary>
        public bool UsePath;
        public BotActions Actions;
    }

    /// <summary>
    /// The bot's decisions (plan section 7a, first version). Every <see cref="BotHandling.ReactionSeconds"/> it scores its
    /// needs and picks a mode and a target: evade (missile, lock), retreat and repair (low health), attack (an enemy in
    /// sight or heard), else patrol. Every frame it acts on the mode: an order for the pilot, a goal for the navigator and
    /// button presses (weapons, pylon cycling, flares, the pilot ability, repair). Abilities and flares follow the
    /// <see cref="BotUse"/> rule on their definition. Human limits: it reacts late, sees the target through a lag, aims
    /// with an error that shrinks while it holds the aim, and sometimes forgets a gadget.
    /// </summary>
    public struct BotBrain : IComponentData
    {
        public Random Random;
        public BotMode Mode;
        public Entity Target;
        /// <summary>Where the bot believes the target is (lagged), and its velocity from those beliefs.</summary>
        public float3 TargetPosition;
        public float3 TargetVelocity;
        public bool TargetKnown;
        public double NextThink;
        public double LastDamage;
        public float LastHealth;
        public bool Aiming;
        public double AimSince;
        public float3 AimOffset;
        public double NextAimOffset;
        public float StrafeSign;
        public double NextStrafeFlip;
        public double ExtendUntil;
        public bool GunCooling;
        public double NextCycle;
        /// <summary>No missile before this time (<see cref="BotHandling.SeekerPause"/>).</summary>
        public double NextSeeker;
        public int SeekerRoundsUsed;
        /// <summary>In a rocket run until this time; the next run starts after <see cref="NextRocketRun"/>.</summary>
        public double RocketRunUntil;
        public double NextRocketRun;
        public double NextFlareTry;
        public double NextAbilityTry;

        /// <summary>Seconds of no damage before the bot stops running and repairs.</summary>
        private const double SafeSeconds = 2.5;
        private const double CycleRepeatSeconds = 0.35;
        /// <summary>Circle a ground target this far outside its gun range, metres (the bot targets the nearest turret of the pad ring).</summary>
        public const float StandOffMargin = 40f;

        /// <summary>
        /// Strafe radius round a target: the preferred range, or outside a ground target's gun range
        /// (<paramref name="reach"/>, 0 = none) while the own gun still reaches (90 % of <paramref name="gunRange"/>).
        /// </summary>
        public static float StrafeRange(float preferred, float gunRange, float reach) =>
            reach <= 0f ? preferred : math.max(preferred, math.min(reach + StandOffMargin, gunRange * 0.9f));

        /// <summary>Aim error on a ground target (a turret) as a share of the error on a chopper.</summary>
        public const float GroundAimErrorScale = 0.5f;
        /// <summary>Inside this part of the gun range, with the gun ready, a bot uses the gun (and its seeker), not rockets.</summary>
        public const float GunFirstFraction = 0.6f;

        /// <summary>Fire cone floor, degrees: a chopper (it moves; a miss gives it away) and a turret (it sits still).</summary>
        public const float AirFireConeDegrees = 1.5f;
        public const float GroundFireConeDegrees = 2.5f;
        /// <summary>Half the target width the fire cone covers near in, metres: a chopper, and a turret with its base.</summary>
        public const float AirTargetRadius = 5f;
        public const float GroundTargetRadius = 7f;

        /// <summary>
        /// Cosine of the fire cone: the target's half width at this distance, or the floor angle far out. A turret gets
        /// the wider floor: from the 300 m stand-off it is about 13 m round the turret, so a hovering bot meets it
        /// while its nose sways in the orbit (26 Nov; was 1.5 degrees for every target).
        /// </summary>
        public static float FireConeCos(float distance, bool ground)
        {
            var floor = math.radians(ground ? GroundFireConeDegrees : AirFireConeDegrees);
            var radius = ground ? GroundTargetRadius : AirTargetRadius;
            return math.cos(math.max(floor, math.atan(radius / math.max(distance, 1f))));
        }

        /// <summary>A rocket run on a chopper starts only inside this flight time: longer, and a moving target flies out of the lead.</summary>
        private const float RocketRunFlightSeconds = 1.3f;

        /// <summary>True when the rockets reach this far before their lifetime ends (no lifetime: always).</summary>
        public static bool InRocketRange(in BotSituation s, float distance) =>
            s.RocketLifetime <= 0f || s.RocketSpeed <= 1f || distance < s.RocketSpeed * s.RocketLifetime * 0.9f;

        public static BotBrain Create(uint seed) => new()
        {
            Random = Random.CreateFromIndex(seed),
            LastHealth = 1f,
            LastDamage = -100d,
            StrafeSign = 1f,
        };

        /// <summary>A new chopper (spawn): forget the old fight.</summary>
        public void Reset()
        {
            Mode = BotMode.Patrol;
            Target = Entity.Null;
            TargetKnown = false;
            LastHealth = 1f;
            LastDamage = -100d;
            Aiming = false;
            ExtendUntil = 0d;
            GunCooling = false;
            NextSeeker = 0d;
            RocketRunUntil = 0d;
            NextRocketRun = 0d;
        }

        public void Think(in BotSituation s, in NativeArray<BotContact> contacts, in BotHandling h, double now, float deltaTime,
            ref PilotOrder order, out BotIntent intent)
        {
            intent = default;
            if (s.Health01 < LastHealth - 1e-3f) LastDamage = now;
            LastHealth = s.Health01;
            // A missile left: use the gun and rockets for a while (13 Dec: a missile on every lock made 11 of 18 kills, and
            // the rockets were never selected).
            if (s.SeekerRoundsUsed > SeekerRoundsUsed) NextSeeker = now + h.SeekerPause * Random.NextFloat(0.7f, 1.3f);
            SeekerRoundsUsed = s.SeekerRoundsUsed;

            var targetIndex = Find(contacts, Target);
            Perceive(contacts, targetIndex, h, deltaTime);

            if (now >= NextThink)
            {
                NextThink = now + h.ReactionSeconds * Random.NextFloat(0.8f, 1.2f);
                Decide(s, contacts, h, now);
                targetIndex = Find(contacts, Target);
            }

            order.Speed = h.CruiseSpeed;
            order.ArriveRadius = h.ArriveRadius;
            order.RemainingDistance = 0f;
            order.Aim = false;
            order.Face = false;
            order.Fire = false;
            order.FireSecondary = false;
            order.AllowBoost = false;

            switch (Mode)
            {
                case BotMode.Patrol:
                    intent.Wander = true;
                    break;
                case BotMode.Attack:
                    Attack(s, contacts, targetIndex, h, now, deltaTime, ref order, ref intent);
                    break;
                case BotMode.Evade:
                    Evade(s, contacts, h, ref order, ref intent);
                    break;
                case BotMode.Retreat:
                    intent.Goal = s.Position + Away(s, contacts) * h.RetreatDistance;
                    intent.UsePath = true;
                    order.AllowBoost = true;
                    break;
                case BotMode.Repair:
                    intent.Goal = s.Position;
                    order.Speed = 0f;
                    intent.Actions.Repair = s.CanRepair;
                    break;
            }

            Gadgets(s, contacts, targetIndex, h, now, ref intent.Actions);

            // Repair drone (a pylon item), in any mode: hurt and the drone is ready, so select its pylon and send it.
            if (s.DronePylon >= 0 && s.Health01 < DroneHealth)
            {
                if (s.SelectedPylon == s.DronePylon)
                {
                    intent.Actions.CyclePylon = false;
                    order.FireSecondary = true;
                }
                else
                {
                    order.FireSecondary = false;
                    intent.Actions.CyclePylon = now >= NextCycle;
                    if (intent.Actions.CyclePylon) NextCycle = now + CycleRepeatSeconds;
                }
            }
        }

        /// <summary>Health share below which a bot sends its repair drone.</summary>
        public const float DroneHealth = 0.5f;

        /// <summary>The target as the bot sees it: a lagged position, and a velocity from that.</summary>
        private void Perceive(in NativeArray<BotContact> contacts, int targetIndex, in BotHandling h, float deltaTime)
        {
            if (targetIndex < 0)
            {
                Target = Entity.Null;
                TargetKnown = false;
                return;
            }
            var seen = contacts[targetIndex].Position;
            if (!TargetKnown)
            {
                TargetPosition = seen;
                TargetVelocity = float3.zero;
                TargetKnown = true;
                return;
            }
            var blend = 1f - math.exp(-deltaTime / math.max(h.ReactionSeconds * 0.5f, 0.01f));
            var previous = TargetPosition;
            TargetPosition = math.lerp(TargetPosition, seen, blend);
            if (deltaTime > 1e-4f)
                TargetVelocity = math.lerp(TargetVelocity, (TargetPosition - previous) / deltaTime, blend);
        }

        private void Decide(in BotSituation s, in NativeArray<BotContact> contacts, in BotHandling h, double now)
        {
            // Target: close, hurt, in front, and the current one is kept unless another is much better.
            var best = Entity.Null;
            var bestScore = float.MinValue;
            var turrets = false;
            for (var i = 0; i < contacts.Length; i++)
                if (contacts[i].Ground) turrets = true;
            for (var i = 0; i < contacts.Length; i++)
            {
                var c = contacts[i];
                if (!c.InSight && c.Distance > h.HearingRange) continue;
                var ahead = math.dot(s.Forward, math.normalizesafe(c.Position - s.Position));
                var score = -c.Distance + (1f - c.Health01) * 150f + ahead * 120f + (c.Entity == Target ? 200f : 0f) + (c.InSight ? 100f : 0f) +
                            (c.Objective ? BotObjective.ObjectiveTargetBonus : 0f) -
                            (c.Ground ? BotObjective.TurretScorePenalty : 0f) -
                            (turrets && !c.Ground && c.Distance > BotObjective.FocusRange ? BotObjective.FarChopperPenalty : 0f);
                if (score <= bestScore) continue;
                bestScore = score;
                best = c.Entity;
            }
            if (best != Target)
            {
                Target = best;
                TargetKnown = false;
            }

            // Needs.
            var evade = s.MissileIncoming && s.MissileTimeToImpact < 4f ? 1f : s.LockedBy > 0 ? 0.75f : s.Locking > 0 ? 0.4f : 0f;
            var hurt = Mode is BotMode.Retreat or BotMode.Repair ? s.Health01 < h.RepairDoneHealth : s.Health01 < h.RetreatHealth;
            var retreat = hurt ? 0.8f : 0f;
            var attack = Target != Entity.Null ? 0.6f : 0f;
            // A bot with endless boost and no crash damage (Battering Ram) goes in instead of running.
            if (s.AbilityActive && s.AbilityKind == AbilityKind.BatteringRam && Target != Entity.Null) attack = 1.2f;

            var mode = BotMode.Patrol;
            var top = 0.2f;
            if (attack > top) { mode = BotMode.Attack; top = attack; }
            if (retreat > top) { mode = BotMode.Retreat; top = retreat; }
            if (evade > top) mode = BotMode.Evade;

            if (mode == BotMode.Retreat && now - LastDamage > SafeSeconds && !EnemyClose(s, contacts, h))
                mode = BotMode.Repair;

            if (mode != Mode)
            {
                if (mode == BotMode.Evade || mode == BotMode.Attack) StrafeSign = Random.NextBool() ? 1f : -1f;
                Aiming = false;
                Mode = mode;
            }
        }

        private void Attack(in BotSituation s, in NativeArray<BotContact> contacts, int targetIndex, in BotHandling h,
            double now, float deltaTime, ref PilotOrder order, ref BotIntent intent)
        {
            if (targetIndex < 0 || !TargetKnown)
            {
                intent.Wander = true;
                return;
            }

            var contact = contacts[targetIndex];
            var target = TargetPosition;
            var toTarget = target - s.Position;
            var distance = math.length(toTarget);
            var ramming = s.AbilityActive && s.AbilityKind == AbilityKind.BatteringRam;
            var engageRange = math.max(h.HasGunRange(s), s.SeekerPylon >= 0 ? s.SeekerLockRange : 0f) * 1.1f;

            if (ramming)
            {
                intent.Goal = target;
                order.Speed = h.CruiseSpeed * 1.5f;
                order.ArriveRadius = 1f;
                order.AllowBoost = true;
                order.Face = true;
                order.FacePoint = target;
                return;
            }

            if (now < ExtendUntil)
            {
                // Extend: away and a little up, then turn back for a new pass.
                var away = math.normalizesafe(Flat(s.Position - target), s.Forward);
                intent.Goal = s.Position + away * 250f + new float3(0f, 15f, 0f);
                order.AllowBoost = true;
                return;
            }

            if (!contact.InSight || distance > engageRange)
            {
                // Approach on a path; look at it when close.
                intent.Goal = target + new float3(0f, 15f, 0f);
                intent.UsePath = true;
                order.AllowBoost = distance > 400f;
                if (distance < engageRange * 2f)
                {
                    order.Face = true;
                    order.FacePoint = target;
                }
                Aiming = false;
                return;
            }

            if (distance < h.MinRange)
            {
                ExtendUntil = now + Random.NextFloat(1.8f, 3f);
                Aiming = false;
                return;
            }

            // Circle the target at the preferred range (a strafe), and change direction now and then.
            if (now >= NextStrafeFlip)
            {
                NextStrafeFlip = now + Random.NextFloat(4f, 9f);
                if (Random.NextFloat() < 0.4f) StrafeSign = -StrafeSign;
            }
            var radial = math.normalizesafe(Flat(s.Position - target), -s.Forward);
            var tangent = math.cross(math.up(), radial) * StrafeSign;
            var range = StrafeRange(h.PreferredRange, h.HasGunRange(s), contact.Reach);
            // A turret: orbit at the stand-off range itself (the sideways lead pushed the spot 20 % out, to 380-540 m,
            // where the gun cone was rarely met; played 25 Nov). A chopper: the old wider strafe.
            var spot = contact.Ground
                ? target + math.normalizesafe(radial + tangent * (h.StrafeRate * 2f), radial) * range
                : target + radial * range + tangent * (range * h.StrafeRate * 2f);
            spot.y = math.max(target.y + 12f, s.Position.y - 20f);
            intent.Goal = spot;
            order.Speed = h.EngageSpeed;
            order.ArriveRadius = 10f;

            // Weapon by situation (owner, 5 Dec: bots used their pylons over the gun; 13 Dec: gun and missiles together).
            // The nose follows the gun lead and the gun fires when it lines up. A seeker needs no aim, only its lock, so it
            // fires with the gun at any range, with a pause between missiles (BotSkillTuning.SeekerPause). Rockets need the nose, so they come in runs
            // like a player's (owner, 13 Dec: "as much as they want"): a few seconds on the rocket lead when the flight time is
            // short, then back to gun and missiles. A turret, a slow target or a hot gun gets rockets at any time. With no pylon wanted, a pylon left selected does not fire.
            var targetSpeed = math.length(TargetVelocity);
            var gunReady = s.HasGun && distance < s.GunRange && !GunCooling;
            var gunClose = gunReady && distance < s.GunRange * GunFirstFraction;
            var rocketsReach = s.RocketPylon >= 0 && InRocketRange(s, distance);
            if (now >= NextRocketRun && rocketsReach && !s.Locked && distance < s.RocketSpeed * RocketRunFlightSeconds)
            {
                RocketRunUntil = now + Random.NextFloat(2.5f, 4.5f);
                NextRocketRun = RocketRunUntil + h.RocketRest * Random.NextFloat(0.6f, 1.4f);
            }
            var wanted = -1;
            if (rocketsReach && now < RocketRunUntil) wanted = s.RocketPylon;
            else if (s.SeekerPylon >= 0 && now >= NextSeeker && distance < s.SeekerLockRange && distance > h.MinRange * 1.5f) wanted = s.SeekerPylon;
            else if (rocketsReach && (contact.Ground || (targetSpeed < 10f && !gunClose) || !gunReady))
                wanted = s.RocketPylon;
            if (wanted >= 0 && wanted != s.SelectedPylon && now >= NextCycle)
            {
                intent.Actions.CyclePylon = true;
                NextCycle = now + CycleRepeatSeconds;
            }
            var rockets = wanted >= 0 && wanted == s.SelectedPylon && wanted == s.RocketPylon;
            var seeker = wanted >= 0 && wanted == s.SelectedPylon && wanted == s.SeekerPylon;

            // Aim point: rockets and gun rounds lead the target, with the same solution as the HUD lead reticle
            // (relative to the bot's own velocity, which both keep; rockets also aim up by their drop). An instant gun
            // aims straight at the target.
            var aim = AimPoint(s, target, TargetVelocity, rockets);
            var lead = aim;
            if (now >= NextAimOffset)
            {
                NextAimOffset = now + Random.NextFloat(0.4f, 0.9f);
                AimOffset = Random.NextFloat3Direction();
            }
            var settle = Aiming ? math.saturate((float)(now - AimSince) / h.AimSettleSeconds) : 0f;
            // A turret does not move, so the aim is steadier (26 Nov: at the 300 m stand-off the full error kept the
            // nose off the 1.5 degree fire cone and the last turret stood 60 s+, so bots never got to hook).
            var error = h.AimError * (1f - 0.67f * settle) * (contact.Ground ? GroundAimErrorScale : 1f);
            aim += AimOffset * (distance * math.tan(error));

            var toAim = math.normalizesafe(aim - s.Position, s.Forward);
            var alignment = math.dot(s.Forward, toAim);
            if (alignment > h.AimConeCos)
            {
                if (!Aiming) AimSince = now;
                Aiming = true;
                order.Aim = true;
                order.AimPoint = aim;
            }
            else
            {
                Aiming = false;
                order.Face = true;
                order.FacePoint = aim;
            }

            // Fire when lined up (the true lead point, not the aim point: the error makes it miss sometimes). Each weapon
            // checks its own lead: with rockets selected the nose follows the rocket lead, and the gun only fires when
            // that also lines up with the gun lead.
            var fireCone = FireConeCos(distance, contact.Ground);
            var onTarget = math.dot(s.Forward, math.normalizesafe(lead - s.Position)) > fireCone;
            var gunSolved = GunLead(s, target, TargetVelocity, out var gunLead);
            var gunOnTarget = gunSolved && math.dot(s.Forward, math.normalizesafe(gunLead - s.Position)) > fireCone;
            if (s.GunOverheated || s.GunHeat >= h.GunHeatRelease) GunCooling = true;
            else if (s.GunHeat < h.GunHeatRelease * 0.4f) GunCooling = false;
            order.Fire = Aiming && gunOnTarget && s.HasGun && distance < s.GunRange && !GunCooling;
            order.FireSecondary = (rockets && Aiming && onTarget) || (seeker && s.Locked && s.LockTarget == Target);
        }

        /// <summary>
        /// Where to point the nose so the selected weapon meets the target (no aim error): rockets and gun rounds lead
        /// with the shared lead solution (<see cref="Ballistics"/>),
        /// rockets also aim up by their drop. Out of range, an instant gun, or no solution: the target itself.
        /// </summary>
        public static float3 AimPoint(in BotSituation s, float3 target, float3 targetVelocity, bool rockets)
        {
            if (rockets)
            {
                if (s.RocketSpeed <= 1f) return target;
                var maxTime = s.RocketLifetime > 0f ? s.RocketLifetime : float.MaxValue;
                return Ballistics.LeadPoint(s.Position, s.Velocity, target, targetVelocity, s.RocketSpeed, s.RocketGravity, maxTime,
                    out var rocketLead, out _)
                    ? rocketLead
                    : target;
            }

            GunLead(s, target, targetVelocity, out var gunLead);
            return gunLead;
        }

        /// <summary>
        /// The gun's lead point. False when gun rounds cannot reach the target in their flight time (it pulls away
        /// faster than they close, or it is too far): the point is then the target itself and the bot holds fire.
        /// An instant gun always has a solution: the target.
        /// </summary>
        public static bool GunLead(in BotSituation s, float3 target, float3 targetVelocity, out float3 point)
        {
            point = target;
            if (Ballistics.IsInstant(s.GunBulletSpeed)) return true;
            if (!Ballistics.LeadPoint(s.Position, s.Velocity, target, targetVelocity, s.GunBulletSpeed,
                    Ballistics.FlightTime(s.GunRange, s.GunBulletSpeed), out var lead, out _))
                return false;
            point = lead;
            return true;
        }

        private void Evade(in BotSituation s,in NativeArray<BotContact> contacts, in BotHandling h, ref PilotOrder order, ref BotIntent intent)
        {
            // Break across the missile's path and down towards cover; without a missile, across the line to the enemy.
            var threat = s.MissileIncoming ? s.MissileDirection : -Away(s, contacts);
            var side = math.normalizesafe(math.cross(math.up(), threat), math.right()) * StrafeSign;
            intent.Goal = s.Position + side * 250f + threat * 60f + new float3(0f, -35f, 0f);
            order.Speed = h.CruiseSpeed * 1.3f;
            order.AllowBoost = true;
            intent.Actions.Dive = s.MissileIncoming && s.MissileTimeToImpact < 1.5f;
        }

        private void Gadgets(in BotSituation s, in NativeArray<BotContact> contacts, int targetIndex, in BotHandling h, double now,
            ref BotActions actions)
        {
            if (s.FlaresReady && now >= NextFlareTry)
            {
                var use = BotUseRules.Flares(s.FlareUse);
                if (use.Trigger == BotTrigger.IncomingMissile) use.Threshold *= h.FlareTimingScale;
                if (Wants(use, s, contacts, targetIndex, h, now, 0f))
                {
                    NextFlareTry = now + 0.6;
                    actions.Countermeasure = Random.NextFloat() >= h.MistakeChance;
                }
            }

            if (s.AbilityReady && now >= NextAbilityTry)
            {
                var use = BotUseRules.Resolve(s.AbilityUse, s.AbilityKind);
                if (Wants(use, s, contacts, targetIndex, h, now, s.AbilityRadius))
                {
                    NextAbilityTry = now + 1.0;
                    actions.Ability = Random.NextFloat() >= h.MistakeChance;
                }
            }
        }

        public bool Wants(in BotUse use, in BotSituation s, in NativeArray<BotContact> contacts, int targetIndex, in BotHandling h,
            double now, float radius)
        {
            var hasTarget = targetIndex >= 0 && TargetKnown;
            var distance = hasTarget ? math.distance(TargetPosition, s.Position) : float.MaxValue;
            switch (use.Trigger)
            {
                case BotTrigger.IncomingMissile:
                    return s.MissileIncoming && s.MissileTimeToImpact < use.Threshold;
                case BotTrigger.BeingLocked:
                    return s.Locking > 0 || s.LockedBy > 0;
                case BotTrigger.LowHealth:
                    return s.Health01 < use.Threshold;
                case BotTrigger.UnderFire:
                    return now - LastDamage < use.Threshold;
                case BotTrigger.AttackRun:
                    return Mode == BotMode.Attack && Aiming && distance < use.Threshold;
                case BotTrigger.Chase:
                    return Mode == BotMode.Attack && hasTarget && distance > use.Threshold &&
                           math.dot(s.Velocity, TargetPosition - s.Position) > 0f;
                case BotTrigger.Escape:
                    return Mode is BotMode.Evade or BotMode.Retreat;
                case BotTrigger.EnemiesNear:
                {
                    var reach = use.Threshold > 0f ? use.Threshold : radius;
                    for (var i = 0; i < contacts.Length; i++)
                        if (contacts[i].Distance < reach) return true;
                    return false;
                }
                case BotTrigger.NoTarget:
                    return Mode == BotMode.Patrol && !hasTarget;
                case BotTrigger.Ram:
                    return Mode == BotMode.Attack && distance < use.Threshold &&
                           math.dot(s.Velocity - TargetVelocity, TargetPosition - s.Position) > 5f * distance;
                default:
                    return false;
            }
        }

        /// <summary>Away from the nearest known enemy (flat), or back the way it faces when none.</summary>
        private static float3 Away(in BotSituation s, in NativeArray<BotContact> contacts)
        {
            var nearest = float.MaxValue;
            var away = -s.Forward;
            for (var i = 0; i < contacts.Length; i++)
            {
                if (contacts[i].Distance >= nearest) continue;
                nearest = contacts[i].Distance;
                away = s.Position - contacts[i].Position;
            }
            return math.normalizesafe(Flat(away), math.forward());
        }

        private static bool EnemyClose(in BotSituation s, in NativeArray<BotContact> contacts, in BotHandling h)
        {
            for (var i = 0; i < contacts.Length; i++)
            {
                var c = contacts[i];
                if (c.Distance < h.HearingRange || (c.InSight && c.Distance < h.RetreatDistance)) return true;
            }
            return false;
        }

        private static int Find(in NativeArray<BotContact> contacts, Entity entity)
        {
            if (entity == Entity.Null) return -1;
            for (var i = 0; i < contacts.Length; i++)
                if (contacts[i].Entity == entity) return i;
            return -1;
        }

        private static float3 Flat(float3 v) => new(v.x, 0f, v.z);
    }

    internal static class BotHandlingExtensions
    {
        /// <summary>Gun range, or a default when the chopper has no gun.</summary>
        public static float HasGunRange(this in BotHandling handling, in BotSituation s) => s.HasGun ? s.GunRange : handling.PreferredRange;
    }
}
