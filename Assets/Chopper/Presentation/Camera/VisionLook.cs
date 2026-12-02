using System;
using System.Collections.Generic;
using Chopper.Simulation.Combat;
using UnityEngine;

namespace Chopper.Presentation.Camera
{
    /// <summary>
    /// How one special view looks: the screen grade (exposure, contrast, a channel mix that makes the picture one
    /// colour, grain, vignette) and the glow on marked targets. Tune on <see cref="CameraSettings"/>; a mode with no
    /// entry there uses <see cref="Default"/>.
    /// </summary>
    [Serializable]
    public sealed class VisionLook
    {
        [SerializeField] private VisionMode mode;
        [Header("Screen")]
        [SerializeField, Tooltip("Exposure change in stops. Night vision: above 0 (it sees in the dark).")] private float exposure;
        [SerializeField, Range(-100f, 100f)] private float contrast;
        [SerializeField, Tooltip("Red output = this mix of the red, green and blue input (1 = 100%).")] private Vector3 redMix = new(1f, 0f, 0f);
        [SerializeField] private Vector3 greenMix = new(0f, 1f, 0f);
        [SerializeField] private Vector3 blueMix = new(0f, 0f, 1f);
        [SerializeField, Range(0f, 1f)] private float grain;
        [SerializeField, Range(0f, 1f)] private float vignette;
        [Header("Target glow")]
        [SerializeField, ColorUsage(false, true), Tooltip("Colour of a marked target's model at full strength, and of the glow on a mark with no model (HDR: above 1 blooms).")] private Color glowColor = Color.clear;
        [SerializeField, Min(0f), Tooltip("Glow size near, metres (marks with no model: flares, rockets, blasts).")] private float glowSize = 7f;
        [SerializeField, Min(0f), Tooltip("Smallest glow size as a part of the distance, so a far target stays a visible dot.")]
        private float glowAngularSize = 0.012f;
        [SerializeField, Tooltip("On: the glow shows through walls and terrain.")] private bool throughWalls;

        public VisionMode Mode => mode;
        public float Exposure => exposure;
        public float Contrast => contrast;
        public Vector3 RedMix => redMix;
        public Vector3 GreenMix => greenMix;
        public Vector3 BlueMix => blueMix;
        public float Grain => grain;
        public float Vignette => vignette;
        public Color GlowColor => glowColor;
        public float GlowSize => glowSize;
        public float GlowAngularSize => glowAngularSize;
        public bool ThroughWalls => throughWalls;

        /// <summary>Glow size for a target at <paramref name="distance"/>, metres.</summary>
        public float GlowSizeAt(float distance) => Mathf.Max(glowSize, distance * glowAngularSize);

        /// <summary>
        /// The mark of every view that marks targets: the target's model turns blue (marks with no model, such as
        /// flares, rockets and blasts, get a small glow of it). The view's grade (channel mixer) acts on everything, the
        /// marks too: the world is made from its red and green only, and the blue input passes only into blue
        /// (<see cref="MarkPass"/>). So the world stays grey or tinted and only the marks come out blue.
        /// </summary>
        /// <param name="exposure">The view's exposure (EV): a darker view needs a stronger input for the same blue.</param>
        /// <param name="shown">Blue on screen after the grade (about 1: clear, with a little bloom; tuned in the effects
        /// bench, 2 Dec 2026).</param>
        public static Color MarkColour(float exposure, float shown = 1f) =>
            new(0.05f, 0.25f, shown / (MarkPass * Mathf.Pow(2f, exposure)));

        /// <summary>How much of the blue input reaches the blue output in a view that marks targets (world: a cool tint).</summary>
        public const float MarkPass = 0.35f;

        /// <summary>How much the blue covers the model's own colours at full strength (0..1).</summary>
        public const float MarkCover = 0.85f;

