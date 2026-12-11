using System;
using System.Collections.Generic;
using Chopper.Presentation.Visuals;
using Chopper.Simulation.Visuals;
using UniStorm;
using UnityEngine;

namespace Chopper.Presentation.Sky
{
    using Camera = UnityEngine.Camera;

    /// <summary>
    /// <see cref="EnvironmentDriver"/> for the UniStorm asset (sky, sun, moon, clouds, precipitation, lightning).
    /// On the first <see cref="Apply"/> it makes the UniStorm system from <see cref="systemPrefab"/>, set up before it
    /// wakes: no time flow, no weather generation, no UniStorm menu or music, the view camera as its player, and the
    /// match's hour and weather. Later changes go through <c>UniStormManager</c>. The scene's own sun is turned off
    /// (UniStorm brings its own). Setup step 10 places this in each match scene and fills the weather table (<see cref="FillDefaults"/>).
    /// Its own assembly (<c>UNISTORM_PRESENT</c>), so the asset can be removed without breaking the game.
    /// </summary>
    public sealed class UniStormEnvironmentDriver : EnvironmentDriver
    {
        [Serializable]
        public sealed class WeatherBinding
        {
            public Weather Weather;
            public WeatherType Type;
        }

        [SerializeField, Tooltip("UniStorm's URP system prefab (UniStorm Weather System/Resources/Systems/Resources).")]
        private GameObject systemPrefab;
        [SerializeField, Tooltip("UniStorm weather type per match weather. A missing one uses the first entry.")]
        private List<WeatherBinding> weathers = new();
        [SerializeField, Tooltip("Hour (0-23) for Morning, Day, Afternoon and Night.")]
        private int[] hours = { 7, 12, 17, 23 };
        [SerializeField, Range(0f, 1f), Tooltip("UniStorm's own weather sounds (rain, wind, thunder). Its music and time-of-day ambience stay off.")]
        private float weatherSoundVolume = 0.8f;

        [Header("Sky style (owner, 19 Nov 2026: sky parts in the game's style)")]
        [SerializeField, Tooltip("Moon disc texture (RGBA). Replaces UniStorm's photo moon phases. Empty = UniStorm's own.")]
        private Texture moonTexture;
        [SerializeField, Tooltip("Tint on the moon disc (UniStorm multiplies by 2, so 0.5 grey = no change).")]
        private Color moonTint = new(0.5f, 0.55f, 0.55f, 1f);
        [SerializeField, Min(0.1f), Tooltip("Moon size against UniStorm's default.")]
        private float moonScale = 10f;
        [SerializeField, Tooltip("Star tint at night (UniStorm's star light colour).")]
        private Color starTint = new(0.75f, 1f, 0.9f, 1f);

        private UniStormSystem _system;
        private LightShadows _moonShadow;
        private bool _moonShadowKnown;
        private EnvironmentRequest _pending;
        private bool _hasPending;
        private Camera _camera;

        [Header("Weather particles at speed (rain, snow, ash)")]
        [SerializeField, Range(0f, 1f), Tooltip("UniStorm spawns rain in a small box round the camera, in world space: fast " +
            "flight left it behind (owner, 6 Dec 2026). The box moves ahead along the flight path by this part of a drop's " +
            "life, so you fly into the drops. 0 (owner, 6 Dec 2026): the rain showed spawning ahead; the wider area " +
            "(Particle Area Scale) and the extra drops per metre flown keep it round you instead.")]
        private float particleLead = 0f;
        [SerializeField, Min(0f), Tooltip("Speed (m/s) above which the lead stops growing.")]
        private float particleLeadMaxSpeed = 120f;
        [SerializeField, Min(0f), Tooltip("Extra drops per metre flown, x the rate per second / this box depth (m). " +
            "Keeps the rain as dense at speed as in a hover.")]
        private float particleBoxDepth = 30f;
        [SerializeField, Range(1f, 5f), Tooltip("UniStorm's particle box is about 30 m wide and moves with the camera, so the " +
            "rain looked fixed to you (owner, 6 Dec 2026). This widens it (the rate goes up by its square, so the rain is as " +
            "dense): you fly through rain that stays in the world.")]
        private float particleAreaScale = 3f;
        [SerializeField, Min(0f), Tooltip("Streaks at speed: drop length per m/s of camera speed (stretched particles only). " +
            "0 (owner, 6 Dec 2026): streaks along the camera's motion made the rain look carried with you.")]
        private float particleSpeedStreak = 0f;
        private readonly Dictionary<ParticleSystem, float> _particleRates = new();

