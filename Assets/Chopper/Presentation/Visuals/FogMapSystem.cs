using Chopper.Presentation.Bridge;
using Chopper.Simulation.Visuals;
using Unity.Burst;
using Unity.Collections;
using Unity.Entities;
using Unity.Jobs;
using Unity.Mathematics;
using Unity.NetCode;
using UnityEngine;

namespace Chopper.Presentation.Visuals
{
    /// <summary>
    /// Client only, cosmetic. Bakes the map's fog field (<see cref="MapFog"/>: deep fog banks of the match weather, and
    /// the lava smoke columns) into a texture round the camera, with the same maths the server uses for hiding and heat
    /// (<see cref="FogField"/>), so what you see is what hides you. Texel: r = bank amount (0..1), g = bank top (world y),
    /// b = smoke amount, a = smoke top. Globals for the shaders:
    /// <c>_ChopperFogMap</c>, <c>_ChopperFogMapRect</c> (xy = world x,z of the map's corner, zw = 1 / size),
    /// <c>_ChopperFogMapParams</c> (x = deep fog density, y = smoke density, both 1/m; z = 1 on; w = top blend, m).
    /// Readers: Buto's media shader (patched by Setup step 9) and CityHeightFog.shader (the far part).
    /// Tuning: <see cref="EnvironmentSettings.FogMap"/> (look) and the Simulation <c>FogFieldSettings</c> (where).
    /// Written without the editor (6 Dec 2026).
    /// </summary>
    [WorldSystemFilter(WorldSystemFilterFlags.ClientSimulation)]
    [UpdateInGroup(typeof(PresentationSystemGroup))]
    [UpdateAfter(typeof(EnvironmentSystem))]
    public partial class FogMapSystem : PresentationSystemBase
    {
        private static readonly int MapId = Shader.PropertyToID("_ChopperFogMap");
        private static readonly int RectId = Shader.PropertyToID("_ChopperFogMapRect");
        private static readonly int ParamsId = Shader.PropertyToID("_ChopperFogMapParams");
        private static readonly int TopId = Shader.PropertyToID("_ChopperFogMapTop");
        private static readonly int WispId = Shader.PropertyToID("_ChopperFogWisp");
        private static readonly int WispParamsId = Shader.PropertyToID("_ChopperFogWispParams");
        /// <summary>Low cloud deck amount (0..1) per texel, same square as the fog map.</summary>
        private static readonly int CloudMapId = Shader.PropertyToID("_ChopperCloudMap");
        /// <summary>x = deck density (1/m), y = deck base world height (under a thin cloud), z = thickness (m), w = sag (m).</summary>
        private static readonly int CloudDeckId = Shader.PropertyToID("_ChopperCloudDeck");

        /// <summary>Cell size of the lava grid (m). The lava does not move: its smoke is rasterised once per map.</summary>
        private const float LavaCell = 8f;
        private const int MaxLavaCells = 1024;

        private Texture2D _texture;
        private Texture2D _empty;
        private NativeArray<half4> _texels;
        private Texture2D _cloudTexture;
        private NativeArray<half> _cloudTexels;
        private Vector4 _pendingDeck;
        private NativeArray<float2> _lavaGrid;
        private BlobAssetReference<FogFieldBlob> _lavaGridField;
        private float2 _lavaCorner;
        private int2 _lavaSize;
        private JobHandle _bake;
        private bool _baking;
        private Vector4 _pendingRect;
        private Vector4 _pendingParams;
        private float _pendingTop;
        private float _lavaTop;
        private float2 _windDirection = new(1f, 0f);
        private float _nextUpdate;
        private bool _on;

        protected override void OnCreate()
        {
            base.OnCreate();
            // Compute shaders fail on an unset texture: a blank map from the start, before any city loads.
            _empty = new Texture2D(1, 1, TextureFormat.RGBAHalf, false, true) { name = "Chopper Fog Map (empty)" };
            _empty.SetPixel(0, 0, Color.clear);
            _empty.Apply(false, true);
            SetOff();
        }

