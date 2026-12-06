using Chopper.Presentation.Bridge;
using Chopper.Simulation.Visuals;
using Unity.Entities;
using UnityEngine;
using UnityEngine.Rendering;

namespace Chopper.Presentation.Visuals
{
    using Camera = UnityEngine.Camera;

    /// <summary>
    /// Client: applies the match's <see cref="MatchConditions"/> (from the server's map announcement) in match scenes.
    /// Hands them to the scene's <see cref="EnvironmentDriver"/> (sky asset), or with none applies the plain
    /// <see cref="EnvironmentSettings"/> look: sun light colour, strength and angle, ambient trilight, camera background.
    /// Always sets the global shader values <c>_ChopperCityLights</c> (0 or 1: street lamps and window glow on) and
    /// <c>_ChopperWetness</c> (0..1), for city and terrain shaders, and the city fog's conditions (<c>_CityFogEnvTint</c>,
    /// <c>_CityFogEnvColour</c>, <c>_CityFogEnvGlow</c>: time tint and glow, weather density and colour; see
    /// CityHeightFog.shader). In the editor, the settings' preview override wins.
    /// </summary>
    [WorldSystemFilter(WorldSystemFilterFlags.ClientSimulation)]
    [UpdateInGroup(typeof(PresentationSystemGroup))]
    public partial class EnvironmentSystem : PresentationSystemBase
    {
        private static readonly int CityLightsId = Shader.PropertyToID("_ChopperCityLights");
        private static readonly int WetnessId = Shader.PropertyToID("_ChopperWetness");
        private static readonly int FogTintId = Shader.PropertyToID("_CityFogEnvTint");
        private static readonly int FogColourId = Shader.PropertyToID("_CityFogEnvColour");
        private static readonly int FogGlowId = Shader.PropertyToID("_CityFogEnvGlow");

        private EnvironmentDriver _driver;
        private UnityEngine.SceneManagement.Scene _scene;
        private bool _applied;
        private TimeOfDay _time;
        private Weather _weather;
        private Camera _camera;

        protected override void OnCreate()
        {
            base.OnCreate();
            RequireForUpdate<MatchConditions>();
        }

        protected override void OnUpdate()
        {
            if (!TryGetContext(out var context) || !context.IsMatchScene) return;
            var settings = context.Config != null ? context.Config.Environment : null;
            var conditions = SystemAPI.GetSingleton<MatchConditions>();
            var time = conditions.Time;
            var weather = conditions.Weather;
            if (settings != null && settings.TryGetPreview(out var previewTime, out var previewWeather))
            {
                time = previewTime;
                weather = previewWeather;
            }

            // A new scene: find its driver and apply again.
            var scene = UnityEngine.SceneManagement.SceneManager.GetActiveScene();
            if (scene != _scene)
            {
                _scene = scene;
                _driver = Object.FindAnyObjectByType<EnvironmentDriver>();
                if (_driver != null) _driver.UseAudio(context.Audio);
                _applied = false;
                _camera = null;
            }

            var camera = context.CameraRig != null ? context.CameraRig.GetComponent<Camera>() : Camera.main;
            if (camera != _camera && camera != null)
            {
                _camera = camera;
                if (_driver != null) _driver.Follow(camera);
            }

            if (_applied && time == _time && weather == _weather) return;
            _applied = true;
            _time = time;
            _weather = weather;

            var timeLook = settings != null ? settings.Look(time) : null;
            var weatherLook = settings != null ? settings.Look(weather) : null;
            var request = new EnvironmentRequest(time, weather, timeLook, weatherLook, _camera);
            if (_driver != null) _driver.Apply(request);
            else ApplyPlainLook(request);

            Shader.SetGlobalFloat(CityLightsId, timeLook == null || timeLook.CityLights ? 1f : 0f);
            Shader.SetGlobalFloat(WetnessId, weatherLook != null ? weatherLook.Wetness : 0f);
            ApplyFog(timeLook, weatherLook);
        }

        /// <summary>The city fog's conditions: the time of day tints it and sets how much neon glow it takes, the weather
        /// scales its density and pulls its colour. y of <c>_CityFogEnvGlow</c> = 1 marks them set (the shader ignores
        /// them while it is 0, outside matches).</summary>
        private static void ApplyFog(EnvironmentSettings.TimeOfDayLook timeLook, EnvironmentSettings.WeatherLook weatherLook)
        {
            var tint = timeLook != null ? timeLook.FogTint.linear : Color.white;
            var density = weatherLook != null ? weatherLook.FogDensityScale : 1f;
            var colour = weatherLook != null ? weatherLook.FogColour : new Color(0f, 0f, 0f, 0f);
            // The weather colour is what the fog is made of (its albedo), not how bright it is: the light that reaches
            // it is the time of day's. Before 6 Dec 2026 Fog weather pulled the fog to a fixed light grey at any hour, so
            // at night it glowed white over the dark city (owner). The time's ambient sky sets the light: day about 1.
            var linear = colour.linear * FogLight(timeLook);
            Shader.SetGlobalVector(FogTintId, new Vector4(tint.r, tint.g, tint.b, density));
            Shader.SetGlobalVector(FogColourId, new Vector4(linear.r, linear.g, linear.b, Mathf.Clamp01(colour.a)));
            Shader.SetGlobalVector(FogGlowId, new Vector4(timeLook != null ? timeLook.FogGlow : 1f, 1f, 0f, 0f));
        }

        /// <summary>Light reaching the fog at this time of day, from its ambient sky (linear): day about 1, night about 0.1.</summary>
        public static float FogLight(EnvironmentSettings.TimeOfDayLook timeLook)
        {
            if (timeLook == null) return 1f;
            var sky = timeLook.AmbientSky;
            var luminance = 0.2126f * sky.r + 0.7152f * sky.g + 0.0722f * sky.b;
            return Mathf.Clamp(luminance / DaySkyLuminance, 0.03f, 1.5f);
        }

        /// <summary>Ambient sky luminance of a plain day (EnvironmentSettings' Day look, about 0.55): light 1.</summary>
        private const float DaySkyLuminance = 0.55f;

        /// <summary>No sky asset: the scene's sun and ambient light from the look (as Setup step 10 bakes them).</summary>
        private static void ApplyPlainLook(in EnvironmentRequest request)
        {
            var look = request.TimeLook;
            if (look == null) return;
            var sun = RenderSettings.sun;
            if (sun != null)
            {
                sun.color = look.SunColour;
                sun.intensity = look.SunIntensity;
                sun.transform.rotation = Quaternion.Euler(look.SunPitchYaw.x, look.SunPitchYaw.y, 0f);
            }
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = look.AmbientSky;
            RenderSettings.ambientEquatorColor = look.AmbientEquator;
            RenderSettings.ambientGroundColor = look.AmbientGround;
            if (request.Camera != null && request.Camera.clearFlags == CameraClearFlags.SolidColor)
                request.Camera.backgroundColor = look.Background;
        }
    }
}
