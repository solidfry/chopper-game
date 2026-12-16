using System.Collections.Generic;
using Chopper.Presentation.Camera;
using Chopper.Simulation.Session;
using NUnit.Framework;
using Unity.Entities;

namespace Chopper.Tests
{
    public sealed class ObserverTests
    {
        private static Entity E(int index) => new() { Index = index, Version = 1 };

        private static List<ObserverSubject> Scene(params int[] gone)
        {
            var list = new List<ObserverSubject>
            {
                new() { Entity = E(3), Kind = ObserverSubjectKind.GroundVehicle },
                new() { Entity = E(1), Kind = ObserverSubjectKind.Chopper },
                new() { Entity = E(2), Kind = ObserverSubjectKind.Chopper },
            };
            list.RemoveAll(s => System.Array.IndexOf(gone, s.Entity.Index) >= 0);
            return list;
        }

        [Test]
        public void Director_StepsBothWays_AndWrapsRound()
        {
            var director = new ObserverDirector();
            Assert.That(director.Pick(Scene(), 0, 0f, out var subject, out var cut), Is.True);
            Assert.That((subject.Entity.Index, cut), Is.EqualTo((1, true)));
            director.Pick(Scene(), 0, 0.1f, out _, out cut);
            Assert.That(cut, Is.False);
            director.Pick(Scene(), -1, 0.1f, out subject, out cut);
            Assert.That((subject.Entity.Index, cut), Is.EqualTo((3, true)));
            director.Pick(Scene(), 1, 0.1f, out subject, out _);
            Assert.That(subject.Entity.Index, Is.EqualTo(1));
        }

        [Test]
        public void Director_ChangesByItself_OnlyInAuto()
        {
            var director = new ObserverDirector { Auto = false };
            director.Pick(Scene(), 0, 0f, out _, out _);
            director.Pick(Scene(), 0, ObserverDirector.ShotSeconds + 1f, out var subject, out _);
            Assert.That(subject.Entity.Index, Is.EqualTo(1));
            director.Auto = true;
            director.Pick(Scene(), 0, 0f, out subject, out _);
            Assert.That(subject.Entity.Index, Is.EqualTo(2));
        }

        [Test]
        public void Director_SubjectGone_TakesTheOneInItsPlace()
        {
            var director = new ObserverDirector();
            director.Pick(Scene(), 0, 0f, out _, out _);
            director.Pick(Scene(), 1, 0f, out _, out _);
            director.Pick(Scene(2), 0, 0f, out var subject, out var cut);
            Assert.That((subject.Entity.Index, cut), Is.EqualTo((3, true)));
            Assert.That(director.Pick(new List<ObserverSubject>(), 0, 0f, out _, out _), Is.False);
        }

        [Test]
        public void Director_VehiclesOnly_UntilThereIsNone()
        {
            var director = new ObserverDirector { VehiclesOnly = true };
            director.Pick(Scene(), 0, 0f, out var subject, out _);
            Assert.That(subject.Entity.Index, Is.EqualTo(3));
            director.Pick(Scene(3), 0, 0f, out subject, out _);
            Assert.That(subject.Kind, Is.EqualTo(ObserverSubjectKind.Chopper));
        }

        [Test]
        public void Server_HasRoomForAFewObservers()
        {
            Assert.That(ObserverRules.HasRoom(0), Is.True);
            Assert.That(ObserverRules.HasRoom(ObserverRules.MaxObservers), Is.False);
        }
    }
}
