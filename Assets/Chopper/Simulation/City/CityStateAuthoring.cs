using Unity.Collections;
using Unity.Entities;
using UnityEngine;

namespace Chopper.Simulation.City
{
    /// <summary>On the CityState ghost prefab, one in each city scene (Setup step 8). Gives <see cref="CityState"/>.</summary>
    [DisallowMultipleComponent]
    public sealed class CityStateAuthoring : MonoBehaviour
    {
        [SerializeField] private CityDamageSettings settings;

        public CityDamageSettings Settings { get => settings; set => settings = value; }

        private sealed class Baker : Baker<CityStateAuthoring>
        {
            public override void Bake(CityStateAuthoring authoring)
            {
                DependsOn(authoring.settings);
                var entity = GetEntity(TransformUsageFlags.Dynamic);
                AddComponent<CityState>(entity);
                AddComponent(entity, authoring.settings != null ? authoring.settings.Rules : CityDamageRules.Default);
                AddBuffer<CityStateBits>(entity).Resize(CityStates.Words, NativeArrayOptions.ClearMemory);
                AddBuffer<CityBite>(entity).Resize(CityBite.Slots, NativeArrayOptions.ClearMemory);
            }
        }
    }
}
