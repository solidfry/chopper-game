using System;
using System.Collections.Generic;
using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;
using UnityEngine;

namespace Chopper.Simulation.Visuals
{
    /// <summary>Traffic path kinds, as CityForge writes them (<c>Tools/CityForge/cityforge/traffic.py</c>).</summary>
    public enum TrafficKind : byte
    {
        Street,
        Main,
        Highway,
        Freeway,
        Sky,
        Spiral,
        Air,
        Drone,
    }

    /// <summary>One traffic path: points along a lane or air route, and the distance along it at each point.</summary>
    public struct TrafficPath
    {
        public TrafficKind Kind;
        /// <summary>A loop: the last point joins the first.</summary>
        public bool Closed;
        /// <summary>Cruise speed, m/s.</summary>
        public float Speed;
        /// <summary>Total length, m (with the closing segment of a loop).</summary>
        public float Length;
        public BlobArray<float3> Points;
        /// <summary>Distance along the path at each point; a loop has one more (its full length, back at the start).</summary>
        public BlobArray<float> Distances;
        /// <summary>Stop lines before junctions, sorted: x = distance along the path (m), y = signal phase (0 or 1).</summary>
        public BlobArray<float2> Stops;

        public int SegmentCount => Closed ? Points.Length : Points.Length - 1;
    }

    /// <summary>A sweeping searchlight on a roof.</summary>
    public struct Searchlight
    {
        public float3 Position;
        /// <summary>Start angle (radians) and sweep speed, so no two lights move together.</summary>
        public float Phase;
        public float Speed;
        /// <summary>Linear colour (multiplies the beam material's colour).</summary>
        public float3 Colour;
    }

    /// <summary>A tower crane: the jib turns round <see cref="Pivot"/> (the mast top), swinging back and forth.</summary>
    public struct Crane
    {
        public float3 Pivot;
        /// <summary>Centre angle of the swing (radians, Unity yaw).</summary>
        public float Phase;
        /// <summary>Slew rate (radians of the sine per second).</summary>
        public float Speed;
        /// <summary>Swing each way (radians).</summary>
        public float Swing;
    }

    /// <summary>A lava centre line for the heat shimmer.</summary>
    public struct LavaPath
    {
        public BlobArray<float3> Points;
        public float Width;
    }

    public struct TrafficBlob
    {
        public BlobArray<LavaPath> Lava;
        public BlobArray<TrafficPath> Paths;
        public BlobArray<Searchlight> Searchlights;
        public BlobArray<Crane> Cranes;
        /// <summary>Floodlights under every jib: distance out along the jib (m).</summary>
        public BlobArray<float> Floods;
    }

    /// <summary>
    /// The map's cosmetic traffic: paths (blob), the vehicle meshes and the instanced material, and how much traffic
    /// to show. Baked from the city scene (Setup step 8 adds it from <c>&lt;kit&gt;.terrain.json</c> "traffic"); the
    /// client's <c>CityTrafficSystem</c> moves and draws the vehicles. Never on the server, no colliders, not networked.
    /// </summary>
    public struct CityTraffic : IComponentData
    {
        public BlobAssetReference<TrafficBlob> Paths;
        public UnityObjectRef<Mesh> Car;
        public UnityObjectRef<Mesh> Truck;
        public UnityObjectRef<Mesh> Flyer;
        public UnityObjectRef<Mesh> Drone;
        public UnityObjectRef<Material> Material;
        /// <summary>Additive LightBeam materials: the flying cars' tail-light trails and the searchlight beams.</summary>
        public UnityObjectRef<Material> Trail;
        public UnityObjectRef<Material> Beam;
        /// <summary>The cranes' turning top (Crane_Jib, LOD0).</summary>
        public UnityObjectRef<Mesh> Jib;
        /// <summary>HeatHaze material (shimmer over the lava); null on maps without lava.</summary>
        public UnityObjectRef<Material> Haze;
        public TrafficLook Look;
    }

    /// <summary>Traffic numbers, copied from <see cref="TrafficSettings"/> when the city scene bakes.</summary>
    public struct TrafficLook
    {
        /// <summary>Vehicles per km of path, by <see cref="TrafficKind"/> (index = kind).</summary>
        public FixedList64Bytes<float> PerKm;
        public float TruckShare;
        public float SpeedJitter;
        public float DrawDistance;
        public int MaxVehicles;
        public float DroneBob;
        public float FlyerBank;
        /// <summary>Open paths: vehicles grow from nothing over this distance at the start and shrink at the end (m).</summary>
        public float EndFade;
        /// <summary>Signal cycle (s): phase 0 is green for <see cref="SignalGreen"/> s from the start, phase 1 the same
        /// from the middle; the rest is red for both.</summary>
        public float SignalCycle;
        public float SignalGreen;
        public float Acceleration;
        public float Braking;
        /// <summary>Gap kept to the vehicle in front (m, nose to nose: a car length and a bit).</summary>
        public float MinGap;
        /// <summary>Flying cars' tail-light trails: seconds of flight they show (0 = none).</summary>
        public float TrailSeconds;
        public float BeamLength;
        public float BeamRadius;
        public float FloodRadius;
        /// <summary>Linear colour of the crane floodlights.</summary>
        public float3 FloodColour;
    }

