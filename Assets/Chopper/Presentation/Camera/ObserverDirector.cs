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
        /// <summary>How much happens here (<see cref="ObserverInterest"/>); 0 = nothing.</summary>
        public float Interest;
    }

    /// <summary>What makes a subject worth a look. They add up.</summary>
    public static class ObserverInterest
    {
        public const float Fires = 1f;
        public const float Hurt = 2f;
        public const float CarriesNuke = 3f;
        /// <summary>A shot or a hit counts for this long, seconds.</summary>
        public const float Seconds = 3f;
    }

    /// <summary>
    /// Picks what a spectator sees: it changes by itself every <see cref="ShotSeconds"/>, or after
    /// <see cref="MinShotSeconds"/> when more happens somewhere else, until the viewer chooses. No engine calls, so
    /// EditMode tests cover it.
    /// </summary>
    public sealed class ObserverDirector
    {
        public const float ShotSeconds = 12f;
        /// <summary>No cut by itself before this, so the view does not jump about.</summary>
        public const float MinShotSeconds = 5f;

        private float _shotTime;
        private int _index = -1;

        public Entity Current { get; private set; }
        /// <summary>Changes the subject by itself.</summary>
        public bool Auto { get; set; } = true;
        /// <summary>Only ground vehicles, while there is one.</summary>
        public bool VehiclesOnly { get; set; }

        /// <summary>The viewer looks about: no change by itself for a while (<see cref="MinShotSeconds"/>).</summary>
        public void Hold() => _shotTime = 0f;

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
            else if (Auto)
            {
                var best = Best(subjects, at);
                if (best >= 0 && (_shotTime >= ShotSeconds ||
                                  _shotTime >= MinShotSeconds && subjects[best].Interest > subjects[at].Interest))
                {
                    at = best;
                    cut = true;
                }
            }
            if (cut) _shotTime = 0f;
            _index = at;
            subject = subjects[at];
            Current = subject.Entity;
            return true;
        }

        /// <summary>The most interesting other subject; equal ones in turn. -1 when there is no other.</summary>
        private static int Best(List<ObserverSubject> subjects, int at)
        {
            var best = -1;
            for (var i = 1; i < subjects.Count; i++)
            {
                var other = (at + i) % subjects.Count;
                if (best < 0 || subjects[other].Interest > subjects[best].Interest) best = other;
            }
            return best;
        }
    }
}
