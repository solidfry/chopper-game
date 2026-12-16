// BuildingRuin: a damaged or fallen city building (Docs/BuildingDestructionDesign.md, section 3). The same look as
// BuildingWear, plus one value per building, Break (set by CityFallSystem):
//   x = world height (m) where the building is cut off; a very large value = not cut.
//   y = damage 0..1: windows go dark, walls get soot.
//   z = heat 0..1: embers inside and at the broken edge.
//   w = height of the ruin (m): a low ruin breaks less deep.
// Bite0..3 = holes that weapons made in a tower: xyz = world position, w = radius (m), + 100 when it burns, 0 = none.
// Only damaged buildings and ruins use this shader, so a whole city costs the same as before.
// BuildingRuin.shadergraph wraps it (Tools/CityForge/make_city_graphs.py writes the graph): alpha clip, both faces.

#ifndef BUILDING_RUIN_INCLUDED
#define BUILDING_RUIN_INCLUDED

#include "Assets/Chopper/Art/Shaders/BuildingWear.hlsl"

// How far (m) the broken edge goes down below the cut, at a place in the plan. Long runs of wall stand higher (below
// zero) or are gone; then slabs, then small teeth.
float BR_Edge(float2 plan, float height)
{
    float run = smoothstep(0.22, 0.78, BW_Noise(plan * 0.07 + 11.0));
    float slabs = BW_Noise(floor(plan / 2.4) * 0.73 + 3.1) * 2.4;
    float teeth = BW_Noise(plan * 1.7) * 0.7;
    return (lerp(-4.5, 4.0, run) + slabs + teeth) * saturate(height / 16.0);
}

// Distance (m) from the edge of a hole; below zero = in the hole. The edge follows the floors and breaks in slabs.
float BR_Bite(float3 position, float4 bite)
{
    if (bite.w <= 0.0) return 1000.0;
    float radius = bite.w > 50.0 ? bite.w - 100.0 : bite.w;
    float3 from = position - bite.xyz;
    from.y *= 1.15;
    float slabs = BW_Hash(floor(position.xz / 1.7) * 0.31 + floor(position.y / 1.1) * 0.77);
    float teeth = BW_Noise(position.xz * 0.9 + position.y * 0.8);
    return length(from) - radius * (0.72 + 0.28 * slabs + 0.2 * (teeth - 0.5));
}

// Where a view ray leaves the round hole of a bite: the broken inside that the eye sees. False = the ray misses it.
bool BR_Inside(float3 eye, float3 ray, float reach, float4 bite, out float3 wall)
{
    wall = 0.0;
    if (bite.w <= 0.0) return false;
    float radius = bite.w > 50.0 ? bite.w - 100.0 : bite.w;
    float3 from = eye - bite.xyz;
    float b = dot(from, ray);
    float c = dot(from, from) - radius * radius;
    float d = b * b - c;
    if (d <= 0.0) return false;
    float far = -b + sqrt(d);
    if (far <= 0.0 || far > reach) return false;
    wall = eye + ray * far;
    return true;
}

