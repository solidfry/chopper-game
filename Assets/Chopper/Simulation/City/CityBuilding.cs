using Unity.Entities;

namespace Chopper.Simulation.City
{
    /// <summary>How a building may break (Docs/BuildingDestructionDesign.md, section 2).</summary>
    public enum CityBuildingKind : byte
    {
        /// <summary>Blocks, slums, industry: falls to the nuke and to weapons.</summary>
        Small = 0,
        /// <summary>Falls to the nuke only.</summary>
        Tower = 1,
        /// <summary>Never falls.</summary>
        Landmark = 2,
    }

    /// <summary>
    /// One building of a city, on its own static physics body, so a ray or collision hit names the building. Street props
    /// are not buildings: they share one body.
    /// </summary>
    public struct CityBuilding : IComponentData
    {
        /// <summary>Its place in the city's layout list: the same on the server and every client.</summary>
        public ushort Id;
        public CityBuildingKind Kind;
    }
}
