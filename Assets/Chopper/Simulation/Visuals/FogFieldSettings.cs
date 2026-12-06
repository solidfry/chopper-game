using System;
using System.Collections.Generic;
using Chopper.Simulation.Config;
using Unity.Entities;
using Unity.Mathematics;
using UnityEngine;

namespace Chopper.Simulation.Visuals
{
    /// <summary>
    /// Deep fog banks per weather and the lava smoke columns (<see cref="FogField"/>). Gameplay as well as look: the
    /// server hides choppers in the banks and breaks locks in the smoke. Baked with each city scene
    /// (<see cref="CityTrafficAuthoring"/>; it loads <see cref="AssetPath"/> when the scene has no link), so reimport
    /// the city SubScenes (or press Setup step 8) after a change, and rebuild the server. How thick the fog looks:
    /// <c>EnvironmentSettings.Volumetric</c> (client only).
    /// </summary>
    [CreateAssetMenu(menuName = "Chopper/Rendering/Fog Field Settings", fileName = "FogFieldSettings")]
    public sealed class FogFieldSettings : ScriptableObject, IValidatedAsset
    {
        public const string AssetPath = "Assets/Chopper/Data/Rendering/FogFieldSettings.asset";

        [Serializable]
        public sealed class Banks
        {
            public Weather weather;
            [Range(0f, 1f), Tooltip("Share of the map under deep fog, about. 0 = no banks in this weather.")] public float coverage;
            [Range(0.02f, 0.5f), Tooltip("Soft edge of a bank. Higher = a wider thin edge round the thick core.")] public float softness = 0.15f;
            [Min(20f), Tooltip("Size of one bank, about (m).")] public float bankSize = 350f;
            [Tooltip("Direction the banks drift to (degrees, 0 = north, +z).")] public float windDirection = 60f;
            [Min(0f), Tooltip("Drift speed of the banks (m/s).")] public float windSpeed = 3f;
            [Min(0f), Tooltip("Fog top above the map's fog base (m). The core is up to 1.2 x this deep, the edge 0.6 x.")] public float depth = 60f;
        }

        [SerializeField, Tooltip("One entry per weather. A weather with no entry has no banks.")]
        private List<Banks> weathers = new()
        {
            new Banks { weather = Weather.Clear, coverage = 0f },
            new Banks { weather = Weather.Rain, coverage = 0.2f, depth = 35f, windSpeed = 4f },
            new Banks { weather = Weather.Sandstorm, coverage = 0.3f, depth = 60f, windSpeed = 9f, bankSize = 450f },
            new Banks { weather = Weather.Fog, coverage = 0.45f, depth = 75f, windSpeed = 2.5f },
            new Banks { weather = Weather.Snow, coverage = 0.25f, depth = 45f, windSpeed = 3f },
            new Banks { weather = Weather.Ash, coverage = 0.3f, depth = 55f, windSpeed = 3.5f },
        };

        [Serializable]
        public sealed class Deck
        {
            public Weather weather;
            [Range(0f, 1f), Tooltip("Share of the sky under the low cloud deck, about. 0 = no deck in this weather.")] public float coverage;
            [Range(0.02f, 0.5f), Tooltip("Soft edge of a cloud.")] public float softness = 0.2f;
            [Min(50f), Tooltip("Size of one cloud, about (m).")] public float cloudSize = 600f;
            [Tooltip("Direction the clouds drift to (degrees, 0 = north, +z).")] public float windDirection = 60f;
            [Min(0f), Tooltip("Drift speed of the clouds (m/s).")] public float windSpeed = 6f;
            [Min(0f), Tooltip("Deck base above the map's fog base (m). Below the tower tops, the towers go up into it.")] public float baseHeight = 150f;
            [Min(5f), Tooltip("Deck thickness at a cloud's core (m); a thin cloud is about a third of this.")] public float thickness = 120f;
            [Min(0f), Tooltip("How much lower the base hangs under a cloud's core (m).")] public float sag = 40f;
        }

        [Header("Low cloud deck (owner, 6 Dec 2026: fly into it, hides like deep fog)")]
        [SerializeField, Tooltip("One entry per weather. A weather with no entry has no deck.")]
        private List<Deck> decks = new()
        {
            new Deck { weather = Weather.Clear, coverage = 0f },
            new Deck { weather = Weather.Rain, coverage = 0.5f, baseHeight = 150f, thickness = 120f },
            new Deck { weather = Weather.Sandstorm, coverage = 0f },
            new Deck { weather = Weather.Fog, coverage = 0.6f, baseHeight = 110f, thickness = 100f, windSpeed = 3f },
            new Deck { weather = Weather.Snow, coverage = 0.45f, baseHeight = 170f, thickness = 120f },
            new Deck { weather = Weather.Ash, coverage = 0.5f, baseHeight = 130f, thickness = 110f, windSpeed = 4f },
        };

