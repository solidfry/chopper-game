// BuildingRuin: a damaged or fallen city building (Docs/BuildingDestructionDesign.md, section 3). The same look as
// BuildingWear, plus one value per building, Break (set by CityFallSystem):
//   x = world height (m) where the building is cut off; a very large value = not cut.
//   y = damage 0..1: windows go dark, walls get soot.
//   z = heat 0..1: embers inside and at the broken edge.
//   w = height of the ruin (m): a low ruin breaks less deep.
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

void BuildingRuin_float(float2 UV, float3 PositionWS, float3 NormalWS, float4 Masks,
    UnityTexture2D PaletteColour, UnityTexture2D PaletteEmission, UnityTexture2D PaletteMetalSmooth,
    UnityTexture2D BiomeTable, float BiomeIndex, float Wear, float EmissionStrength,
    UnityTexture2D ConcreteColour, UnityTexture2D ConcreteNormal, UnityTexture2D LightPools, float MapSize, float4 Break,
    out float3 Albedo, out float Metallic, out float Smoothness, out float3 NormalOut, out float3 Emission,
    out float AmbientOcclusion, out float Alpha)
{
    BuildingWear_float(UV, PositionWS, NormalWS, Masks, PaletteColour, PaletteEmission, PaletteMetalSmooth, BiomeTable,
        BiomeIndex, Wear, EmissionStrength, ConcreteColour, ConcreteNormal, LightPools, MapSize,
        Albedo, Metallic, Smoothness, NormalOut, Emission, AmbientOcclusion);

    float3 local = TransformWorldToObject(PositionWS);
    float below = Break.x - BR_Edge(local.xz + local.y * 0.05, Break.w) - PositionWS.y;   // m under the broken edge
    Alpha = below > 0.0 ? 1.0 : 0.0;

    // Windows: most go dark, in blocks of rooms.
    float3 room = floor(local / float3(3.0, 3.4, 3.0));
    float alive = step(saturate(Break.y) * 0.97, BW_Hash(room.xz * 0.37 + room.y * 1.91));
    Emission *= alive;

    // Soot: patches that run up the walls, and more near the broken edge.
    float soot = BW_Fbm(float2(local.x + local.z, local.y * 0.35) * 0.11 + 5.0, 3);
    float edge = saturate(1.0 - below / 6.0);
    float black = saturate(smoothstep(0.35, 0.75, soot) * Break.y + edge * 0.7 * Break.y);
    Albedo *= lerp(1.0, 0.16, black);
    Smoothness *= 1.0 - 0.7 * black;

    // The inside (the back of a wall): dark rooms between bare concrete floors.
    float3 n = normalize(NormalWS);
    float3 toEye = GetWorldSpaceViewDir(PositionWS);
    if (dot(n, toEye) < 0.0)
    {
        float storey = frac(local.y / 3.4);
        float slab = step(storey, 0.13);
        float column = step(frac((local.x + local.z) / 6.2), 0.08);
        float concrete = BW_Noise(local.xz * 2.1 + local.y) * 0.08 + 0.13;
        Albedo = lerp(0.02, concrete, saturate(slab + column * 0.7)).xxx * lerp(1.0, 0.45, soot);
        Metallic = 0.0;
        Smoothness = 0.08;
        NormalOut = -n;
        Emission = 0.0;
        AmbientOcclusion = 0.6;
    }
    else
    {
        // Bare concrete where the wall broke.
        float bare = step(below, 0.45) * step(0.0, below);
        Albedo = lerp(Albedo, float3(0.27, 0.25, 0.23), bare * 0.8);
        Emission *= 1.0 - bare;
    }

    // Embers: small glowing spots near the edge that breathe slowly.
    float spot = BW_Noise(local.xz * 1.3 + local.y * 1.1) * BW_Noise(local.zy * 0.7 + 9.0);
    float breathe = 0.7 + 0.3 * sin(_Time.y * 1.7 + spot * 40.0);
    float grain = BW_Noise(local.xz * 5.0 + local.y * 4.3);
    float ember = smoothstep(0.52, 0.85, spot) * grain * saturate(1.0 - below / 7.0) * Break.z * breathe;
    Emission += float3(1.5, 0.3, 0.04) * ember;
}

void BuildingRuin_half(half2 UV, half3 PositionWS, half3 NormalWS, half4 Masks,
    UnityTexture2D PaletteColour, UnityTexture2D PaletteEmission, UnityTexture2D PaletteMetalSmooth,
    UnityTexture2D BiomeTable, half BiomeIndex, half Wear, half EmissionStrength,
    UnityTexture2D ConcreteColour, UnityTexture2D ConcreteNormal, UnityTexture2D LightPools, half MapSize, half4 Break,
    out half3 Albedo, out half Metallic, out half Smoothness, out half3 NormalOut, out half3 Emission,
    out half AmbientOcclusion, out half Alpha)
{
    float3 albedo, normal, emission;
    float metallic, smoothness, occlusion, alpha;
    BuildingRuin_float(UV, PositionWS, NormalWS, Masks, PaletteColour, PaletteEmission, PaletteMetalSmooth, BiomeTable,
        BiomeIndex, Wear, EmissionStrength, ConcreteColour, ConcreteNormal, LightPools, MapSize, Break,
        albedo, metallic, smoothness, normal, emission, occlusion, alpha);
    Albedo = albedo; Metallic = metallic; Smoothness = smoothness; NormalOut = normal; Emission = emission;
    AmbientOcclusion = occlusion; Alpha = alpha;
}

#endif
