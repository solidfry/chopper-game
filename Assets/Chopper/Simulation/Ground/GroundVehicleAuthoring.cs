using Chopper.Simulation.Combat;
using Unity.Entities;
using Unity.Mathematics;
using UnityEngine;

namespace Chopper.Simulation.Ground
{
    /// <summary>
    /// Makes a turret drive: add it beside <see cref="TurretAuthoring"/>, with a kinematic Rigidbody. It patrols a ring
    /// round its team's base (team 0: round the nuke pad). Place it near there; it starts on the nearest street.
    /// </summary>
    [DisallowMultipleComponent]
    [RequireComponent(typeof(TurretAuthoring))]
    public sealed class GroundVehicleAuthoring : MonoBehaviour
    {
        [Header("Drive")]
        [SerializeField, Tooltip("Metres per second.")] private float maxSpeed = 8f;
        [SerializeField, Tooltip("Metres per second, per second.")] private float acceleration = 2.5f;
        [SerializeField, Tooltip("Metres per second, per second.")] private float braking = 6f;
        [SerializeField, Tooltip("Degrees per second.")] private float turnRate = 40f;
        [SerializeField, Range(0f, 1f), Tooltip("Share of the speed while it shoots at a target.")] private float fightSpeed = 0.4f;
        [SerializeField, Tooltip("Half the track (x) and half the wheel base (y), metres.")] private Vector2 halfFootprint = new(1.4f, 2.8f);

        [Header("Patrol")]
        [SerializeField, Tooltip("Metres outside the base zone.")] private float ringMargin = 30f;
        [SerializeField, Range(3, 16)] private int ringPoints = 8;
        [SerializeField, Tooltip("Seconds it waits at each place.")] private float waitSeconds = 4f;

        [Header("Model")]
        [SerializeField, Tooltip("Wheel pivots: they turn about their x axis.")] private Transform[] wheels;
        [SerializeField, Tooltip("Metres.")] private float wheelRadius = 0.74f;
        [SerializeField, Tooltip("Blue for a friend, red for an enemy. Its material needs emission.")] private Renderer teamLights;

        private sealed class Baker : Baker<GroundVehicleAuthoring>
        {
            public override void Bake(GroundVehicleAuthoring a)
            {
                var entity = GetEntity(TransformUsageFlags.Dynamic);
                AddComponent(entity, new GroundVehicle
                {
                    MaxSpeed = math.max(a.maxSpeed, 0f),
                    Acceleration = math.max(a.acceleration, 0.1f),
                    Braking = math.max(a.braking, 0.1f),
                    TurnRate = math.radians(math.max(a.turnRate, 1f)),
                    FightSpeed = a.fightSpeed,
                    HalfFootprint = math.max((float2)a.halfFootprint, 0.1f),
                    RingMargin = math.max(a.ringMargin, 0f),
                    RingPoints = math.max(a.ringPoints, 3),
                    WaitSeconds = math.max(a.waitSeconds, 0f),
                });
                AddComponent<GroundPost>(entity);
                AddComponent(entity, new GroundDriveState { Yaw = math.radians(a.transform.eulerAngles.y), Up = math.up() });
                AddBuffer<GroundWaypoint>(entity);
                AddComponent(entity, new GroundVehicleRig
                {
                    Lights = a.teamLights != null ? GetEntity(a.teamLights, TransformUsageFlags.Dynamic) : Entity.Null,
                    WheelRadius = math.max(a.wheelRadius, 0.05f),
                });
                var wheels = AddBuffer<GroundWheel>(entity);
                if (a.wheels == null) return;
                foreach (var wheel in a.wheels)
                    if (wheel != null) wheels.Add(new GroundWheel { Value = GetEntity(wheel, TransformUsageFlags.Dynamic) });
            }
        }
    }
}
