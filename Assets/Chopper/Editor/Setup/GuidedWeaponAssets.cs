using System.Linq;
using Chopper.Simulation.Combat;
using Chopper.Simulation.Definitions;
using Chopper.Simulation.Loadout;
using UnityEditor;
using UnityEngine;

namespace Chopper.Editor.Setup
{
    /// <summary>
    /// Guided weapons and flares: the missile ghost prefab, heat-seeker definitions (air-to-air, air-to-ground), the
    /// cluster missile, the swarm pod, the flares ability, and their links to modules (Homing Missiles, new Ground Seeker, Cluster
    /// Missiles and Swarm Pod modules, Flares). Creates or links only
    /// what is missing; never overwrites tuned values.
    /// </summary>
    internal static class GuidedWeaponAssets
    {
        public const string MissilePrefabPath = "Assets/Chopper/Prefabs/GuidedMissileGhost.prefab";
        private const string Folder = LoadoutAssets.Folder;

        public const ushort HomingMissilesId = 112;
        public const ushort GroundSeekerId = 115;
        public const ushort ClusterMissilesId = 116;
        public const ushort SwarmPodId = 117;
        public const ushort GuidedRocketsId = 126;
        public const ushort SmartRocketsId = 127;
        private const ushort FlaresId = 131;
        private const ushort SmokeId = 132;

