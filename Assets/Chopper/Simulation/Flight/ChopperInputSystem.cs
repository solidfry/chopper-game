using Chopper.Simulation.Input;
using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Chopper.Simulation.Flight
{
    /// <summary>
    /// Reads the Flight action map into the local player's <see cref="ChopperInput"/> each frame.
    /// Keyboard/gamepad axes request a fraction of the max turn rate. The mouse works like aiming: moving it
    /// faster turns faster (degrees per pixel), so it is precise for small corrections and fast for big flicks.
    /// Options come from <see cref="PlayerInputSettings"/>: mouse X steers roll (Battlefield, default) or yaw (aim style),
    /// sensitivity, invert pitch. While a menu is open the input is neutral.
    /// </summary>
    [UpdateInGroup(typeof(GhostInputSystemGroup))]
    [WorldSystemFilter(WorldSystemFilterFlags.ClientSimulation)]
    public partial class ChopperInputSystem : SystemBase
    {
        /// <summary>Mouse turn speed at sensitivity 1. Mouse forward = nose down (flight style); invert flips it.</summary>
        private const float MouseDegreesPerPixel = 0.12f;
        // Mouse deltas arrive per frame and are noisy; average them over a few frames.
        private const float MouseSmoothing = 30f;

        private const double CycleRepeatSeconds = 0.2;

        private PlayerControls _controls;
        private double _nextCycleTime;
        private float2 _mouseRate;
        private int _keysVersion;

        protected override void OnCreate()
        {
            _controls = new PlayerControls();
            ControlOverrides.Load(_controls);
            _controls.Flight.Enable();
            RequireForUpdate<NetworkStreamInGame>();
        }

        protected override void OnDestroy()
        {
            if (_controls == null) return;
            _controls.Flight.Disable();
            // Worlds can shut down after play has ended (domain unload, a cut-short play start): then the editor is in
            // edit mode and Object.Destroy (PlayerControls.Dispose) is not allowed.
            if (UnityEngine.Application.isPlaying) _controls.Dispose();
            else UnityEngine.Object.DestroyImmediate(_controls.asset);
            _controls = null;
        }

        protected override void OnUpdate()
        {
            // Dev: the scripted pilot flies the local chopper (Session.ScriptedPilotSystem).
            if (SystemAPI.HasSingleton<Session.ScriptedPilotOverride>()) return;

            var settings = SystemAPI.TryGetSingleton<PlayerInputSettings>(out var saved) ? saved : PlayerInputSettings.Default;
            if (settings.KeysVersion != _keysVersion)
            {
                _keysVersion = settings.KeysVersion;
                ControlOverrides.Load(_controls);
            }
            if (settings.Blocked)
            {
                _mouseRate = float2.zero;
                foreach (var input in SystemAPI.Query<RefRW<ChopperInput>>().WithAll<GhostOwnerIsLocal>())
                    input.ValueRW = default;
                return;
            }

            var flight = _controls.Flight;
            var thrust = math.clamp(flight.Thrust.ReadValue<float>(), -1f, 1f);
            // Zoomed: slower turns for fine aim (0 = not set = 1).
            var axisScale = settings.ZoomAxisScale > 0f ? settings.ZoomAxisScale : 1f;
            var mouseScale = settings.ZoomMouseScale > 0f ? settings.ZoomMouseScale : 1f;
            var yaw = math.clamp(flight.Yaw.ReadValue<float>(), -1f, 1f) * axisScale;
            // Head look (Alt / R3) uses the mouse and the right stick for the camera: those axes are neutral meanwhile.
            var headLook = settings.HeadLook;
            var pitch = headLook ? 0f : math.clamp(flight.Pitch.ReadValue<float>(), -1f, 1f) * axisScale;
            var roll = headLook ? 0f : math.clamp(flight.Roll.ReadValue<float>(), -1f, 1f) * axisScale;
            var boost = flight.Dash.IsPressed();
            var dive = flight.Dive.IsPressed();
            var fire = flight.Fire1.IsPressed();
            var fireSecondary = flight.Fire2.IsPressed();
            var countermeasure = flight.Fire3.WasPressedThisFrame();
            var cyclePylon = CyclePylonPressed(flight.CyclePylon);
            // Keys 1-5 pick pylon weapon 1-5 (owner, 25 Nov).
            byte selectPylon = flight.Weapon1.IsPressed() ? (byte)1
                : flight.Weapon2.IsPressed() ? (byte)2
                : flight.Weapon3.IsPressed() ? (byte)3
                : flight.Weapon4.IsPressed() ? (byte)4
                : flight.Weapon5.IsPressed() ? (byte)5
                : (byte)0;
            var repair = flight.Repair.IsPressed();
            var ability = flight.Ability.WasPressedThisFrame();
            var lights = flight.Lights.WasPressedThisFrame();

            // Mouse delta (pixels this frame) -> turn rate in degrees per second, smoothed.
            var dt = math.max(SystemAPI.Time.DeltaTime, 1e-4f);
            var mouseDelta = headLook ? float2.zero : (float2)flight.MouseLook.ReadValue<Vector2>();
            var targetRate = mouseDelta * (MouseDegreesPerPixel * math.max(settings.MouseSensitivity, 0.05f) * mouseScale) / dt;
            _mouseRate = math.lerp(_mouseRate, targetRate, 1f - math.exp(-MouseSmoothing * dt));

            foreach (var (input, config) in SystemAPI.Query<RefRW<ChopperInput>, RefRO<ChopperFlightConfig>>().WithAll<GhostOwnerIsLocal>())
            {
                var maxRateDegrees = math.degrees(config.ValueRO.MaxTurnRate);
                var mousePitch = (settings.InvertPitch ? -1f : 1f) * _mouseRate.y / maxRateDegrees.x;
                // Battlefield: mouse X rolls. Aim style: mouse X turns the nose and the flight model banks into the turn.
                var aimStyle = settings.MouseSteer == MouseSteer.Yaw;
                var mouseYaw = aimStyle ? _mouseRate.x / maxRateDegrees.y : 0f;
                var mouseRoll = aimStyle ? 0f : _mouseRate.x / maxRateDegrees.z;

                input.ValueRW = new ChopperInput
                {
                    Thrust = thrust,
                    Yaw = math.clamp(yaw + mouseYaw, -1f, 1f),
                    Pitch = math.clamp(pitch + mousePitch, -1f, 1f),
                    Roll = math.clamp(roll + mouseRoll, -1f, 1f),
                    Boost = boost,
                    Dive = dive,
                    Fire = fire,
                    FireSecondary = fireSecondary,
                    Repair = repair,
                    SelectPylon = selectPylon,
                };
                if (countermeasure)
                    input.ValueRW.Countermeasure.Set();
                if (cyclePylon)
                    input.ValueRW.CyclePylon.Set();
                if (ability)
                    input.ValueRW.Ability.Set();
                if (lights)
                    input.ValueRW.Lights.Set();
            }
        }

        /// <summary>
        /// Mouse wheel (either way), X or gamepad D-pad right (<c>Flight/CyclePylon</c>). One wheel notch can press the
        /// action on a few frames in a row, so repeats are ignored for a moment.
        /// </summary>
        private bool CyclePylonPressed(InputAction action)
        {
            var now = World.Time.ElapsedTime;
            if (now < _nextCycleTime) return false;

            if (!action.WasPressedThisFrame()) return false;
            _nextCycleTime = now + CycleRepeatSeconds;
            return true;
        }
    }
}
