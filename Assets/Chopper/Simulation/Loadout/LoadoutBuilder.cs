using System;
using System.Collections.Generic;
using Chopper.Simulation.Combat;
using Chopper.Simulation.Definitions;
using Chopper.Simulation.Flight;
using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;
using UnityEngine;

namespace Chopper.Simulation.Loadout
{
    /// <summary>All chopper components a loadout gives, before they are written to an entity.</summary>
    public sealed class BuiltLoadout
    {
        public LoadoutCode Code;
        public LoadoutResult Validation;
        /// <summary>The chassis role (Scout, Gunship, ...): bots fly to it (a scout roams, <see cref="Bots.BotObjective"/>).</summary>
        public ChassisClass Class;
        public ChopperFlightConfig Flight;
        public float Health;
        public CrashDamageConfig Crash;
        public RepairConfig Repair;
        /// <summary>The pilot's combat rules (<see cref="PilotTraits.None"/> without a pilot).</summary>
        public PilotTraits Traits = PilotTraits.None;
        /// <summary>The pilot's active ability (kind None without a pilot).</summary>
        public AbilityConfig Ability;
        /// <summary>How seekers see the chopper (pilot: heat and lock resistance).</summary>
        public Targetable Target = new() { Class = TargetClass.Air, BaseHeat = 1f, LockTimeScale = 1f };
        /// <summary>FireInterval 0 = no gun.</summary>
        public HitscanWeaponConfig Gun;
        /// <summary>The automatic turret. Gun.FireInterval 0 = no turret.</summary>
        public ChopperTurret Turret;
        public readonly List<PylonWeapon> Pylons = new();
        /// <summary>Cooldown 0 = no flares.</summary>
        public CountermeasureConfig Countermeasure;
        /// <summary>No steps = no optics module.</summary>
        public OpticsConfig Optics;
        /// <summary>Capture the Nuke: hook time, reach and carry speed (the winch makes them better).</summary>
        public Match.NukeHookConfig NukeHook = Match.NukeHookConfig.Base;
    }

    /// <summary>
    /// Turns a chassis + modules into chopper components. One code path for the prefab baker (default loadout) and
    /// for runtime (each player's loadout, <see cref="LoadoutApplySystem"/>), so both always agree. Stats come from
    /// <see cref="LoadoutRules.Compute"/>; weapon launch points come from the chassis sockets. The pilot
    /// (<see cref="PilotModifiers"/>, optional) scales the result last.
    /// </summary>
    public static class LoadoutBuilder
    {
        private const float FallbackHealth = 100f;

        /// <param name="modulesBySlot">One module (or null) per chassis slot, in slot order.</param>
        /// <param name="resolveMissilePrefab">Missile ghost prefab → entity (baker: GetEntity; runtime: the shared prefab).</param>
        public static BuiltLoadout Build(ChassisDefinition chassis, IReadOnlyList<ModuleDefinition> modulesBySlot,
            IReadOnlyList<ChassisSocket> sockets, Func<GameObject, Entity> resolveMissilePrefab, PilotDefinition pilot = null)
        {
            var built = new BuiltLoadout();
            var stats = Stats(chassis, modulesBySlot, built);
            var flight = chassis != null ? chassis.Flight : new FlightTuning();
            var crash = chassis != null ? chassis.Crash : new CrashTuning();

            built.Flight = new ChopperFlightConfig
            {
                GravityScale = flight.GravityScale,
                CollectiveUp = flight.CollectiveUp * stats.LiftMultiplier,
                CollectiveDown = flight.CollectiveDown,
                TiltCompensation = flight.TiltCompensation,
                MaxCompensatedTilt = math.cos(math.radians(flight.MaxCompensatedTiltDegrees)),
                TiltThrust = flight.TiltThrust,
                PitchThrust = flight.PitchThrust,
                MaxBank = math.radians(flight.BankAngleDegrees),
                BankResponse = flight.BankResponse,
                MaxTurnRate = math.radians(new float3(flight.MaxPitchRate, flight.MaxYawRate, flight.MaxRollRate)) * stats.TurnRateMultiplier,
                TurnResponse = flight.TurnResponse,
                QuadraticDrag = FlightEstimate.QuadraticDrag(flight, stats),
                LinearDrag = FlightEstimate.LinearDrag(flight, stats),
                Weathervane = flight.Weathervane,
                AutoLevel = flight.AutoLevel,
                CollectiveResponse = flight.CollectiveResponse,
                CollectiveLevel = flight.CollectiveLevel,
                DiveLiftCut = flight.DiveLiftCut,
                DiveResponse = flight.DiveResponse,
                BoostAcceleration = FlightEstimate.BoostPower(flight, stats),
                BoostKick = flight.BoostKick * stats.BoostPowerMultiplier,
                BoostDragScale = flight.BoostDragScale,
                BoostDuration = flight.BoostDuration,
                BoostRechargeTime = flight.BoostRechargeTime * stats.BoostRechargeMultiplier,
                BoostRechargeDelay = flight.BoostRechargeDelay,
                BoostStartEnergy = flight.BoostStartEnergy,
            };
            built.Health = stats.Health;
            built.NukeHook = Match.NukeHookConfig.From(stats.HookTimeMultiplier, stats.HookRangeMultiplier, stats.CarrySpeedMultiplier);
            built.Crash = crash.ToConfig();
            built.Repair = chassis != null ? chassis.Repair.ToConfig() : RepairConfig.Default;

            BuildWeapons(chassis, modulesBySlot, sockets, resolveMissilePrefab, built);
            if (pilot != null) ApplyPilot(pilot, built);
            return built;
        }

