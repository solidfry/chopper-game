using System;
using UnityEngine;
using Object = UnityEngine.Object;

namespace Chopper.Presentation.Bridge
{
    /// <summary>
    /// A runtime copy of a tuned accent material (unlit <c>_BaseColor</c>, for example the hangar wireframe) whose colour
    /// follows the player's terminal colour: the hue of <see cref="TerminalShades.Mid"/> at the tuned brightness
    /// (<see cref="TerminalPalette.Recolour"/>; HDR glow is kept). Console green uses the tuned colour. The asset does not
    /// change. Dispose it with its owner.
    /// </summary>
    public sealed class TerminalMaterial : IDisposable
    {
        private static readonly int BaseColorId = Shader.PropertyToID("_BaseColor");

        private readonly Material _source;
        private readonly TerminalColourOption _option;

        public TerminalMaterial(Material source, TerminalColourOption option)
        {
            _source = source;
            _option = option;
            if (source == null) return;
            Material = new Material(source) { name = source.name + " (terminal)", hideFlags = HideFlags.DontSave };
            if (_option != null) _option.Changed += Apply;
            Apply();
        }

        /// <summary>The copy to render with (null when there is no source).</summary>
        public Material Material { get; }

        public void Dispose()
        {
            if (_option != null) _option.Changed -= Apply;
            if (Material != null) Object.Destroy(Material);
        }

        private void Apply()
        {
            if (Material == null || !_source.HasProperty(BaseColorId)) return;
            var tuned = _source.GetColor(BaseColorId);
            var colour = _option == null || _option.Index == 0 ? tuned : TerminalPalette.Recolour(tuned, _option.Current.Shades);
            Material.SetColor(BaseColorId, colour);
        }
    }
}
