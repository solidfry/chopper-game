// A marked target in a special view (thermal, kinetic, deep scan; see VisionEffects), drawn again over itself in one
// colour (owner, 2 Dec 2026: "the enemy chopper should be turned blue", for every view that marks targets): a solid
// fill with brighter edges, so the shape of the chopper reads. Unlit and with no fog, so it shows through haze. HDR
// colour feeds bloom. _ZTest Always = seen through walls (deep scan).
Shader "Hidden/Chopper/VisionShape"
{
    Properties
    {
        [HDR] _Color ("Colour (alpha = cover)", Color) = (0.5, 1.6, 6, 0.85)
        _Rim ("Edge brightness", Range(0, 4)) = 1.6
        [Enum(UnityEngine.Rendering.CompareFunction)] _ZTest ("Depth test", Float) = 4
    }
    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent+50" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }
        // Premultiplied: the fill covers the model's own colours, the edges add light.
        Blend One OneMinusSrcAlpha
        ZWrite Off
        ZTest [_ZTest]
        Cull Back

        Pass
        {
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                half _Rim;
                float _ZTest;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 normalWS : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
            };

            Varyings Vert(Attributes input)
            {
                Varyings output;
                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.normalWS = TransformObjectToWorldNormal(input.normalOS);
                return output;
            }

            half4 Frag(Varyings input) : SV_Target
            {
                float3 normal = normalize(input.normalWS);
                float3 toEye = normalize(GetWorldSpaceViewDir(input.positionWS));
                half edge = 1.0h - saturate((half)abs(dot(normal, toEye)));
                edge *= edge;
                half cover = saturate(_Color.a);
                half3 colour = _Color.rgb * (0.6h + _Rim * edge);
                return half4(colour * cover, cover);
            }
            ENDHLSL
        }
    }
}
