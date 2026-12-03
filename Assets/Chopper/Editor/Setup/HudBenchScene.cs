using System.IO;
using System.Linq;
using Chopper.Editor.Tools;
using Chopper.Presentation.Audio;
using Chopper.Presentation.Bridge;
using Chopper.Presentation.Hud;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Chopper.Editor.Setup
{
    /// <summary>
    /// The HUD bench scene (owner, 3 Dec: "a scene where we can edit the HUD UI without interruptions"): a camera with a
    /// game picture behind it, the game's HUD (<see cref="SceneSetup.EnsureHud"/>) on a presentation bridge with no
    /// music, and a <see cref="HudBench"/> that feeds the HUD made-up values. No netcode, match or bots, so nothing ends
    /// or resets the HUD; UI Toolkit reloads it on each UXML or USS save while it plays. Not a game scene and not in the
    /// build. Made once (so the bench's inspector values stay); delete the scene file to make it again. Backdrop
    /// pictures: every texture in <see cref="BackdropFolder"/>.
    /// </summary>
    internal static class HudBenchScene
    {
        public const string ScenePath = "Assets/Chopper/Scenes/HudBench.unity";
        public const string BackdropFolder = "Assets/Chopper/Art/HudBench";
        private const string BackdropMaterialPath = BackdropFolder + "/HudBenchBackdrop.mat";

        /// <summary>Setup window button: asks to save open scenes, makes the scene if it is missing, and plays it.</summary>
        public static void Open()
        {
            if (EditorApplication.isPlaying)
            {
                Debug.LogWarning("HUD bench: stop play mode first.");
                return;
            }
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            if (!File.Exists(ScenePath)) Build();
            EditorSceneManager.OpenScene(ScenePath, OpenSceneMode.Single);
            var bench = Object.FindAnyObjectByType<HudBench>();
            if (bench != null) Selection.activeGameObject = bench.gameObject;
            // The HUD panel can mark the scene changed on open: save it (it is this tool's scene), so Play does not ask.
            var scene = UnityEngine.SceneManagement.SceneManager.GetActiveScene();
            if (scene.path == ScenePath && scene.isDirty) EditorSceneManager.SaveScene(scene);
            // Play from this scene, whatever the Scene Jumper's start scene is.
            SceneJumper.PlayFrom(ScenePath);
        }

        /// <summary>Makes the scene in place of the open ones (the HUD setup looks for an existing HUD in open scenes).</summary>
        public static void Build()
        {
            Directory.CreateDirectory(Path.GetDirectoryName(ScenePath)!);
            Directory.CreateDirectory(BackdropFolder);
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var config = ConfigAssets.Load();

            var cameraObject = new GameObject("Main Camera") { tag = "MainCamera" };
            cameraObject.transform.position = new Vector3(0f, 2f, 0f);
            var camera = cameraObject.AddComponent<UnityEngine.Camera>();
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(0.008f, 0.03f, 0.016f);
            camera.fieldOfView = 60f;
            camera.farClipPlane = 200f;
            cameraObject.AddComponent<AudioListener>();

            // The picture: a quad in front of the camera; the bench scales it to fill the view.
            var quad = GameObject.CreatePrimitive(PrimitiveType.Quad);
            quad.name = "Backdrop";
            Object.DestroyImmediate(quad.GetComponent<Collider>());
            quad.transform.SetParent(cameraObject.transform, false);
            quad.transform.localPosition = new Vector3(0f, 0f, 100f);
            var renderer = quad.GetComponent<MeshRenderer>();
            renderer.sharedMaterial = BackdropMaterial();
            renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            renderer.receiveShadows = false;

            var presentation = new GameObject("Presentation");
            var bridge = presentation.AddComponent<PresentationBridge>();
            bridge.Configure(config, null);
            bridge.SetMusic(MusicLibrary.Set.None);
            EditorUtility.SetDirty(bridge);
            SceneSetup.EnsureHud(config, bridge);

            var bench = new GameObject("HUD Bench").AddComponent<HudBench>();
            bench.Configure(bridge, renderer, Backdrops());
            EditorUtility.SetDirty(bench);

            EditorSceneManager.SaveScene(scene, ScenePath);
        }

        /// <summary>Unlit, so the picture shows as captured (no scene light).</summary>
        private static Material BackdropMaterial()
        {
            var material = AssetDatabase.LoadAssetAtPath<Material>(BackdropMaterialPath);
            if (material != null) return material;
            material = new Material(Shader.Find("Universal Render Pipeline/Unlit"));
            AssetDatabase.CreateAsset(material, BackdropMaterialPath);
            return material;
        }

        private static Texture2D[] Backdrops() =>
            AssetDatabase.FindAssets("t:Texture2D", new[] { BackdropFolder })
                .Select(AssetDatabase.GUIDToAssetPath)
                .OrderBy(path => path)
                .Select(AssetDatabase.LoadAssetAtPath<Texture2D>)
                .Where(texture => texture != null)
                .ToArray();
    }
}
