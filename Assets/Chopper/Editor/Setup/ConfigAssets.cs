using Chopper.Presentation.Config;
using UnityEditor;
using UnityEngine;
using UnityEngine.UIElements;

namespace Chopper.Editor.Setup
{
    /// <summary>
    /// Creates or repairs every config asset and links them into the <see cref="GameConfig"/> root.
    /// Creates only what is missing; never overwrites tuned values.
    /// </summary>
    internal static class ConfigAssets
    {
        public const string GameConfigPath = "Assets/Chopper/Data/GameConfig.asset";
        private const string PanelSettingsPath = "Assets/Chopper/UI/Settings/ChopperPanelSettings.asset";
        private const string ThemePath = "Assets/Chopper/UI/Theme/ChopperRuntimeTheme.tss";
        private const string HudLayoutPath = "Assets/Chopper/UI/Hud/ChopperHud.uxml";
        private const string OptionsLayoutPath = "Assets/Chopper/UI/Options/OptionsMenu.uxml";
        private const string ResultsLayoutPath = "Assets/Chopper/UI/Results/MatchResults.uxml";
        private const string LobbyLayoutPath = "Assets/Chopper/UI/Lobby/Lobby.uxml";
        private const string CameraSettingsPath = "Assets/Chopper/Data/Camera/CameraSettings.asset";
        private const string SpeedLineShaderPath = "Assets/Chopper/Presentation/Camera/SpeedLine.shader";
        private const string VisionGlowShaderPath = "Assets/Chopper/Presentation/Camera/VisionGlow.shader";
        private const string VisionShapeShaderPath = "Assets/Chopper/Presentation/Camera/VisionShape.shader";

        public static GameConfig Load() => AssetDatabase.LoadAssetAtPath<GameConfig>(GameConfigPath);

        public static GameConfig EnsureAll()
        {
            RootScopeSetup.Ensure();
            NetcodeSettingsSetup.Ensure();
            var mixer = AudioAssets.LoadMixer();
            var catalog = LoadoutAssets.Ensure();
            GuidedWeaponAssets.Ensure(catalog);
            WeaponRosterAssets.Ensure(catalog);
            PartChainAssets.Ensure(catalog);
            IconAssets.Ensure(catalog);
            PilotAssets.Ensure(catalog);
            SocketAssets.EnsureModuleVisuals(catalog);
            var library = AudioAssets.Ensure(mixer);
            var effects = EffectsAssets.Ensure(mixer);
            var panel = EnsurePanelSettings();
            FontAssets.EnsureAll();
            FontAssets.EnsureTextSettings(panel);
            var look = HudLookAssets.Ensure();
            var cameraSettings = EnsureCameraSettings();
            var hud = AssetDatabase.LoadAssetAtPath<VisualTreeAsset>(HudLayoutPath);
            var options = AssetDatabase.LoadAssetAtPath<VisualTreeAsset>(OptionsLayoutPath);
            var music = AudioAssets.EnsureMusic();

            var config = Load();
            if (config == null)
            {
                config = ScriptableObject.CreateInstance<GameConfig>();
                System.IO.Directory.CreateDirectory(System.IO.Path.GetDirectoryName(GameConfigPath));
                AssetDatabase.CreateAsset(config, GameConfigPath);
                config.Initialise(catalog, library, effects, music, panel, hud, look, options, cameraSettings);
            }
            else
            {
                // Repair: fill only the empty slots.
                config.Initialise(
                    config.LoadoutCatalog != null ? config.LoadoutCatalog : catalog,
                    config.Audio != null ? config.Audio : library,
                    config.Effects != null ? config.Effects : effects,
                    config.Music != null ? config.Music : music,
                    config.PanelSettings != null ? config.PanelSettings : panel,
                    config.HudLayout != null ? config.HudLayout : hud,
                    config.HudLook != null ? config.HudLook : look,
                    config.OptionsLayout != null ? config.OptionsLayout : options,
                    config.Camera != null ? config.Camera : cameraSettings);
            }

            if (config.ResultsLayout == null)
                config.SetResults(AssetDatabase.LoadAssetAtPath<VisualTreeAsset>(ResultsLayoutPath));
            if (config.LobbyLayout == null)
                config.SetLobby(AssetDatabase.LoadAssetAtPath<VisualTreeAsset>(LobbyLayoutPath));

            if (config.CockpitScreensLayout == null || config.CockpitScreensPanel == null)
                config.SetCockpitScreens(
                    config.CockpitScreensLayout != null ? config.CockpitScreensLayout : CockpitScreenAssets.Layout,
                    config.CockpitScreensPanel != null ? config.CockpitScreensPanel : CockpitScreenAssets.EnsurePanel(config.PanelSettings));

            if (config.Spawn == null) config.SetSpawn(SpawnAssets.EnsureSettings());
            if (config.CockpitLight == null) config.SetCockpitLight(EnsureCockpitLight());
            // Always: an existing roster may need an upgrade.
            var bots = BotAssets.EnsureSettings(config.LoadoutCatalog);
            if (config.Bots == null) config.SetBots(bots);
            if (config.Progression == null) config.SetProgression(ProgressionAssets.EnsureSettings());

            EditorUtility.SetDirty(config);
            AssetDatabase.SaveAssets();
            TransitionAssets.Ensure(config.PanelSettings, mixer);
            return config;
        }

