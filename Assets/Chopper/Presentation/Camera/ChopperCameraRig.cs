using System;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Chopper.Presentation.Camera
{
    /// <summary>What the camera follows this frame: the local chopper's rendered pose and its motion.</summary>
    public struct CameraTarget
    {
        public Vector3 Position;
        public Quaternion Rotation;
        /// <summary>World velocity, m/s.</summary>
        public Vector3 Velocity;
        public bool Boosting;
        /// <summary>The chassis has a cockpit: mounted views sit at <see cref="Eye"/> (chopper space).</summary>
        public bool HasEye;
        public Vector3 Eye;
        /// <summary>Zoom of the optics module (<see cref="ZoomState.Current"/>). 0 or 1 = none.</summary>
        public float Magnification;
    }

    /// <summary>
    /// The chopper camera. <see cref="LocalChopperCameraSystem"/> calls <see cref="Follow"/> once per frame with the chopper's
    /// rendered pose, so the camera never lags a frame behind it.
    /// <list type="bullet">
    /// <item>Views come from <see cref="CameraSettings"/> (on the game config): chase (smoothed heading, roll on a delay,
    /// speed pull-back) and mounted (cockpit: rigid to the chopper). C / gamepad Y cycles them for the session; the start view is the saved default (cockpit). Alt / R3 looks around on a mounted view.</item>
    /// <item>Switching blends position, rotation, field of view and near clip over the blend time.</item>
    /// <item>Each view can add noise (handheld / engine wobble); hits add shake (<see cref="AddShake"/>).</item>
    /// <item>Weight: the camera lags with acceleration (the chopper pulls away when it speeds up, closes in when it brakes,
    /// swings out in turns).</item>
    /// <item>Boost: a spring drives wider FOV and pull-back with a punch, a shake kick and an engine rumble; post effects
    /// and speed lines come from <see cref="SpeedEffects"/>.</item>
    /// <item>A respawn or teleport snaps the camera instead of swinging across the map.</item>
    /// </list>
    /// </summary>
    [RequireComponent(typeof(UnityEngine.Camera))]
    public sealed class ChopperCameraRig : MonoBehaviour
    {
        /// <summary>The view used at start (a view name). C / gamepad Y only switches for the current session.</summary>
        private const string DefaultViewKey = "Chopper.Camera.DefaultView";
        private const string DefaultViewName = "Cockpit";
        /// <summary>Head look: degrees per mouse pixel (at sensitivity 1) and per second at full right stick.</summary>
        private const float HeadMouseDegreesPerPixel = 0.15f;
        private const float HeadStickDegreesPerSecond = 140f;
        private const float HeadMaxYaw = 130f;
        private const float HeadMinPitch = -50f;
        private const float HeadMaxPitch = 65f;
        /// <summary>How fast the head snaps back to the front when the look key is released (1/s).</summary>
        private const float HeadReturnSharpness = 14f;
        /// <summary>A jump larger than this in one frame (metres) is a respawn or teleport: snap, do not smooth.</summary>
        private const float TeleportDistance = 60f;
        /// <summary>Seconds the boost must be off before a new boost counts as a new kick.</summary>
        private const float MinBoostGap = 0.3f;

        [SerializeField, Tooltip("Optional override. Empty = the game config's camera settings (given by the presentation bridge).")]
        private CameraSettings settings;
        [SerializeField] private bool lockCursor = true;

        private struct Pose
        {
            public Vector3 Position;
            public Quaternion Rotation;
            public float FieldOfView;
            public float NearClip;
        }

        /// <summary>Smoothing state of one chase view.</summary>
        private struct ViewState
        {
            public bool Valid;
            public Vector3 Forward;
            public Vector3 Up;
        }

        private UnityEngine.Camera _camera;
        private CameraSettings _fallback;
        private SpeedEffects _effects;
        private VisionEffects _vision;
        private Vector3 _lastVelocity;
        private bool _hasLastVelocity;
        private Vector3 _acceleration;
        private Vector3 _lag;
        private float _boost;
        private float _boostVelocity;
        private bool _wasBoosting;
        private float _boostEndTime = float.NegativeInfinity;
        private ViewState[] _states = Array.Empty<ViewState>();
        private int _view;
        private int _previousView = -1;
        private float _blend = 1f;
        private bool _hasLastTarget;
        private Vector3 _lastTargetPosition;
        private float _smoothedSpeed;
        private float _trauma;
        /// <summary>A menu is open (<see cref="SetCursorFree"/>): no view switching.</summary>
        private bool _menuOpen;
        /// <summary>
        /// Open requests to free the cursor (lobby, options, results can overlap): the cursor locks again only when the
        /// last one closes. Owner, 5 Dec: closing Options in the lobby locked the mouse.
        /// </summary>
        private int _freeRequests;
        private float _headYaw;
        private float _headPitch;
        /// <summary>The chassis's cockpit eye this frame (chopper space), if it has one.</summary>
        private Vector3? _eye;
        /// <summary>Alt / R3 held on a mounted view: flight turn input must be neutral (see <c>InputSettingsSystem</c>).</summary>
        public bool HeadLookActive { get; private set; }

        /// <summary>True while Alt / R3 is held on a chase view: the camera sits ahead of the chopper and looks back.</summary>
        public bool LookBackActive { get; private set; }

        private CameraSettings Settings
        {
            get
            {
                if (settings != null) return settings;
                // No asset yet (old scene): the defaults in code.
                if (_fallback == null) _fallback = ScriptableObject.CreateInstance<CameraSettings>();
                return _fallback;
            }
        }

        /// <summary>The settings in use (own override, the game config's, or code defaults).</summary>
        public CameraSettings ActiveSettings => Settings;
        /// <summary>A boost started this frame (set by <see cref="Follow"/>).</summary>
        public bool BoostKicked { get; private set; }
        public int ViewIndex => _view;
        public string ViewName => ViewAt(_view)?.Name ?? "";
        public bool IsMounted => ViewAt(_view)?.Kind == CameraViewKind.Mounted;
        /// <summary>
        /// The camera is in a cockpit: your own hull and module art are not drawn, the cockpit model is. During a blend the
        /// swap waits until the camera is nearly inside (going in) or just outside (going out), so the hull does not
        /// vanish in plain view.
        /// </summary>
        public bool HidesOwnChopper
        {
            get
            {
                if (_watch != WatchKind.None) return _watch == WatchKind.Inside;
                var hides = Hides(_view);
                if (_previousView < 0 || _blend >= 1f || hides == Hides(_previousView)) return hides;
                return Mathf.SmoothStep(0f, 1f, _blend) >= (hides ? HideSwapIn : HideSwapOut) ? hides : !hides;
            }
        }

        /// <summary>Blend points (0..1, camera travel) where the own hull hides going into a cockpit and shows going out.</summary>
        private const float HideSwapIn = 0.9f;
        private const float HideSwapOut = 0.1f;

        /// <summary>Something other than your own views drives the camera: a spectator, or the nuke's blast.</summary>
        private enum WatchKind : byte
        {
            None,
            Outside,
            Inside,
        }

        private WatchKind _watch;

        private bool Hides(int index)
        {
            var view = ViewAt(index);
            return view != null && view.Kind == CameraViewKind.Mounted && !view.ShowOwnChopper;
        }

        /// <summary>Called by the presentation context with the game config's settings, unless this rig has its own.</summary>
        public void UseSettings(CameraSettings value)
        {
            if (settings == null && value != null) settings = value;
            _view = FindDefaultView();
            _states = new ViewState[Settings.Views.Count];
            if (_camera == null) return;
            // The effects read their shader from the settings: make them again for new settings.
            _effects?.Dispose();
            _effects = new SpeedEffects(transform, _camera, Settings);
            _vision?.Dispose();
            _vision = new VisionEffects(transform, Settings);
        }

        /// <summary>Switches view with a blend (saved).</summary>
        public void SetView(int index)
        {
            var count = Settings.Views.Count;
            if (count == 0) return;
            index = (index % count + count) % count;
            if (index == _view) return;

            _previousView = _view;
            _view = index;
            _blend = Settings.BlendTime > 0f ? 0f : 1f;
            EnsureStates();
            // The new view starts from the chopper's current heading, not from where it was last used.
            _states[_view].Valid = false;
        }

        /// <summary>The saved default view (set in the options). Cockpit when nothing is saved.</summary>
        public string DefaultView
        {
            get => PlayerPrefs.GetString(DefaultViewKey, DefaultViewName);
            set => PlayerPrefs.SetString(DefaultViewKey, value ?? DefaultViewName);
        }

        private int FindDefaultView()
        {
            var views = Settings.Views;
            var wanted = DefaultView;
            for (var i = 0; i < views.Count; i++)
                if (views[i] != null && views[i].Name == wanted) return i;
            return 0;
        }

        /// <summary>Head look while Alt / R3 is held on a mounted view; snaps back to the front on release.</summary>
        private void UpdateHeadLook(float deltaTime)
        {
            var keyboard = Keyboard.current;
            var gamepad = Gamepad.current;
            var altHeld = keyboard != null && (keyboard.leftAltKey.isPressed || keyboard.rightAltKey.isPressed);
            var stickHeld = gamepad != null && gamepad.rightStickButton.isPressed;
            HeadLookActive = IsMounted && !_menuOpen && (altHeld || stickHeld);
            // Chase views (owner, 26 Nov): the same button looks backwards (the flight input stays live).
            LookBackActive = !IsMounted && !_menuOpen && (altHeld || stickHeld);

            if (HeadLookActive)
            {
                var sensitivity = 1f;
                if (altHeld && Mouse.current != null)
                {
                    var delta = Mouse.current.delta.ReadValue();
                    _headYaw += delta.x * HeadMouseDegreesPerPixel * sensitivity;
                    _headPitch -= delta.y * HeadMouseDegreesPerPixel * sensitivity;
                }
                if (stickHeld)
                {
                    var stick = gamepad.rightStick.ReadValue();
                    _headYaw += stick.x * HeadStickDegreesPerSecond * deltaTime;
                    _headPitch -= stick.y * HeadStickDegreesPerSecond * deltaTime;
                }
                _headYaw = Mathf.Clamp(_headYaw, -HeadMaxYaw, HeadMaxYaw);
                _headPitch = Mathf.Clamp(_headPitch, HeadMinPitch, HeadMaxPitch);
            }
            else
            {
                var k = 1f - Mathf.Exp(-HeadReturnSharpness * deltaTime);
                _headYaw = Mathf.Lerp(_headYaw, 0f, k);
                _headPitch = Mathf.Lerp(_headPitch, 0f, k);
            }
        }

        public void NextView() => SetView(_view + 1);

        /// <summary>
        /// The special view of the optics (night, thermal, ...), once per frame from <see cref="VisionSystem"/>.
        /// </summary>
        /// <param name="mode">None = the normal picture.</param>
        /// <param name="blend">0..1: how much of the view is on (it fades).</param>
        /// <param name="glows">Marks with no model this frame.</param>
        /// <param name="shapes">Mesh parts of the marked targets this frame (they turn blue).</param>
        public void ShowVision(Chopper.Simulation.Combat.VisionMode mode, float blend,
            System.Collections.Generic.IReadOnlyList<VisionGlow> glows, System.Collections.Generic.IReadOnlyList<VisionShape> shapes) =>
            _vision?.Apply(Settings, Settings.VisionLookFor(mode), blend, glows, shapes);

        /// <summary>Adds camera shake. 0..1; trauma is capped at 1 and the shake grows with its square.</summary>
        public void AddShake(float trauma) => _trauma = Mathf.Clamp01(_trauma + trauma);

        /// <summary>
        /// Own gun recoil (owner 27 Nov: the squared trauma shake hid small gun kicks). Linear, not squared: a nose-up
        /// jolt plus a fast jitter, gone in about a quarter second. Shares the view's shake share.
        /// </summary>
        public void AddGunKick(float kick) => _gunKick = Mathf.Min(1f, _gunKick + kick);

        private float _gunKick;
        /// <summary>Degrees at full gun kick; recovery rate (kick halves about every 0.7 / rate seconds).</summary>
        public const float GunKickDegrees = 10f, GunKickRecovery = 5f;

        /// <summary>The kick after <paramref name="deltaTime"/>: an exponential fade, so a jolt reads for about 0.4 s.</summary>
        public static float FadeGunKick(float kick, float deltaTime) => kick * Mathf.Exp(-GunKickRecovery * deltaTime);

        /// <summary>
        /// The kick the camera shows: eases toward the kick (owner 27 Nov: a snap per shot read too sudden), so each shot
        /// rises over about 0.05 s and the fade stays smooth.
        /// </summary>
        public static float EaseGunKick(float shown, float kick, float deltaTime) =>
            Mathf.Lerp(shown, kick, 1f - Mathf.Exp(-GunKickEase * deltaTime));

        public const float GunKickEase = 30f;
        private float _gunKickShown;

        /// <summary>The recoil rotation for a kick level (shared with the weapon review scene).</summary>
        public static Quaternion GunKickRotation(float kick, float time)
        {
            if (kick <= 0f) return Quaternion.identity;
            var degrees = kick * GunKickDegrees;
            var t = time * 14f;
            return Quaternion.Euler(-degrees * (0.6f + 0.4f * Mathf.PerlinNoise(t, 0.2f)),
                degrees * 0.3f * (Mathf.PerlinNoise(0.5f, t) * 2f - 1f),
                degrees * 0.2f * (Mathf.PerlinNoise(t, 0.9f) * 2f - 1f));
        }

        public void Follow(in CameraTarget target, float deltaTime)
        {
            var settingsAsset = Settings;
            if (settingsAsset.Views.Count == 0 || _camera == null) return;
            EnsureStates();
            UpdateHeadLook(deltaTime);
            _eye = target.HasEye ? target.Eye : null;
            EndKillCam();
            _watch = WatchKind.None;
            var targetPosition = target.Position;
            var targetRotation = target.Rotation;
            UpdateSpeed(target, deltaTime, settingsAsset);
            UpdateLag(target.Velocity, deltaTime, settingsAsset);
            UpdateBoost(target.Boosting, deltaTime, settingsAsset);

            var speed01 = Mathf.Clamp01(_smoothedSpeed / settingsAsset.FullEffectSpeed);
            var pose = Evaluate(_view, targetPosition, targetRotation, deltaTime, speed01);

            if (_previousView >= 0 && _previousView < _states.Length && _blend < 1f)
            {
                _blend = Mathf.Min(1f, _blend + deltaTime / Mathf.Max(settingsAsset.BlendTime, 1e-4f));
                var from = Evaluate(_previousView, targetPosition, targetRotation, deltaTime, speed01);
                var t = Mathf.SmoothStep(0f, 1f, _blend);
                pose = new Pose
                {
                    Position = Vector3.Lerp(from.Position, pose.Position, t),
                    Rotation = Quaternion.Slerp(from.Rotation, pose.Rotation, t),
                    FieldOfView = Mathf.Lerp(from.FieldOfView, pose.FieldOfView, t),
                    // The smaller near plane while blending, so neither view cuts the model.
                    NearClip = Mathf.Min(from.NearClip, pose.NearClip),
                };
            }
            else
            {
                _previousView = -1;
            }

            var blendT = _previousView >= 0 ? Mathf.SmoothStep(0f, 1f, _blend) : 1f;
            var feel = CameraView.Mix(ViewAt(_previousView), ViewAt(_view), blendT);
            var rumble = Rumble(settingsAsset, feel.Rumble, out var jolt);
            _camera.fieldOfView = Chopper.Simulation.Combat.ZoomMath.FieldOfView(pose.FieldOfView, target.Magnification);
            _camera.nearClipPlane = pose.NearClip;
            transform.SetPositionAndRotation(pose.Position + pose.Rotation * jolt,
                pose.Rotation * rumble * Shake(deltaTime, settingsAsset, feel.Shake));
            // Zoomed: the speed lines and boost effects step back by the magnification, so the sight stays clear.
            _effects?.Apply(settingsAsset, _smoothedSpeed, speed01, _boost, BoostKicked, deltaTime,
                feel.Effects / Mathf.Max(target.Magnification, 1f));
        }

        private const float KillCamDistance = 26f;
        private const float KillCamHeight = 9f;
        private const float KillCamFieldOfView = 60f;
        /// <summary>How fast the kill cam's aim point follows the wreck (1/s): low, so the spin's circling is smoothed out.</summary>
        private const float KillCamFollow = 3f;
        private float _killCamYaw;
        private bool _killCamActive;
        private Vector3 _killCamTarget;

        /// <summary>
        /// Kill cam (Docs/ChopperDeathDesign.md): while you have no chopper, chase your falling wreck from behind and
        /// above. The heading is fixed at death (the view's heading then), not taken from the wreck's spin or wobble,
        /// and the aim point is smoothed: a spinning wreck's origin circles round its centre, and aiming at it made the
        /// view wobble (owner, 19 Nov). Call each frame with the wreck's position (after it exploded: the blast point,
        /// so the view holds there).
        /// </summary>
        public void FollowWreck(Vector3 position, Vector3 velocity, float deltaTime)
        {
            if (_camera == null) return;
            _watch = WatchKind.None;
            if (!_killCamActive)
            {
                // Start from the current view's heading, so the cut is not a jump.
                var forward = transform.forward;
                _killCamYaw = Mathf.Atan2(forward.x, forward.z) * Mathf.Rad2Deg;
                _killCamTarget = position;
                _killCamActive = true;
            }
            _killCamTarget = Vector3.Lerp(_killCamTarget, position, 1f - Mathf.Exp(-KillCamFollow * deltaTime));
            position = _killCamTarget;
            var back = Quaternion.Euler(0f, _killCamYaw, 0f) * Vector3.back;
            var desired = position + back * KillCamDistance + Vector3.up * KillCamHeight;
            var place = 1f - Mathf.Exp(-4f * deltaTime);
            var aim = 1f - Mathf.Exp(-8f * deltaTime);
            var at = Vector3.Lerp(transform.position, desired, place);
            var look = Quaternion.LookRotation((position - at).normalized + Vector3.up * 1e-4f, Vector3.up);
            var rotation = Quaternion.Slerp(transform.rotation, look, aim);
            _camera.fieldOfView = Mathf.Lerp(_camera.fieldOfView, KillCamFieldOfView, place);
            transform.SetPositionAndRotation(at, rotation * Shake(deltaTime, Settings, 1f));
        }

        private const float WatchFieldOfView = 50f;

        /// <summary>A spectator's view (<see cref="ObserverCameraSystem"/>): from <paramref name="eye"/> to
        /// <paramref name="target"/>. <paramref name="cut"/> jumps there, else the view glides.</summary>
        /// <param name="shake">How much of <see cref="AddShake"/> shows.</param>
        public void Watch(Vector3 target, Vector3 eye, bool cut, float deltaTime, float shake = 0f)
        {
            if (_camera == null) return;
            BeginWatch(WatchKind.Outside);
            var at = cut ? eye : Vector3.Lerp(transform.position, eye, 1f - Mathf.Exp(-6f * deltaTime));
            var look = Quaternion.LookRotation((target - at).normalized + Vector3.up * 1e-4f, Vector3.up);
            var rotation = cut ? look : Quaternion.Slerp(transform.rotation, look, 1f - Mathf.Exp(-12f * deltaTime));
            _camera.fieldOfView = WatchFieldOfView;
            transform.SetPositionAndRotation(at, rotation * Shake(deltaTime, Settings, shake));
        }

        /// <summary>A spectator's own camera: it goes exactly where it is told.</summary>
        public void WatchFrom(Vector3 eye, Quaternion rotation)
        {
            if (_camera == null) return;
            BeginWatch(WatchKind.Outside);
            _camera.fieldOfView = WatchFieldOfView;
            transform.SetPositionAndRotation(eye, rotation);
        }

        /// <summary>A spectator in a pilot's seat, with the lens of the cockpit view. False when there is no such view.</summary>
        public bool WatchCockpit(in CameraTarget target, Quaternion head)
        {
            var view = FirstView(CameraViewKind.Mounted);
            if (_camera == null || view == null) return false;
            BeginWatch(WatchKind.Inside);
            var pose = EvaluateMounted(view, target.Position, target.Rotation, head, target.HasEye && !view.FixedEye ? target.Eye : null);
            _camera.fieldOfView = view.FieldOfView;
            _camera.nearClipPlane = view.NearClip;
            transform.SetPositionAndRotation(pose.Position, pose.Rotation);
            return true;
        }

        private void BeginWatch(WatchKind kind)
        {
            EndKillCam();
            _watch = kind;
            // From outside: not the cockpit's near plane, which makes far surfaces flicker.
            var chase = kind == WatchKind.Outside ? FirstView(CameraViewKind.Chase) : null;
            if (chase != null) _camera.nearClipPlane = chase.NearClip;
        }

        private CameraView FirstView(CameraViewKind kind)
        {
            foreach (var view in Settings.Views)
                if (view != null && view.Kind == kind) return view;
            return null;
        }

        /// <summary>The chase cam takes over again (a new chopper).</summary>
        private void EndKillCam() => _killCamActive = false;

        /// <summary>
        /// Inertia lag: the camera falls behind the chopper's acceleration and catches up on a slow curve. Acceleration
        /// comes from the physics velocity (steps once per tick), so it is smoothed before use.
        /// </summary>
        private void UpdateLag(Vector3 velocity, float deltaTime, CameraSettings settingsAsset)
        {
            if (deltaTime <= 0f) return;
            if (!_hasLastVelocity)
            {
                _lastVelocity = velocity;
                _hasLastVelocity = true;
            }
            var acceleration = (velocity - _lastVelocity) / deltaTime;
            _lastVelocity = velocity;
            _acceleration = Vector3.Lerp(_acceleration, acceleration, 1f - Mathf.Exp(-10f * deltaTime));

            var target = Vector3.ClampMagnitude(-_acceleration * settingsAsset.AccelerationLag, settingsAsset.MaxLag);
            _lag = Vector3.Lerp(_lag, target, 1f - Mathf.Exp(-settingsAsset.LagSharpness * deltaTime));
        }

        /// <summary>Boost look on a spring: it overshoots on the kick (the punch) and settles while the boost lasts.</summary>
        private void UpdateBoost(bool boosting, float deltaTime, CameraSettings settingsAsset)
        {
            // A kick only after the boost was off for a moment: a prediction correction can flip Boosting off and on
            // for one frame, which must not flash, shake and glitch the screen again.
            BoostKicked = boosting && !_wasBoosting && Time.time - _boostEndTime > MinBoostGap;
            if (!boosting && _wasBoosting) _boostEndTime = Time.time;
            _wasBoosting = boosting;
            if (BoostKicked) AddShake(settingsAsset.BoostKickShake);

            var dt = Mathf.Min(deltaTime, 0.05f);
            var omega = 2f * Mathf.PI * Mathf.Max(settingsAsset.BoostSpringFrequency, 0.1f) / 2f;
            var target = boosting ? 1f : 0f;
            _boostVelocity += (omega * omega * (target - _boost) - 2f * settingsAsset.BoostSpringDamping * omega * _boostVelocity) * dt;
            _boost += _boostVelocity * dt;
        }

        /// <summary>Engine rumble while boosting: fast small shake and a jolt of the camera (the chopper seems to shudder).</summary>
        /// <param name="share">The view's rumble share (<see cref="CameraView.Rumble"/>).</param>
        private Quaternion Rumble(CameraSettings settingsAsset, float share, out Vector3 jolt)
        {
            var amount = Mathf.Clamp01(_boost) * share;
            jolt = Vector3.zero;
            if (amount <= 0.001f) return Quaternion.identity;

            var t = Time.time * settingsAsset.BoostRumbleFrequency;
            var degrees = settingsAsset.BoostRumbleDegrees * amount;
            var offset = settingsAsset.BoostRumbleOffset * amount;
            jolt = new Vector3(
                offset * (Mathf.PerlinNoise(t, 5.1f) * 2f - 1f),
                offset * (Mathf.PerlinNoise(6.3f, t) * 2f - 1f),
                0f);
            return Quaternion.Euler(
                degrees * (Mathf.PerlinNoise(t, 3.7f) * 2f - 1f),
                degrees * (Mathf.PerlinNoise(4.2f, t) * 2f - 1f),
                degrees * 0.6f * (Mathf.PerlinNoise(t + 9.1f, 1.3f) * 2f - 1f));
        }

        private Pose Evaluate(int index, Vector3 targetPosition, Quaternion targetRotation, float deltaTime, float speed01)
        {
            var view = ViewAt(index);
            var pose = view.Kind == CameraViewKind.Mounted
                ? EvaluateMounted(view, targetPosition, targetRotation, Quaternion.Euler(_headPitch, _headYaw, 0f),
                    view.FixedEye ? null : _eye)
                : EvaluateChase(view, ref _states[index], targetPosition, targetRotation, deltaTime, speed01,
                    Settings.BoostPullBack * Mathf.Max(_boost, 0f), LookBackActive);
            pose.FieldOfView = Mathf.Lerp(view.FieldOfView, view.MaxFieldOfView, speed01) + view.BoostFieldOfView * _boost;
            pose.NearClip = view.NearClip;
            pose.Position += _lag * view.Inertia;
            pose.Rotation *= Noise(view, index);
            return pose;
        }

        /// <summary>Behind the chopper. Only orientation is smoothed: smoothing position against a moving target jitters.</summary>
        private static Pose EvaluateChase(CameraView view, ref ViewState state, Vector3 targetPosition, Quaternion targetRotation,
            float deltaTime, float speed01, float boostPullBack, bool lookBack = false)
        {
            var forward = targetRotation * Vector3.forward;
            // Near-vertical noses have no stable heading; keep the last one.
            if (state.Valid && Mathf.Abs(Vector3.Dot(forward, Vector3.up)) > 0.98f)
                forward = state.Forward;
            var rolledUp = Vector3.Slerp(Vector3.up, targetRotation * Vector3.up, view.RollFollow);

            if (!state.Valid)
            {
                state.Valid = true;
                state.Forward = forward;
                state.Up = rolledUp;
            }
            else if (deltaTime > 0f)
            {
                state.Forward = Vector3.Slerp(state.Forward, forward, 1f - Mathf.Exp(-view.HeadingSharpness * deltaTime)).normalized;
                // Roll follows on its own, slower curve: the horizon tilts with the chopper a moment later.
                state.Up = Vector3.Slerp(state.Up, rolledUp, 1f - Mathf.Exp(-view.RollSharpness * deltaTime)).normalized;
            }

            // Looking back: the same view turned round, so the camera is ahead and sees what follows the chopper.
            var heading = lookBack ? -state.Forward : state.Forward;
            var frame = Quaternion.LookRotation(heading, state.Up);
            var position = targetPosition + frame * (view.Offset * (1f + view.PullBack * speed01 + boostPullBack));
            var lookPoint = targetPosition + heading * view.LookAhead;
            return new Pose { Position = position, Rotation = Quaternion.LookRotation(lookPoint - position, state.Up) };
        }

        /// <summary>
        /// Rigid to the chopper: the horizon tilts and turns with it, as from the pilot's seat. The eye is the chassis's
        /// cockpit eye when it has one, else the view's offset; the look direction is the view's either way.
        /// </summary>
        private static Pose EvaluateMounted(CameraView view, Vector3 targetPosition, Quaternion targetRotation, Quaternion head,
            Vector3? eye) => new()
        {
            Position = targetPosition + targetRotation * (eye ?? view.Offset),
            Rotation = targetRotation * head * Quaternion.LookRotation(view.LookPoint - view.Offset, Vector3.up),
        };

        private static Quaternion Noise(CameraView view, int index)
        {
            if (view.NoiseAmplitude <= 0f) return Quaternion.identity;
            var t = Time.time * view.NoiseFrequency;
            var seed = index * 7.31f;
            return Quaternion.Euler(
                view.NoiseAmplitude * (Mathf.PerlinNoise(t, 0.4f + seed) * 2f - 1f),
                view.NoiseAmplitude * (Mathf.PerlinNoise(0.9f + seed, t) * 2f - 1f),
                view.NoiseAmplitude * 0.5f * (Mathf.PerlinNoise(t + seed, 2.3f) * 2f - 1f));
        }

        private void UpdateSpeed(in CameraTarget target, float deltaTime, CameraSettings settingsAsset)
        {
            var targetPosition = target.Position;
            if (_hasLastTarget && Vector3.Distance(targetPosition, _lastTargetPosition) > TeleportDistance)
            {
                // Respawn or teleport: start every view fresh.
                for (var i = 0; i < _states.Length; i++) _states[i].Valid = false;
                _smoothedSpeed = 0f;
                _blend = 1f;
                _hasLastTarget = false;
                _hasLastVelocity = false;
                _lag = Vector3.zero;
                _acceleration = Vector3.zero;
            }

            if (deltaTime > 0f)
                _smoothedSpeed = Mathf.Lerp(_smoothedSpeed, target.Velocity.magnitude, 1f - Mathf.Exp(-settingsAsset.SpeedSmoothing * deltaTime));
            _lastTargetPosition = targetPosition;
            _hasLastTarget = true;
        }

        /// <param name="share">The view's shake share (<see cref="CameraView.Shake"/>).</param>
        private Quaternion Shake(float deltaTime, CameraSettings settingsAsset, float share)
        {
            _gunKick = FadeGunKick(_gunKick, deltaTime);
            _gunKickShown = EaseGunKick(_gunKickShown, _gunKick, deltaTime);
            var kick = Quaternion.Slerp(Quaternion.identity, GunKickRotation(_gunKickShown, Time.time), share);
            if (_trauma <= 0f) return kick;
            _trauma = Mathf.Max(0f, _trauma - settingsAsset.ShakeRecovery * deltaTime);

            var amount = _trauma * _trauma * settingsAsset.MaxShakeDegrees * share;
            var t = Time.time * settingsAsset.ShakeFrequency;
            return kick * Quaternion.Euler(
                amount * (Mathf.PerlinNoise(t, 0.1f) * 2f - 1f),
                amount * (Mathf.PerlinNoise(0.3f, t) * 2f - 1f),
                amount * 0.5f * (Mathf.PerlinNoise(t, 0.7f) * 2f - 1f));
        }

        private CameraView ViewAt(int index)
        {
            var views = Settings.Views;
            return index >= 0 && index < views.Count ? views[index] : null;
        }

        /// <summary>Keeps one state per view, also after the views list was edited in play mode.</summary>
        private void EnsureStates()
        {
            if (_states.Length == Settings.Views.Count) return;
            Array.Resize(ref _states, Settings.Views.Count);
            _view = Mathf.Clamp(_view, 0, Mathf.Max(0, _states.Length - 1));
            if (_previousView >= _states.Length) _previousView = -1;
        }

        private void Update()
        {
            var keyboard = Keyboard.current != null && Keyboard.current.cKey.wasPressedThisFrame;
            var gamepad = Gamepad.current != null && Gamepad.current.buttonNorth.wasPressedThisFrame;
            if ((keyboard || gamepad) && !_menuOpen && _watch == WatchKind.None) NextView();
        }

        private void Awake()
        {
            _camera = GetComponent<UnityEngine.Camera>();
            UseSettings(settings);
        }

        private void OnDestroy()
        {
            _effects?.Dispose();
            _effects = null;
            _vision?.Dispose();
            _vision = null;
            if (_fallback != null) Destroy(_fallback);
        }

        private void OnEnable()
        {
            if (!lockCursor || _menuOpen) return;
            Cursor.lockState = CursorLockMode.Locked;
            Cursor.visible = false;
        }

        /// <summary>Free: cursor visible and unlocked (a menu is open). Not free: back to this rig's setting.</summary>
        public void SetCursorFree(bool free)
        {
            _freeRequests = Mathf.Max(0, _freeRequests + (free ? 1 : -1));
            _menuOpen = _freeRequests > 0;
            free = _menuOpen;
            var locked = !free && lockCursor && isActiveAndEnabled;
            Cursor.lockState = locked ? CursorLockMode.Locked : CursorLockMode.None;
            Cursor.visible = !locked;
        }

        private void OnDisable()
        {
            Cursor.lockState = CursorLockMode.None;
            Cursor.visible = true;
        }
    }
}