        [Header("Lava smoke (heat)")]
        [SerializeField, Min(1f), Tooltip("Smoke column width = lava width x this.")] private float smokeWidthScale = 3f;
        [SerializeField, Min(5f), Tooltip("Smoke top above the lava (m). Choppers below it are in the heat.")] private float smokeHeight = 60f;

        [Header("Rules")]
        [SerializeField, Min(1f), Tooltip("Fog and smoke thin out over this much height below their top (m).")] private float topBlend = 15f;
        [SerializeField, Range(0.05f, 1f), Tooltip("Deep fog thickness (0..1) at which a chopper is hidden.")] private float hideAt = 0.5f;
        [SerializeField, Range(0.05f, 1f), Tooltip("Smoke thickness (0..1) at which a chopper is in the heat.")] private float heatAt = 0.4f;

        public IReadOnlyList<Banks> Weathers => weathers;
        public IReadOnlyList<Deck> Decks => decks;

        /// <summary>Builds the field for one map. <paramref name="seed"/> moves the noise so maps differ.</summary>
        public static BlobAssetReference<FogFieldBlob> Build(FogFieldSettings settings, IReadOnlyList<CityTrafficAuthoring.LavaData> lava,
            float2 seed)
        {
            var source = settings != null ? settings : CreateInstance<FogFieldSettings>();
            var builder = new BlobBuilder(Unity.Collections.Allocator.Temp);
            ref var root = ref builder.ConstructRoot<FogFieldBlob>();
            var weatherCount = Enum.GetValues(typeof(Weather)).Length;
            var looks = builder.Allocate(ref root.Weathers, weatherCount);
            for (var i = 0; i < weatherCount; i++) looks[i] = default;
            foreach (var banks in source.weathers)
            {
                if (banks == null || (int)banks.weather < 0 || (int)banks.weather >= weatherCount) continue;
                var radians = math.radians(banks.windDirection);
                looks[(int)banks.weather] = new FogBankLook
                {
                    Coverage = banks.coverage,
                    Softness = banks.softness,
                    BankSize = banks.bankSize,
                    Wind = new float2(math.sin(radians), math.cos(radians)) * banks.windSpeed,
                    Depth = banks.depth,
                };
            }

            var deckLooks = builder.Allocate(ref root.Decks, weatherCount);
            for (var i = 0; i < weatherCount; i++) deckLooks[i] = default;
            foreach (var deck in source.decks)
            {
                if (deck == null || (int)deck.weather < 0 || (int)deck.weather >= weatherCount) continue;
                var radians = math.radians(deck.windDirection);
                deckLooks[(int)deck.weather] = new FogDeckLook
                {
                    Coverage = deck.coverage,
                    Softness = deck.softness,
                    CloudSize = deck.cloudSize,
                    Wind = new float2(math.sin(radians), math.cos(radians)) * deck.windSpeed,
                    Base = deck.baseHeight,
                    Thickness = deck.thickness,
                    Sag = deck.sag,
                };
            }

            var segments = new List<FogSegment>();
            if (lava != null)
                foreach (var line in lava)
                {
                    if (line?.points == null) continue;
                    for (var i = 1; i < line.points.Length; i++)
                        segments.Add(new FogSegment
                        {
                            A = line.points[i - 1],
                            B = line.points[i],
                            HalfWidth = math.max(5f, line.width * source.smokeWidthScale) * 0.5f,
                        });
                }
            var lavaArray = builder.Allocate(ref root.Lava, segments.Count);
            for (var i = 0; i < segments.Count; i++) lavaArray[i] = segments[i];

            root.SmokeHeight = source.smokeHeight;
            root.TopBlend = source.topBlend;
            root.HideAt = source.hideAt;
            root.HeatAt = source.heatAt;
            root.Seed = seed;
            var blob = builder.CreateBlobAssetReference<FogFieldBlob>(Unity.Collections.Allocator.Persistent);
            builder.Dispose();
            if (settings == null) DestroyImmediate(source);
            return blob;
        }

        public void CollectProblems(List<string> problems)
        {
            var seen = new HashSet<Weather>();
            foreach (var banks in weathers)
            {
                if (banks == null) continue;
                if (!seen.Add(banks.weather)) problems.Add($"weather {banks.weather} is listed twice.");
            }
            var seenDecks = new HashSet<Weather>();
            foreach (var deck in decks)
            {
                if (deck == null) continue;
                if (!seenDecks.Add(deck.weather)) problems.Add($"cloud deck: weather {deck.weather} is listed twice.");
            }
        }
    }
}
