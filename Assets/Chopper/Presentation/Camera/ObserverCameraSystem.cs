using System.Collections.Generic;
using Chopper.Presentation.Bridge;
using Chopper.Simulation.Combat;
using Chopper.Simulation.Flight;
using Chopper.Simulation.Ground;
using Chopper.Simulation.Session;
using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;
using Unity.Physics;
using Unity.Transforms;
using UnityEngine.InputSystem;

namespace Chopper.Presentation.Camera
{
    /// <summary>
    /// A spectator's camera (<see cref="ObserveMatch"/>): circles one chopper or ground vehicle and changes the subject
    /// by itself (<see cref="ObserverDirector"/>). Keys: left and right arrow = other subject, V = ground vehicles only,
    /// space = change by itself on or off. Test windows: <c>-watch vehicles</c> starts on the ground vehicles.
    /// </summary>
    [WorldSystemFilter(WorldSystemFilterFlags.ClientSimulation)]
    [UpdateInGroup(typeof(PresentationSystemGroup))]
    public partial class ObserverCameraSystem : PresentationSystemBase
    {
        private const float ChopperDistance = 30f, ChopperHeight = 9f;
        private const float VehicleDistance = 13f, VehicleHeight = 5f;
        /// <summary>Degrees per second round the subject.</summary>
        private const float CircleSpeed = 8f;
        /// <summary>The view stays this far in front of a wall, metres.</summary>
        private const float WallGap = 0.6f;

        private readonly ObserverDirector _director = new();
        private readonly List<ObserverSubject> _subjects = new();
        private float _yaw;

        protected override void OnCreate()
        {
            base.OnCreate();
            RequireForUpdate<ObserveMatch>();
            RequireForUpdate<NetworkStreamInGame>();
            RequireForUpdate<PhysicsWorldSingleton>();
            _director.VehiclesOnly = ServerArgs.String("-watch") == "vehicles";
        }

        protected override void OnUpdate()
        {
            if (!TryGetContext(out var context) || context.CameraRig == null || !context.CameraRig.enabled) return;

            _subjects.Clear();
            foreach (var (pose, wreck, entity) in SystemAPI.Query<RefRO<LocalToWorld>, RefRO<Wreck>>()
                         .WithAll<ChopperFlightState>().WithEntityAccess())
                if (!wreck.ValueRO.Active)
                    _subjects.Add(new ObserverSubject { Entity = entity, Kind = ObserverSubjectKind.Chopper, Position = pose.ValueRO.Position });
            foreach (var (pose, entity) in SystemAPI.Query<RefRO<LocalToWorld>>().WithAll<GroundVehicleRig>().WithEntityAccess())
                _subjects.Add(new ObserverSubject { Entity = entity, Kind = ObserverSubjectKind.GroundVehicle, Position = pose.ValueRO.Position });

            var step = 0;
            var keys = Keyboard.current;
            if (keys != null && !context.MenuOpen)
            {
                if (keys.rightArrowKey.wasPressedThisFrame) step = 1;
                if (keys.leftArrowKey.wasPressedThisFrame) step = -1;
                if (step != 0) _director.Auto = false;
                if (keys.spaceKey.wasPressedThisFrame) _director.Auto = !_director.Auto;
                if (keys.vKey.wasPressedThisFrame) _director.VehiclesOnly = !_director.VehiclesOnly;
            }

            var deltaTime = UnityEngine.Time.deltaTime;
            context.Observing = _director.Pick(_subjects, step, deltaTime, out var subject, out var cut);
            if (!context.Observing) return;

            var vehicle = subject.Kind == ObserverSubjectKind.GroundVehicle;
            _yaw += math.radians(CircleSpeed) * deltaTime;
            var target = subject.Position + new float3(0f, vehicle ? 1.5f : 0f, 0f);
            var offset = math.mul(quaternion.RotateY(_yaw), new float3(0f, 0f, vehicle ? VehicleDistance : ChopperDistance));
            offset.y = vehicle ? VehicleHeight : ChopperHeight;
            context.CameraRig.Watch(target, ClearEye(target, offset), cut, deltaTime);
        }

        /// <summary>The eye, pulled in to the near side of a wall. Choppers and vehicles do not block it.</summary>
        private float3 ClearEye(float3 target, float3 offset)
        {
            var world = SystemAPI.GetSingleton<PhysicsWorldSingleton>().PhysicsWorld;
            var ray = new RaycastInput { Start = target, End = target + offset, Filter = CollisionFilter.Default };
            var hits = new NativeList<RaycastHit>(8, Allocator.Temp);
            var share = 1f;
            if (world.CastRay(ray, ref hits))
                foreach (var hit in hits)
                    if (hit.RigidBodyIndex >= world.NumDynamicBodies) share = math.min(share, hit.Fraction);
            hits.Dispose();
            if (share < 1f) share = math.max(0.1f, share - WallGap / math.length(offset));
            return target + offset * share;
        }
    }
}
