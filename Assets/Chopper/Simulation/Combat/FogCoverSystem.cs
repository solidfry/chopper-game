using Chopper.Simulation.Visuals;
using Unity.Burst;
using Unity.Entities;
using Unity.NetCode;
using Unity.Physics.Systems;
using Unity.Transforms;

namespace Chopper.Simulation.Combat
{
    /// <summary>
    /// Server only. Each tick, from the map's fog field (<see cref="MapFog"/>) and the match weather: is each chopper hidden
    /// in a deep fog bank, and is it in a lava smoke column (<see cref="FogCover"/>). <see cref="TargetLockSystem"/>, the
    /// bots and the client HUD and radar read it. No field or no weather yet: nobody is hidden or in the heat.
    /// </summary>
    [BurstCompile]
    [WorldSystemFilter(WorldSystemFilterFlags.ServerSimulation)]
    [UpdateInGroup(typeof(PhysicsSystemGroup), OrderLast = true)]
    [UpdateAfter(typeof(ExportPhysicsWorld))]
    [UpdateBefore(typeof(TargetLockSystem))]
    public partial struct FogCoverSystem : ISystem
    {
        [BurstCompile]
        public void OnCreate(ref SystemState state)
        {
            state.RequireForUpdate<FogCover>();
        }

        [BurstCompile]
        public void OnUpdate(ref SystemState state)
        {
            var hasField = SystemAPI.TryGetSingleton<MapFog>(out var fog) && fog.Field.IsCreated;
            var weather = SystemAPI.TryGetSingleton<MatchConditions>(out var conditions) ? conditions.Weather : Conditions.DefaultWeather;
            var baseHeight = SystemAPI.TryGetSingleton<CityAtmosphere>(out var atmosphere) ? atmosphere.BaseHeight : 0f;
            var tickRate = SystemAPI.TryGetSingleton<ClientServerTickRate>(out var rates) && rates.SimulationTickRate > 0
                ? rates.SimulationTickRate
                : 60;
            var seconds = SystemAPI.TryGetSingleton<NetworkTime>(out var time) ? FogField.Seconds(time, tickRate) : 0d;

            foreach (var (cover, pose) in SystemAPI.Query<RefRW<FogCover>, RefRO<LocalToWorld>>())
            {
                var next = default(FogCover);
                if (hasField)
                {
                    ref var field = ref fog.Field.Value;
                    var position = pose.ValueRO.Position;
                    next.Hidden = FogField.Hidden(position, seconds, ref field, weather, baseHeight);
                    next.InHeat = FogField.InHeat(position, ref field);
                }
                // Write only on a change, so the ghost field is not marked dirty every tick.
                if (cover.ValueRO.Hidden != next.Hidden || cover.ValueRO.InHeat != next.InHeat) cover.ValueRW = next;
            }
        }
    }
}