        /// <summary>The built-in look of a mode (first tuning, written without the editor).</summary>
        public static VisionLook Default(VisionMode mode) => mode switch
        {
            // Bright green from all light, heavy grain: sees in the dark, washes out in daylight.
            VisionMode.Night => new VisionLook
            {
                mode = mode, exposure = 2.2f, contrast = 10f,
                redMix = new Vector3(0.10f, 0.20f, 0.05f), greenMix = new Vector3(0.40f, 0.90f, 0.20f), blueMix = new Vector3(0.10f, 0.25f, 0.05f),
                grain = 0.6f, vignette = 0.45f,
            },
            // A dark, cool grey world. Every view that marks targets shows them the same way (owner, 2 Dec 2026: "the
            // enemy chopper should be turned blue"): the target's own model drawn again in blue (MarkColour, VisionShape).
            VisionMode.Thermal => new VisionLook
            {
                mode = mode, exposure = -0.6f, contrast = 35f,
                redMix = new Vector3(0.31f, 0.61f, 0f), greenMix = new Vector3(0.33f, 0.65f, 0f), blueMix = new Vector3(0.33f, 0.65f, MarkPass),
                grain = 0.25f, vignette = 0.3f,
                glowColor = MarkColour(-0.6f), glowSize = 7f,
            },
            // A dim violet world; what moves turns blue.
            VisionMode.Motion => new VisionLook
            {
                mode = mode, exposure = -1.2f, contrast = 20f,
                redMix = new Vector3(0.28f, 0.40f, 0f), greenMix = new Vector3(0.06f, 0.11f, 0f), blueMix = new Vector3(0.30f, 0.50f, MarkPass),
                grain = 0.35f, vignette = 0.4f,
                glowColor = MarkColour(-1.2f), glowSize = 7f,
            },
            // Very dark grey and noisy; targets turn blue, also behind walls.
            VisionMode.DeepScan => new VisionLook
            {
                mode = mode, exposure = -1.8f, contrast = 40f,
                redMix = new Vector3(0.22f, 0.44f, 0f), greenMix = new Vector3(0.22f, 0.44f, 0f), blueMix = new Vector3(0.22f, 0.44f, MarkPass),
                grain = 0.8f, vignette = 0.55f,
                // Its strong contrast lifts bright parts: a weaker input gives the same clear blue.
                glowColor = MarkColour(-1.8f, 0.45f), glowSize = 7f, throughWalls = true,
            },
            _ => new VisionLook { mode = mode },
        };
    }

    /// <summary>Marks from GameObject models: module visuals in a match, the stand-in chopper in the effects bench.</summary>
    public static class VisionShapes
    {
        /// <summary>Adds every shown mesh under <paramref name="root"/>. <paramref name="scratch"/> is the caller's list (no allocation).</summary>
        public static void AddRenderers(Transform root, float strength, List<VisionShape> into, List<MeshFilter> scratch, int max = int.MaxValue)
        {
            if (root == null || !root.gameObject.activeInHierarchy) return;
            root.GetComponentsInChildren(false, scratch);
            foreach (var filter in scratch)
            {
                var mesh = filter.sharedMesh;
                if (mesh == null || !filter.TryGetComponent<MeshRenderer>(out var meshRenderer) || !meshRenderer.enabled) continue;
                for (var subMesh = 0; subMesh < mesh.subMeshCount && into.Count < max; subMesh++)
                    into.Add(new VisionShape { Mesh = mesh, SubMesh = subMesh, LocalToWorld = filter.transform.localToWorldMatrix, Strength = strength });
            }
        }
    }

    /// <summary>One mesh part of a marked target's model, drawn again in <see cref="VisionLook.MarkColour"/>.</summary>
    public struct VisionShape
    {
        public Mesh Mesh;
        public int SubMesh;
        public Matrix4x4 LocalToWorld;
        /// <summary>0..1 (<see cref="VisionMath.Signal"/>).</summary>
        public float Strength;
    }

    /// <summary>A mark with no model (a flare, a rocket, a blast) the special view shows this frame.</summary>
    public struct VisionGlow
    {
        public Vector3 Position;
        /// <summary>0..1 (<see cref="VisionMath.Signal"/>).</summary>
        public float Strength;
    }
}