        [Header("Weather sounds")]
        [SerializeField, Range(0f, 1f), Tooltip("x UniStorm's weather sound volume (rain was too loud, owner 6 Dec 2026). The " +
            "sounds also take the Ambient slider, the cockpit muffle, and go quieter and duller between buildings.")]
        private float weatherSoundGain = 0.5f;
        private Chopper.Presentation.Audio.IAudioService _audio;
        private Renderer _clouds;
        private readonly List<Material> _cloudMaterials = new();
        private bool _cloudsSearched;
        private bool _domeFeatureChecked;
        private bool _domeFeature;
        private Vector3 _lastCameraPosition;
        private Vector3 _cameraVelocity;
        private bool _hasCameraPosition;

        /// <summary>UniStorm weather type asset names used for each match weather by <see cref="FillDefaults"/>.</summary>
        private static readonly (Weather Weather, string Asset)[] DefaultTypes =
        {
            (Weather.Clear, "Clear"), (Weather.Rain, "Rain"), (Weather.Sandstorm, "Dust Storm"),
            (Weather.Fog, "Foggy"), (Weather.Snow, "Snow"), (Weather.Ash, "Hazy"),
        };

        private const string PrefabResource = "UniStorm URP System";
        /// <summary>Stylised moon disc: hard tone bands, neon rim, scan lines (made by a script, 19 Nov 2026).</summary>
        private const string MoonTexturePath = "Assets/Chopper/Art/Sky/StylisedMoon.png";

        private void Reset() => FillDefaults();

        /// <summary>Editor: links UniStorm's URP prefab and a weather type per match weather (by asset name) where
        /// missing. Setup step 10 calls it. Tune the table on the component afterwards.</summary>
        public void FillDefaults()
        {
#if UNITY_EDITOR
            if (systemPrefab == null) systemPrefab = Resources.Load<GameObject>(PrefabResource);
            if (moonTexture == null) moonTexture = UnityEditor.AssetDatabase.LoadAssetAtPath<Texture>(MoonTexturePath);
            weathers ??= new List<WeatherBinding>();
            foreach (var (weather, asset) in DefaultTypes)
            {
                if (weathers.Exists(b => b != null && b.Weather == weather && b.Type != null)) continue;
                WeatherType found = null;
                foreach (var guid in UnityEditor.AssetDatabase.FindAssets($"t:{nameof(WeatherType)} {asset}"))
                {
                    var type = UnityEditor.AssetDatabase.LoadAssetAtPath<WeatherType>(UnityEditor.AssetDatabase.GUIDToAssetPath(guid));
                    if (type != null && type.name == asset) { found = type; break; }
                }
                weathers.RemoveAll(b => b == null || b.Weather == weather);
                if (found != null) weathers.Add(new WeatherBinding { Weather = weather, Type = found });
            }
            UnityEditor.EditorUtility.SetDirty(this);
#endif
        }

        public override void Apply(in EnvironmentRequest request)
        {
            if (request.Camera != null) _camera = request.Camera;
            if (_system == null)
            {
                _pending = request;
                _hasPending = true;
                TryCreate();
                return;
            }
            if (!_system.UniStormInitialized)
            {
                _pending = request;
                _hasPending = true;
                return;
            }
            var manager = UniStormManager.Instance;
            if (manager == null) return;
            manager.SetTime(Hour(request.Time), 0);
            var type = TypeFor(request.Weather);
            if (type != null) manager.ChangeWeatherInstantly(type);
            NightShadows(request.Time == Chopper.Simulation.Visuals.TimeOfDay.Night);
        }