    [DisallowMultipleComponent]
    public sealed class CityTrafficAuthoring : MonoBehaviour
    {
        [Serializable]
        public sealed class PathData
        {
            public TrafficKind kind;
            public bool closed;
            public float speed;
            public Vector3[] points;
            /// <summary>x = distance along the path, y = signal phase.</summary>
            public Vector2[] stops;
        }

        [Serializable]
        public sealed class LavaData
        {
            public Vector3[] points;
            public float width;
        }

        [Serializable]
        public sealed class CraneData
        {
            public Vector3 pivot;
            public float phase;
            public float speed;
            public float swing;
        }

        [Serializable]
        public sealed class SearchlightData
        {
            public Vector3 position;
            public float phase;
            public float speed;
            public Color colour = Color.white;
        }

        [SerializeField, Tooltip("Shared traffic numbers (Data/Rendering/TrafficSettings.asset). Empty: the defaults.")]
        private TrafficSettings settings;
        [SerializeField] private Mesh car;
        [SerializeField] private Mesh truck;
        [SerializeField] private Mesh flyer;
        [SerializeField] private Mesh drone;
        [SerializeField, Tooltip("The city palette material with GPU instancing on.")] private Material material;
        [SerializeField, Tooltip("LightBeam material for the flying cars' tail-light trails.")] private Material trail;
        [SerializeField, Tooltip("LightBeam material for the searchlight beams.")] private Material beam;
        [SerializeField, HideInInspector] private List<PathData> paths = new();
        [SerializeField] private List<SearchlightData> searchlights = new();
        [SerializeField] private Mesh jib;
        [SerializeField] private List<CraneData> cranes = new();
        [SerializeField] private float[] floods = Array.Empty<float>();
        [SerializeField, Tooltip("HeatHaze material for the shimmer over the lava.")] private Material haze;
        [SerializeField, HideInInspector] private List<LavaData> lava = new();
        [SerializeField, Tooltip("Deep fog banks and lava smoke (gameplay: hiding, heat). Empty: " + FogFieldSettings.AssetPath + ".")]
        private FogFieldSettings fogField;

        /// <summary>The lava lines (centre points and width): Setup keeps Capture the Nuke sites off them.</summary>
        public IReadOnlyList<LavaData> Lava => lava;

        public int PathCount => paths.Count;

        /// <summary>Editor only: used by the setup tool (CityForge import).</summary>
        public void Set(TrafficSettings trafficSettings, Mesh carMesh, Mesh truckMesh, Mesh flyerMesh, Mesh droneMesh, Material instanced,
            Material trailMaterial, Material beamMaterial, List<PathData> pathData, List<SearchlightData> lights, Mesh jibMesh,
            List<CraneData> craneData, float[] floodSpots, Material hazeMaterial, List<LavaData> lavaData)
        {
            haze = hazeMaterial;
            lava = lavaData;
            jib = jibMesh;
            cranes = craneData;
            floods = floodSpots;
            trail = trailMaterial;
            beam = beamMaterial;
            searchlights = lights;
            settings = trafficSettings;
            car = carMesh;
            truck = truckMesh;
            flyer = flyerMesh;
            drone = droneMesh;
            material = instanced;
            paths = pathData;
        }

        private sealed class Baker : Baker<CityTrafficAuthoring>
        {
            public override void Bake(CityTrafficAuthoring authoring)
            {
                var entity = GetEntity(TransformUsageFlags.None);
                BakeFogField(authoring, entity);
                if (authoring.material == null || authoring.paths == null || authoring.paths.Count == 0) return;
                if (authoring.settings != null) DependsOn(authoring.settings);
                var blob = Build(authoring.paths, authoring.searchlights, authoring.jib != null ? authoring.cranes : null, authoring.floods,
                    authoring.haze != null ? authoring.lava : null);
                AddBlobAsset(ref blob, out _);
                AddComponent(entity, new CityTraffic
                {
                    Paths = blob,
                    Car = authoring.car,
                    Truck = authoring.truck != null ? authoring.truck : authoring.car,
                    Flyer = authoring.flyer != null ? authoring.flyer : authoring.car,
                    Drone = authoring.drone != null ? authoring.drone : authoring.flyer,
                    Material = authoring.material,
                    Trail = authoring.trail,
                    Beam = authoring.beam,
                    Jib = authoring.jib,
                    Haze = authoring.haze,
                    Look = authoring.settings != null ? authoring.settings.ToLook() : TrafficSettings.DefaultLook(),
                });
            }

