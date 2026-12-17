using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UIElements;

namespace Chopper.Editor.Setup
{
    /// <summary>
    /// The one editor entry point for project setup: create/repair config, set up the chopper prefab and the open
    /// scene, and validate everything in one list. Add new systems' setup steps and checks here.
    /// </summary>
    internal sealed class ChopperSetupWindow : EditorWindow
    {
        private ScrollView _problems;
        private Label _summary;

        [MenuItem("Chopper/Setup", priority = 0)]
        private static void Open() => GetWindow<ChopperSetupWindow>("Chopper Setup");

        private void CreateGUI()
        {
            var root = rootVisualElement;
            root.style.paddingLeft = root.style.paddingRight = root.style.paddingTop = 8;

            root.Add(new Label("Steps") { style = { unityFontStyleAndWeight = FontStyle.Bold } });
            root.Add(new Button(() => Do(() => ConfigAssets.EnsureAll())) { text = "1. Create / repair config" });
            root.Add(new Button(() => Do(() => PrefabSetup.Apply(ConfigAssets.Load()))) { text = "2. Set up chopper prefab" });
            root.Add(new Button(() => Do(() => SceneSetup.Apply(ConfigAssets.Load()))) { text = "3. Set up open scene" });
            root.Add(new Button(() => Do(GameplaySceneSetup.Apply)) { text = "4. Set up gameplay subscene" });
            root.Add(new Button(() => Do(KitAssets.EnsureAll)) { text = "5. Import part kits (PartForge)" });
            root.Add(new Button(() => Do(() => KitChassis.EnsureAll(ConfigAssets.Load()))) { text = "6. Build chassis from kit" });
            root.Add(new Button(() => Do(() => HangarSetup.Apply(ConfigAssets.Load()))) { text = "7. Build hangar" });
            root.Add(new Button(() => Do(CityAssets.EnsureAll)) { text = "8. Import city (CityForge)" });
            root.Add(new Button(() => Do(CityLookSetup.Apply)) { text = "9. City look (fog, SSAO, bloom)" });
            root.Add(new Button(() => Do(() => MapSceneSetup.Apply(ConfigAssets.Load()))) { text = "10. City match scenes (light, probes)" });
            root.Add(new Button(() => Do(() => HomeSetup.Apply(ConfigAssets.Load()))) { text = "11. Build home screen (main menu)" });
            root.Add(new Button(() => Do(() =>
            {
                var config = ConfigAssets.EnsureAll();
                PrefabSetup.Apply(config);
                SceneSetup.Apply(config);
                GameplaySceneSetup.Apply();
                KitAssets.EnsureAll();
                KitChassis.EnsureAll(config);
                HangarSetup.Apply(config);
                CityAssets.EnsureAll();
                CityLookSetup.Apply();
                MapSceneSetup.Apply(config);
                HomeSetup.Apply(config);
                TextureBudget.EnsureAll();
            })) { text = "Do all" });

            var configRow = new Button(() =>
            {
                var config = ConfigAssets.Load();
                if (config != null) { Selection.activeObject = config; EditorGUIUtility.PingObject(config); }
            }) { text = "Select game config" };
            root.Add(configRow);
            root.Add(new Button(SkinPreviewScene.Open) { text = "Open skin preview scene" });
            root.Add(new Button(EffectsBenchScene.Open) { text = "Open effects bench scene" });
            root.Add(new Button(WeaponReviewScene.Open) { text = "Open weapon review scene" });
            root.Add(new Button(HudBenchScene.Open) { text = "Open HUD bench scene" });
            root.Add(new Button(() =>
            {
                if (EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo() && System.IO.File.Exists(HangarSetup.ScenePath))
                    EditorSceneManager.OpenScene(HangarSetup.ScenePath);
            }) { text = "Open hangar scene" });
            root.Add(new Button(() => Do(TextureBudget.EnsureAll)) { text = "Texture budget (build size)" });
            root.Add(new Button(ServerBuild.BuildLinux) { text = "Build Linux server (Edgegap)" });
            root.Add(new Button(ClientBuild.BuildWindows) { text = "Build Windows client (test)" });
            root.Add(new Button(ClientBuild.BuildWindowsPlaytest) { text = "Build Windows client (playtest)" });

            root.Add(new Label("Problems") { style = { unityFontStyleAndWeight = FontStyle.Bold, marginTop = 10 } });
            root.Add(new Button(Validate) { text = "Validate" });
            _summary = new Label();
            root.Add(_summary);
            _problems = new ScrollView { style = { flexGrow = 1 } };
            root.Add(_problems);

            Validate();
        }

        private void Do(System.Action step)
        {
            step();
            Validate();
        }

        private void Validate()
        {
            _problems.Clear();
            var problems = SetupValidator.Run();
            _summary.text = problems.Count == 0 ? "No problems found." : $"{problems.Count} problem(s). Click one to select its asset.";

            foreach (var problem in problems)
            {
                var box = new HelpBox(problem.Message, HelpBoxMessageType.Warning);
                var context = problem.Context;
                if (context != null)
                    box.RegisterCallback<ClickEvent>(_ => { Selection.activeObject = context; EditorGUIUtility.PingObject(context); });
                _problems.Add(box);
            }
        }
    }
}
