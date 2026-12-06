// CityHeightFog: full-screen height fog for the CityForge maps (URP Full Screen Pass Renderer Feature, before post
// processing, needs the depth texture; Setup step 9 adds it). Thick on the low ground, thinning out with height:
// density(y) = d * exp(-(y - base) / falloff), integrated along the view ray from the camera to the depth buffer
// (analytic, exponential height fog). The sky (far plane, 20 km out) gets the same rule, so the horizon hazes while
// the sky straight up stays clear.
//
// Global values (Presentation CityAtmosphereSystem, from the city scene's CityAtmosphere):
//   _CityFogColour  rgb linear
//   _CityFogParams  x density at the base (1/m; 0 = off), y base height (m), z falloff (m), w most opacity
//   _CityFogEnvTint   rgb x fog colour (time of day), w x density (weather)      } from EnvironmentSystem (the match's
//   _CityFogEnvColour rgb weather fog colour, w how much it pulls (0..1)          } conditions, EnvironmentSettings);
//   _CityFogEnvGlow   x how much glow (time of day: 1 night, low by day), y 1 = set (0 = ignore the three)
//   _CityFogStart     metres from the camera where this fog starts (0 = at the camera). Volumetric fog (Buto)
//                     covers the near part and sets it to its range; this pass runs before Buto, so the near fog lies
//                     over the far fog.
//   _ChopperFogMap, _ChopperFogMapRect, _ChopperFogMapParams: the map's fog field (deep fog banks, lava smoke) round
//                   the camera, from Presentation FogMapSystem. Sampled in steps along the same part of the ray, so the
//                   banks show past the volumetric fog's range too (6 Dec 2026).
//   _CityFogGlow    rgb linear fog colour low down (city light from below), w height above the base (m) where the
//                   colour has turned to _CityFogColour. Bright (HDR) emission partly shines through the fog, so bloom
//                   gives neon halos in it (owner's references, 18 Nov 2026).
//
// Written without the editor (4 Nov 2026): check it compiles and tune the numbers in the city JSON.
Shader "Hidden/Chopper/CityHeightFog"
{
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" }
        ZWrite Off ZTest Always Cull Off Blend Off

        Pass
        {
            Name "CityHeightFog"

            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"

            float4 _CityFogColour;
            float4 _CityFogParams;
            float4 _CityFogGlow;
            float4 _CityFogEnvTint;
            float4 _CityFogEnvColour;
            float4 _CityFogEnvGlow;
            float _CityFogStart;
            TEXTURE2D(_ChopperFogMap);
            float4 _ChopperFogMapRect;
            float4 _ChopperFogMapParams;
            float _ChopperFogMapTop; // highest fog, smoke or cloud deck top on the map now (world y)
            // Low cloud deck (6 Dec 2026): amount per texel, and x density, y base (world y), z thickness, w sag.
            TEXTURE2D(_ChopperCloudMap);
            float4 _ChopperCloudDeck;

            // Deck thickness (0..1) at p, the same shape as FogField.DeckThickness.
            float CloudDeck(float3 p, float2 uv, float blend)
            {
                float amount = SAMPLE_TEXTURE2D_LOD(_ChopperCloudMap, sampler_LinearClamp, uv, 0).r;
                float bottom = _ChopperCloudDeck.y - _ChopperCloudDeck.w * amount;
                float top = _ChopperCloudDeck.y + _ChopperCloudDeck.z * (0.35 + 0.65 * amount);
                return amount * saturate((p.y - bottom) / blend) * saturate((top - p.y) / blend);
            }

            // Optical depth of the fog field along from..to: the part of the ray over the fog map, in 12 steps.
            float FogMapDepth(float3 from, float3 to)
            {
                if (_ChopperFogMapParams.z < 0.5)
                    return 0.0;
                // Clip the ray to the map square (x,z slab test).
                float2 lo = _ChopperFogMapRect.xy;
                float2 hi = lo + 1.0 / max(_ChopperFogMapRect.zw, 1e-6);
                float2 d = to.xz - from.xz;
                float2 inv = 1.0 / ((step(0.0, d) * 2.0 - 1.0) * max(abs(d), 1e-4));
                float2 t0 = (lo - from.xz) * inv;
                float2 t1 = (hi - from.xz) * inv;
                float enter = max(max(min(t0.x, t1.x), min(t0.y, t1.y)), 0.0);
                float leave = min(min(max(t0.x, t1.x), max(t0.y, t1.y)), 1.0);
                if (leave <= enter)
                    return 0.0;
                float3 a = from + (to - from) * enter;
                float3 b = from + (to - from) * leave;
                // Only the part below the highest fog top can cross fog: clip to it, or skip the ray.
                float top = _ChopperFogMapTop;
                if (a.y > top && b.y > top)
                    return 0.0;
                if (a.y > top)
                    a = lerp(a, b, (a.y - top) / max(a.y - b.y, 1e-4));
                else if (b.y > top)
                    b = lerp(b, a, (b.y - top) / max(b.y - a.y, 1e-4));
                float3 stepRay = (b - a) / 12.0;
                float stepLength = length(stepRay);
                float blend = max(_ChopperFogMapParams.w, 1.0);
                float sum = 0.0;
                [loop]
                for (int i = 0; i < 12; i++)
                {
                    float3 p = a + stepRay * (i + 0.5);
                    float2 uv = (p.xz - _ChopperFogMapRect.xy) * _ChopperFogMapRect.zw;
                    float4 m = SAMPLE_TEXTURE2D_LOD(_ChopperFogMap, sampler_LinearClamp, uv, 0);
                    sum += (m.r * saturate((m.g - p.y) / blend) * _ChopperFogMapParams.x +
                            m.b * saturate((m.a - p.y) / blend) * _ChopperFogMapParams.y +
                            (_ChopperCloudDeck.x > 0.0 ? CloudDeck(p, uv, blend) * _ChopperCloudDeck.x : 0.0)) * stepLength;
                }
                return sum;
            }

            half4 Frag(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float2 uv = input.texcoord;
                half4 colour = SAMPLE_TEXTURE2D_X(_BlitTexture, sampler_LinearClamp, uv);
                float density = max(_CityFogParams.x, 0.0);
                bool env = _CityFogEnvGlow.y > 0.5;
                if (env)
                    density *= _CityFogEnvTint.w;
                bool mapOn = _ChopperFogMapParams.z > 0.5;
                if (density <= 0.0 && !mapOn)
                    return colour;

                float depth = SampleSceneDepth(uv);
            #if !UNITY_REVERSED_Z
                depth = lerp(UNITY_NEAR_CLIP_VALUE, 1.0, depth);
            #endif
                float3 world = ComputeWorldSpacePosition(uv, depth, UNITY_MATRIX_I_VP);
                float3 camera = _WorldSpaceCameraPos;
                float3 ray = world - camera;
                float distance = length(ray);
                // The near part belongs to the volumetric fog: integrate from _CityFogStart on.
                float start = max(0.0, _CityFogStart);
                if (start > 0.0)
                {
                    if (distance <= start)
                        return colour;
                    float3 direction = ray / distance;
                    camera += direction * start;
                    ray = world - camera;
                    distance -= start;
                }

                float falloff = max(1.0, _CityFogParams.z);
                float k = clamp(ray.y / falloff, -80.0, 80.0);
                float atCamera = exp(-clamp((camera.y - _CityFogParams.y) / falloff, -80.0, 80.0));
                float along = abs(k) > 1e-4 ? (1.0 - exp(-k)) / k : 1.0;
                float amount = density * distance * atCamera * along;
                float fog = density > 0.0 ? min(1.0 - exp(-amount), _CityFogParams.w) : 0.0;
                // The fog field (banks, lava smoke) on top: no opacity cap, a deep bank hides what is behind it.
                fog = 1.0 - (1.0 - fog) * exp(-FogMapDepth(camera, world));
                if (fog <= 0.0)
                    return colour;
                // Fog colour by the height of the fog the ray crosses (its lowest point weighs most: the fog is
                // densest there): the glow colour low down, the fog colour higher up.
                float low = min(camera.y, world.y) - _CityFogParams.y;
                float glowHeight = max(1.0, _CityFogGlow.w);
                float3 baseColour = _CityFogColour.rgb;
                float3 glowColour = _CityFogGlow.rgb;
                if (env)
                {
                    baseColour = lerp(baseColour * _CityFogEnvTint.rgb, _CityFogEnvColour.rgb, _CityFogEnvColour.w);
                    glowColour = lerp(baseColour, lerp(glowColour * _CityFogEnvTint.rgb, _CityFogEnvColour.rgb, _CityFogEnvColour.w * 0.5),
                                      saturate(_CityFogEnvGlow.x));
                }
                float3 fogColour = lerp(glowColour, baseColour, saturate(low / glowHeight));
                // HDR emission above 1 keeps 60 % of its excess through the fog: lights glow in it instead of fading.
                float3 excess = max(colour.rgb - 1.0, 0.0);
                colour.rgb = lerp(colour.rgb, fogColour, fog) + excess * fog * 0.6;
                return colour;
            }
            ENDHLSL
        }
    }
}