        /// <summary>
        /// Night (owner, 26 Nov): the sun and moon cast no shadows. They are faint at night, and the cascaded shadow
        /// pass of a city is a large share of the CPU frame. Day keeps UniStorm's sun shadows.
        /// </summary>
        private void NightShadows(bool night)
        {
            if (_system.m_SunLight != null) _system.m_SunLight.shadows = night ? LightShadows.None : _system.SunShadowType;
            if (_system.m_MoonLight != null)
            {
                if (!_moonShadowKnown)
                {
                    _moonShadow = _system.m_MoonLight.shadows;
                    _moonShadowKnown = true;
                }
                _system.m_MoonLight.shadows = night ? LightShadows.None : _moonShadow;
            }
        }

        public override void UseAudio(Chopper.Presentation.Audio.IAudioService audio) => _audio = audio;

        public override void Follow(Camera camera)
        {
            if (camera == null || camera == _camera && _system != null) return;
            _camera = camera;
            if (_system == null)
            {
                if (_hasPending) TryCreate();
                return;
            }
            if (_system.UniStormInitialized && UniStormManager.Instance != null && _system.PlayerCamera != camera)
                UniStormManager.Instance.ChangeCameraSource(camera.transform, camera);
        }

        /// <summary>
        /// Keeps the weather particles round a fast camera: moves UniStorm's effects root (a child of the camera) ahead
        /// along the flight path, and emits extra particles per metre flown. The drops stay in world space, so they
        /// streak past at speed. Runs after UniStorm's Update, which puts the root back on the camera.
        /// </summary>
        private void LateUpdate()
        {
            if (_system == null || _camera == null || _system.m_EffectsTransform == null) return;
            var deltaTime = Time.deltaTime;
            var position = _camera.transform.position;
            if (_hasCameraPosition && deltaTime > 1e-4f)
            {
                var velocity = (position - _lastCameraPosition) / deltaTime;
                // A jump (respawn, viewer teleport) is not flight.
                if (velocity.sqrMagnitude > 400f * 400f) velocity = Vector3.zero;
                _cameraVelocity = Vector3.Lerp(_cameraVelocity, velocity, 1f - Mathf.Exp(-8f * deltaTime));
            }
            _lastCameraPosition = position;
            _hasCameraPosition = true;

            KeepCloudsUnderFog();
            if (_audio != null)
                foreach (var sound in _system.WeatherSoundsList)
                    if (sound != null) _audio.AddAmbience(sound, weatherSoundGain);

            var flat = Vector3.ClampMagnitude(_cameraVelocity, particleLeadMaxSpeed);
            var speed = _cameraVelocity.magnitude;
            Lead(_system.CurrentParticleSystem, flat, speed);
            Lead(_system.AdditionalCurrentParticleSystem, flat, speed);
        }

        private void KeepCloudsUnderFog()
        {
            // UniStorm makes the dome while it starts up: look until it is there.
            if (_clouds == null && (!_cloudsSearched || Time.frameCount % 60 == 0))
            {
                _cloudsSearched = true;
                var clouds = _system.GetComponentInChildren<UniStorm.Utility.UniStormClouds>(true);
                if (clouds == null) clouds = FindAnyObjectByType<UniStorm.Utility.UniStormClouds>();
                _clouds = clouds != null ? clouds.GetComponent<Renderer>() : null;
            }
            // CloudDomeFeature draws the dome before the fog passes; its own (transparent, after the fog) draw is off.
            // Without the feature in the renderer (Setup step 9 not run), the dome keeps drawing itself.
            if (!_domeFeatureChecked)
            {
                _domeFeatureChecked = true;
                _domeFeature = HasDomeFeature();
                if (!_domeFeature) Debug.LogWarning("UniStorm: no Cloud Dome feature in the renderer, so the clouds are not fogged. Run Setup step 9.");
            }
            if (_clouds != null) _clouds.forceRenderingOff = _domeFeature;
        }

        private static bool HasDomeFeature()
        {
            if (UnityEngine.Rendering.GraphicsSettings.currentRenderPipeline is not UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset asset)
                return false;
            // The renderer list is not public: the default renderer's features, through the asset's scriptable renderer.
            var renderer = asset.scriptableRenderer;
            if (renderer == null) return false;
            var property = typeof(UnityEngine.Rendering.Universal.ScriptableRenderer).GetProperty("rendererFeatures",
                System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Public);
            if (property?.GetValue(renderer) is not System.Collections.IEnumerable features) return false;
            foreach (var feature in features)
                if (feature is CloudDomeFeature { isActive: true }) return true;
            return false;
        }

