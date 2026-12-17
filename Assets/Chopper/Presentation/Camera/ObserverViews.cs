using Unity.Mathematics;

namespace Chopper.Presentation.Camera
{
    /// <summary>How a spectator looks at the match. The camera key goes through them in this order.</summary>
    public enum ObserverView : byte
    {
        /// <summary>Behind or round the subject; the mouse or stick turns the view round it.</summary>
        Follow,
        /// <summary>From the seat of the pilot in view.</summary>
        Cockpit,
        /// <summary>The viewer flies the camera.</summary>
        Free,
    }

    /// <summary>
    /// The viewer's own angle round the subject. A bump of the mouse does not count: it starts after
    /// <see cref="StartDegrees"/> of movement. Angles in degrees. No engine calls, so EditMode tests cover it.
    /// </summary>
    public struct ObserverOrbit
    {
        public const float MinPitch = -20f, MaxPitch = 80f;
        public const float MinZoom = 0.4f, MaxZoom = 4f;
        private const float StartDegrees = 3f;
        /// <summary>A started bump is forgotten at this rate, degrees per second.</summary>
        private const float ForgetSpeed = 6f;

        private float _moved;

        /// <summary>The viewer chose the angle; the camera does not turn by itself.</summary>
        public bool Held { get; private set; }
        /// <summary>Direction from the subject to the eye: round the up axis, and up from level.</summary>
        public float Yaw { get; private set; }
        public float Pitch { get; private set; }
        /// <summary>Distance, as a share of the normal one (0 before the first use: see <see cref="Scale"/>).</summary>
        private float _zoom;
        public float Scale => _zoom > 0f ? _zoom : 1f;

        /// <param name="look">Degrees this frame: right, up.</param>
        /// <param name="offset">The eye now, from the subject: the viewer starts from here.</param>
        public void Turn(float2 look, float3 offset, float deltaTime)
        {
            if (!Held)
            {
                _moved = math.max(0f, _moved - ForgetSpeed * deltaTime) + math.length(look);
                if (_moved < StartDegrees) return;
                Held = true;
                Yaw = math.degrees(math.atan2(offset.x, offset.z));
                Pitch = math.degrees(math.atan2(offset.y, math.length(offset.xz)));
            }
            Yaw = (Yaw + look.x) % 360f;
            // Looking up puts the eye lower.
            Pitch = math.clamp(Pitch - look.y, MinPitch, MaxPitch);
        }

        /// <param name="steps">Wheel steps: up = nearer.</param>
        public void Zoom(float steps) => _zoom = math.clamp(Scale * math.pow(0.85f, steps), MinZoom, MaxZoom);

        /// <summary>Back to the camera's own angle; the distance stays.</summary>
        public void Release()
        {
            Held = false;
            _moved = 0f;
        }

        public float3 Offset(float distance)
        {
            math.sincos(math.radians(new float2(Yaw, Pitch)), out var sin, out var cos);
            return new float3(sin.x * cos.y, sin.y, cos.x * cos.y) * distance;
        }
    }

    /// <summary>A camera that the viewer flies. Angles in degrees. No engine calls, so EditMode tests cover it.</summary>
    public struct ObserverFreeCamera
    {
        public const float MinSpeed = 5f, MaxSpeed = 250f, StartSpeed = 40f;
        private const float FastFactor = 3f;
        private const float MaxPitch = 89f;
        /// <summary>How fast the camera gets to its speed, and stops (1/s).</summary>
        private const float Response = 7f;

        private float _speed;

        public float3 Position;
        public float3 Velocity;
        public float Yaw, Pitch;
        /// <summary>Metres per second without the fast key.</summary>
        public float Speed => _speed > 0f ? _speed : StartSpeed;
        public quaternion Rotation => quaternion.Euler(math.radians(new float3(Pitch, Yaw, 0f)));

        /// <summary>Starts where the view is now.</summary>
        public void Start(float3 position, float3 forward)
        {
            Position = position;
            Velocity = float3.zero;
            Yaw = math.degrees(math.atan2(forward.x, forward.z));
            Pitch = math.clamp(-math.degrees(math.asin(math.clamp(forward.y, -1f, 1f))), -MaxPitch, MaxPitch);
        }

        public void ChangeSpeed(float steps) => _speed = math.clamp(Speed * math.pow(1.25f, steps), MinSpeed, MaxSpeed);

        /// <param name="look">Degrees this frame: right, up.</param>
        /// <param name="move">Right, up, forward, each -1 to 1. Up is the world's.</param>
        /// <returns>The way to go this frame; the caller stops it at walls and moves <see cref="Position"/>.</returns>
        public float3 Step(float2 look, float3 move, bool fast, float deltaTime)
        {
            Yaw = (Yaw + look.x) % 360f;
            Pitch = math.clamp(Pitch - look.y, -MaxPitch, MaxPitch);
            var way = math.rotate(Rotation, new float3(move.x, 0f, move.z)) + new float3(0f, move.y, 0f);
            var length = math.length(way);
            if (length > 1f) way /= length;
            Velocity = math.lerp(way * (Speed * (fast ? FastFactor : 1f)), Velocity, math.exp(-Response * deltaTime));
            return Velocity * deltaTime;
        }
    }
}
