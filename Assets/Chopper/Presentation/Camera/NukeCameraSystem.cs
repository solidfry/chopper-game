using System;
using Chopper.Presentation.Bridge;
using Chopper.Presentation.Events;
using Chopper.Simulation.Match;
using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;
using Unity.NetCode;
using Unity.Physics;

namespace Chopper.Presentation.Camera
{
    /// <summary>
    /// The end of a Capture the Nuke round (owner, 16 Dec 2026): every player and spectator sees the nuke go off from a
    /// distance, for as long as <see cref="MatchPhase.RoundOver"/>. The cut is on the flash. While it runs,
    /// <see cref="PresentationContext.BlastShot"/> keeps the other cameras off.
    /// </summary>
    [WorldSystemFilter(WorldSystemFilterFlags.ClientSimulation)]
    [UpdateInGroup(typeof(PresentationSystemGroup))]
    [UpdateBefore(typeof(LocalChopperCameraSystem))]
    [UpdateBefore(typeof(ObserverCameraSystem))]
    public partial class NukeCameraSystem : PresentationSystemBase
    {
        private const float Distance = 620f, Height = 250f;
        /// <summary>The view aims here over the blast, in the middle of the cloud.</summary>
        private const float AimHeight = 110f;
        /// <summary>Half the width of the cloud that must be in view.</summary>
        private const float CloudRadius = 80f;
        /// <summary>Degrees per second round the blast.</summary>
        private const float Drift = 1.5f;
        private const int Directions = 16;

        private PresentationContext _context;
        private IDisposable _subscription;
        private float3 _blast;
        private float _yaw, _left;
        private bool _asked, _cut;

        protected override void OnCreate()
        {
            base.OnCreate();
            RequireForUpdate<NetworkStreamInGame>();
            RequireForUpdate<PhysicsWorldSingleton>();
        }

        protected override void OnDestroy()
        {
            _subscription?.Dispose();
            if (_context != null) _context.BlastShot = false;
        }

        protected override void OnUpdate()
        {
            if (!TryGetContext(out var context) || context.CameraRig == null) return;
            if (_context != context)
            {
                _subscription?.Dispose();
                _context = context;
                _subscription = context.Events.Subscribe<NukeDetonated>(OnDetonated);
            }
            if (_asked)
            {
                _asked = false;
                _left = NukeRounds.OverSeconds;
                _yaw = ClearYaw(_blast, ((float3)context.CameraRig.transform.position - _blast).xz);
                _cut = true;
            }
            // The server's end of the stage counts too: a late message must not hold the view in the next round.
            if (_left > 0f && context.Match.CountdownLeft > 0f) _left = 0f;
            context.BlastShot = _left > 0f && context.CameraRig.enabled;
            if (!context.BlastShot) return;

            var deltaTime = UnityEngine.Time.deltaTime;
            _left -= deltaTime;
            _yaw += math.radians(Drift) * deltaTime;
            context.CameraRig.Watch(_blast + new float3(0f, AimHeight, 0f), Eye(_blast, _yaw), _cut, deltaTime, shake: 1f);
            _cut = false;
        }

        private void OnDetonated(NukeDetonated detonation)
        {
            _blast = detonation.Position;
            _asked = true;
        }

        private static float3 Eye(float3 blast, float yaw) =>
            blast + new float3(math.sin(yaw) * Distance, Height, math.cos(yaw) * Distance);

        /// <summary>The direction nearest to where the viewer was that sees the blast; the most open one when none does.</summary>
        private float ClearYaw(float3 blast, float2 from)
        {
            var world = SystemAPI.GetSingleton<PhysicsWorldSingleton>().PhysicsWorld;
            var start = math.lengthsq(from) > 1f ? math.atan2(from.x, from.y) : 0f;
            var best = start;
            var bestShare = -1f;
            var hits = new NativeList<RaycastHit>(16, Allocator.Temp);
            for (var i = 0; i < Directions; i++)
            {
                // 0, +1, -1, +2, -2 ... steps away from the viewer's side.
                var step = (i + 1) / 2 * (i % 2 == 0 ? -1 : 1);
                var yaw = start + step * math.PI2 / Directions;
                var eye = Eye(blast, yaw);
                var side = new float3(math.cos(yaw), 0f, -math.sin(yaw)) * CloudRadius;
                // The cloud's foot, middle, top and both sides.
                var share = Clear(world, blast + new float3(0f, 35f, 0f), eye, ref hits) +
                            Clear(world, blast + new float3(0f, AimHeight, 0f), eye, ref hits) +
                            Clear(world, blast + new float3(0f, AimHeight * 2f, 0f), eye, ref hits) +
                            Clear(world, blast + new float3(0f, AimHeight, 0f) + side, eye, ref hits) +
                            Clear(world, blast + new float3(0f, AimHeight, 0f) - side, eye, ref hits);
                if (share <= bestShare) continue;
                bestShare = share;
                best = yaw;
                if (share >= 5f) break;
            }
            hits.Dispose();
            return best;
        }

        /// <summary>1 = the eye sees this point; less than half when a building is in between.</summary>
        private static float Clear(in PhysicsWorld world, float3 point, float3 eye, ref NativeList<RaycastHit> hits)
        {
            hits.Clear();
            var share = 1f;
            if (!world.CastRay(new RaycastInput { Start = point, End = eye, Filter = CollisionFilter.Default }, ref hits)) return share;
            foreach (var hit in hits)
                if (hit.RigidBodyIndex >= world.NumDynamicBodies) share = math.min(share, hit.Fraction * 0.5f);
            return share;
        }
    }
}