        private void Lead(ParticleSystem particles, Vector3 velocity, float speed)
        {
            if (particles == null) return;
            var area = particleAreaScale * particleAreaScale;
            var emission = particles.emission;
            if (!_particleRates.TryGetValue(particles, out var written))
            {
                // Once per system: a wider box, room for the extra particles, and speed streaks.
                var shape = particles.shape;
                var scale = shape.scale;
                // The two largest sides are the ground plane (the third is the box's thin depth).
                if (scale.z <= scale.x && scale.z <= scale.y) scale = new Vector3(scale.x * particleAreaScale, scale.y * particleAreaScale, scale.z);
                else if (scale.y <= scale.x) scale = new Vector3(scale.x * particleAreaScale, scale.y, scale.z * particleAreaScale);
                else scale = new Vector3(scale.x, scale.y * particleAreaScale, scale.z * particleAreaScale);
                shape.scale = scale;
                shape.radius *= particleAreaScale;
                var main = particles.main;
                main.maxParticles = Mathf.Min(main.maxParticles * Mathf.CeilToInt(area), 40000);
                var renderer = particles.GetComponent<ParticleSystemRenderer>();
                if (renderer != null && renderer.renderMode == ParticleSystemRenderMode.Stretch)
                    renderer.cameraVelocityScale = particleSpeedStreak;
                // Some UniStorm effects (blowing mist, snow) inherit the emitter's velocity: the emitter rides on the
                // camera, so their particles flew along with the player (owner, 6 Dec 2026). Weather stays in the world.
                var inherit = particles.inheritVelocity;
                inherit.enabled = false;
                written = -1f;
            }
            // UniStorm fades the rate per second itself: scale its value by the area, once each time it writes a new one.
            var rate = emission.rateOverTimeMultiplier;
            if (!Mathf.Approximately(rate, written))
            {
                written = rate * area;
                emission.rateOverTimeMultiplier = written;
            }
            _particleRates[particles] = written;

            var lifetime = particles.main.startLifetime.constantMax;
            var root = _system.m_EffectsTransform.transform;
            // The root has the camera as parent and a world rotation of identity: offset in the camera's frame.
            root.localPosition = _camera.transform.InverseTransformVector(velocity * (lifetime * particleLead));
            emission.rateOverDistanceMultiplier = particleBoxDepth > 0f && speed > 1f
                ? written / (particleBoxDepth * particleAreaScale)
                : 0f;
        }

        private void Update()
        {
            // Conditions that came while UniStorm was still starting up.
            if (_hasPending && _system != null && _system.UniStormInitialized)
            {
                _hasPending = false;
                Apply(_pending);
            }
        }

        /// <summary>Makes the UniStorm system once a camera exists (UniStorm needs its player camera at start).</summary>
        private void TryCreate()
        {
            if (_system != null || _camera == null) return;
            if (systemPrefab == null) systemPrefab = Resources.Load<GameObject>(PrefabResource);
            if (systemPrefab == null)
            {
                Debug.LogWarning($"{name}: no UniStorm system prefab. Run Chopper → Setup, step 10.", this);
                return;
            }

            // The scene's baked sun would light the city twice; the camera clears to UniStorm's sky box.
            if (RenderSettings.sun != null) RenderSettings.sun.gameObject.SetActive(false);
            _camera.clearFlags = CameraClearFlags.Skybox;

            // Made under an inactive holder, so it does not wake before it is set up (the prefab asset is not touched).
            var holder = new GameObject("UniStorm (setting up)");
            holder.SetActive(false);
            holder.transform.SetParent(transform, false);
            var instance = Instantiate(systemPrefab, holder.transform);
            instance.name = "UniStorm";
            _system = instance.GetComponent<UniStormSystem>();
            if (_system == null)
            {
                Debug.LogError($"{name}: the prefab {systemPrefab.name} has no UniStormSystem.", this);
                Destroy(holder);
                return;
            }

            var request = _pending;
            _system.GetPlayerAtRuntime = UniStormSystem.EnableFeature.Disabled;
            _system.PlayerTransform = _camera.transform;
            _system.PlayerCamera = _camera;
            _system.UseUniStormMenu = UniStormSystem.EnableFeature.Disabled;
            _system.TimeFlow = UniStormSystem.EnableFeature.Disabled;
            _system.WeatherGeneration = UniStormSystem.EnableFeature.Disabled;
            _system.StartingHour = Hour(request.Time);
            _system.StartingMinute = 0;
            _system.MusicVolume = 0f;
            _system.AmbienceVolume = 0f;
            _system.WeatherSoundsVolume = weatherSoundVolume;
            var type = TypeFor(request.Weather);
            if (type != null)
            {
                _system.CurrentWeatherType = type;
                if (!_system.AllWeatherTypes.Contains(type)) _system.AllWeatherTypes.Add(type);
            }
            ApplySkyStyle();
            CopyCloudMaterials(instance);
            instance.SetActive(true);
            instance.transform.SetParent(transform, false);
            Destroy(holder);
            // Applied again once it says it is ready (Update), in case its start-up overwrote anything.
            _hasPending = true;
        }