            /// <summary>The map's fog field (<see cref="MapFog"/>): on the server too, as hiding and heat are gameplay.</summary>
            private void BakeFogField(CityTrafficAuthoring authoring, Entity entity)
            {
                var settings = authoring.fogField;
#if UNITY_EDITOR
                if (settings == null) settings = UnityEditor.AssetDatabase.LoadAssetAtPath<FogFieldSettings>(FogFieldSettings.AssetPath);
#endif
                if (settings != null) DependsOn(settings);
                // Seed from the scene name, so each map has its own banks (the same on the server and the clients).
                var hash = (uint)authoring.gameObject.scene.name.GetHashCode();
                var seed = new float2(hash & 0xffff, hash >> 16) * 0.37f;
                var field = FogFieldSettings.Build(settings, authoring.lava, seed);
                AddBlobAsset(ref field, out _);
                AddComponent(entity, new MapFog { Field = field });
            }

            private static BlobAssetReference<TrafficBlob> Build(List<PathData> source, List<SearchlightData> lights,
                List<CraneData> craneData, float[] floodSpots, List<LavaData> lavaData)
            {
                var builder = new BlobBuilder(Allocator.Temp);
                ref var root = ref builder.ConstructRoot<TrafficBlob>();
                var usable = source.FindAll(p => p.points != null && p.points.Length >= 2);
                var paths = builder.Allocate(ref root.Paths, usable.Count);
                for (var i = 0; i < usable.Count; i++)
                {
                    var data = usable[i];
                    ref var path = ref paths[i];
                    path.Kind = data.kind;
                    path.Closed = data.closed;
                    path.Speed = math.max(0.5f, data.speed);
                    var count = data.points.Length;
                    var points = builder.Allocate(ref path.Points, count);
                    var distances = builder.Allocate(ref path.Distances, data.closed ? count + 1 : count);
                    var run = 0f;
                    for (var k = 0; k < count; k++)
                    {
                        points[k] = data.points[k];
                        if (k > 0) run += Vector3.Distance(data.points[k - 1], data.points[k]);
                        distances[k] = run;
                    }
                    if (data.closed)
                    {
                        run += Vector3.Distance(data.points[count - 1], data.points[0]);
                        distances[count] = run;
                    }
                    path.Length = math.max(run, 0.01f);
                    var stopCount = data.stops?.Length ?? 0;
                    var stops = builder.Allocate(ref path.Stops, stopCount);
                    for (var k = 0; k < stopCount; k++) stops[k] = data.stops[k];
                }
                var lightCount = lights?.Count ?? 0;
                var beams = builder.Allocate(ref root.Searchlights, lightCount);
                for (var i = 0; i < lightCount; i++)
                {
                    var linear = lights[i].colour.linear;
                    beams[i] = new Searchlight
                    {
                        Position = lights[i].position,
                        Phase = lights[i].phase,
                        Speed = lights[i].speed,
                        Colour = new float3(linear.r, linear.g, linear.b),
                    };
                }
                var craneCount = craneData?.Count ?? 0;
                var craneArray = builder.Allocate(ref root.Cranes, craneCount);
                for (var i = 0; i < craneCount; i++)
                    craneArray[i] = new Crane
                        { Pivot = craneData[i].pivot, Phase = craneData[i].phase, Speed = craneData[i].speed, Swing = craneData[i].swing };
                var lavaCount = lavaData?.Count ?? 0;
                var lavaArray = builder.Allocate(ref root.Lava, lavaCount);
                for (var i = 0; i < lavaCount; i++)
                {
                    ref var lavaPath = ref lavaArray[i];
                    lavaPath.Width = lavaData[i].width;
                    var count = lavaData[i].points?.Length ?? 0;
                    var lavaPoints = builder.Allocate(ref lavaPath.Points, count);
                    for (var k = 0; k < count; k++) lavaPoints[k] = lavaData[i].points[k];
                }
                var floodCount = floodSpots?.Length ?? 0;
                var floodArray = builder.Allocate(ref root.Floods, floodCount);
                for (var i = 0; i < floodCount; i++) floodArray[i] = floodSpots[i];
                var blob = builder.CreateBlobAssetReference<TrafficBlob>(Allocator.Persistent);
                builder.Dispose();
                return blob;
            }
        }
    }
}