        protected override void OnUpdate()
        {
            // Last update's bake ran on worker threads since then: upload it now.
            if (_baking)
            {
                _bake.Complete();
                _baking = false;
                _texture.SetPixelData(_texels, 0);
                _texture.Apply(false, false);
                _cloudTexture.SetPixelData(_cloudTexels, 0);
                _cloudTexture.Apply(false, false);
                Shader.SetGlobalTexture(MapId, _texture);
                Shader.SetGlobalTexture(CloudMapId, _cloudTexture);
                Shader.SetGlobalVector(CloudDeckId, _pendingDeck);
                Shader.SetGlobalVector(RectId, _pendingRect);
                Shader.SetGlobalVector(ParamsId, _pendingParams);
                Shader.SetGlobalFloat(TopId, _pendingTop);
                _on = true;
            }

            var look = TryGetContext(out var context) && context.Config != null && context.Config.Environment != null
                ? context.Config.Environment.FogMap
                : null;
            var camera = UnityEngine.Camera.main;
            if (look == null || camera == null || !SystemAPI.TryGetSingleton<MapFog>(out var fog) || !fog.Field.IsCreated ||
                !SystemAPI.TryGetSingleton<MatchConditions>(out var conditions))
            {
                if (_on) SetOff();
                return;
            }
            SetWisps(look);
            if (UnityEngine.Time.unscaledTime < _nextUpdate) return;
            _nextUpdate = UnityEngine.Time.unscaledTime + look.UpdateSeconds;

            ref var field = ref fog.Field.Value;
            if (_lavaGridField != fog.Field) BuildLavaGrid(fog.Field);

            var resolution = math.clamp(look.Resolution, 64, 512);
            EnsureTexture(resolution);
            var size = math.max(256f, look.Size);
            var texel = size / resolution;
            // Snap the corner to whole texels so the fog does not crawl as the camera moves.
            float3 eye = camera.transform.position;
            var corner = math.floor((eye.xz - size * 0.5f) / texel) * texel;

            var tickRate = SystemAPI.TryGetSingleton<ClientServerTickRate>(out var rates) && rates.SimulationTickRate > 0
                ? rates.SimulationTickRate
                : 60;
            var seconds = SystemAPI.TryGetSingleton<NetworkTime>(out var time) ? FogField.Seconds(time, tickRate) : 0d;
            var deck = FogField.DeckLook(ref field, conditions.Weather);
            _bake = new BakeJob
            {
                Texels = _texels,
                CloudTexels = _cloudTexels,
                Deck = deck,
                LavaGrid = _lavaGrid,
                LavaCorner = _lavaCorner,
                LavaSize = _lavaSize,
                LavaCellSize = _lavaCellSize,
                Look = FogField.Look(ref field, conditions.Weather),
                Seed = field.Seed,
                BaseHeight = SystemAPI.TryGetSingleton<CityAtmosphere>(out var atmosphere) ? atmosphere.BaseHeight : 0f,
                Seconds = seconds,
                Corner = corner,
                Texel = texel,
                Resolution = resolution,
            }.Schedule(_texels.Length, 512);
            JobHandle.ScheduleBatchedJobs();
            _baking = true;
            _pendingRect = new Vector4(corner.x, corner.y, 1f / size, 1f / size);
            _pendingParams = new Vector4(look.DeepFogDensity, look.LavaSmokeDensity, 1f, field.TopBlend);
            // Banks reach 1.2 x their depth above the base (FogField.Banks); smoke counts only when it is drawn.
            var bankLook = FogField.Look(ref field, conditions.Weather);
            if (math.lengthsq(bankLook.Wind) > 1e-4f) _windDirection = math.normalize(bankLook.Wind);
            var bankTop = bankLook.Coverage > 0f ? (SystemAPI.TryGetSingleton<CityAtmosphere>(out var air) ? air.BaseHeight : 0f) + bankLook.Depth * 1.2f
                                                 : float.MinValue;
            _pendingTop = math.max(bankTop, look.LavaSmokeDensity > 0f ? _lavaTop : float.MinValue);
            var fogBase = SystemAPI.TryGetSingleton<CityAtmosphere>(out var deckAir) ? deckAir.BaseHeight : 0f;
            var hasDeck = deck.Coverage > 0f && deck.Thickness > 0f && look.CloudDeckDensity > 0f;
            _pendingDeck = hasDeck ? new Vector4(look.CloudDeckDensity, fogBase + deck.Base, deck.Thickness, deck.Sag) : Vector4.zero;
            // The deck's highest top (a full cloud): FogField.DeckSpan.
            if (hasDeck) _pendingTop = math.max(_pendingTop, fogBase + deck.Base + deck.Thickness);
            if (!_on) Debug.Log($"[Fog] fog map on: {conditions.Weather}, {field.Lava.Length} lava pieces, {resolution}² over {size:0} m.");
        }

