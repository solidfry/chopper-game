using Unity.Entities;
using UnityEngine;

namespace Chopper.Simulation.City
{
    /// <summary>On the root of each placed building, set by the city import (Setup step 8). Gives <see cref="CityBuilding"/>;
    /// the bake then adds the ruin's collision and the render entities (CityRuinBakingSystem).</summary>
    [DisallowMultipleComponent]
    public sealed class CityBuildingAuthoring : MonoBehaviour
    {
        [SerializeField] private int id;
        [SerializeField] private CityBuildingKind kind;

        public int Id => id;
        public CityBuildingKind Kind => kind;

        public void Set(int newId, CityBuildingKind newKind)
        {
            id = newId;
            kind = newKind;
        }

        private sealed class Baker : Baker<CityBuildingAuthoring>
        {
            public override void Bake(CityBuildingAuthoring authoring)
            {
                // None: the physics bake gives this entity its body and its transform.
                var entity = GetEntity(TransformUsageFlags.None);
                AddComponent(entity, new CityBuilding { Id = (ushort)authoring.id, Kind = authoring.kind });
                AddComponent<CityBuildingShown>(entity);
                AddComponent<CityRuin>(entity);
                var parts = AddBuffer<CityBuildingPart>(entity);
                foreach (var part in GetComponentsInChildren<MeshRenderer>())
                    parts.Add(new CityBuildingPart { Value = GetEntity(part, TransformUsageFlags.Renderable) });
            }
        }
    }
}
