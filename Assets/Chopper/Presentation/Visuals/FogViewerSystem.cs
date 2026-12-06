#if UNITY_EDITOR // Editor only (owner, 6 Dec 2026): never in any build, development builds included.
using Chopper.Presentation.Bridge;
using Chopper.Simulation.Visuals;
using Unity.Entities;
using Unity.NetCode;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace Chopper.Presentation.Visuals
{
    /// <summary>
    /// Dev tool, editor only (not in any build), owner 6 Dec 2026: look at the fog and the weather in a match
    /// without flying. Start Training on a city map, then:
    /// F8 free camera on / off (the chopper's controls are blocked meanwhile, so it holds its place);
    /// mouse look, W A S D move, Q / E down / up, Shift x4, mouse wheel sets the speed;
    /// F9 next weather (Shift+F9 back), F7 next time of day. The whole UI hides, and in a local match your chopper is held
    /// still on the server (it cannot fall or crash).
    /// Weather and time are written to every world in this process that has <see cref="MatchConditions"/> (the client
    /// and, in a local match, the server: so hiding follows too). Online, only the client's look changes.
    /// </summary>
    [WorldSystemFilter(WorldSystemFilterFlags.ClientSimulation)]
    [UpdateInGroup(typeof(PresentationSystemGroup))]
    [UpdateBefore(typeof(EnvironmentSystem))]
    public partial class FogViewerSystem : PresentationSystemBase
    {
        private const float LookSpeed = 0.12f;
        private const float MinSpeed = 2f;
        private const float MaxSpeed = 400f;

        private bool _active;
        private float _speed = 30f;
        private float _yaw;
        private float _pitch;
        private GameObject _labelObject;
        private Label _label;
        private int _viewBefore = -1;
        private readonly System.Collections.Generic.List<VisualElement> _hidden = new();
        private PanelSettings _labelPanel;
        private readonly System.Collections.Generic.List<GameObject> _probes = new();
        /// <summary>The local chopper in this process's server world (local match), held still while the viewer is on.</summary>
        private World _heldWorld;
        private Entity _held;
        private Unity.Transforms.LocalTransform _heldPose;

        protected override void OnCreate()
        {
            base.OnCreate();
            RequireForUpdate<MatchConditions>();
        }

        protected override void OnUpdate()
        {
            var keys = Keyboard.current;
            if (keys == null || !TryGetContext(out var context)) return;
            var shift = keys.leftShiftKey.isPressed || keys.rightShiftKey.isPressed;

            if (keys.f8Key.wasPressedThisFrame) SetActive(context, !_active);
            if (keys.f9Key.wasPressedThisFrame) StepWeather(shift ? -1 : 1);
            if (keys.f7Key.wasPressedThisFrame) StepTime();
            if (!_active) return;

            // Block the chopper's controls every frame (a menu closing clears the flag).
            context.MenuOpen = true;
            UnityEngine.Cursor.lockState = CursorLockMode.Locked;
            UnityEngine.Cursor.visible = false;
            Fly(keys, shift);
            HoldChopper();
            ShowLabel(context);
        }

        private void SetActive(PresentationContext context, bool on)
        {
            _active = on;
            var camera = UnityEngine.Camera.main;
            var rig = context.CameraRig;
            if (rig != null)
            {
                if (on)
                {
                    // Out of the cockpit first (a chase view), so the cockpit model is not left round the camera.
                    _viewBefore = rig.ViewIndex;
                    var views = rig.ActiveSettings.Views;
                    for (var i = 0; i < views.Count; i++)
                        if (views[i] != null && views[i].Kind != Camera.CameraViewKind.Mounted)
                        {
                            rig.SetView(i);
                            break;
                        }
                }
                else if (_viewBefore >= 0) rig.SetView(_viewBefore);
                rig.enabled = !on;
            }
            ShowUi(!on);
            if (on) FindChopperToHold();
            else _held = Entity.Null;
            if (on && camera != null)
            {
                var angles = camera.transform.eulerAngles;
                _yaw = angles.y;
                _pitch = angles.x > 180f ? angles.x - 360f : angles.x;
            }
            if (!on)
            {
                context.MenuOpen = false;
                if (_labelObject != null) Object.Destroy(_labelObject);
                if (_labelPanel != null) Object.Destroy(_labelPanel);
                _labelObject = null;
                _labelPanel = null;
                _label = null;
            }
            Debug.Log(on ? "[FogViewer] free camera on (F8 off, F9 weather, F7 time)." : "[FogViewer] free camera off.");
        }

        /// <summary>
        /// Hides the whole screen UI while the viewer is on. The screens are PanelRenderers (Unity 6.6), which give no
        /// root element; so for each screen-space PanelSettings they use, a small probe UIDocument joins that panel and
        /// hides the panel's visual tree (every screen on it). The screens' own code does not touch that tree, so nothing
        /// switches itself back on. The viewer label has its own panel. All shown again after.
        /// </summary>
        private void ShowUi(bool show)
        {
            if (show)
            {
                foreach (var element in _hidden)
                    if (element != null) element.style.display = StyleKeyword.Null;
                _hidden.Clear();
                foreach (var probe in _probes)
                    if (probe != null) Object.Destroy(probe);
                _probes.Clear();
                return;
            }
            var panels = new System.Collections.Generic.HashSet<PanelSettings>();
            foreach (var renderer in Object.FindObjectsByType<PanelRenderer>(FindObjectsInactive.Exclude))
                if (renderer != null && renderer.panelSettings != null && renderer.panelSettings.renderMode == PanelRenderMode.ScreenSpaceOverlay)
                    panels.Add(renderer.panelSettings);
            foreach (var settings in panels)
            {
                var probe = new GameObject("Fog Viewer UI Probe");
                var document = probe.AddComponent<UIDocument>();
                document.panelSettings = settings;
                _probes.Add(probe);
                var tree = document.rootVisualElement?.panel?.visualTree;
                if (tree == null || _hidden.Contains(tree)) continue;
                tree.style.display = DisplayStyle.None;
                _hidden.Add(tree);
            }
        }

        /// <summary>
        /// Local match only (a server world in this process): finds the local player's chopper on the server by its ghost
        /// id, so <see cref="HoldChopper"/> can keep it still. Its controls are blocked, so without this it falls.
        /// </summary>
        private void FindChopperToHold()
        {
            _held = Entity.Null;
            var client = World;
            using var local = client.EntityManager.CreateEntityQuery(typeof(FogCover), typeof(Unity.NetCode.GhostOwnerIsLocal),
                typeof(Unity.NetCode.GhostInstance));
            // GhostOwnerIsLocal is enableable: no GetSingletonEntity on this query.
            using var mine = local.ToEntityArray(Unity.Collections.Allocator.Temp);
            if (mine.Length == 0) return;
            var ghostId = client.EntityManager.GetComponentData<Unity.NetCode.GhostInstance>(mine[0]).ghostId;
            foreach (var world in World.All)
            {
                if (world == null || !world.IsCreated || !world.IsServer()) continue;
                var manager = world.EntityManager;
                using var choppers = manager.CreateEntityQuery(typeof(FogCover), typeof(Unity.NetCode.GhostInstance),
                    typeof(Unity.Transforms.LocalTransform));
                using var entities = choppers.ToEntityArray(Unity.Collections.Allocator.Temp);
                foreach (var entity in entities)
                {
                    if (manager.GetComponentData<Unity.NetCode.GhostInstance>(entity).ghostId != ghostId) continue;
                    _heldWorld = world;
                    _held = entity;
                    _heldPose = manager.GetComponentData<Unity.Transforms.LocalTransform>(entity);
                    return;
                }
            }
        }

        private void HoldChopper()
        {
            if (_held == Entity.Null && UnityEngine.Time.frameCount % 30 == 0) FindChopperToHold(); // spawned later
            if (_held == Entity.Null || _heldWorld == null || !_heldWorld.IsCreated) return;
            var manager = _heldWorld.EntityManager;
            if (!manager.Exists(_held)) { _held = Entity.Null; return; }
            manager.CompleteAllTrackedJobs();
            manager.SetComponentData(_held, _heldPose);
            if (manager.HasComponent<Unity.Physics.PhysicsVelocity>(_held))
                manager.SetComponentData(_held, new Unity.Physics.PhysicsVelocity());
        }

        private void Fly(Keyboard keys, bool shift)
        {
            var camera = UnityEngine.Camera.main;
            if (camera == null) return;
            var mouse = Mouse.current;
            if (mouse != null)
            {
                var delta = mouse.delta.ReadValue();
                _yaw += delta.x * LookSpeed;
                _pitch = Mathf.Clamp(_pitch - delta.y * LookSpeed, -89f, 89f);
                var scroll = mouse.scroll.ReadValue().y;
                if (scroll != 0f) _speed = Mathf.Clamp(_speed * (scroll > 0f ? 1.25f : 0.8f), MinSpeed, MaxSpeed);
            }
            var rotation = Quaternion.Euler(_pitch, _yaw, 0f);
            var move = Vector3.zero;
            if (keys.wKey.isPressed) move += Vector3.forward;
            if (keys.sKey.isPressed) move += Vector3.back;
            if (keys.dKey.isPressed) move += Vector3.right;
            if (keys.aKey.isPressed) move += Vector3.left;
            var step = rotation * move;
            if (keys.eKey.isPressed) step += Vector3.up;
            if (keys.qKey.isPressed) step += Vector3.down;
            var speed = _speed * (shift ? 4f : 1f);
            var transform = camera.transform;
            transform.SetPositionAndRotation(transform.position + step * (speed * UnityEngine.Time.unscaledDeltaTime), rotation);
        }

        /// <summary>Writes the weather (or time) to every local world with match conditions: client look and server rules.</summary>
        private static void SetConditions(System.Func<MatchConditions, MatchConditions> change)
        {
            foreach (var world in World.All)
            {
                if (world == null || !world.IsCreated) continue;
                var manager = world.EntityManager;
                using var query = manager.CreateEntityQuery(typeof(MatchConditions));
                if (query.CalculateEntityCount() != 1) continue;
                var entity = query.GetSingletonEntity();
                manager.SetComponentData(entity, change(manager.GetComponentData<MatchConditions>(entity)));
            }
        }

        private void StepWeather(int direction)
        {
            var count = System.Enum.GetValues(typeof(Weather)).Length;
            var current = SystemAPI.GetSingleton<MatchConditions>().Weather;
            var next = (Weather)(((int)current + direction + count) % count);
            SetConditions(c => { c.Weather = next; return c; });
            Debug.Log($"[FogViewer] weather {next}.");
        }

        private void StepTime()
        {
            var count = System.Enum.GetValues(typeof(TimeOfDay)).Length;
            var next = (TimeOfDay)(((int)SystemAPI.GetSingleton<MatchConditions>().Time + 1) % count);
            SetConditions(c => { c.Time = next; return c; });
            Debug.Log($"[FogViewer] time {next}.");
        }

        private void ShowLabel(PresentationContext context)
        {
            if (_label == null)
            {
                var settings = context.Config != null ? context.Config.PanelSettings : null;
                if (settings == null) return;
                _labelObject = new GameObject("Fog Viewer Label");
                var document = _labelObject.AddComponent<UIDocument>();
                // Its own panel: the shared one is hidden while the viewer is on.
                _labelPanel = Object.Instantiate(settings);
                document.panelSettings = _labelPanel;
                document.sortingOrder = 1000;
                _label = new Label();
                _label.style.position = Position.Absolute;
                _label.style.left = 24;
                _label.style.bottom = 24;
                _label.style.fontSize = 18;
                _label.style.color = new Color(0.6f, 1f, 0.7f);
                _label.style.backgroundColor = new Color(0f, 0f, 0f, 0.6f);
                _label.style.paddingLeft = 8;
                _label.style.paddingRight = 8;
                _label.style.paddingTop = 4;
                _label.style.paddingBottom = 4;
                document.rootVisualElement.Add(_label);
            }
            var conditions = SystemAPI.GetSingleton<MatchConditions>();
            _label.text = $"FOG VIEWER   weather {conditions.Weather} (F9)   time {conditions.Time} (F7)   speed {_speed:0} m/s (wheel)   F8 exit";
        }

        protected override void OnDestroy()
        {
            if (_active) ShowUi(true);
            if (_labelObject != null) Object.Destroy(_labelObject);
            if (_labelPanel != null) Object.Destroy(_labelPanel);
            base.OnDestroy();
        }
    }
}
#endif