        /// <summary>
        /// The pilot's passive (plan section 5b): hull, flight, repair and weapon numbers on the built configs, combat
        /// rules on <see cref="BuiltLoadout.Traits"/>, heat and lock resistance on <see cref="BuiltLoadout.Target"/>.
        /// </summary>
        public static void ApplyPilot(PilotDefinition pilot, BuiltLoadout built)
        {
            var m = pilot.Modifiers;
            built.Code.PilotId = pilot.Id;
            built.Health *= Positive(m.HealthMultiplier);

            var flight = built.Flight;
            flight.MaxTurnRate *= Positive(m.TurnRateMultiplier);
            flight.CollectiveUp *= Positive(m.LiftMultiplier);
            flight.BoostRechargeTime *= Positive(m.BoostRechargeMultiplier);
            built.Flight = flight;

            built.Repair.Seconds *= Positive(m.RepairTimeMultiplier);
            built.Repair.InterruptCooldown *= Positive(m.RepairLockMultiplier);

            built.Gun.Damage *= Positive(m.GunDamageMultiplier);
            built.Turret.Gun.Damage *= Positive(m.GunDamageMultiplier);
            for (var i = 0; i < built.Pylons.Count; i++)
            {
                var pylon = built.Pylons[i];
                pylon.LockTime *= Positive(m.LockTimeMultiplier);
                if (pylon.MagazineSize > 0)
                    pylon.MagazineSize = (byte)math.clamp((int)math.round(pylon.MagazineSize * Positive(m.MagazineMultiplier)), 1, 255);
                built.Pylons[i] = pylon;
            }

            built.Traits = m.ToTraits();
            built.Ability = pilot.Ability.ToConfig();
            built.Target = new Targetable
            {
                Class = TargetClass.Air,
                BaseHeat = Positive(m.HeatMultiplier),
                LockTimeScale = Positive(m.EnemyLockTimeMultiplier),
            };
        }

        /// <summary>A multiplier of 0 or below (unset) counts as 1.</summary>
        private static float Positive(float multiplier) => multiplier > 0f ? multiplier : 1f;

        private static LoadoutStats Stats(ChassisDefinition chassis, IReadOnlyList<ModuleDefinition> modules, BuiltLoadout built)
        {
            if (chassis == null)
            {
                built.Validation = new LoadoutResult(LoadoutError.UnknownChassis);
                return new LoadoutStats(FallbackHealth, 0f, 0f, 1f, 1f, 1f);
            }

            built.Class = chassis.Class;
            var ids = new ushort[chassis.Slots.Count];
            for (var i = 0; i < ids.Length && i < modules.Count; i++)
                ids[i] = modules[i] != null ? modules[i].Id : LoadoutSelection.EmptySlot;

            var catalog = new ListCatalog(chassis, modules);
            var selection = new LoadoutSelection(chassis.Id, ids);
            built.Code = LoadoutCode.From(selection);
            built.Validation = LoadoutRules.Validate(selection, catalog, catalog);
            catalog.TryGetChassis(chassis.Id, out var spec);
            return LoadoutRules.Compute(spec, selection, catalog);
        }

