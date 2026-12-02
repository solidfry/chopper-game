using System;
using UnityEngine;

namespace Chopper.Presentation.Hud
{
    public enum WorldMarkerKind : byte
    {
        /// <summary>Another player's chopper.</summary>
        Enemy = 0,
        /// <summary>Ground target (training targets now; later turrets, vehicles).</summary>
        Ground = 1,
        /// <summary>A team mate's chopper (team modes): always with health, for the repair drone.</summary>
        Ally = 2,
        /// <summary>Capture the Nuke: the nuke, at any range. The bar is the hook, arm or defuse progress.</summary>
        Nuke = 3,
        /// <summary>Capture the Nuke: your team's base zone (arm the nuke here).</summary>
        HomeBase = 4,
        /// <summary>Capture the Nuke: the enemy base zone (set the armed nuke off here).</summary>
        EnemyBase = 5,
    }

    /// <summary>One screen marker. Positions are viewport space: (0,0) bottom left to (1,1) top right.</summary>
    public struct WorldMarker
    {
        public WorldMarkerKind Kind;
        /// <summary>On screen: the target's place. Off screen: clamped to the screen edge, towards the target.</summary>
        public Vector2 Viewport;
        public bool OnScreen;
        /// <summary>Off screen only: arrow direction, clockwise from up (0 = up, 90 = right).</summary>
        public float EdgeAngleDegrees;
        /// <summary>Direction from your chopper, clockwise from its nose in the horizontal plane (-180..180). Cockpit radar.</summary>
        public float BearingDegrees;
        /// <summary>Metres, rounded to <see cref="WorldMarkerModel.DistanceStep"/>.</summary>
        public int Distance;
        /// <summary>0 to 1; below 0 = no bar (too far to read).</summary>
        public float HealthFraction;
        /// <summary>The selected seeker is locking or has locked this target.</summary>
        public bool IsLockTarget;
        /// <summary>Shown by the own pilot's Ping (OVERWATCH): beyond the usual range, health at any range.</summary>
        public bool Pinged;
        /// <summary>Capture the Nuke: the local chopper is inside its own hook range of this nuke (it can hook).</summary>
        public bool InRange;
        /// <summary>
        /// No HUD marker: an enemy chopper outside the view cone or behind a wall (<see cref="WorldMarkerSystem"/>). It
        /// can still be on the radar.
        /// </summary>
        public bool HudHidden;
        /// <summary>Not on the radar: an enemy chopper that is not in sight and has not fired lately.</summary>
        public bool RadarHidden;
    }

    /// <summary>
    /// View model for world markers (plan section 3b, "Dynamic HUD overlay"), the rocket lead indicator and the gun lead.
    /// <see cref="WorldMarkerSystem"/> fills it each frame (<see cref="Begin"/>, <see cref="Add"/>, <see cref="End"/>);
    /// the HUD view draws it with a fixed pool of elements. Markers change every frame, so this raises one
    /// <see cref="Changed"/> event per frame instead of per-property events.
    /// </summary>
    public sealed class WorldMarkerModel
    {
        /// <summary>Most markers shown at once (the closest ones).</summary>
        public const int Capacity = 24;
        public const int DistanceStep = 10;
        /// <summary>Off-screen arrows stay this far (viewport) from the screen edge.</summary>
        public const float EdgeMargin = 0.04f;

        private readonly WorldMarker[] _markers = new WorldMarker[Capacity];

        public event Action Changed;

        public int Count { get; private set; }
        public ReadOnlySpan<WorldMarker> Markers => new(_markers, 0, Count);

        /// <summary>Where to put the nose so the selected rockets hit the target.</summary>
        public bool LeadVisible { get; private set; }
        public Vector2 LeadViewport { get; private set; }
        /// <summary>True: the lead is on a target. False: free aim, where the rockets go (first hit, or end of range).</summary>
        public bool LeadOnTarget { get; private set; }

        /// <summary>Where to put the gun reticle so the gun's rounds meet the target (guns with travel time only).</summary>
        public bool GunLeadVisible { get; private set; }
        public Vector2 GunLeadViewport { get; private set; }

        public void Begin()
        {
            Count = 0;
            LeadVisible = false;
            GunLeadVisible = false;
        }

        /// <summary>False when full.</summary>
        public bool Add(in WorldMarker marker)
        {
            if (Count >= Capacity) return false;
            _markers[Count++] = marker;
            return true;
        }

        /// <param name="viewport">Lead point in viewport space; z below 0 = behind the camera (hidden).</param>
        /// <param name="onTarget">False for free aim (no target near the nose).</param>
        public void SetLead(Vector3 viewport, bool onTarget)
        {
            LeadOnTarget = onTarget;
            LeadVisible = OnScreen(viewport);
            if (LeadVisible) LeadViewport = new Vector2(viewport.x, viewport.y);
        }

        /// <param name="viewport">Gun lead point in viewport space; z below 0 = behind the camera (hidden).</param>
        public void SetGunLead(Vector3 viewport)
        {
            GunLeadVisible = OnScreen(viewport);
            if (GunLeadVisible) GunLeadViewport = new Vector2(viewport.x, viewport.y);
        }

        private static bool OnScreen(Vector3 viewport) => viewport.z > 0f && viewport.x is >= 0f and <= 1f && viewport.y is >= 0f and <= 1f;

        public void End() => Changed?.Invoke();

        /// <summary>No local chopper: nothing to show.</summary>
        public void Clear()
        {
            if (Count == 0 && !LeadVisible && !GunLeadVisible) return;
            Begin();
            End();
        }

        /// <summary>
        /// Places a marker from a camera viewport point (x, y, z = depth). On screen: the point itself. Off screen or
        /// behind the camera: on the screen edge in the target's direction, with the arrow angle.
        /// </summary>
        public static bool Place(Vector3 viewport, out Vector2 position, out float edgeAngleDegrees)
        {
            var behind = viewport.z <= 0f;
            if (!behind && viewport.x is >= 0f and <= 1f && viewport.y is >= 0f and <= 1f)
            {
                position = new Vector2(viewport.x, viewport.y);
                edgeAngleDegrees = 0f;
                return true;
            }

            var direction = new Vector2(viewport.x - 0.5f, viewport.y - 0.5f);
            // Behind the camera the projection is mirrored.
            if (behind) direction = -direction;
            if (direction.sqrMagnitude < 1e-8f) direction = Vector2.down;

            var half = 0.5f - EdgeMargin;
            var scale = half / Mathf.Max(Mathf.Abs(direction.x), Mathf.Abs(direction.y));
            position = new Vector2(0.5f, 0.5f) + direction * scale;
            edgeAngleDegrees = Mathf.Atan2(direction.x, direction.y) * Mathf.Rad2Deg;
            return false;
        }
    }
}