        public static void Ensure(LoadoutCatalog catalog)
        {
            if (catalog == null) return;
            var prefab = EnsureMissilePrefab();

            var airToAir = Definition<GuidedMissileDefinition>("Weapon_HeatSeekerAA", d =>
            {
                // Agile, needs a lock: a dogfight missile.
                d.Initialise(prefab, TargetClass.Air, needsLock: true, cone: 15f, range: 600f, lockSeconds: 1.2f, missileSpeed: 160f,
                    turnDegreesPerSecond: 120f, gain: 3f, fuse: 6f, direct: 45f, splash: 20f, radius: 6f, interval: 2.5f, life: 6f);
                d.SetMagazine(size: 4, reload: 12f);
                d.SetMuzzleOffset(new Vector3(1.4f, -0.8f, 1.5f));
            });
            var airToGround = Definition<GuidedMissileDefinition>("Weapon_HeatSeekerAG", d =>
            {
                // Slower and heavier; fires only with a lock (owner, 26 Nov; it used to dumb-fire).
                d.Initialise(prefab, TargetClass.Ground, needsLock: true, cone: 10f, range: 800f, lockSeconds: 1.5f, missileSpeed: 110f,
                    turnDegreesPerSecond: 60f, gain: 2f, fuse: 3f, direct: 60f, splash: 35f, radius: 9f, interval: 3f, life: 8f);
                d.SetMagazine(size: 2, reload: 14f);
                d.SetMuzzleOffset(new Vector3(1.4f, -0.8f, 1.5f));
            });
            var cluster = Definition<GuidedMissileDefinition>("Weapon_ClusterMissile", d =>
            {
                // Area denial: flies at the locked ground target (lock needed, owner 26 Nov), splits into 8 bomblets.
                d.Initialise(prefab, TargetClass.Ground, needsLock: true, cone: 12f, range: 900f, lockSeconds: 1.5f, missileSpeed: 120f,
                    turnDegreesPerSecond: 45f, gain: 2f, fuse: 3f, direct: 30f, splash: 15f, radius: 6f, interval: 5f, life: 6f);
                d.SetCluster(count: 8, distance: 60f, time: 1.8f, subSpeed: 90f, spread: 14f, subLifetime: 2.5f, direct: 20f, splash: 18f,
                    radius: 6f);
                d.SetMagazine(size: 2, reload: 16f);
                d.SetMuzzleOffset(new Vector3(1.4f, -0.8f, 1.5f));
            });
            var swarm = Definition<GuidedMissileDefinition>("Weapon_SwarmMissiles", d =>
            {
                // 10 weak, agile seekers fanned out; 3 of them ignore flares, so one flare drop does not stop a salvo.
                d.Initialise(prefab, TargetClass.Air, needsLock: true, cone: 20f, range: 500f, lockSeconds: 1f, missileSpeed: 140f,
                    turnDegreesPerSecond: 150f, gain: 3f, fuse: 4f, direct: 8f, splash: 5f, radius: 3f, interval: 6f, life: 4f);
                d.SetSalvo(count: 10, interval: 0.06f, spreadDegrees: 20f, resistance: 0.3f);
                d.SetMagazine(size: 2, reload: 18f);
                d.SetMuzzleOffset(new Vector3(1.4f, -0.8f, 1.5f));
            });
            var guided = Definition<GuidedMissileDefinition>("Weapon_GuidedRockets", d =>
            {
                // The pilot steers it: it follows the nose while the trigger is held. No lock, so no warning and no flares.
                d.Initialise(prefab, TargetClass.Air, needsLock: false, cone: 10f, range: 700f, lockSeconds: 1f, missileSpeed: 130f,
                    turnDegreesPerSecond: 70f, gain: 0f, fuse: 3f, direct: 40f, splash: 30f, radius: 6f, interval: 1.4f, life: 5f);
                d.SetSeeker(SeekerType.Aim);
                d.SetStraightLaunch(speedShare: 0.6f, boost: 0.5f);
                d.SetMagazine(size: 4, reload: 12f);
                d.SetMuzzleOffset(new Vector3(1.4f, -0.8f, 1.5f));
            });
            var smart = Definition<GuidedMissileDefinition>("Weapon_SmartRockets", d =>
            {
                // Rockets that forgive a small aim error: a quick lock helps them round, but they turn too slowly to chase.
                d.Initialise(prefab, TargetClass.Air, needsLock: false, cone: 12f, range: 450f, lockSeconds: 0.5f, missileSpeed: 170f,
                    turnDegreesPerSecond: 25f, gain: 3f, fuse: 4f, direct: 24f, splash: 18f, radius: 5f, interval: 0.5f, life: 3f);
                d.SetStraightLaunch(speedShare: 0.8f, boost: 0.3f);
                d.SetMagazine(size: 8, reload: 12f);
                d.SetMuzzleOffset(new Vector3(1.4f, -0.8f, 1.5f));
            });
            var flares = Definition<CountermeasureDefinition>("Ability_Flares", _ => { });

            // Smoke hides for longer than flares burn, but only inside the cloud, and it blinds its owner's seekers too.
            var smoke = Definition<CountermeasureDefinition>("Ability_Smoke",
                d => d.InitialiseSmoke(radius: 30f, seconds: 7f, dropCooldown: 6f, drops: 2, reload: 28f));

            Link(catalog, HomingMissilesId, m => m.Weapon == null, m => m.SetWeapon(airToAir));
            Link(catalog, FlaresId, m => m.Ability == null, m => m.SetAbility(flares));
            Link(catalog, SmokeId, m => m.Ability == null, m => m.SetAbility(smoke));
            EnsureModule(catalog, GroundSeekerId, "Ground Seeker", "Heat-seeking air-to-ground missile. Fires only with a lock.",
                "Pylon_GroundSeeker", weight: 16f, unlockLevel: 6, airToGround);
            EnsureModule(catalog, ClusterMissilesId, "Cluster Missiles", "Splits into bomblets over the target. Area denial.",
                "Pylon_ClusterMissiles", weight: 18f, unlockLevel: 8, cluster);
            EnsureModule(catalog, SwarmPodId, "Swarm Pod", "Ten micro-missiles per lock. Some ignore flares.",
                "Pylon_SwarmPod", weight: 15f, unlockLevel: 10, swarm);
            EnsureModule(catalog, GuidedRocketsId, "Guided Rockets", "Hold fire to steer them with your nose. No lock, no warning.",
                "Pylon_GuidedRockets", weight: 15f, unlockLevel: 9, guided);
            EnsureModule(catalog, SmartRocketsId, "Smart Rockets", "Fast rockets that bend a little to a locked target.",
                "Pylon_SmartRockets", weight: 13f, unlockLevel: 7, smart);
            AssetDatabase.SaveAssets();
        }