        /// <summary>
        /// The nose module's hitscan weapon is the gun. Every pylon module with a rocket or missile becomes a pylon
        /// weapon (cycled in play). The countermeasure slot's flares give the countermeasure.
        /// </summary>
        private static void BuildWeapons(ChassisDefinition chassis, IReadOnlyList<ModuleDefinition> modules,
            IReadOnlyList<ChassisSocket> sockets, Func<GameObject, Entity> resolveMissilePrefab, BuiltLoadout built)
        {
            var pylonIndex = 0;
            var gunFound = false;
            var flaresFound = false;
            OpticsDefinition optics = null;
            var gunMaxZoom = ZoomMath.NoGunMaxZoom;
            for (var slot = 0; slot < modules.Count; slot++)
            {
                var module = modules[slot];
                if (module == null) continue;
                var slotType = chassis != null && slot < chassis.Slots.Count ? chassis.Slots[slot] : module.Slot;

                if (!gunFound && module.Weapon is HitscanWeaponDefinition gun)
                {
                    gunFound = true;
                    gunMaxZoom = gun.MaxZoom;
                    built.Gun = new HitscanWeaponConfig
                    {
                        FireInterval = gun.FireInterval,
                        Damage = gun.DamagePerShot,
                        Range = gun.Range,
                        FalloffStart = gun.FalloffStart,
                        FalloffFloor = gun.FalloffFloor,
                        MuzzleOffset = Muzzle(sockets, SlotType.Nose, 0, module.Muzzle, gun.MuzzleOffset, mirror: false),
                        HeatPerShot = gun.HeatPerShot,
                        CoolRate = gun.CoolRate,
                        BulletSpeed = gun.BulletSpeed,
                        SpinUpRate = gun.SpinUpRate,
                        SpinDownRate = gun.SpinDownRate,
                        Name = ShortName(module),
                        ModuleId = module.Id,
                    };
                }

                if (built.Turret.Gun.FireInterval <= 0f && module.Weapon is TurretWeaponDefinition turret)
                    built.Turret = new ChopperTurret
                    {
                        Gun = new HitscanWeaponConfig
                        {
                            FireInterval = turret.FireInterval,
                            Damage = turret.DamagePerShot,
                            Range = turret.Range,
                            FalloffStart = turret.FalloffStart,
                            FalloffFloor = turret.FalloffFloor,
                            // The ball's centre: the barrel turns about it.
                            MuzzleOffset = Muzzle(sockets, SlotType.Turret, 0, turret.Pivot, turret.MuzzleOffset, mirror: false),
                            BulletSpeed = turret.BulletSpeed,
                            Name = ShortName(module),
                            ModuleId = module.Id,
                        },
                        BarrelLength = turret.BarrelLength,
                        TurnRate = math.radians(turret.TurnRate),
                        FireCone = math.radians(turret.FireCone),
                        Spread = math.radians(turret.Spread),
                        MaxUp = math.radians(turret.MaxUp),
                    };

                if (!flaresFound && module.Ability is CountermeasureDefinition flares)
                {
                    flaresFound = true;
                    built.Countermeasure = new CountermeasureConfig
                    {
                        Cooldown = flares.Cooldown,
                        DecoyDuration = flares.DecoyDuration,
                        MagazineSize = flares.MagazineSize,
                        ReloadSeconds = flares.ReloadSeconds,
                        SmokeRadius = flares.SmokeRadius,
                        Bot = flares.Bot,
                    };
                }

                if (optics == null && module.Ability is OpticsDefinition sight) optics = sight;

                if (slotType != SlotType.Pylon) continue;
                // Without a socket, odd pylons mirror the definition's launch point to the other side.
                var mirror = pylonIndex % 2 == 1;
                if (module.Weapon is RocketWeaponDefinition rocket)
                    built.Pylons.Add(RocketPylon(module, rocket, Muzzle(sockets, SlotType.Pylon, pylonIndex, module.Muzzle, rocket.MuzzleOffset, mirror)));
                else if (module.Weapon is GuidedMissileDefinition missile)
                    built.Pylons.Add(MissilePylon(module, missile, Muzzle(sockets, SlotType.Pylon, pylonIndex, module.Muzzle, missile.MuzzleOffset, mirror),
                        resolveMissilePrefab));
                else if (module.Weapon is RepairDroneDefinition drone)
                    built.Pylons.Add(DronePylon(module, drone, Muzzle(sockets, SlotType.Pylon, pylonIndex, module.Muzzle, drone.MuzzleOffset, mirror)));
                pylonIndex++;
            }

            // After the loop: the gun limits the zoom, whatever the slot order.
            if (optics != null)
                built.Optics = new OpticsConfig
                {
                    Steps = ZoomMath.Steps(optics.Levels(), gunMaxZoom),
                    Vision = optics.Vision,
                    VisionRange = optics.VisionRange,
                };
        }

        /// <summary>Launch point: the module's barrel tip on the matching socket if the chassis has one, else the
        /// definition's offset.</summary>
        private static float3 Muzzle(IReadOnlyList<ChassisSocket> sockets, SlotType slot, int index, Vector3 tip, Vector3 fallback, bool mirror)
        {
            if (sockets != null)
                foreach (var socket in sockets)
                    if (socket.Slot == slot && socket.Index == index)
                        return socket.LocalPosition + math.mul(socket.LocalRotation, (float3)tip * (socket.Scale > 0f ? socket.Scale : 1f));

            float3 offset = fallback;
            if (mirror) offset.x = -offset.x;
            return offset;
        }

