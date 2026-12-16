#if UNITY_EDITOR
using Unity.Collections;
using Unity.Entities;
using Unity.Entities.Hybrid.Baking;
using Unity.Mathematics;
using Unity.Physics;

namespace Chopper.Simulation.City
{
    /// <summary>
    /// Bake only. Cuts each building's finished collision (its boxes) at the ruin height: the same boxes, only lower, with
    /// the same filter and material. Also completes the list of render entities (a renderer with several materials bakes
    /// to several entities).
    /// </summary>
    [WorldSystemFilter(WorldSystemFilterFlags.BakingSystem)]
    [UpdateInGroup(typeof(PostBakingSystemGroup))]
    public partial class CityRuinBakingSystem : SystemBase
    {
        protected override void OnUpdate()
        {
            CompleteDependency();
            var rules = SystemAPI.TryGetSingleton<CityDamageRules>(out var baked) ? baked : CityDamageRules.Default;
            var store = World.GetExistingSystemManaged<BakingSystem>().BlobAssetStore;
            var extras = SystemAPI.GetBufferLookup<AdditionalEntitiesBakingData>(isReadOnly: true);
            foreach (var (ruin, collider, parts) in SystemAPI
                         .Query<RefRW<CityRuin>, RefRO<PhysicsCollider>, DynamicBuffer<CityBuildingPart>>()
                         .WithAll<CityBuilding>())
            {
                AddMaterialParts(parts, extras);
                var whole = collider.ValueRO.Value;
                if (!whole.IsCreated) continue;
                var top = whole.Value.CalculateAabb().Max.y;
                var cut = rules.CutHeight(top);
                var shape = CityRuinShape.Cut(whole, cut);
                if (!shape.IsCreated) continue;
                // Copies of one building share one shape.
                store.TryAdd(ref shape);
                ruin.ValueRW = new CityRuin { Whole = whole, Ruin = shape, Drop = math.max(top - cut, 0f) };
            }
        }

        private static void AddMaterialParts(DynamicBuffer<CityBuildingPart> parts, in BufferLookup<AdditionalEntitiesBakingData> extras)
        {
            var all = new NativeHashSet<Entity>(16, Allocator.Temp);
            foreach (var part in parts)
            {
                all.Add(part.Value);
                if (!extras.TryGetBuffer(part.Value, out var more)) continue;
                foreach (var extra in more) all.Add(extra.Value);
            }
            parts.Clear();
            foreach (var entity in all) parts.Add(new CityBuildingPart { Value = entity });
            all.Dispose();
        }
    }
}
#endif