        /// <summary>A ghost with no mesh: presentation draws the missile. Owner-predicted, so the shooter predicts it.</summary>
        private static GameObject EnsureMissilePrefab()
        {
            var existing = AssetDatabase.LoadAssetAtPath<GameObject>(MissilePrefabPath);
            if (existing != null) return existing;

            var go = new GameObject("GuidedMissileGhost");
            try
            {
                go.AddComponent<GuidedMissileAuthoring>();
                var ghostType = TypeCache.GetTypesDerivedFrom<MonoBehaviour>().FirstOrDefault(t => t.Name == "GhostAuthoringComponent");
                if (ghostType == null)
                {
                    Debug.LogError("Setup: GhostAuthoringComponent type not found. Is Netcode for Entities installed?");
                    return null;
                }

                var ghost = new SerializedObject(go.AddComponent(ghostType));
                SetInt(ghost, "DefaultGhostMode", 2);    // OwnerPredicted
                SetInt(ghost, "SupportedGhostModes", 3); // All
                SetInt(ghost, "OptimizationMode", 0);    // Dynamic
                SetInt(ghost, "Importance", 10);         // Missiles matter: send them often.
                SetBool(ghost, "HasOwner", true);
                SetBool(ghost, "SupportAutoCommandTarget", false);
                ghost.ApplyModifiedPropertiesWithoutUndo();

                return PrefabUtility.SaveAsPrefabAsset(go, MissilePrefabPath);
            }
            finally
            {
                Object.DestroyImmediate(go);
            }
        }

        /// <summary>The asset, made and filled only when it is missing (tuned values are never overwritten).</summary>
        internal static T Definition<T>(string assetName, System.Action<T> initialise) where T : ScriptableObject
        {
            var path = $"{Folder}/{assetName}.asset";
            var existing = AssetDatabase.LoadAssetAtPath<T>(path);
            if (existing != null) return existing;

            var asset = ScriptableObject.CreateInstance<T>();
            initialise(asset);
            AssetDatabase.CreateAsset(asset, path);
            return asset;
        }

        internal static void Link(LoadoutCatalog catalog, ushort moduleId, System.Func<ModuleDefinition, bool> isEmpty,
            System.Action<ModuleDefinition> link)
        {
            var module = catalog.Modules.FirstOrDefault(m => m != null && m.Id == moduleId);
            if (module == null || !isEmpty(module)) return;
            link(module);
            EditorUtility.SetDirty(module);
        }

        /// <summary>A weapon module that is not in the original catalog (a pylon module if no slot is given). Returns
        /// the module, new or old.</summary>
        internal static ModuleDefinition EnsureModule(LoadoutCatalog catalog, ushort id, string displayName, string description,
            string assetName, float weight, int unlockLevel, WeaponDefinition weapon, SlotType slot = SlotType.Pylon)
        {
            var existing = catalog.Modules.FirstOrDefault(m => m != null && m.Id == id);
            if (existing != null) return existing;

            var module = ScriptableObject.CreateInstance<ModuleDefinition>();
            var stats = ModuleStats.None;
            stats.Weight = weight;
            module.Initialise(id, displayName, description, slot, stats, unlockLevel);
            module.SetWeapon(weapon);
            AssetDatabase.CreateAsset(module, $"{Folder}/{assetName}.asset");

            catalog.Initialise(catalog.Chassis.ToArray(), catalog.Modules.Append(module).ToArray());
            EditorUtility.SetDirty(catalog);
            return module;
        }

        private static void SetInt(SerializedObject target, string property, int value)
        {
            var p = target.FindProperty(property);
            if (p != null) p.intValue = value;
            else Debug.LogWarning($"Setup: GhostAuthoringComponent has no '{property}' (Netcode changed?).");
        }

        private static void SetBool(SerializedObject target, string property, bool value)
        {
            var p = target.FindProperty(property);
            if (p != null) p.boolValue = value;
            else Debug.LogWarning($"Setup: GhostAuthoringComponent has no '{property}' (Netcode changed?).");
        }
    }
}
