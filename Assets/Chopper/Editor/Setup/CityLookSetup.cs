using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using Object = UnityEngine.Object;

namespace Chopper.Editor.Setup
{
    /// <summary>
    /// Setup step 9, the city look (plan: light and air). On every URP renderer in use: the full-screen height fog pass
    /// (<c>Art/Shaders/CityHeightFog.shader</c>, before post processing, depth) and screen-space ambient occlusion. A
    /// post profile (<c>Data/Rendering/CityPost.asset</c>: bloom on the lights, ACES tonemapping, a little contrast and
    /// a vignette) on a Global Volume in each open match scene with a city SubScene, and post processing on its cameras. Each map's fog numbers come
    /// with the city scene (step 8). Made once, then left alone, so tuning by hand stays.
    /// Written without the editor (4 Nov 2026): check the renderer asset after the first run.
    /// </summary>
    internal static class CityLookSetup
    {
        public const string FogShader = "Hidden/Chopper/CityHeightFog";
        private const string Folder = "Assets/Chopper/Data/Rendering";
        private const string FogMaterialPath = Folder + "/CityHeightFog.mat";
        private const string ProfilePath = Folder + "/CityPost.asset";
        private const string VolumeName = "City Post Volume";
        // Internal in some URP versions: found by name.
        private const string SsaoType = "UnityEngine.Rendering.Universal.ScreenSpaceAmbientOcclusion, Unity.RenderPipelines.Universal.Runtime";
        // Volumetric fog (OccaSoftware Buto package), optional: found by name, so the editor builds without it.
        private const string ButoFeatureType = "OccaSoftware.Buto.Runtime.ButoRenderFeature, OccaSoftware.Buto.Runtime";
        // UniStorm draws its clouds only through this URP feature; without it the sky has no clouds in any weather
        // (owner, 6 Dec 2026: "no clouds when it is raining"). Found by name, like Buto.
        private const string CloudsFeatureType = "UniStorm.Utility.UniStormCloudsRendererFeature, UniStorm";
        // Draws UniStorm's cloud dome before the fog passes, so the clouds are fogged (Presentation/UniStorm/CloudDomeFeature).
        // Must come after the clouds feature in the list (same pass event: the dome reads the clouds UniStorm just drew).
        private const string DomeFeatureType = "Chopper.Presentation.Sky.CloudDomeFeature, Chopper.Presentation.UniStorm";

        public static void Apply()
        {
            var renderers = RendererDatas();
            if (renderers.Count == 0)
                Debug.LogWarning("Setup: no URP renderer found (Project Settings > Graphics / Quality). No city fog pass or SSAO.");
            var fog = EnsureFogMaterial();
            var buto = Type.GetType(ButoFeatureType);
            var clouds = Type.GetType(CloudsFeatureType);
            foreach (var data in renderers)
            {
                if (clouds != null) EnsureFeature(data, clouds, "UniStorm Clouds");
                var dome = Type.GetType(DomeFeatureType);
                if (clouds != null && dome != null) EnsureFeature(data, dome, "Chopper Cloud Dome");
                if (fog != null) EnsureFog(data, fog, buto != null);
                if (buto != null) EnsureButo(data, buto);
                EnsureSsao(data);
            }
            var profile = EnsureProfile();
            EnsureVolume(profile);
            EnsureOpaqueTexture();
            if (buto != null) ButoFogMapPatch.Apply();
            if (buto != null) ButoShadowKeywordPatch.Apply();
            EnsureFogFieldSettings();
            AssetDatabase.SaveAssets();
        }

        /// <summary>Deep fog banks and lava smoke (Simulation FogFieldSettings): made once, then left alone for tuning.
        /// Each city scene's traffic object bakes it (it loads this path when it has no link).</summary>
        public static Chopper.Simulation.Visuals.FogFieldSettings EnsureFogFieldSettings()
        {
            var path = Chopper.Simulation.Visuals.FogFieldSettings.AssetPath;
            var settings = AssetDatabase.LoadAssetAtPath<Chopper.Simulation.Visuals.FogFieldSettings>(path);
            if (settings != null) return settings;
            settings = ScriptableObject.CreateInstance<Chopper.Simulation.Visuals.FogFieldSettings>();
            Directory.CreateDirectory(Path.GetDirectoryName(path));
            AssetDatabase.CreateAsset(settings, path);
            Debug.Log($"Setup: made {path}. Reimport the city SubScenes so they bake it.");
            return settings;
        }

