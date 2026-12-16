using System.Collections.Generic;
using Unity.Entities;
using Unity.Mathematics;

namespace Chopper.Presentation.Camera
{
    public enum ObserverSubjectKind : byte
    {
        Chopper,
        GroundVehicle,
    }

    /// <summary>One thing a spectator can watch.</summary>
    public struct ObserverSubject
    {
        public Entity Entity;
        public ObserverSubjectKind Kind;
        public float3 Position;
    }

    /// <summary>
    /// Picks what a spectator sees: it changes by itself every <see cref="ShotSeconds"/>, until the viewer chooses. No
    /// engine calls, so EditMode tests cover it.
    /// </summary>
    public sealed class ObserverDirector
    {
        public const float ShotSeconds = 12f;

        private float _shotTime;
        private int _index = -1;

        public Entity Current { get; private set; }
        /// <summary>Changes the subject by itself.</summary>
        public bool Auto { get; set; } = true;
        /// <summary>Only ground vehicles, while there is one.</summary>
        public bool VehiclesOnly { get; set; }

        /// <summary>The subject for this frame. <paramref name="step"/>: +1 next, -1 previous, 0 stay. False with nothing
        /// to watch. <paramref name="cut"/>: the subject changed.</summary>
        public bool Pick(List<ObserverSubject> subjects, int step, float deltaTime, out ObserverSubject subject, out bool cut)
        {
            subject = default;
            cut = false;
            if (VehiclesOnly && subjects.Exists(s => s.Kind == ObserverSubjectKind.GroundVehicle))
                subjects.RemoveAll(s => s.Kind != ObserverSubjectKind.GroundVehicle);
            if (subjects.Count == 0) return false;

            // The query's order can change between frames; the entity's does not.
            subjects.Sort((a, b) => a.Entity.CompareTo(b.Entity));
            var at = subjects.FindIndex(s => s.Entity == Current);
            _shotTime += deltaTime;
            if (step == 0 && Auto && _shotTime >= ShotSeconds) step = 1;
            if (at < 0)
            {
                // It is gone (shot down): the one that took its place in the list.
                at = math.clamp(_index, 0, subjects.Count - 1);
                cut = true;
            }
            else if (step != 0)
            {
                var next = ((at + step) % subjects.Count + subjects.Count) % subjects.Count;
                cut = next != at;
                at = next;
                _shotTime = 0f;
            }
            if (cut) _shotTime = 0f;
            _index = at;
            subject = subjects[at];
            Current = subject.Entity;
            return true;
        }
    }
}