        /// <summary>
        /// The wisps' noise (Buto patch v2): every frame, so they move smoothly between map updates. They drift along the
        /// banks' wind, faster than the banks, and churn slowly upwards. Cosmetic: the client clock is fine.
        /// </summary>
        private void SetWisps(EnvironmentSettings.FogMapLook look)
        {
            var size = math.max(5f, look.WispSize);
            var t = (float)(UnityEngine.Time.timeAsDouble % 10000d);
            var drift = new float3(_windDirection.x, 0f, _windDirection.y) * look.WispSpeed * t + new float3(0f, -look.WispRise * t, 0f);
            var offset = drift / size;
            Shader.SetGlobalVector(WispId, new Vector4(-offset.x, -offset.y, -offset.z, 1f / size));
            Shader.SetGlobalVector(WispParamsId, new Vector4(look.RaggedTop, look.WispStrength, 0f, 0f));
        }

        /// <summary>
        /// The lava smoke (amount, top) on a fixed 8 m grid over all the lava, once per map: each piece fills only the
        /// cells round it. The per-update bake then reads one cell instead of testing every lava piece.
        /// </summary>
        private void BuildLavaGrid(BlobAssetReference<FogFieldBlob> fieldReference)
        {
            ref var field = ref fieldReference.Value;
            if (_lavaGrid.IsCreated) _lavaGrid.Dispose();
            _lavaGridField = fieldReference;
            var low = new float2(float.MaxValue);
            var high = new float2(float.MinValue);
            for (var i = 0; i < field.Lava.Length; i++)
            {
                var s = field.Lava[i];
                low = math.min(low, math.min(s.A.xz, s.B.xz) - s.HalfWidth);
                high = math.max(high, math.max(s.A.xz, s.B.xz) + s.HalfWidth);
            }
            if (field.Lava.Length == 0)
            {
                low = float2.zero;
                high = new float2(LavaCell);
            }
            var cell = math.max(LavaCell, math.cmax(high - low) / MaxLavaCells);
            _lavaSize = (int2)math.ceil((high - low) / cell) + 1;
            _lavaCorner = low;
            _lavaGrid = new NativeArray<float2>(_lavaSize.x * _lavaSize.y, Allocator.Persistent);
            new LavaGridJob
            {
                Field = fieldReference,
                Grid = _lavaGrid,
                Corner = low,
                Cell = cell,
                Size = _lavaSize,
            }.Run();
            _lavaCellSize = cell;
            _lavaTop = float.MinValue;
            for (var i = 0; i < field.Lava.Length; i++)
                _lavaTop = math.max(_lavaTop, math.max(field.Lava[i].A.y, field.Lava[i].B.y) + field.SmokeHeight);
        }

        private float _lavaCellSize = LavaCell;