        /// <summary>Camera views and feel. Defaults: the tuned chase view and the old game's cockpit camera.</summary>
        private static Chopper.Presentation.Camera.CameraSettings EnsureCameraSettings()
        {
            var settings = AssetDatabase.LoadAssetAtPath<Chopper.Presentation.Camera.CameraSettings>(CameraSettingsPath);
            if (settings == null)
            {
                settings = ScriptableObject.CreateInstance<Chopper.Presentation.Camera.CameraSettings>();
                System.IO.Directory.CreateDirectory(System.IO.Path.GetDirectoryName(CameraSettingsPath));
                AssetDatabase.CreateAsset(settings, CameraSettingsPath);
            }
            if (settings.SpeedLineShader == null)
            {
                settings.SetSpeedLineShader(AssetDatabase.LoadAssetAtPath<Shader>(SpeedLineShaderPath));
                EditorUtility.SetDirty(settings);
            }
            if (settings.SunFlare == null)
            {
                settings.SetSunFlare(LensFlareAssets.EnsureSun());
                EditorUtility.SetDirty(settings);
            }
            if (settings.LensDirt == null)
            {
                settings.SetLensDirt(LensDirtTexture.Ensure());
                EditorUtility.SetDirty(settings);
            }
            if (settings.VisionGlowShader == null)
            {
                settings.SetVisionGlowShader(AssetDatabase.LoadAssetAtPath<Shader>(VisionGlowShaderPath));
                EditorUtility.SetDirty(settings);
            }
            if (settings.VisionShapeShader == null)
            {
                settings.SetVisionShapeShader(AssetDatabase.LoadAssetAtPath<Shader>(VisionShapeShaderPath));
                EditorUtility.SetDirty(settings);
            }
            // The looks of the special views go into the asset once, so they can be tuned in the inspector.
            if (settings.EnsureVisionLooks()) EditorUtility.SetDirty(settings);
            return settings;
        }

        private static PanelSettings EnsurePanelSettings()
        {
            var settings = AssetDatabase.LoadAssetAtPath<PanelSettings>(PanelSettingsPath);
            if (settings != null) return settings;

            var theme = AssetDatabase.LoadAssetAtPath<ThemeStyleSheet>(ThemePath);
            if (theme == null)
            {
                Debug.LogError($"Setup: no theme at {ThemePath}.");
                return null;
            }

            settings = ScriptableObject.CreateInstance<PanelSettings>();
            settings.themeStyleSheet = theme;
            settings.scaleMode = PanelScaleMode.ScaleWithScreenSize;
            settings.referenceResolution = new Vector2Int(1920, 1080);
            settings.screenMatchMode = PanelScreenMatchMode.MatchWidthOrHeight;
            settings.match = 0.5f;

            System.IO.Directory.CreateDirectory(System.IO.Path.GetDirectoryName(PanelSettingsPath));
            AssetDatabase.CreateAsset(settings, PanelSettingsPath);
            return settings;
        }

        /// <summary>Cockpit light: made once, then left alone for tuning.</summary>
        internal static Chopper.Presentation.Visuals.CockpitLightSettings EnsureCockpitLight()
        {
            const string path = "Assets/Chopper/Data/Camera/CockpitLightSettings.asset";
            var settings = AssetDatabase.LoadAssetAtPath<Chopper.Presentation.Visuals.CockpitLightSettings>(path);
            if (settings != null) return settings;
            settings = ScriptableObject.CreateInstance<Chopper.Presentation.Visuals.CockpitLightSettings>();
            AssetDatabase.CreateAsset(settings, path);
            return settings;
        }
    }
}
