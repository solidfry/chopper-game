using Chopper.Simulation.Combat;
using Chopper.Simulation.Session;
using Unity.Entities;

namespace Chopper.Simulation.Match
{
    /// <summary>
    /// Tests only: <c>-noEnemies</c> on the server (editor: Chopper → Play Without Enemies) removes the turrets and the
    /// ground vehicles, which are turrets too. They are ghosts, so clients lose them as well. The same switch keeps the
    /// bots out (<see cref="Bots.ServerBotFillSystem"/>).
    /// </summary>
    [WorldSystemFilter(WorldSystemFilterFlags.ServerSimulation)]
    [UpdateInGroup(typeof(SimulationSystemGroup))]
    public partial class NoEnemiesSystem : SystemBase
    {
        public const string Switch = "-noEnemies";
        private EntityQuery _turrets;

        protected override void OnCreate()
        {
            Enabled = ServerArgs.Flag(Switch);
            _turrets = GetEntityQuery(ComponentType.ReadOnly<TurretConfig>());
            // As TurretModeSystem: only once the match is there.
            RequireForUpdate<MatchState>();
            RequireForUpdate(_turrets);
        }

        protected override void OnUpdate()
        {
            var ecb = new EntityCommandBuffer(Unity.Collections.Allocator.Temp);
            foreach (var (_, entity) in SystemAPI.Query<RefRO<TurretConfig>>().WithEntityAccess()) ecb.DestroyEntity(entity);
            ecb.Playback(EntityManager);
            ecb.Dispose();
        }
    }
}
