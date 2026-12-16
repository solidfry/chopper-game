using Unity.Burst;
using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;
using Unity.Physics;
using UnityEngine;

namespace Chopper.Simulation.City
{
    /// <summary>
    /// Server and clients: gives each building the collision of its state in <see cref="CityStateBits"/>. It only swaps two
    /// shapes made in the bake, and the body stays, so the bots' flight map and the trucks' street map stay valid. When no
    /// state changed it writes nothing (a write rebuilds the tree of static bodies).
    /// Runs after the prediction group (netcode puts that first), so a new shape counts from the next tick.
    /// </summary>
    [BurstCompile]
    [WorldSystemFilter(WorldSystemFilterFlags.ServerSimulation | WorldSystemFilterFlags.ClientSimulation)]
    [UpdateInGroup(typeof(SimulationSystemGroup))]
    public partial struct CityRuinSystem : ISystem
    {
        /// <summary>The state goes to the log when it has been quiet this long (s).</summary>
        private const float LogSeconds = 1f;

        private double _logAt;

        private struct Change
        {
            public Entity Entity;
            public CityBuildingState State;
            public bool Live;
            public bool NewShape;
        }

        [BurstCompile]
        public void OnCreate(ref SystemState state)
        {
            state.RequireForUpdate<CityState>();
            state.RequireForUpdate<CityBuilding>();
        }

        [BurstCompile]
        public void OnUpdate(ref SystemState state)
        {
            if (SystemAPI.GetSingleton<CityState>().Ready == 0) return;
            var bits = SystemAPI.GetSingletonBuffer<CityStateBits>(isReadOnly: true);
            var changes = new NativeList<Change>(Allocator.Temp);
            foreach (var (building, shown, entity) in SystemAPI
                         .Query<RefRO<CityBuilding>, RefRO<CityBuildingShown>>().WithEntityAccess())
            {
                var wanted = CityStates.Get(bits, building.ValueRO.Id);
                var now = shown.ValueRO;
                if (now.Known && now.State == wanted) continue;
                changes.Add(new Change
                {
                    Entity = entity, State = wanted, Live = now.Known,
                    NewShape = (now.State == CityBuildingState.Ruin) != (wanted == CityBuildingState.Ruin),
                });
            }

            var time = SystemAPI.Time.ElapsedTime;
            if (changes.Length == 0)
            {
                if (_logAt > 0 && time >= _logAt)
                {
                    _logAt = 0;
                    Report(ref state, bits);
                }
                return;
            }

            foreach (var change in changes)
            {
                SystemAPI.SetComponent(change.Entity, new CityBuildingShown { State = change.State, Known = true, Live = change.Live });
                if (change.State != CityBuildingState.Whole || change.Live) _logAt = time + LogSeconds;
                if (!change.NewShape) continue;
                var ruin = SystemAPI.GetComponent<CityRuin>(change.Entity);
                var shape = change.State == CityBuildingState.Ruin ? ruin.Ruin : ruin.Whole;
                if (shape.IsCreated) SystemAPI.SetComponent(change.Entity, new PhysicsCollider { Value = shape });
            }
        }

        /// <summary>One line per world: the same check number on the server and a client = the same city.</summary>
        private void Report(ref SystemState state, in DynamicBuffer<CityStateBits> bits)
        {
            int ruins = 0, damaged = 0;
            foreach (var shown in SystemAPI.Query<RefRO<CityBuildingShown>>())
            {
                if (shown.ValueRO.State == CityBuildingState.Ruin) ruins++;
                else if (shown.ValueRO.State == CityBuildingState.Damaged) damaged++;
            }
            var check = 0u;
            for (var i = 0; i < bits.Length; i++) check = math.hash(new uint2(check, bits[i].Value));
            var server = state.WorldUnmanaged.IsServer() ? 1 : 0;
            Debug.Log($"[City] server {server}: {ruins} ruins, {damaged} damaged, check {check}.");
        }
    }
}
