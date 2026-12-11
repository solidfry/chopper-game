using Unity.Mathematics;

namespace Chopper.Simulation.Flight
{
    /// <summary>
    /// The landed state (<see cref="ChopperFlightState.Landed"/>; owner, 11 Dec 2026). Without it the rotor carried the full
    /// weight on the ground too: nothing held a parked chopper, so a lean of 0.2 degrees slid it off its pad.
    /// Landed, the rotor carries less: the gear takes the rest of the weight, a lean no longer pushes, and the slide
    /// brakes. The pilot can still turn and aim on the ground. Collective up or boost takes off at once.
    /// Pure rules, used by <see cref="ChopperFlightSystem"/> on the server and the predicting client.
    /// </summary>
    public static class Landed
    {
        /// <summary>The gear this close to the ground (m) touches down.</summary>
        public const float TouchHeight = 0.3f;
        /// <summary>Higher than this (m) it flies again (rolled off an edge, pushed up).</summary>
        public const float LeaveHeight = 0.8f;
        /// <summary>Faster than this (m/s) it does not settle: a fast low pass is not a landing.</summary>
        public const float TouchSpeed = 3f;
        /// <summary>Pushed faster than this (m/s) it flies again.</summary>
        public const float LeaveSpeed = 6f;
        /// <summary>Collective above this takes off.</summary>
        public const float LiftOffThrust = 0.05f;
        /// <summary>Share of the hover lift the idle rotor keeps: the gear carries the rest.</summary>
        public const float RotorLift = 0.6f;
        /// <summary>How fast the slide along the ground stops, 1/s.</summary>
        public const float Brake = 5f;
        /// <summary>Leaning more than this it is not on its gear (cos 25 degrees): a roof edge, or toppled.</summary>
        private static readonly float MinUpright = math.cos(math.radians(25f));

        /// <param name="landed">The state before this step.</param>
        /// <param name="gearHeight">Gear over the ground below, m.</param>
        /// <param name="upright">Rotor axis dot world up.</param>
        public static bool Step(bool landed, float gearHeight, float upright, float speed, float thrust, bool boost)
        {
            if (thrust > LiftOffThrust || boost || upright < MinUpright) return false;
            return landed
                ? gearHeight < LeaveHeight && speed < LeaveSpeed
                : gearHeight < TouchHeight && speed < TouchSpeed;
        }

        /// <summary>The velocity after one step of the ground brake (along the ground only).</summary>
        public static float3 Slow(float3 velocity, float deltaTime)
        {
            var keep = math.exp(-Brake * deltaTime);
            return new float3(velocity.x * keep, velocity.y, velocity.z * keep);
        }
    }
}