        /// <summary>
        /// Before UniStorm starts: gives the clouds their own material copies. UniStorm writes the weather into these
        /// materials each frame; on the shared assets, the editor kept the last play run's values (a git change each run).
        /// </summary>
        private void CopyCloudMaterials(GameObject instance)
        {
            var copies = new Dictionary<Material, Material>();
            Material Copy(Material source)
            {
                if (source == null) return null;
                if (copies.TryGetValue(source, out var copy)) return copy;
                copy = new Material(source) { name = source.name + " (runtime)" };
                copies.Add(source, copy);
                _cloudMaterials.Add(copy);
                return copy;
            }

            foreach (var clouds in instance.GetComponentsInChildren<UniStorm.Utility.UniStormClouds>(true))
            {
                clouds.skyMaterial = Copy(clouds.skyMaterial);
                clouds.cloudsMaterial = Copy(clouds.cloudsMaterial);
                clouds.shadowsMaterial = Copy(clouds.shadowsMaterial);
            }

            // The dome draws with the same materials: point it at the copies.
            foreach (var target in instance.GetComponentsInChildren<Renderer>(true))
            {
                var materials = target.sharedMaterials;
                var changed = false;
                for (var i = 0; i < materials.Length; i++)
                {
                    if (materials[i] == null || !copies.TryGetValue(materials[i], out var copy)) continue;
                    materials[i] = copy;
                    changed = true;
                }
                if (changed) target.sharedMaterials = materials;
            }
        }

        private void OnDestroy()
        {
            foreach (var material in _cloudMaterials) Destroy(material);
            _cloudMaterials.Clear();
        }

        /// <summary>Before UniStorm starts: our moon disc, tint and size, and the star tint.</summary>
        private void ApplySkyStyle()
        {
            if (moonTexture != null)
            {
                _system.MoonPhaseList.Clear();
                _system.MoonPhaseList.Add(new UniStormSystem.MoonPhaseClass { MoonPhaseTexture = moonTexture, MoonPhaseIntensity = 1f });
                _system.MoonPhaseIndex = 0;
            }
            _system.MoonPhaseColor = moonTint;
            var keys = _system.MoonSize.keys;
            for (var i = 0; i < keys.Length; i++) keys[i].value *= moonScale;
            _system.MoonSize = new AnimationCurve(keys);
            _system.StarLightColor = Tint(_system.StarLightColor, starTint);
        }

        /// <summary>The gradient with every colour key multiplied by <paramref name="tint"/>.</summary>
        private static Gradient Tint(Gradient source, Color tint)
        {
            if (source == null) return null;
            var colours = source.colorKeys;
            for (var i = 0; i < colours.Length; i++) colours[i].color *= tint;
            var gradient = new Gradient { mode = source.mode };
            gradient.SetKeys(colours, source.alphaKeys);
            return gradient;
        }

        private int Hour(TimeOfDay time)
        {
            var index = (int)time;
            return hours != null && index < hours.Length ? Mathf.Clamp(hours[index], 0, 23) : 12;
        }

        private WeatherType TypeFor(Weather weather)
        {
            if (weathers == null || weathers.Count == 0) return null;
            foreach (var binding in weathers)
                if (binding != null && binding.Weather == weather && binding.Type != null)
                    return binding.Type;
            return weathers[0]?.Type;
        }
    }
}