        private static PylonWeapon RocketPylon(ModuleDefinition module, RocketWeaponDefinition rocket, float3 muzzle) => new()
        {
            Behaviour = PylonBehaviour.Rocket,
            ModuleId = module.Id,
            Name = ShortName(module),
            FireInterval = rocket.FireInterval,
            Speed = rocket.Speed,
            Lifetime = rocket.Lifetime,
            DirectDamage = rocket.DirectDamage,
            SplashDamage = rocket.SplashDamage,
            SplashRadius = rocket.SplashRadius,
            MuzzleOffset = muzzle,
            MagazineSize = rocket.MagazineSize,
            ReloadSeconds = rocket.ReloadSeconds,
            Gravity = rocket.Gravity,
            Drag = rocket.Drag,
            ProximityFuse = rocket.ProximityFuse,
            Targets = rocket.FuseTargets,
            SalvoCount = rocket.SalvoCount,
            SalvoInterval = rocket.SalvoInterval,
            SalvoConeCos = rocket.SalvoConeCos,
        };

        private static PylonWeapon DronePylon(ModuleDefinition module, RepairDroneDefinition drone, float3 muzzle) => new()
        {
            Behaviour = PylonBehaviour.Drone,
            ModuleId = module.Id,
            Name = ShortName(module),
            // Fire interval: a repeat press cannot launch twice; the magazine is the real limit.
            FireInterval = 0.5f,
            Speed = drone.Speed,
            Lifetime = drone.HealSeconds,
            MuzzleOffset = muzzle,
            MagazineSize = drone.MagazineSize,
            ReloadSeconds = drone.ReloadSeconds,
            HealShare = drone.HealShare,
            HealSeconds = drone.HealSeconds,
        };

        private static PylonWeapon MissilePylon(ModuleDefinition module, GuidedMissileDefinition missile, float3 muzzle,
            Func<GameObject, Entity> resolveMissilePrefab) => new()
        {
            Behaviour = PylonBehaviour.Guided,
            ModuleId = module.Id,
            Name = ShortName(module),
            FireInterval = missile.FireInterval,
            Speed = missile.Speed,
            Lifetime = missile.Lifetime,
            DirectDamage = missile.DirectDamage,
            SplashDamage = missile.SplashDamage,
            SplashRadius = missile.SplashRadius,
            MuzzleOffset = muzzle,
            MagazineSize = missile.MagazineSize,
            ReloadSeconds = missile.ReloadSeconds,
            Seeker = missile.Seeker,
            Targets = missile.Targets,
            LockConeCos = missile.LockConeCos,
            LockRange = missile.LockRange,
            LockTime = missile.LockTime,
            LockGrace = missile.LockGrace,
            RequiresLock = missile.RequiresLock,
            TurnRate = missile.TurnRateRadians,
            NavigationGain = missile.NavigationGain,
            ProximityFuse = missile.ProximityFuse,
            ArmTime = missile.ArmTime,
            Arc = missile.Arc,
            Cluster = missile.Cluster,
            SalvoCount = missile.SalvoCount,
            SalvoInterval = missile.SalvoInterval,
            SalvoConeCos = missile.SalvoConeCos,
            FlareResistance = missile.FlareResistance,
            MissilePrefab = missile.MissilePrefab != null && resolveMissilePrefab != null ? resolveMissilePrefab(missile.MissilePrefab) : Entity.Null,
        };

        /// <summary>HUD name: the module name, upper case, cut to fit.</summary>
        private static FixedString32Bytes ShortName(ModuleDefinition module)
        {
            var name = string.IsNullOrEmpty(module.DisplayName) ? module.name : module.DisplayName;
            name = name.ToUpperInvariant();
            return name.Length > 28 ? name.Substring(0, 28) : name;
        }

        /// <summary>A catalog of just the given assets, for <see cref="LoadoutRules"/>. Everything counts as unlocked.</summary>
        private sealed class ListCatalog : ILoadoutCatalog, IPlayerUnlocks
        {
            private readonly ChassisSpec _chassis;
            private readonly Dictionary<ushort, ModuleSpec> _modules = new();

            public ListCatalog(ChassisDefinition chassis, IEnumerable<ModuleDefinition> modules)
            {
                _chassis = chassis.ToSpec();
                foreach (var module in modules)
                    if (module != null) _modules[module.Id] = module.ToSpec();
            }

            public bool TryGetChassis(ushort id, out ChassisSpec chassis)
            {
                chassis = _chassis;
                return id == _chassis.Id;
            }

            public bool TryGetModule(ushort id, out ModuleSpec module) => _modules.TryGetValue(id, out module);
            public int Level => int.MaxValue;
            public bool Owns(ushort moduleId) => true;
        }
    }
}
