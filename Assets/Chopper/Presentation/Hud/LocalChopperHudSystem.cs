using Chopper.Presentation.Bridge;
using Chopper.Simulation.Combat;
using Chopper.Simulation.Flight;
using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;
using Unity.Physics;
using Unity.Transforms;

namespace Chopper.Presentation.Hud
{
    /// <summary>
    /// Writes the local player's chopper values (speed, altitude, boost, health, repair, attitude, gun aim, out of bounds) into the HUD
    /// model. Hit markers come from messages (<see cref="Feedback.CombatFeedback"/>).
    /// </summary>
    [WorldSystemFilter(WorldSystemFilterFlags.ClientSimulation)]
    // After the camera moves: screen points are worked out with this frame's camera, not last frame's (owner, 3 Dec: jitter).
    [UpdateInGroup(typeof(PresentationSystemGroup))]
    [UpdateAfter(typeof(Camera.LocalChopperCameraSystem))]
    public partial class LocalChopperHudSystem : PresentationSystemBase
    {
        /// <summary>The reticle shows where the gun points at this distance (or the gun range, if shorter).</summary>
        private const float AimDistance = 200f;

        private MeasuredVelocity _velocity;
        private bool _wasJammed;
        /// <summary>HUD glitch strength while jammed by a Blackout.</summary>
        private const float JamGlitch = 0.9f;

        protected override void OnCreate()
        {
            base.OnCreate();
            RequireForUpdate<NetworkStreamInGame>();
        }

        protected override void OnUpdate()
        {
            if (!TryGetContext(out var context)) return;
            var model = context.Hud;
            var hasBounds = SystemAPI.TryGetSingleton<ArenaBounds>(out var bounds);

            foreach (var (velocity, mass, state, config, health, localToWorld, entity) in SystemAPI
                         .Query<RefRO<PhysicsVelocity>, RefRO<PhysicsMass>, RefRO<ChopperFlightState>, RefRO<ChopperFlightConfig>,
                             RefRO<Health>, RefRO<LocalToWorld>>()
                         .WithAll<GhostOwnerIsLocal>()
                         .WithEntityAccess())
            {
                // Speed from real movement: blocked (boosting into the ground), the physics velocity grows but the chopper does not move.
                _velocity.Update(localToWorld.ValueRO.Position, SystemAPI.Time.DeltaTime);
                model.Update(
                    _velocity.Speed,
                    state.ValueRO.Altitude,
                    state.ValueRO.BoostEnergy,
                    state.ValueRO.Boosting,
                    config.ValueRO.BoostStartEnergy);
                model.UpdateHealth(health.ValueRO.Current, health.ValueRO.Max);
                var repair = SystemAPI.HasComponent<ChopperRepair>(entity) ? SystemAPI.GetComponent<ChopperRepair>(entity) : default;
                var share = health.ValueRO.Max > 0f ? health.ValueRO.Current / health.ValueRO.Max : 1f;
                var repairConfig = SystemAPI.HasComponent<RepairConfig>(entity) ? SystemAPI.GetComponent<RepairConfig>(entity) : RepairConfig.Default;
                model.UpdateRepair(repair.State, repair.LockLeft, health.ValueRO.IsDead ? 1f : share, repairConfig.InterruptCooldown);
                var abilityConfig = SystemAPI.HasComponent<AbilityConfig>(entity) ? SystemAPI.GetComponent<AbilityConfig>(entity) : default;
                var ability = SystemAPI.HasComponent<AbilityState>(entity) ? SystemAPI.GetComponent<AbilityState>(entity) : default;
                model.UpdateAbility(AbilityNames.Of(abilityConfig.Kind), ability.ActiveLeft, ability.CooldownLeft, ability.JammedLeft,
                    abilityConfig.Duration, abilityConfig.Cooldown);
                model.UpdateShield(ability.Shield, abilityConfig.Kind == AbilityKind.Aegis ? abilityConfig.Strength : 0f);
                // Blackout: the HUD glitches for as long as the jam lasts.
                if (ability.Jammed && !_wasJammed) context.HudLook.Disrupt(JamGlitch, ability.JammedLeft);
                _wasJammed = ability.Jammed;
                model.OutOfBounds = hasBounds && !bounds.Contains(localToWorld.ValueRO.Position);
                UpdateAttitude(model, localToWorld.ValueRO, velocity.ValueRO, mass.ValueRO);

                // The gun is a module: a loadout without one (range 0) has no reticle.
                var gun = SystemAPI.HasComponent<HitscanWeaponConfig>(entity) ? SystemAPI.GetComponent<HitscanWeaponConfig>(entity) : default;
                if (gun.Range > 0f)
                    UpdateAim(model, gun, localToWorld.ValueRO);
                else
                    model.UpdateAim(new UnityEngine.Vector3(0f, 0f, -1f));
                return;
            }

            _velocity.Reset();
            model.ClearChopper();
        }

        /// <summary>Bank and pitch for the horizon, heading for the compass, turn rates (chopper axes) for the frame sway.</summary>
        private static void UpdateAttitude(ChopperHudModel model, in LocalToWorld pose, in PhysicsVelocity velocity, in PhysicsMass mass)
        {
            var worldUp = math.up();
            var roll = math.degrees(math.atan2(math.dot(pose.Right, worldUp), math.dot(pose.Up, worldUp)));
            // Same conversion as the flight model: angular velocity is stored in inertia space.
            var localRate = math.degrees(math.mul(mass.InertiaOrientation, velocity.Angular));
            var forward = pose.Forward;
            var pitch = math.degrees(math.asin(math.clamp(math.dot(forward, worldUp), -1f, 1f)));
            var heading = math.degrees(math.atan2(forward.x, forward.z));
            model.UpdateAttitude(roll, yawRate: localRate.y, pitchRate: localRate.x, pitchDegrees: pitch, headingDegrees: heading);
        }

        private static void UpdateAim(ChopperHudModel model, in HitscanWeaponConfig gun, in LocalToWorld pose)
        {
            var camera = UnityEngine.Camera.main;
            if (camera == null) return;

            // Rendered pose (interpolated), so the reticle does not jitter against the chopper.
            var muzzle = math.transform(pose.Value, gun.MuzzleOffset);
            var aimPoint = muzzle + pose.Forward * math.min(AimDistance, gun.Range);
            model.UpdateAim(camera.WorldToViewportPoint(aimPoint));
        }
    }
}
