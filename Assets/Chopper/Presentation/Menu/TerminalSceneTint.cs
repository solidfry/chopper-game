using Chopper.Presentation.Bridge;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Chopper.Presentation.Menu
{
    /// <summary>
    /// A scene's backdrop takes the player's terminal colour (<see cref="TerminalColourOption"/>), like the UI does.
    /// <list type="bullet">
    /// <item>Volume (home screen): its channel mixer turns the city picture into one colour; this sets that colour, the
    /// bloom tint and the vignette shade from <see cref="TerminalShades.Screen"/>. Another colour than console green works
    /// on a runtime copy of the profile (the asset does not change).</item>
    /// <item>Backgrounds (hangar): each camera's clear colour becomes <see cref="TerminalShades.Dark"/>, the terminal
    /// backdrop behind the see-through panels.</item>
    /// </list>
    /// Console green keeps the scene and asset values as they are (tune them there). Added by Setup steps 7 and 11.
    /// </summary>
    public sealed class TerminalSceneTint : MonoBehaviour
    {
        [SerializeField, Tooltip("Scene presentation bridge; it owns the terminal colour option.")]
        private PresentationBridge bridge;

        [SerializeField, Tooltip("Volume with a monochrome channel mixer (home screen). Empty = the Volume on this object, if any.")]
        private Volume volume;

        [SerializeField, Tooltip("Cameras whose clear colour is the terminal backdrop (hangar).")]
        private UnityEngine.Camera[] backgrounds;

        private VolumeProfile _asset;
        private Color[] _tunedBackgrounds;
        private TerminalColourOption _option;

        /// <summary>Editor only: used by the setup tool.</summary>
        public void Configure(PresentationBridge value, Volume tinted, params UnityEngine.Camera[] cameras)
        {
            bridge = value;
            volume = tinted;
            backgrounds = cameras;
        }

        private void OnEnable()
        {
            if (volume == null) volume = GetComponent<Volume>();
            _asset = volume != null ? volume.sharedProfile : null;
            backgrounds ??= new UnityEngine.Camera[0];
            _tunedBackgrounds = new Color[backgrounds.Length];
            for (var i = 0; i < backgrounds.Length; i++)
                if (backgrounds[i] != null) _tunedBackgrounds[i] = backgrounds[i].backgroundColor;
            if (bridge == null) return;
            _option = bridge.Context.TerminalColour;
            _option.Changed += Apply;
            Apply();
        }

        private void OnDisable()
        {
            if (_option != null) _option.Changed -= Apply;
            _option = null;
        }

        private void Apply()
        {
            if (_option == null) return;
            var tuned = _option.Index == 0;
            var shades = _option.Current.Shades;
            for (var i = 0; i < backgrounds.Length; i++)
                if (backgrounds[i] != null) backgrounds[i].backgroundColor = tuned ? _tunedBackgrounds[i] : shades.Dark;
            if (volume == null || _asset == null) return;
            if (tuned)
            {
                // Back to the asset (drops the runtime copy, if any).
                volume.sharedProfile = _asset;
                return;
            }
            // Volume.profile makes a runtime copy of the shared profile the first time; later calls return that copy.
            var profile = volume.profile;
            var screen = shades.Screen;
            if (profile.TryGet<ChannelMixer>(out var mixer))
            {
                // Each output channel is the picture's brightness (0.3 R + 0.59 G + 0.11 B), scaled to the colour.
                Mix(mixer.redOutRedIn, mixer.redOutGreenIn, mixer.redOutBlueIn, screen.r);
                Mix(mixer.greenOutRedIn, mixer.greenOutGreenIn, mixer.greenOutBlueIn, screen.g);
                Mix(mixer.blueOutRedIn, mixer.blueOutGreenIn, mixer.blueOutBlueIn, screen.b);
            }
            if (profile.TryGet<Bloom>(out var bloom)) bloom.tint.value = Color.Lerp(screen, Color.white, 0.25f);
            if (profile.TryGet<Vignette>(out var vignette)) vignette.color.value = screen * 0.04f;
        }

        /// <summary>Channel mixer values are percent (100 = 1x).</summary>
        private static void Mix(ClampedFloatParameter fromRed, ClampedFloatParameter fromGreen, ClampedFloatParameter fromBlue, float scale)
        {
            fromRed.value = 30f * scale;
            fromGreen.value = 59f * scale;
            fromBlue.value = 11f * scale;
        }
    }
}
