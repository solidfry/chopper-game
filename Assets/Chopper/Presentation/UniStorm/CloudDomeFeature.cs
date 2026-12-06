using UniStorm.Utility;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.Universal;

namespace Chopper.Presentation.Sky
{
    /// <summary>
    /// Draws UniStorm's cloud dome right after the skybox (and after UniStorm's own cloud pass, which renders the
    /// clouds into the dome's texture: keep this feature below "UniStorm Clouds" in the renderer list), so the city
    /// height fog and Buto, both before transparents, fog the clouds like the sky behind them. UniStorm draws the dome
    /// as a transparent (queue 2600): after the fog, so the clouds showed crisp over hazy towers (owner, 6 Dec 2026).
    /// An opaque queue does not work: the skybox is drawn after opaques and covers the dome (it writes no depth).
    /// The dome's own draw is off (<see cref="UniStormEnvironmentDriver"/> sets forceRenderingOff); without this feature
    /// in the renderer the driver leaves it on. Setup step 9 adds the feature. Written without the editor (6 Dec 2026).
    /// </summary>
    public sealed class CloudDomeFeature : ScriptableRendererFeature
    {
        private sealed class DomePass : ScriptableRenderPass
        {
            public Mesh Mesh;
            public Material Material;
            public Matrix4x4 Matrix;

            private sealed class PassData
            {
                public Mesh Mesh;
                public Material Material;
                public Matrix4x4 Matrix;
            }

            public DomePass() => renderPassEvent = RenderPassEvent.AfterRenderingSkybox;

            public override void RecordRenderGraph(RenderGraph renderGraph, ContextContainer frameData)
            {
                if (Mesh == null || Material == null) return;
                var resources = frameData.Get<UniversalResourceData>();
                using var builder = renderGraph.AddRasterRenderPass<PassData>("Chopper Cloud Dome", out var data);
                data.Mesh = Mesh;
                data.Material = Material;
                data.Matrix = Matrix;
                builder.SetRenderAttachment(resources.activeColorTexture, 0);
                builder.SetRenderAttachmentDepth(resources.activeDepthTexture, AccessFlags.Read);
                builder.AllowPassCulling(false);
                builder.SetRenderFunc(static (PassData pass, RasterGraphContext context) =>
                    context.cmd.DrawMesh(pass.Mesh, pass.Matrix, pass.Material, 0, 0));
            }
        }

        private DomePass _pass;
        private UniStormClouds _clouds;
        private MeshFilter _mesh;
        private Renderer _renderer;

        public override void Create() => _pass = new DomePass();

        public override void AddRenderPasses(ScriptableRenderer renderer, ref RenderingData renderingData)
        {
            if (!Application.isPlaying || renderingData.cameraData.cameraType != CameraType.Game) return;
            if (_clouds == null)
            {
                _clouds = FindAnyObjectByType<UniStormClouds>();
                if (_clouds == null) return;
                _mesh = _clouds.GetComponent<MeshFilter>();
                _renderer = _clouds.GetComponent<Renderer>();
            }
            if (_mesh == null || _renderer == null || !_clouds.isActiveAndEnabled) return;
            _pass.Mesh = _mesh.sharedMesh;
            _pass.Material = _renderer.sharedMaterial;
            _pass.Matrix = _clouds.transform.localToWorldMatrix;
            renderer.EnqueuePass(_pass);
        }
    }
}
