using System.Linq;
using Chopper.Simulation.Combat;
using Chopper.Simulation.Ground;
using Chopper.Simulation.Match;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace Chopper.Editor.Setup
{
    /// <summary>
    /// The mobile AA truck (Docs/GroundVehicleDesign.md): the PartForge hull with the pad turret's head and guns on its rear
    /// deck. A pre-spawned ghost with a kinematic body, so it moves on the server and clients see it interpolated. Kit
    /// step (5) builds the prefab; the gameplay step (4) puts one at each Capture the Nuke base.
    /// </summary>
    public static class GroundVehicleAssets
    {
        public const string PrefabPath = "Assets/Chopper/Prefabs/MobileAA.prefab";
        private const string Models = KitAssets.KitsFolder + "/Kit02/Models";
        // PartForge modules.py: AA_YAW_HEIGHT, AA_YAW_Z and TURRET_PITCH_HEIGHT.
        private const float YawHeight = 2.36f;
        private const float YawZ = -1f;
        private const float PitchHeight = 1.3f;
        private const float WheelX = 1.25f;
        private const float WheelRadius = 0.74f;
        private static readonly float[] WheelsZ = { 2.65f, 1.05f, -1.2f, -2.8f };
        private const string LightMaterialPath = KitAssets.KitsFolder + "/Kit02/Materials/Kit02_TeamLights.mat";

        /// <summary>Builds the prefab. An existing one is kept, so values tuned by hand stay: delete it to build it again.</summary>
        public static GameObject EnsurePrefab()
        {
            var existing = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath);
            if (existing != null) return EnsureMovingParts(existing);

            var hull = AssetDatabase.LoadAssetAtPath<GameObject>($"{Models}/Prop_AA_Hull.fbx");
            var headPart = AssetDatabase.LoadAssetAtPath<GameObject>($"{Models}/Prop_Turret_Head.fbx");
            var gunsPart = AssetDatabase.LoadAssetAtPath<GameObject>($"{Models}/Prop_Turret_Guns.fbx");
            if (hull == null || headPart == null || gunsPart == null)
            {
                Debug.LogWarning($"Setup: mobile AA models missing in {Models}. Run Tools/PartForge/ground_vehicle.py with --export 1.");
                return null;
            }
            var ghostType = TypeCache.GetTypesDerivedFrom<MonoBehaviour>().FirstOrDefault(t => t.Name == "GhostAuthoringComponent");
            if (ghostType == null)
            {
                Debug.LogError("Setup: GhostAuthoringComponent type not found. Is Netcode for Entities installed?");
                return null;
            }

            var root = new GameObject("MobileAA");
            try
            {
                Model(hull, root.transform);
                var head = Pivot("Head", root.transform, new Vector3(0f, YawHeight, YawZ));
                Model(headPart, head);
                var guns = Pivot("Guns", head, new Vector3(0f, PitchHeight, 0f));
                Model(gunsPart, guns);

                var box = root.AddComponent<BoxCollider>();
                box.center = new Vector3(0f, 1.95f, 0.1f);
                box.size = new Vector3(3.4f, 3.3f, 8.2f);
                // Kinematic: the drive system moves it, and a chopper cannot push it.
                var body = root.AddComponent<Rigidbody>();
                body.isKinematic = true;
                body.useGravity = false;

                var turret = new SerializedObject(root.AddComponent<TurretAuthoring>());
                turret.FindProperty("head").objectReferenceValue = head;
                turret.FindProperty("guns").objectReferenceValue = guns;
                turret.FindProperty("muzzleOffset").vector3Value = new Vector3(0f, YawHeight + PitchHeight, YawZ);
                turret.FindProperty("gunName").stringValue = "MOBILE AA";
                // Heavier than the pad turret (owner, 15 Dec 2026), but less reach and damage, a slower barrel, back much sooner.
                turret.FindProperty("maxHealth").floatValue = 100f;
                turret.FindProperty("healthPerPilot").floatValue = 25f;
                turret.FindProperty("minHealth").floatValue = 35f;
                turret.FindProperty("range").floatValue = 200f;
                turret.FindProperty("damage").floatValue = 3f;
                turret.FindProperty("falloffStart").floatValue = 120f;
                turret.FindProperty("turnRate").floatValue = 60f;
                turret.FindProperty("spread").floatValue = 2f;
                turret.FindProperty("respawnSeconds").floatValue = 90f;
                turret.ApplyModifiedPropertiesWithoutUndo();
                root.AddComponent<GroundVehicleAuthoring>();

                var ghost = new SerializedObject(root.AddComponent(ghostType));
                SetInt(ghost, "DefaultGhostMode", 0);    // Interpolated
                SetInt(ghost, "SupportedGhostModes", 1); // Interpolated only
                SetInt(ghost, "OptimizationMode", 0);    // Dynamic: it moves
                ghost.ApplyModifiedPropertiesWithoutUndo();

                System.IO.Directory.CreateDirectory(System.IO.Path.GetDirectoryName(PrefabPath));
                return EnsureMovingParts(PrefabUtility.SaveAsPrefabAsset(root, PrefabPath));
            }
            finally
            {
                Object.DestroyImmediate(root);
            }
        }

        /// <summary>One AA truck per Capture the Nuke base. Trucks that are there are kept. Returns the number added.</summary>
        internal static int EnsureInScene(Scene scene)
        {
            var there = scene.GetRootGameObjects().SelectMany(r => r.GetComponentsInChildren<GroundVehicleAuthoring>(true))
                .Select(v => TeamOf(v.GetComponent<TurretAuthoring>())).ToHashSet();
            var added = 0;
            foreach (var zone in scene.GetRootGameObjects().SelectMany(r => r.GetComponentsInChildren<NukeBaseAuthoring>(true)).ToArray())
            {
                if (there.Contains(zone.Team)) continue;
                var prefab = EnsurePrefab();
                if (prefab == null) return added;
                var truck = (GameObject)PrefabUtility.InstantiatePrefab(prefab, scene);
                Undo.RegisterCreatedObjectUndo(truck, "Add mobile AA");
                truck.name = $"MobileAA_Team{zone.Team}";
                // The server moves it to the nearest street of its patrol ring when the match map is ready.
                truck.transform.SetPositionAndRotation(zone.transform.position + zone.transform.forward * zone.Radius, zone.transform.rotation);
                var turret = new SerializedObject(truck.GetComponent<TurretAuthoring>());
                turret.FindProperty("team").intValue = zone.Team;
                turret.ApplyModifiedPropertiesWithoutUndo();
                EditorSceneManager.MarkSceneDirty(scene);
                added++;
            }
            return added;
        }

        private static byte TeamOf(TurretAuthoring turret) => (byte)new SerializedObject(turret).FindProperty("team").intValue;

        /// <summary>Adds the wheels and team lights to a prefab without them; its tuned values stay.</summary>
        private static GameObject EnsureMovingParts(GameObject prefab)
        {
            if (prefab.transform.Find("Wheels") != null) return prefab;
            var wheelPart = AssetDatabase.LoadAssetAtPath<GameObject>($"{Models}/Prop_AA_Wheel.fbx");
            var lightPart = AssetDatabase.LoadAssetAtPath<GameObject>($"{Models}/Prop_AA_Lights.fbx");
            if (wheelPart == null || lightPart == null)
            {
                Debug.LogWarning($"Setup: AA truck wheels or lights missing in {Models}. Run Tools/PartForge/ground_vehicle.py with --export 1.");
                return prefab;
            }
            var root = PrefabUtility.LoadPrefabContents(PrefabPath);
            try
            {
                var group = Pivot("Wheels", root.transform, Vector3.zero);
                var authoring = new SerializedObject(root.GetComponent<GroundVehicleAuthoring>());
                var wheels = authoring.FindProperty("wheels");
                wheels.arraySize = WheelsZ.Length * 2;
                for (var i = 0; i < wheels.arraySize; i++)
                {
                    var side = i % 2 == 0 ? 1f : -1f;
                    var pivot = Pivot($"Wheel{i}", group, new Vector3(side * WheelX, WheelRadius, WheelsZ[i / 2]));
                    Model(wheelPart, pivot);
                    // The outer face looks outward on both sides.
                    if (side < 0f) pivot.GetChild(0).localRotation = Quaternion.Euler(0f, 180f, 0f) * pivot.GetChild(0).localRotation;
                    wheels.GetArrayElementAtIndex(i).objectReferenceValue = pivot;
                }
                authoring.FindProperty("wheelRadius").floatValue = WheelRadius;

                Model(lightPart, root.transform);
                var lights = root.transform.Find(lightPart.name).GetComponentInChildren<Renderer>();
                lights.sharedMaterial = LightMaterial();
                lights.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                authoring.FindProperty("teamLights").objectReferenceValue = lights;
                authoring.ApplyModifiedPropertiesWithoutUndo();
                return PrefabUtility.SaveAsPrefabAsset(root, PrefabPath);
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }

        /// <summary>Black with a glow; the game sets the glow's colour for friend or enemy.</summary>
        private static Material LightMaterial()
        {
            var material = AssetDatabase.LoadAssetAtPath<Material>(LightMaterialPath);
            if (material != null) return material;
            material = new Material(Shader.Find("Universal Render Pipeline/Lit"));
            material.SetColor("_BaseColor", new Color(0.02f, 0.02f, 0.02f));
            material.EnableKeyword("_EMISSION");
            material.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive;
            material.SetColor("_EmissionColor", new Color(1f, 0.6f, 0.2f) * 2f);
            AssetDatabase.CreateAsset(material, LightMaterialPath);
            return material;
        }

        private static Transform Pivot(string name, Transform parent, Vector3 position)
        {
            var pivot = new GameObject(name).transform;
            pivot.SetParent(parent, false);
            pivot.localPosition = position;
            return pivot;
        }

        private static void Model(GameObject source, Transform parent)
        {
            var model = (GameObject)PrefabUtility.InstantiatePrefab(source);
            model.transform.SetParent(parent, false);
            model.transform.localPosition = Vector3.zero;
            model.transform.localRotation = Quaternion.identity;
            model.name = source.name;
        }

        private static void SetInt(SerializedObject target, string property, int value)
        {
            var p = target.FindProperty(property);
            if (p != null) p.intValue = value;
        }
    }
}
