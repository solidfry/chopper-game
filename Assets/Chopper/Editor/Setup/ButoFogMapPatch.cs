using System.IO;
using UnityEditor;
using UnityEngine;

namespace Chopper.Editor.Setup
{
    /// <summary>
    /// Patches Buto's media shader (<c>MediaSampler.compute</c>) so its volumetric fog adds the map's fog field (deep fog
    /// banks and lava smoke) from the fog map texture of FogMapSystem, with moving wisps and a ragged top. Buto's own
    /// density masks take only the 8 nearest the camera, so lava fog showed only round you; the fog map has no such
    /// limit and shows from outside. The package is git-ignored (Packages/com.occasoftware.buto), so a fresh copy loses
    /// the patch: Setup step 9 applies it again, and the validator reports it missing or old. Text patch, idempotent
    /// (<see cref="VersionMarker"/>); an older version is taken out first.
    /// Written without the editor (6 Dec 2026).
    /// </summary>
    internal static class ButoFogMapPatch
    {
        public const string ShaderPath = "Packages/com.occasoftware.buto/Shaders/Resources/MediaSampler.compute";
        public const string Marker = "CHOPPER FOG MAP";
        /// <summary>The current patch. Raise the version when <see cref="Declare"/> changes.</summary>
        public const string VersionMarker = "CHOPPER FOG MAP (begin) v4";

        private const string DeclareAnchor = "float _VolumeBlendDistance[MAX_VOLUME_COUNT]; // Blend Distance per Volume";
        private const string BlockBegin = "\n\n// CHOPPER FOG MAP (begin)";
        private const string BlockEnd = "// CHOPPER FOG MAP (end)";

