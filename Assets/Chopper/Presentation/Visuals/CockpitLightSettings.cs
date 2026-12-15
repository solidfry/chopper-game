using System;
using System.Collections.Generic;
using Chopper.Simulation.Config;
using UnityEngine;

namespace Chopper.Presentation.Visuals
{
    /// <summary>Which colour of the maker's scheme a cockpit lamp takes.</summary>
    public enum CockpitLampColour
    {
        /// <summary>The displays' glow.</summary>
        Key = 0,
        /// <summary>The second colour: foot well, frame edges.</summary>
        Accent = 1,
        /// <summary>The soft light that shows the surfaces.</summary>
        Fill = 2,
    }

    /// <summary>
    /// Light inside the cockpit (cockpit view, your own chopper): lamps placed from the pilot's eye, one colour scheme per
    /// maker, and how the light reacts (locked, missile, hit, low health, jammed). Used by <see cref="CockpitLights"/>.
    /// </summary>
    [CreateAssetMenu(menuName = "Chopper/Cockpit Light Settings", fileName = "CockpitLightSettings")]
    public sealed class CockpitLightSettings : ScriptableObject, IValidatedAsset
    {
        [Serializable]
        public sealed class Lamp
        {
            public string Name;
            public CockpitLampColour Colour;
            [Tooltip("From the pilot's eye, metres: x right, y up, z forward.")] public Vector3 Offset;
            [Min(0f)] public float Intensity = 0.3f;
            [Range(0.2f, 4f), Tooltip("Metres. Short, so nothing outside the cockpit is lit.")] public float Range = 1.4f;
            [Range(0f, 1f), Tooltip("How much of the warning colour this lamp takes (1 = all).")] public float Warning = 1f;
        }

        [Serializable]
        public sealed class Scheme
        {
            [Tooltip("Maker name, as on the chassis asset.")] public string Maker;
            public Color Key = Color.cyan;
            public Color Accent = Color.magenta;
            public Color Fill = Color.white;
        }

        [SerializeField, Range(0f, 3f), Tooltip("All cockpit light. 1 = as set below.")] private float strength = 0.6f;
        [SerializeField, Tooltip("One per maker. The first one is used for a maker with no scheme.")]
        private List<Scheme> schemes = new()
        {
            new Scheme { Maker = "Corvid Heavy Industries", Key = Rgb(0xFF9A3C), Accent = Rgb(0xFF4A22), Fill = Rgb(0xFFCFA0) },
            new Scheme { Maker = "Arcus Aerodyne", Key = Rgb(0x35C8FF), Accent = Rgb(0x6A4DFF), Fill = Rgb(0xA8C8FF) },
            new Scheme { Maker = "Vanta Dynamics", Key = Rgb(0xA64DFF), Accent = Rgb(0xFF3D8A), Fill = Rgb(0xC9B4FF) },
            new Scheme { Maker = "Switchyard Flight Works", Key = Rgb(0x4DFFA0), Accent = Rgb(0xFFAE42), Fill = Rgb(0xC8FFE0) },
        };
        [SerializeField] private List<Lamp> lamps = new()
        {
            new Lamp { Name = "Left display", Colour = CockpitLampColour.Key, Offset = new Vector3(-0.24f, -0.24f, 0.30f), Intensity = 0.20f, Range = 1.1f },
            new Lamp { Name = "Right display", Colour = CockpitLampColour.Key, Offset = new Vector3(0.24f, -0.24f, 0.30f), Intensity = 0.20f, Range = 1.1f },
            new Lamp { Name = "Foot well", Colour = CockpitLampColour.Accent, Offset = new Vector3(0f, -0.62f, 0.30f), Intensity = 0.75f, Range = 1.3f },
            new Lamp { Name = "Frame left", Colour = CockpitLampColour.Accent, Offset = new Vector3(-0.20f, 0.16f, -0.10f), Intensity = 0.22f, Range = 1.6f },
            new Lamp { Name = "Frame right", Colour = CockpitLampColour.Key, Offset = new Vector3(0.20f, 0.16f, -0.10f), Intensity = 0.14f, Range = 1.6f },
            new Lamp { Name = "Map light", Colour = CockpitLampColour.Fill, Offset = new Vector3(0f, 0.34f, 0.12f), Intensity = 0.30f, Range = 2f, Warning = 0.4f },
        };

        [Header("Warnings")]
        [SerializeField, Tooltip("Enemy lock or missile.")] private Color warning = Rgb(0xFF1A1A);
        [SerializeField, Range(0f, 1f), Tooltip("Part of the warning colour while an enemy gets a lock.")] private float locking = 0.25f;
        [SerializeField, Range(0f, 1f), Tooltip("Part of the warning colour while locked or with a missile inbound.")] private float locked = 0.85f;
        [SerializeField, Range(0f, 8f), Tooltip("Pulses a second when locked. A near missile pulses up to twice as fast.")] private float pulseRate = 1.6f;
        [SerializeField, Range(1f, 4f), Tooltip("Light strength at the top of a pulse.")] private float pulseStrength = 2.2f;

        [Header("Damage")]
        [SerializeField, Range(0f, 1f), Tooltip("How far the light drops when you are hit.")] private float hitDrop = 0.85f;
        [SerializeField, Range(0.05f, 2f), Tooltip("Seconds the light stutters after a hit.")] private float hitSeconds = 0.45f;
        [SerializeField, Range(0f, 1f), Tooltip("How far the light drops in the random flickers at low health or when jammed.")] private float faultDrop = 0.6f;

        public float Strength => strength;
        public IReadOnlyList<Lamp> Lamps => lamps;
        public IReadOnlyList<Scheme> Schemes => schemes;
        public Color Warning => warning;
        public float Locking => locking;
        public float Locked => locked;
        public float PulseRate => pulseRate;
        public float PulseStrength => pulseStrength;
        public float HitDrop => hitDrop;
        public float HitSeconds => hitSeconds;
        public float FaultDrop => faultDrop;

        /// <summary>The maker's colours; the first scheme when the maker has none.</summary>
        public Scheme SchemeOf(string maker)
        {
            foreach (var scheme in schemes)
                if (string.Equals(scheme.Maker, maker, StringComparison.OrdinalIgnoreCase)) return scheme;
            return schemes.Count > 0 ? schemes[0] : null;
        }

        public void CollectProblems(List<string> problems)
        {
            if (schemes.Count == 0) problems.Add($"{name}: no colour scheme, so the cockpit has no light.");
            if (lamps.Count == 0) problems.Add($"{name}: no lamps, so the cockpit is black at night.");
        }

        private static Color Rgb(int hex) => new Color32((byte)(hex >> 16), (byte)(hex >> 8), (byte)hex, 255);
    }
}