        private void EnsureTexture(int resolution)
        {
            if (_texture != null && _texture.width == resolution) return;
            if (_texture != null) Object.Destroy(_texture);
            if (_texels.IsCreated) _texels.Dispose();
            _texture = new Texture2D(resolution, resolution, TextureFormat.RGBAHalf, false, true)
            {
                name = "Chopper Fog Map",
                wrapMode = TextureWrapMode.Clamp,
                filterMode = FilterMode.Bilinear,
            };
            _texels = new NativeArray<half4>(resolution * resolution, Allocator.Persistent);
            if (_cloudTexture != null) Object.Destroy(_cloudTexture);
            if (_cloudTexels.IsCreated) _cloudTexels.Dispose();
            _cloudTexture = new Texture2D(resolution, resolution, TextureFormat.RHalf, false, true)
            {
                name = "Chopper Cloud Deck Map",
                wrapMode = TextureWrapMode.Clamp,
                filterMode = FilterMode.Bilinear,
            };
            _cloudTexels = new NativeArray<half>(resolution * resolution, Allocator.Persistent);
        }

        private void SetOff()
        {
            if (_baking) _bake.Complete();
            _baking = false;
            _on = false;
            Shader.SetGlobalTexture(MapId, _empty);
            Shader.SetGlobalTexture(CloudMapId, _empty);
            Shader.SetGlobalVector(ParamsId, Vector4.zero);
            Shader.SetGlobalVector(CloudDeckId, Vector4.zero);
            Shader.SetGlobalFloat(TopId, float.MinValue);
        }

        protected override void OnDestroy()
        {
            SetOff();
            if (_texture != null) Object.Destroy(_texture);
            if (_empty != null) Object.Destroy(_empty);
            if (_texels.IsCreated) _texels.Dispose();
            if (_cloudTexture != null) Object.Destroy(_cloudTexture);
            if (_cloudTexels.IsCreated) _cloudTexels.Dispose();
            if (_lavaGrid.IsCreated) _lavaGrid.Dispose();
            base.OnDestroy();
        }

        [BurstCompile]
        private struct LavaGridJob : IJob
        {
            [ReadOnly] public BlobAssetReference<FogFieldBlob> Field;
            public NativeArray<float2> Grid;
            public float2 Corner;
            public float Cell;
            public int2 Size;

            public void Execute()
            {
                ref var field = ref Field.Value;
                for (var i = 0; i < field.Lava.Length; i++)
                {
                    var s = field.Lava[i];
                    var from = math.max((int2)math.floor((math.min(s.A.xz, s.B.xz) - s.HalfWidth - Corner) / Cell), 0);
                    var to = math.min((int2)math.ceil((math.max(s.A.xz, s.B.xz) + s.HalfWidth - Corner) / Cell), Size - 1);
                    for (var y = from.y; y <= to.y; y++)
                    for (var x = from.x; x <= to.x; x++)
                    {
                        var index = y * Size.x + x;
                        FogField.Smoke(Corner + new float2(x, y) * Cell, s, field.SmokeHeight, out var amount, out var top);
                        if (amount > Grid[index].x) Grid[index] = new float2(amount, top);
                    }
                }
            }
        }

        [BurstCompile]
        private struct BakeJob : IJobParallelFor
        {
            [WriteOnly] public NativeArray<half4> Texels;
            [WriteOnly] public NativeArray<half> CloudTexels;
            public FogDeckLook Deck;
            [ReadOnly] public NativeArray<float2> LavaGrid;
            public float2 LavaCorner;
            public int2 LavaSize;
            public float LavaCellSize;
            public FogBankLook Look;
            public float2 Seed;
            public float BaseHeight;
            public double Seconds;
            public float2 Corner;
            public float Texel;
            public int Resolution;

            public void Execute(int index)
            {
                var xz = Corner + (new float2(index % Resolution, index / Resolution) + 0.5f) * Texel;
                FogField.Banks(xz, Seconds, Look, Seed, BaseHeight, out var bank, out var bankTop);
                var cell = (int2)math.round((xz - LavaCorner) / LavaCellSize);
                var lava = math.all(cell >= 0) && math.all(cell < LavaSize) ? LavaGrid[cell.y * LavaSize.x + cell.x] : float2.zero;
                bank = FogField.ClearOverLava(bank, lava.x);
                Texels[index] = new half4((half)bank, (half)bankTop, (half)lava.x, (half)lava.y);
                CloudTexels[index] = (half)FogField.Deck(xz, Seconds, Deck, Seed);
            }
        }
    }
}
