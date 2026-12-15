using System.Collections.Generic;
using UnityEngine;

namespace Chopper.Presentation.Visuals
{
    /// <summary>What the cockpit light reacts to, read from the HUD model each frame.</summary>
    public struct CockpitLightState
    {
        public float Health;
        public bool HealthLow;
        public bool Locking;
        /// <summary>An enemy has a lock, or a missile is inbound.</summary>
        public bool Locked;
        /// <summary>0 = missile far, 1 = missile here.</summary>
        public float Urgency;
        public bool Jammed;
        /// <summary>Options, "reduce flicker / effects": steady light, colour changes only.</summary>
        public bool Steady;
    }

    /// <summary>The light level and the part of the warning colour, from the state over time. No Unity objects.</summary>
    public sealed class CockpitLightMood
    {
        private const float Fade = 8f;
        private readonly CockpitLightSettings _settings;
        private float _health = -1f;
        private float _hit;
        private float _phase;
        private float _time;

        public CockpitLightMood(CockpitLightSettings settings) => _settings = settings;

        /// <summary>Multiplies every lamp.</summary>
        public float Level { get; private set; } = 1f;
        /// <summary>0 = the maker's colours, 1 = the warning colour.</summary>
        public float Warning { get; private set; }

        public void Tick(float deltaTime, in CockpitLightState state)
        {
            _time += deltaTime;
            // A fall in health is a hit; a rise (repair, a new chopper) is not.
            if (_health >= 0f && state.Health < _health - 0.004f) _hit = _settings.HitSeconds;
            _health = state.Health;
            _hit = Mathf.Max(0f, _hit - deltaTime);

            var target = state.Locked ? _settings.Locked : state.Locking ? _settings.Locking : 0f;
            Warning = Mathf.MoveTowards(Warning, target, Fade * deltaTime);

            Level = 1f;
            if (state.Steady) return;
            if (state.Locked)
            {
                _phase = Mathf.Repeat(_phase + deltaTime * _settings.PulseRate * (1f + Mathf.Clamp01(state.Urgency)), 1f);
                // Fast on, slow off: a beacon, not a sine wave.
                var beat = (1f - _phase) * (1f - _phase);
                Level = Mathf.Lerp(0.55f, _settings.PulseStrength, beat);
            }
            else _phase = 0f;

            if (_hit > 0f)
            {
                var left = _hit / Mathf.Max(0.01f, _settings.HitSeconds);
                Level *= 1f - _settings.HitDrop * left * Mathf.PerlinNoise(_time * 38f, 0.3f) * 1.4f;
            }
            if (state.HealthLow || state.Jammed)
            {
                // Short faults now and then: the slow noise picks when, the fast one is the stutter.
                var fault = Mathf.PerlinNoise(_time * 1.7f, 7.1f) > (state.Jammed ? 0.45f : 0.62f);
                if (fault) Level *= 1f - _settings.FaultDrop * Mathf.Round(Mathf.PerlinNoise(_time * 24f, 2.7f));
            }
            Level = Mathf.Max(0f, Level);
        }
    }

    /// <summary>
    /// The lamps of one cockpit instance: real point lights with a short range and no shadows (cheap in Forward+), under
    /// one child object. <see cref="CockpitVisualSystem"/> makes them with the cockpit and ticks them in cockpit view.
    /// </summary>
    public sealed class CockpitLights
    {
        private readonly CockpitLightSettings _settings;
        private readonly CockpitLightMood _mood;
        private readonly CockpitLightSettings.Scheme _scheme;
        private readonly GameObject _root;
        private readonly List<Light> _lights = new();

        public CockpitLights(CockpitLightSettings settings, Transform cockpit, Vector3 eye, string maker)
        {
            _settings = settings;
            _mood = new CockpitLightMood(settings);
            _scheme = settings.SchemeOf(maker);
            _root = new GameObject("Cockpit Lights");
            _root.transform.SetParent(cockpit, false);
            _root.transform.localPosition = eye;
            foreach (var lamp in settings.Lamps)
            {
                var light = new GameObject(lamp.Name).AddComponent<Light>();
                light.transform.SetParent(_root.transform, false);
                light.type = LightType.Point;
                light.shadows = LightShadows.None;
                _lights.Add(light);
            }
        }

        public void Tick(float deltaTime, in CockpitLightState state)
        {
            if (_root == null || _scheme == null) return;
            _mood.Tick(deltaTime, state);
            // Read from the asset each frame, so tuning in play shows at once.
            var count = Mathf.Min(_lights.Count, _settings.Lamps.Count);
            for (var i = 0; i < count; i++)
            {
                var lamp = _settings.Lamps[i];
                var light = _lights[i];
                var colour = lamp.Colour switch
                {
                    CockpitLampColour.Key => _scheme.Key,
                    CockpitLampColour.Accent => _scheme.Accent,
                    _ => _scheme.Fill,
                };
                light.transform.localPosition = lamp.Offset;
                light.color = Color.Lerp(colour, _settings.Warning, _mood.Warning * lamp.Warning);
                light.range = lamp.Range;
                light.intensity = lamp.Intensity * _settings.Strength * _mood.Level;
            }
        }

        /// <summary>The cockpit goes back to its pool: take the lamps off it.</summary>
        public void Remove()
        {
            if (_root != null) Object.Destroy(_root);
        }
    }
}