        /// <summary>The heat shimmer over the lava (Art/Shaders/HeatHaze.shader) reads the screen behind it: turn on the
        /// opaque texture (and the depth texture, for the soft edges) on every URP asset in use.</summary>
        private static void EnsureOpaqueTexture()
        {
            foreach (var asset in PipelineAssets())
            {
                if (asset.supportsCameraOpaqueTexture && asset.supportsCameraDepthTexture) continue;
                asset.supportsCameraOpaqueTexture = true;
                asset.supportsCameraDepthTexture = true;
                EditorUtility.SetDirty(asset);
            }
        }

        private static HashSet<UniversalRenderPipelineAsset> PipelineAssets()
        {
            var assets = new HashSet<UniversalRenderPipelineAsset>();
            if (GraphicsSettings.defaultRenderPipeline is UniversalRenderPipelineAsset main) assets.Add(main);
            for (var i = 0; i < QualitySettings.names.Length; i++)
                if (QualitySettings.GetRenderPipelineAssetAt(i) is UniversalRenderPipelineAsset level) assets.Add(level);
            return assets;
        }

        public static IEnumerable<(string Message, Object Context)> Problems()
        {
            if (Shader.Find(FogShader) == null)
                yield return ($"No '{FogShader}' shader (Art/Shaders/CityHeightFog.shader does not compile?).", null);
            foreach (var data in RendererDatas())
                if (!data.rendererFeatures.OfType<FullScreenPassRendererFeature>().Any(f => f != null && f.passMaterial != null &&
                                                                                       f.passMaterial.shader.name == FogShader))
                    yield return ($"Renderer {data.name}: no city height fog pass. Press '9. City look'.", data);
            var cloudsType = Type.GetType(CloudsFeatureType);
            if (cloudsType != null)
                foreach (var data in RendererDatas())
                    if (!data.rendererFeatures.Any(f => f != null && f.GetType() == cloudsType))
                        yield return ($"Renderer {data.name}: no UniStorm clouds feature, so the sky has no clouds. Press '9. City look'.", data);
            if (AssetDatabase.LoadAssetAtPath<VolumeProfile>(ProfilePath) == null)
                yield return ("No city post profile. Press '9. City look'.", null);
            foreach (var asset in PipelineAssets())
                if (!asset.supportsCameraOpaqueTexture)
                    yield return ($"URP asset {asset.name}: opaque texture off, so the lava has no heat shimmer. Press '9. City look'.", asset);
            if (!ButoFogMapPatch.IsPatched(out var butoPresent) && butoPresent)
                yield return ("Buto's fog shader has no fog map patch: no deep fog banks or lava smoke in the volumetric fog. Press '9. City look'.", null);
            if (!ButoShadowKeywordPatch.IsClean)
                yield return ("Buto's light shader gives a 'macro redefinition' warning (harmless). Press '9. City look'.", null);
            var fogField = AssetDatabase.LoadAssetAtPath<Chopper.Simulation.Visuals.FogFieldSettings>(Chopper.Simulation.Visuals.FogFieldSettings.AssetPath);
            if (fogField == null)
                yield return ("No fog field settings (deep fog banks, lava heat). Press '9. City look'.", null);
            else
            {
                var fieldProblems = new List<string>();
                fogField.CollectProblems(fieldProblems);
                foreach (var problem in fieldProblems) yield return ($"Fog field settings: {problem}", fogField);
            }
        }