void BuildingRuin_float(float2 UV, float3 PositionWS, float3 NormalWS, float4 Masks,
    UnityTexture2D PaletteColour, UnityTexture2D PaletteEmission, UnityTexture2D PaletteMetalSmooth,
    UnityTexture2D BiomeTable, float BiomeIndex, float Wear, float EmissionStrength,
    UnityTexture2D ConcreteColour, UnityTexture2D ConcreteNormal, UnityTexture2D LightPools, float MapSize, float4 Break,
    float4 Bite0, float4 Bite1, float4 Bite2, float4 Bite3,
    out float3 Albedo, out float Metallic, out float Smoothness, out float3 NormalOut, out float3 Emission,
    out float AmbientOcclusion, out float Alpha)
{
    BuildingWear_float(UV, PositionWS, NormalWS, Masks, PaletteColour, PaletteEmission, PaletteMetalSmooth, BiomeTable,
        BiomeIndex, Wear, EmissionStrength, ConcreteColour, ConcreteNormal, LightPools, MapSize,
        Albedo, Metallic, Smoothness, NormalOut, Emission, AmbientOcclusion);

    float3 local = TransformWorldToObject(PositionWS);
    float below = Break.x - BR_Edge(local.xz + local.y * 0.05, Break.w) - PositionWS.y;   // m under the broken edge
    float bite = min(min(BR_Bite(PositionWS, Bite0), BR_Bite(PositionWS, Bite1)), min(BR_Bite(PositionWS, Bite2), BR_Bite(PositionWS, Bite3)));
    // Only a hole that burns has embers round it.
    float fire = min(min(BR_Bite(PositionWS, Bite0 * step(50.0, Bite0.w)), BR_Bite(PositionWS, Bite1 * step(50.0, Bite1.w))),
                     min(BR_Bite(PositionWS, Bite2 * step(50.0, Bite2.w)), BR_Bite(PositionWS, Bite3 * step(50.0, Bite3.w))));
    Alpha = below > 0.0 && bite > 0.0 ? 1.0 : 0.0;

    // Windows: most go dark, in blocks of rooms.
    float3 room = floor(local / float3(3.0, 3.4, 3.0));
    float alive = step(saturate(Break.y) * 0.97, BW_Hash(room.xz * 0.37 + room.y * 1.91));
    // Round a hole the power is off.
    alive *= step(BW_Hash(room.xz * 0.53 + room.y * 2.17), saturate(bite / 14.0));
    Emission *= alive;

    // Soot: patches that run up the walls, and more near the broken edge.
    float soot = BW_Fbm(float2(local.x + local.z, local.y * 0.35) * 0.11 + 5.0, 3);
    float edge = saturate(1.0 - below / 6.0);
    float black = saturate(smoothstep(0.35, 0.75, soot) * Break.y + edge * 0.7 * Break.y);
    black = max(black, saturate(1.0 - bite / (3.0 + 7.0 * soot)) * 0.95);
    Albedo *= lerp(1.0, 0.16, black);
    Smoothness *= 1.0 - 0.7 * black;

    // The inside (the back of a wall): dark rooms between bare concrete floors.
    float3 n = normalize(NormalWS);
    float3 toEye = GetWorldSpaceViewDir(PositionWS);
    // Through a hole the eye meets its broken inside, not the far wall of the tower. The towers are stacked from closed
    // floors, so the flat tops and undersides seen through a hole are inside too.
    float3 eye = GetCameraPositionWS();
    float3 ray = PositionWS - eye;
    float reach = length(ray);
    ray /= max(reach, 0.001);
    float3 wall;
    bool back = dot(n, toEye) < 0.0;
    bool hole = (back || abs(n.y) > 0.7) &&
        (BR_Inside(eye, ray, reach, Bite0, wall) || BR_Inside(eye, ray, reach, Bite1, wall) ||
         BR_Inside(eye, ray, reach, Bite2, wall) || BR_Inside(eye, ray, reach, Bite3, wall));
    if (back || hole)
    {
        float depth = 1.0;
        if (hole)
        {
            local = TransformWorldToObject(wall);
            n = ray;
            depth = 0.8;
        }
        float storey = frac(local.y / 3.4);
        float slab = step(storey, 0.13);
        float column = step(frac((local.x + local.z) / 6.2), 0.08);
        float concrete = BW_Noise(local.xz * 2.1 + local.y) * 0.08 + 0.13;
        Albedo = lerp(0.02, concrete, saturate(slab + column * 0.7)).xxx * lerp(1.0, 0.45, soot) * depth;
        Metallic = 0.0;
        Smoothness = 0.08;
        NormalOut = -n;
        Emission = 0.0;
        AmbientOcclusion = 0.6;
    }
    else
    {
        // Bare concrete where the wall broke.
        float bare = max(step(below, 0.45) * step(0.0, below), step(bite, 0.3));
        Albedo = lerp(Albedo, float3(0.27, 0.25, 0.23), bare * 0.8);
        Emission *= 1.0 - bare;
    }

    // Embers: small glowing spots near the edge that breathe slowly.
    float spot = BW_Noise(local.xz * 1.3 + local.y * 1.1) * BW_Noise(local.zy * 0.7 + 9.0);
    float breathe = 0.7 + 0.3 * sin(_Time.y * 1.7 + spot * 40.0);
    float grain = BW_Noise(local.xz * 5.0 + local.y * 4.3);
    float ember = smoothstep(0.52, 0.85, spot) * grain * saturate(1.0 - below / 7.0) * Break.z * breathe;
    ember += smoothstep(0.35, 0.7, spot) * grain * saturate(1.0 - abs(fire) / 2.0) * breathe;
    Emission += float3(1.5, 0.3, 0.04) * ember;
}

void BuildingRuin_half(half2 UV, half3 PositionWS, half3 NormalWS, half4 Masks,
    UnityTexture2D PaletteColour, UnityTexture2D PaletteEmission, UnityTexture2D PaletteMetalSmooth,
    UnityTexture2D BiomeTable, half BiomeIndex, half Wear, half EmissionStrength,
    UnityTexture2D ConcreteColour, UnityTexture2D ConcreteNormal, UnityTexture2D LightPools, half MapSize, half4 Break,
    float4 Bite0, float4 Bite1, float4 Bite2, float4 Bite3,
    out half3 Albedo, out half Metallic, out half Smoothness, out half3 NormalOut, out half3 Emission,
    out half AmbientOcclusion, out half Alpha)
{
    float3 albedo, normal, emission;
    float metallic, smoothness, occlusion, alpha;
    BuildingRuin_float(UV, PositionWS, NormalWS, Masks, PaletteColour, PaletteEmission, PaletteMetalSmooth, BiomeTable,
        BiomeIndex, Wear, EmissionStrength, ConcreteColour, ConcreteNormal, LightPools, MapSize, Break, Bite0, Bite1, Bite2, Bite3,
        albedo, metallic, smoothness, normal, emission, occlusion, alpha);
    Albedo = albedo; Metallic = metallic; Smoothness = smoothness; NormalOut = normal; Emission = emission;
    AmbientOcclusion = occlusion; Alpha = alpha;
}

#endif
