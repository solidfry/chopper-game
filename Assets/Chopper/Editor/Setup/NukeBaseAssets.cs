using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Chopper.Simulation.Match;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace Chopper.Editor.Setup
{
    /// <summary>
    /// The Capture the Nuke team bases (owner, 11 Dec 2026: "they don't feel like part of the map"). CityForge
    /// (Tools/CityForge/make_bases.py) builds one base per site from the city's own parts and writes
    /// <c>Art/City/&lt;kit&gt;/&lt;kit&gt;.bases.json</c>: where its dock stands, which way its gate looks, its lamps. Setup step 4
    /// places them. The models use the city's building material, so they wear, light and fog like the buildings beside
    /// them; the team colour is a second material slot.
    /// </summary>
    internal static class NukeBaseAssets
    {
        private const string CityFolder = "Assets/Chopper/Art/City";
        private const string RangeSite = "Base_Range";
        private const string RangeKit = "City01";
        private const string GlowSource = "Base_Glow";
        private const string LookName = "Look";
        private const string SolidSuffix = "_Solid";
        /// <summary>CityForge light kind of the high masts over the bays: the only base lamps that are real lights (they also
        /// light the choppers). The other lamps are painted into the city's light pool map.</summary>
        internal const string MastLight = "mast";

        [Serializable]
        internal sealed class BaseSite
        {
            public string name;
            public string kit;
            public string file;
            /// <summary>True = built for one spot of its map; false = a base for any flat ground.</summary>
            public bool placed;
            public float[] position;
            public float[] forward;
            public CityAssets.CityLight[] lights;
        }

        [Serializable]
        private sealed class BaseList
        {
            public string kit;
            public BaseSite[] bases;
        }

        private static BaseSite[] Sites(string kit) =>
            CityAssets.Load<BaseList>($"{CityFolder}/{kit}/{kit}.bases.json", out _)?.bases ?? Array.Empty<BaseSite>();

        /// <summary>The base for a team on a map: the map's own sites in team order, or the general base (Training Range,
        /// maps without sites). Null when CityForge has not exported it.</summary>
        internal static BaseSite SiteFor(string gameplayScene, byte team)
        {
            foreach (var folder in Directory.Exists(CityFolder) ? Directory.GetDirectories(CityFolder) : Array.Empty<string>())
            {
                var kit = Path.GetFileName(folder);
                if (!gameplayScene.Contains(kit, StringComparison.Ordinal)) continue;
                var own = Sites(kit).Where(s => s.placed).ToArray();
                if (team >= 1 && team <= own.Length) return own[team - 1];
            }
            var general = Sites(RangeKit).FirstOrDefault(s => s.name == RangeSite);
            if (general == null)
                Debug.LogWarning($"Setup: no {RangeSite} in {RangeKit}.bases.json. Run Tools/CityForge/make_bases.py.");
            return general;
        }

        /// <summary>Every lamp of a kit's placed bases in world space, for the city's light pool map.</summary>
        internal static IEnumerable<CityAssets.CityLight> WorldLights(string kit)
        {
            foreach (var site in Sites(kit).Where(s => s.placed))
            {
                var place = Matrix4x4.TRS(Vector(site.position), Quaternion.LookRotation(Vector(site.forward)), Vector3.one);
                foreach (var lamp in site.lights ?? Array.Empty<CityAssets.CityLight>())
                {
                    var p = place.MultiplyPoint3x4(Vector(lamp.position));
                    yield return new CityAssets.CityLight
                        { kind = lamp.kind, colour = lamp.colour, range = lamp.range, intensity = lamp.intensity, position = new[] { p.x, p.y, p.z } };
                }
            }
        }

        /// <summary>Puts the base on its site with its model, colliders and mast lights. Safe to run again.</summary>
        internal static void Place(Scene scene, NukeBaseAuthoring zone, BaseSite site, float radius)
        {
            var modelPath = $"{CityFolder}/{site.kit}/{site.file}";
            CityAssets.Remap(modelPath, BuildingMaterial(site), $"{site.kit}_Kit", TeamGlow(1), GlowSource, readable: true);
            var model = AssetDatabase.LoadAssetAtPath<GameObject>(modelPath);
            if (model == null) return;

            Undo.RecordObject(zone, "Place nuke base");
            Undo.RecordObject(zone.transform, "Place nuke base");
            zone.Radius = Mathf.Max(zone.Radius, radius);
            var position = site.placed ? Vector(site.position) : new Vector3(zone.transform.position.x, Vector(site.position).y, zone.transform.position.z);
            zone.transform.SetPositionAndRotation(position, Quaternion.LookRotation(Vector(site.forward)));
            EditorUtility.SetDirty(zone);

            var old = zone.transform.Find(LookName);
            if (old != null) Undo.DestroyObjectImmediate(old.gameObject);
            var look = (GameObject)PrefabUtility.InstantiatePrefab(model, scene);
            look.name = LookName;
            look.transform.SetParent(zone.transform, false);
            look.transform.SetLocalPositionAndRotation(Vector3.zero, Quaternion.identity);
            Undo.RegisterCreatedObjectUndo(look, "Add base look");

            // The team colour: the same model serves both teams, so the glow slot is set on the instance.
            var glow = TeamGlow(zone.Team);
            foreach (var renderer in look.GetComponentsInChildren<MeshRenderer>(true))
            {
                var materials = renderer.sharedMaterials;
                if (materials.Length < 2) continue;
                materials[1] = glow;
                renderer.sharedMaterials = materials;
            }
            SetLodHeights(look);
            // Solid: CityForge's own collision mesh (a coarse ground sheet and boxes). Not the visible mesh: a chopper
            // parked on that cost 15 ms of contact work a frame (profiled 11 Dec 2026).
            var solid = look.GetComponentsInChildren<MeshFilter>(true).FirstOrDefault(f => f.name.EndsWith(SolidSuffix, StringComparison.Ordinal));
            if (solid != null)
            {
                var mesh = solid.sharedMesh;
                var host = solid.gameObject;
                UnityEngine.Object.DestroyImmediate(host.GetComponent<MeshRenderer>());
                UnityEngine.Object.DestroyImmediate(solid);
                host.AddComponent<MeshCollider>().sharedMesh = mesh;
            }
            else Debug.LogWarning($"Setup: {site.name} has no {SolidSuffix} mesh, so the base is not solid.");

            CityAssets.SetStatic(look);
            PlaceMastLights(look.transform, site);
            EditorSceneManager.MarkSceneDirty(scene);
        }

        /// <summary>Screen heights of the LODs. The base is about 200 m wide, so the full model shows to about 350 m and the
        /// far one is never culled on the map (a base is a landmark).</summary>
        private static void SetLodHeights(GameObject look)
        {
            var group = look.GetComponentInChildren<LODGroup>(true);
            if (group == null) return;
            var heights = new[] { 0.45f, 0.14f, 0.004f };
            var lods = group.GetLODs();
            for (var i = 0; i < lods.Length && i < heights.Length; i++) lods[i].screenRelativeTransitionHeight = heights[i];
            group.SetLODs(lods);
        }

        private static void PlaceMastLights(Transform look, BaseSite site)
        {
            foreach (var lamp in (site.lights ?? Array.Empty<CityAssets.CityLight>()).Where(l => l.kind == MastLight))
            {
                var go = new GameObject("MastLight");
                go.transform.SetParent(look, false);
                go.transform.localPosition = Vector(lamp.position);
                var light = go.AddComponent<Light>();
                light.type = LightType.Point;
                light.color = ColorUtility.TryParseHtmlString(lamp.colour, out var colour) ? colour : new Color(1f, 0.72f, 0.4f);
                light.range = lamp.range;
                light.intensity = lamp.intensity * CityAssets.LightIntensityScale;
                light.shadows = LightShadows.None;
                light.lightmapBakeType = LightmapBakeType.Realtime;
            }
        }

        /// <summary>The city's building material. The general base stands on another map, so it gets a copy without the
        /// city's light pool map (that map is read by world position).</summary>
        private static Material BuildingMaterial(BaseSite site)
        {
            var folder = $"{CityFolder}/{site.kit}";
            var city = AssetDatabase.LoadAssetAtPath<Material>(CityAssets.BuildingMaterialPath(folder, site.kit));
            if (site.placed || city == null) return city;
            var path = $"{folder}/Materials/{RangeSite}.mat";
            var material = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (material == null)
            {
                material = new Material(city);
                AssetDatabase.CreateAsset(material, path);
            }
            material.CopyPropertiesFromMaterial(city);
            if (material.HasTexture("_LightPools")) material.SetTexture("_LightPools", null);
            if (material.HasFloat("_MapSize")) material.SetFloat("_MapSize", 0f);
            EditorUtility.SetDirty(material);
            return material;
        }

        private static Material TeamGlow(byte team)
        {
            var path = $"Assets/Chopper/Data/Effects/NukeBaseGlow_Team{team}.mat";
            var material = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (material != null) return material;       // tuned by hand after that
            material = new Material(Shader.Find("Universal Render Pipeline/Lit"));
            var colour = team == 1 ? new Color(0f, 0.75f, 1f) : new Color(1f, 0.06f, 0.04f);
            material.SetColor("_BaseColor", Color.black);
            material.SetColor("_EmissionColor", colour * 3f);
            material.EnableKeyword("_EMISSION");
            material.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive;
            AssetDatabase.CreateAsset(material, path);
            return material;
        }

        private static Vector3 Vector(float[] v) => CityAssets.ToVector(v);
    }
}
