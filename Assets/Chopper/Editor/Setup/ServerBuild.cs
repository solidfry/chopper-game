using System.IO;
using System.Linq;
using Chopper.Simulation;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace Chopper.Editor.Setup
{
    /// <summary>
    /// "Build Linux server" (plan section 4, Edgegap): a Linux dedicated server (headless): the boot scene
    /// (<see cref="BootScene"/>, picks the match map: <c>-map</c> or random from the map catalog's match pool) and every
    /// match-pool map scene (no catalog: the training range only),
    /// to <see cref="OutputFolder"/>, plus the Dockerfile from <c>Tools/Edgegap</c>. Needs the Unity Hub module "Linux
    /// Dedicated Server Build Support". The server makes only a server world and listens on port 7979
    /// (<see cref="ChopperBootstrap"/>).
    /// Entities builds its content only for the active platform, and switching to Linux Server changes the script
    /// defines (<c>UNITY_SERVER</c>), so the build runs in steps: switch, let the editor recompile and reload, build
    /// (<see cref="Resume"/>), switch back. The result is in the console and in <see cref="ResultFile"/>.
    /// Unity 6.6: Build Profiles → Linux Server → "Build and Run on" must not be "Local Machine" on Windows (set
    /// RemoteSSH; no device needed), or the build fails at once with 0 errors (the Entities content build refuses).
    /// </summary>
    internal static class ServerBuild
    {
        public const string OutputFolder = "Builds/LinuxServer";
        public const string ResultFile = "Builds/server_build_result.txt";
        private const string Executable = "AirwingServer.x86_64";
        private const string Dockerfile = "Tools/Edgegap/Dockerfile";
        private const string GameplayScene = "Assets/Scenes/" + ChopperBootstrap.TrainingRangeScene + ".unity";
        public const string BootScene = "Assets/Scenes/ServerBoot.unity";
        private const string PendingKey = "Chopper.ServerBuild.Pending";
        private const string ReturnTargetKey = "Chopper.ServerBuild.ReturnTarget";
        private const string ReturnSubtargetKey = "Chopper.ServerBuild.ReturnSubtarget";

        public static void BuildLinux()
        {
            if (!BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.Standalone, BuildTarget.StandaloneLinux64))
            {
                EditorUtility.DisplayDialog("Build Linux server",
                    "The Linux Dedicated Server module is not installed. Unity Hub → Installs → this editor → Add modules.", "OK");
                return;
            }
            if (EditorUtility.DisplayDialog("Build Linux server",
                    $"Build the dedicated server to {OutputFolder}? This takes several minutes: the editor switches to Linux " +
                    "Server (scripts recompile), builds, and switches back.", "Build", "Cancel"))
                Start();
        }

        /// <summary>Starts the steps (also for scripts and batch mode). Builds at once when the editor is on Linux Server already.</summary>
        public static void Start()
        {
            NetcodeSettingsSetup.EnsureServerBaking();
            if (IsOnLinuxServer())
            {
                BuildNow();
                return;
            }

            SessionState.SetBool(PendingKey, true);
            SessionState.SetInt(ReturnTargetKey, (int)EditorUserBuildSettings.activeBuildTarget);
            SessionState.SetInt(ReturnSubtargetKey, (int)EditorUserBuildSettings.standaloneBuildSubtarget);
            Debug.Log("Server build: switching to Linux Server; the build starts after the scripts reload.");
            EditorUserBuildSettings.standaloneBuildSubtarget = StandaloneBuildSubtarget.Server;
            EditorUserBuildSettings.SwitchActiveBuildTarget(NamedBuildTarget.Server, BuildTarget.StandaloneLinux64);
            // If the switch needs no reload, carry on here; else Resume runs after the reload.
            WaitToContinue();
        }

        [InitializeOnLoadMethod]
        private static void Resume()
        {
            if (SessionState.GetBool(PendingKey, false)) WaitToContinue();
        }

        /// <summary>On the update loop, not delayCall: with the editor in the background the delayCall after the switch
        /// did not run, and the build stayed pending on Linux (12 Dec, two times).</summary>
        private static void WaitToContinue()
        {
            EditorApplication.update -= ContinueWhenReady;
            EditorApplication.update += ContinueWhenReady;
        }

        private static void ContinueWhenReady()
        {
            var pending = SessionState.GetBool(PendingKey, false);
            if (pending && (EditorApplication.isCompiling || EditorApplication.isUpdating || !IsOnLinuxServer())) return;
            EditorApplication.update -= ContinueWhenReady;
            if (!pending) return;

            SessionState.EraseBool(PendingKey);
            try
            {
                BuildNow();
            }
            finally
            {
                var target = (BuildTarget)SessionState.GetInt(ReturnTargetKey, (int)BuildTarget.StandaloneWindows64);
                EditorUserBuildSettings.standaloneBuildSubtarget =
                    (StandaloneBuildSubtarget)SessionState.GetInt(ReturnSubtargetKey, (int)StandaloneBuildSubtarget.Player);
                EditorUserBuildSettings.SwitchActiveBuildTarget(BuildPipeline.GetBuildTargetGroup(target), target);
            }
        }

        /// <summary>The boot scene and the match maps; just the training range without a map catalog.</summary>
        private static string[] ServerScenes()
        {
            var catalog = AssetDatabase.LoadAssetAtPath<Chopper.Simulation.Session.MapCatalog>(MapSceneSetup.CatalogPath);
            if (catalog == null) return new[] { GameplayScene };
            var scenes = new System.Collections.Generic.List<string> { EnsureBootScene(catalog) };
            foreach (var map in catalog.Maps)
            {
                if (map == null || !map.InMatchPool) continue;
                var path = AssetDatabase.FindAssets($"t:Scene {map.Scene}")
                    .Select(AssetDatabase.GUIDToAssetPath)
                    .FirstOrDefault(p => Path.GetFileNameWithoutExtension(p) == map.Scene);
                if (path != null) scenes.Add(path);
                else Debug.LogWarning($"Server build: map scene {map.Scene} not found; the server cannot run it.");
            }
            Debug.Log($"Server build: scenes {string.Join(", ", scenes)}.");
            return scenes.ToArray();
        }

        /// <summary>The server's first scene: only a <see cref="Chopper.Simulation.Session.ServerMapLoader"/>.</summary>
        private static string EnsureBootScene(Chopper.Simulation.Session.MapCatalog catalog)
        {
            var scene = UnityEditor.SceneManagement.EditorSceneManager.NewScene(
                UnityEditor.SceneManagement.NewSceneSetup.EmptyScene, UnityEditor.SceneManagement.NewSceneMode.Additive);
            var loader = new GameObject("Server Map Loader").AddComponent<Chopper.Simulation.Session.ServerMapLoader>();
            UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(loader.gameObject, scene);
            loader.SetCatalog(catalog);
            UnityEditor.SceneManagement.EditorSceneManager.SaveScene(scene, BootScene);
            UnityEditor.SceneManagement.EditorSceneManager.CloseScene(scene, removeScene: true);
            return BootScene;
        }

        private static bool IsOnLinuxServer() =>
            EditorUserBuildSettings.activeBuildTarget == BuildTarget.StandaloneLinux64 &&
            EditorUserBuildSettings.standaloneBuildSubtarget == StandaloneBuildSubtarget.Server;

        /// <summary>
        /// Unity 6.6: the Entities content build checks the build window's *selected* subtarget (internal
        /// <c>EditorUserBuildSettings.selectedStandaloneBuildSubtarget</c>), not the active one. If it still says Player,
        /// the check wants the Linux Mono player module (not installed; only the server one is) and the build fails at
        /// once with 0 errors ("Unable to build with the current configuration"). Set it to Server before the build.
        /// </summary>
        private static void SelectServerSubtarget()
        {
            var property = typeof(EditorUserBuildSettings).GetProperty("selectedStandaloneBuildSubtarget",
                System.Reflection.BindingFlags.Static | System.Reflection.BindingFlags.Public |
                System.Reflection.BindingFlags.NonPublic);
            if (property != null && property.CanWrite) property.SetValue(null, StandaloneBuildSubtarget.Server);
            else Debug.LogWarning("Server build: cannot set the selected subtarget; if the build fails at once, select Linux Server in Build Profiles.");
        }

        /// <summary>
        /// Takes features whose script is not in the server (Chopper.Presentation.UniStorm: <c>UNISTORM_PRESENT</c> is a client
        /// define) out of the loaded renderers. URP's shader stripping does not skip them: 12 Dec, the build stopped with a
        /// NullReferenceException in RenderingLayerUtils and "Failed: 0 error(s)". Memory only: the assets are not marked
        /// changed, and the switch back to the client target loads them again.
        /// </summary>
        private static void DropClientOnlyRendererFeatures()
        {
            foreach (var guid in AssetDatabase.FindAssets($"t:{nameof(UnityEngine.Rendering.Universal.ScriptableRendererData)}", new[] { "Assets" }))
            {
                var path = AssetDatabase.GUIDToAssetPath(guid);
                var renderer = AssetDatabase.LoadAssetAtPath<UnityEngine.Rendering.Universal.ScriptableRendererData>(path);
                if (renderer == null) continue;
                var dropped = renderer.rendererFeatures.RemoveAll(feature => feature == null);
                if (dropped > 0) Debug.Log($"Server build: left {dropped} client-only renderer feature(s) out of {path}.");
            }
        }

        private static void BuildNow()
        {
            Directory.CreateDirectory(OutputFolder);
            SelectServerSubtarget();
            BuildChecks.Prepare();
            // Entities makes a folder named after the product; "Airwing: Nitro" has a ':' that Windows paths cannot hold.
            // The server never shows its name, so build it without the colon and put the name back after.
            var productName = PlayerSettings.productName;
            BuildReport report;
            try
            {
                PlayerSettings.productName = productName.Replace(":", "");
                DropClientOnlyRendererFeatures();
                report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
                {
                    scenes = ServerScenes(),
                    locationPathName = Path.Combine(OutputFolder, Executable),
                    target = BuildTarget.StandaloneLinux64,
                    subtarget = (int)StandaloneBuildSubtarget.Server,
                    options = BuildOptions.None,
                });
            }
            finally
            {
                // Saved: the build wrote the changed name to ProjectSettings.asset.
                PlayerSettings.productName = productName;
                // The build leaves an empty entry in the preloaded assets; drop it.
                var preloaded = new System.Collections.Generic.List<Object>(PlayerSettings.GetPreloadedAssets());
                if (preloaded.RemoveAll(a => a == null) > 0) PlayerSettings.SetPreloadedAssets(preloaded.ToArray());
                AssetDatabase.SaveAssets();
            }

            var summary = report.summary;
            var result = $"{BuildChecks.Word(summary)}: {summary.totalErrors} error(s), {summary.totalSize / (1024f * 1024f):0} MB, {summary.totalTime.TotalSeconds:0} s";
            File.WriteAllText(ResultFile, result);
            if (BuildChecks.Good(summary))
            {
                File.Copy(Dockerfile, Path.Combine(OutputFolder, "Dockerfile"), overwrite: true);
                File.Copy(Dockerfile + "/../.dockerignore", Path.Combine(OutputFolder, ".dockerignore"), overwrite: true);
                Debug.Log($"Server build: {result} → {summary.outputPath}. Dockerfile copied; see {Dockerfile} for the push steps.");
            }
            else
            {
                Debug.LogError($"Server build {result}. See the errors above.");
            }
        }
    }
}