        /// <summary>The renderer data of every URP asset in use (default and per quality level).</summary>
        private static List<ScriptableRendererData> RendererDatas()
        {
            var assets = new HashSet<UniversalRenderPipelineAsset>();
            if (GraphicsSettings.defaultRenderPipeline is UniversalRenderPipelineAsset main) assets.Add(main);
            for (var i = 0; i < QualitySettings.names.Length; i++)
                if (QualitySettings.GetRenderPipelineAssetAt(i) is UniversalRenderPipelineAsset level) assets.Add(level);
            var list = new List<ScriptableRendererData>();
            foreach (var asset in assets)
            {
                var serialized = new SerializedObject(asset);
                var array = serialized.FindProperty("m_RendererDataList");
                if (array == null) continue;
                for (var i = 0; i < array.arraySize; i++)
                    if (array.GetArrayElementAtIndex(i).objectReferenceValue is ScriptableRendererData data && !list.Contains(data))
                        list.Add(data);
            }
            return list;
        }

        private static Material EnsureFogMaterial()
        {
            var material = AssetDatabase.LoadAssetAtPath<Material>(FogMaterialPath);
            if (material != null) return material;
            var shader = Shader.Find(FogShader);
            if (shader == null)
            {
                Debug.LogWarning($"Setup: no '{FogShader}' shader yet (does Art/Shaders/CityHeightFog.shader compile?). No city fog.");
                return null;
            }
            Directory.CreateDirectory(Folder);
            material = new Material(shader) { name = "CityHeightFog" };
            AssetDatabase.CreateAsset(material, FogMaterialPath);
            return material;
        }

        /// <summary>The height fog pass. With Buto in the project it runs at BeforeRenderingTransparents, before Buto (list order):
        /// it draws only the far fog (past <c>_CityFogStart</c>) and Buto's near volumetric fog lies over it.</summary>
        private static void EnsureFog(ScriptableRendererData data, Material fog, bool beforeButo)
        {
            // Same event as Buto; features at one event run in list order, and Buto is added after this pass.
            var point = beforeButo ? FullScreenPassRendererFeature.InjectionPoint.BeforeRenderingTransparents
                : FullScreenPassRendererFeature.InjectionPoint.BeforeRenderingPostProcessing;
            var existing = data.rendererFeatures.OfType<FullScreenPassRendererFeature>().FirstOrDefault(f => f != null && f.passMaterial == fog);
            if (existing != null)
            {
                if (existing.injectionPoint != point)
                {
                    existing.injectionPoint = point;
                    EditorUtility.SetDirty(existing);
                    EditorUtility.SetDirty(data);
                }
                return;
            }
            var feature = ScriptableObject.CreateInstance<FullScreenPassRendererFeature>();
            feature.name = "City Height Fog";
            feature.passMaterial = fog;
            feature.injectionPoint = point;
            feature.fetchColorBuffer = true;
            feature.requirements = ScriptableRenderPassInput.Depth;
            AddFeature(data, feature);
        }

        /// <summary>Buto's render feature (volumetric fog near the camera; ButoFogSystem drives its settings at runtime).</summary>
        private static void EnsureButo(ScriptableRendererData data, Type type)
        {
            if (data.rendererFeatures.Any(f => f != null && f.GetType() == type)) return;
            var feature = (ScriptableRendererFeature)ScriptableObject.CreateInstance(type);
            feature.name = "Buto Volumetric Fog";
            AddFeature(data, feature);
        }

        private static void EnsureFeature(ScriptableRendererData data, Type type, string name)
        {
            if (data.rendererFeatures.Any(f => f != null && f.GetType() == type)) return;
            var feature = (ScriptableRendererFeature)ScriptableObject.CreateInstance(type);
            feature.name = name;
            AddFeature(data, feature);
        }

        private static void EnsureSsao(ScriptableRendererData data)
        {
            var type = Type.GetType(SsaoType);
            if (type == null)
            {
                Debug.LogWarning("Setup: URP Screen Space Ambient Occlusion feature type not found; add it to the renderer by hand.");
                return;
            }
            if (data.rendererFeatures.Any(f => f != null && f.GetType() == type)) return;
            var feature = (ScriptableRendererFeature)ScriptableObject.CreateInstance(type);
            feature.name = "Screen Space Ambient Occlusion";
            AddFeature(data, feature);
        }

