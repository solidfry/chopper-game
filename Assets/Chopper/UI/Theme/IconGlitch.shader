// UI filter: a short signal glitch on one icon. Horizontal slices jump sideways, and a cyan and a magenta ghost stand
// beside the picture (chromatic aberration). The ghosts have fixed colours: the icons are one flat colour, so a plain
// split of the red, green and blue channels would show nothing on a red or green icon.
// UI Toolkit gives and expects premultiplied colour. Driven by IconGlitchBinding.
Shader "Hidden/Chopper/IconGlitch"
{
    Properties
    {
        _MainTex ("Texture", 2D) = "white" {}
        _Strength ("Strength", Float) = 0
        _Seed ("Seed", Float) = 0
    }
    SubShader
    {
        Cull Off ZWrite Off ZTest Always Blend Off

        Pass
        {
            CGPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "UnityCG.cginc"
            #include "UnityUIEFilter.cginc"

            sampler2D _MainTex;
            float _Strength;
            float _Seed;

            static const float Slices = 9.0;
            static const float SliceChance = 0.45;  // share of the slices that jump
            static const float SliceReach = 0.22;   // how far, as a share of the width
            static const float SplitReach = 0.085;  // ghost distance, as a share of the width

            struct Varyings
            {
                float4 vertex : SV_POSITION;
                float2 uv : TEXCOORD0;
                nointerpolation float4 rect : TEXCOORD1;
            };

            Varyings Vert(FilterVertexInput v)
            {
                Varyings o;
                o.vertex = UnityObjectToClipPos(v.vertex);
                o.uv = v.uv;
                o.rect = GetFilterUVRect(GetFilterRectIndex(v));
                return o;
            }

            float Hash(float2 p) { return frac(sin(dot(p, float2(12.9898, 78.233))) * 43758.5453); }

            // Clear outside the element: its neighbours can share the texture.
            float4 Read(float2 uv, float4 rect)
            {
                float2 inside = step(rect.xy, uv) * step(uv, rect.xy + rect.zw);
                return tex2Dlod(_MainTex, float4(uv, 0, 0)) * inside.x * inside.y;
            }

            float4 Frag(Varyings i) : SV_Target
            {
                float slice = floor((i.uv.y - i.rect.y) / max(i.rect.w, 1e-5) * Slices);
                float jump = Hash(float2(slice, _Seed)) < SliceChance ? Hash(float2(slice, _Seed + 17.0)) * 2.0 - 1.0 : 0.0;
                float2 uv = i.uv + float2(jump * SliceReach * _Strength * i.rect.z, 0);
                float2 split = float2(SplitReach * _Strength * i.rect.z, 0);

                float4 icon = Read(uv, i.rect);
                float cyan = Read(uv + split, i.rect).a;
                float magenta = Read(uv - split, i.rect).a;

                float3 ghosts = saturate(float3(0.0, 0.94, 1.0) * cyan + float3(1.0, 0.1, 0.55) * magenta);
                float ghostAlpha = max(cyan, magenta);
                float4 result = icon + float4(ghosts, ghostAlpha) * (1.0 - icon.a);
                return result;
            }
            ENDCG
        }
    }
}