        private const string Declare = @"

// CHOPPER FOG MAP (begin) v4: added by the chopper game's Setup step 9 (Editor/Setup/ButoFogMapPatch.cs).
Texture2D<float4> _ChopperFogMap;
float4 _ChopperFogMapRect;    // xy = world x,z of the map's corner, zw = 1 / size (m)
float4 _ChopperFogMapParams;  // x = deep fog density, y = lava smoke density (1/m), z = 1 on, w = top blend (m)
float4 _ChopperFogWisp;       // xyz = wisp noise drift (noise units), w = 1 / wisp size (m)
float4 _ChopperFogWispParams; // x = ragged top (m), y = wisp strength (0..1)
Texture2D<float> _ChopperCloudMap; // low cloud deck amount (0..1), same square as the fog map
float4 _ChopperCloudDeck;      // x = density (1/m), y = base (world y), z = thickness (m), w = sag (m)

float ChopperHash(float3 p)
{
	p = frac(p * 0.3183099 + 0.1);
	p *= 17.0;
	return frac(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float ChopperValueNoise(float3 x)
{
	float3 i = floor(x);
	float3 f = frac(x);
	f = f * f * (3.0 - 2.0 * f);
	return lerp(lerp(lerp(ChopperHash(i), ChopperHash(i + float3(1, 0, 0)), f.x),
	                 lerp(ChopperHash(i + float3(0, 1, 0)), ChopperHash(i + float3(1, 1, 0)), f.x), f.y),
	            lerp(lerp(ChopperHash(i + float3(0, 0, 1)), ChopperHash(i + float3(1, 0, 1)), f.x),
	                 lerp(ChopperHash(i + float3(0, 1, 1)), ChopperHash(i + float3(1, 1, 1)), f.x), f.y), f.z);
}

float ChopperFogMapDensity(float3 positionWS)
{
	if (_ChopperFogMapParams.z < 0.5)
		return 0.0;
	float2 uv = (positionWS.xz - _ChopperFogMapRect.xy) * _ChopperFogMapRect.zw;
	if (any(uv < 0.0) || any(uv > 1.0))
		return 0.0;
	float4 m = _ChopperFogMap.SampleLevel(buto_linear_clamp_sampler, uv, 0);
	float deck = _ChopperCloudDeck.x > 0.0 ? _ChopperCloudMap.SampleLevel(buto_linear_clamp_sampler, uv, 0) : 0.0;
	if (m.r < 0.001 && m.b < 0.001 && deck < 0.001)
		return 0.0;
	float blend = max(_ChopperFogMapParams.w, 1.0);
	// Wisps (owner, 6 Dec 2026): two octaves of moving 3D noise lift and cut the fog top (a ragged edge) and thin the
	// fog into strands, more at a bank's edge than in its core. Cosmetic only: hiding uses the smooth bank.
	float3 q = positionWS * _ChopperFogWisp.w + _ChopperFogWisp.xyz;
	float wisp = ChopperValueNoise(q) * 0.6 + ChopperValueNoise(q * 2.7 + 13.1) * 0.4;
	float lift = (wisp - 0.5) * 2.0 * _ChopperFogWispParams.x;
	float fog = m.r * saturate((m.g + lift - positionWS.y) / blend);
	fog *= lerp(1.0, smoothstep(0.2, 0.75, wisp), _ChopperFogWispParams.y * (1.0 - 0.6 * m.r));
	float smoke = m.b * saturate((m.a + lift - positionWS.y) / blend);
	// Low cloud deck (v4): FogField.DeckThickness, with the wisps lifting its base and top and thinning it.
	float cloudBottom = _ChopperCloudDeck.y - _ChopperCloudDeck.w * deck + lift;
	float cloudTop = _ChopperCloudDeck.y + _ChopperCloudDeck.z * (0.35 + 0.65 * deck) + lift;
	float cloud = deck * saturate((positionWS.y - cloudBottom) / blend) * saturate((cloudTop - positionWS.y) / blend);
	cloud *= lerp(1.0, smoothstep(0.2, 0.75, wisp), _ChopperFogWispParams.y * (1.0 - 0.6 * deck));
	// Per metre, like _FogDensity here (Buto applies its x 0.01 in C#, before the shader). v2 had x 100 here: the
	// banks were 100 times too dense and looked opaque at any setting (owner, 6 Dec 2026).
	return fog * _ChopperFogMapParams.x + smoke * _ChopperFogMapParams.y + cloud * _ChopperCloudDeck.x;
}
// CHOPPER FOG MAP (end)";

        private const string NoiseLine = "\tnoise *= GetNoise(positionWS, _InverseNoiseScale);";
        private const string NoisePatched =
            "\tfloat chopperDetail = GetNoise(positionWS, _InverseNoiseScale); // CHOPPER FOG MAP\n" +
            "\tnoise *= chopperDetail;\n" +
            "\tnoise = noise * _FogDensity + ChopperFogMapDensity(positionWS) * lerp(0.6, 1.0, chopperDetail); // CHOPPER FOG MAP";
        private const string ResultLine = "float4 newResult = float4(1.0, 1.0, 1.0, noise * _FogDensity);";
        private const string ResultPatched = "float4 newResult = float4(1.0, 1.0, 1.0, noise); // CHOPPER FOG MAP: density already in noise";

        /// <summary>True when Buto is in the project and its shader has the current patch. False with no Buto.</summary>
        public static bool IsPatched(out bool butoPresent)
        {
            butoPresent = File.Exists(ShaderPath);
            return butoPresent && File.ReadAllText(ShaderPath).Contains(VersionMarker);
        }

        /// <summary>Applies the patch when Buto is present and not on the current version. Logs what it did.</summary>
        public static void Apply()
        {
            if (!File.Exists(ShaderPath)) return;
            var text = File.ReadAllText(ShaderPath).Replace("\r\n", "\n");
            if (text.Contains(VersionMarker)) return;
            if (text.Contains(Marker))
            {
                // An older patch: take out its block and its two line changes, then patch again.
                var begin = text.IndexOf(BlockBegin, System.StringComparison.Ordinal);
                var end = text.IndexOf(BlockEnd, System.StringComparison.Ordinal);
                if (begin < 0 || end < begin)
                {
                    Debug.LogWarning($"Setup: could not take the old fog map patch out of {ShaderPath}. Restore Buto and press step 9 again.");
                    return;
                }
                text = text.Remove(begin, end + BlockEnd.Length - begin)
                    .Replace(NoisePatched, NoiseLine)
                    .Replace(ResultPatched, ResultLine);
            }
            if (!text.Contains(DeclareAnchor) || !text.Contains(NoiseLine) || !text.Contains(ResultLine))
            {
                Debug.LogWarning($"Setup: Buto's {ShaderPath} has changed (new Buto version?): the fog map patch did not apply. " +
                                 "Deep fog banks and lava smoke will not show in the volumetric fog. See Editor/Setup/ButoFogMapPatch.cs.");
                return;
            }
            text = text.Replace(DeclareAnchor, DeclareAnchor + Declare.Replace("\r\n", "\n"))
                .Replace(NoiseLine, NoisePatched)
                .Replace(ResultLine, ResultPatched);
            File.WriteAllText(ShaderPath, text);
            AssetDatabase.ImportAsset(ShaderPath, ImportAssetOptions.ForceUpdate);
            Debug.Log("Setup: patched Buto's MediaSampler.compute with the chopper fog map v4 (fog banks, lava smoke, wisps, cloud deck).");
        }
    }
}