        /// <summary>Adds a feature the way the renderer inspector does: a sub-asset, in the feature list and the id map.</summary>
        private static void AddFeature(ScriptableRendererData data, ScriptableRendererFeature feature)
        {
            AssetDatabase.AddObjectToAsset(feature, data);
            AssetDatabase.SaveAssets();
            AssetDatabase.TryGetGUIDAndLocalFileIdentifier(feature, out _, out long localId);
            var serialized = new SerializedObject(data);
            serialized.Update();
            var features = serialized.FindProperty("m_RendererFeatures");
            var map = serialized.FindProperty("m_RendererFeatureMap");
            features.arraySize++;
            features.GetArrayElementAtIndex(features.arraySize - 1).objectReferenceValue = feature;
            if (map != null)
            {
                map.arraySize++;
                map.GetArrayElementAtIndex(map.arraySize - 1).longValue = localId;
            }
            serialized.ApplyModifiedProperties();
            data.SetDirty();
            EditorUtility.SetDirty(data);
            Debug.Log($"Setup: added '{feature.name}' to renderer {data.name}.");
        }

        internal static VolumeProfile EnsureProfile()
        {
            var profile = AssetDatabase.LoadAssetAtPath<VolumeProfile>(ProfilePath);
            if (profile != null) return profile;
            Directory.CreateDirectory(Folder);
            profile = ScriptableObject.CreateInstance<VolumeProfile>();
            AssetDatabase.CreateAsset(profile, ProfilePath);

            var bloom = profile.Add<Bloom>(true);
            bloom.threshold.Override(1.0f);
            bloom.intensity.Override(0.9f);
            bloom.scatter.Override(0.72f);
            var tonemapping = profile.Add<Tonemapping>(true);
            tonemapping.mode.Override(TonemappingMode.ACES);
            var colour = profile.Add<ColorAdjustments>(true);
            colour.contrast.Override(10f);
            colour.saturation.Override(-4f);
            var vignette = profile.Add<Vignette>(true);
            vignette.intensity.Override(0.2f);
            vignette.smoothness.Override(0.45f);
            // Volume components are sub-assets of the profile.
            foreach (var component in profile.components)
            {
                component.hideFlags = HideFlags.HideInInspector | HideFlags.HideInHierarchy;
                AssetDatabase.AddObjectToAsset(component, profile);
            }
            EditorUtility.SetDirty(profile);
            return profile;
        }

        /// <summary>
        /// A Global Volume with the city profile in each open match scene that holds a city SubScene (a Volume inside
        /// the SubScene would be baked away), and post processing on that scene's cameras. Other scenes (hangar, menus)
        /// keep their own look.
        /// </summary>
        internal static void EnsureVolume(VolumeProfile profile)
        {
            var hosts = GameplaySceneSetup.SubScenesInOpenScenes()
                .Where(s => s.Path.StartsWith(CityAssets.SceneFolder + "/City", StringComparison.OrdinalIgnoreCase))
                .Select(s => s.Host).Distinct().ToArray();
            if (hosts.Length == 0)
            {
                Debug.Log("Setup: no open scene has a city SubScene, so no city post volume was added. Open the match " +
                          "scene with the city SubScene and press '9. City look' again.");
                return;
            }
            foreach (var scene in hosts)
            {
                var roots = scene.GetRootGameObjects();
                var volume = roots.SelectMany(r => r.GetComponentsInChildren<Volume>(true))
                    .FirstOrDefault(v => v.isGlobal && v.sharedProfile == profile);
                if (volume == null)
                {
                    var go = new GameObject(VolumeName);
                    SceneManager.MoveGameObjectToScene(go, scene);
                    Undo.RegisterCreatedObjectUndo(go, "Add city post volume");
                    volume = Undo.AddComponent<Volume>(go);
                    volume.isGlobal = true;
                    volume.sharedProfile = profile;
                }
                foreach (var camera in roots.SelectMany(r => r.GetComponentsInChildren<UnityEngine.Camera>(true)))
                {
                    var data = camera.GetComponent<UniversalAdditionalCameraData>();
                    if (data == null) data = Undo.AddComponent<UniversalAdditionalCameraData>(camera.gameObject);
                    Undo.RecordObject(data, "City post processing");
                    data.renderPostProcessing = true;
                    EditorUtility.SetDirty(data);
                }
                EditorSceneManager.MarkSceneDirty(scene);
                Debug.Log($"Setup: city post volume ready in scene '{scene.name}'.");
            }
        }
    }
}
