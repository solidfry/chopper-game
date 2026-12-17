using System.Collections.Generic;
using Chopper.Presentation.Camera;
using Chopper.Simulation.Session;
using NUnit.Framework;
using Unity.Entities;
using Unity.Mathematics;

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
        public void Director_GoesToTheAction_ButNotTooSoon()
        {
            var director = new ObserverDirector();
            director.Pick(Scene(), 0, 0f, out _, out _);
            var busy = Scene();
            busy[0] = new ObserverSubject { Entity = E(3), Interest = ObserverInterest.CarriesNuke };
            director.Pick(new List<ObserverSubject>(busy), 0, ObserverDirector.MinShotSeconds - 1f, out var subject, out _);
            Assert.That(subject.Entity.Index, Is.EqualTo(1));
            director.Pick(new List<ObserverSubject>(busy), 0, 1.5f, out subject, out var cut);
            Assert.That((subject.Entity.Index, cut), Is.EqualTo((3, true)));
        }

        [Test]
        public void SpectatorHud_RaisesChanged_OnlyWhenSomethingChanges()
        {
            var model = new Chopper.Presentation.Hud.SpectatorHudModel();
            var count = 0;
            model.Changed += () => count++;
            model.Show("VIPER 3", 1, 49.6f, 100f, false, true);
            model.Show("VIPER 3", 1, 49.7f, 100f, false, true);
            Assert.That((count, model.Health, model.TeamText), Is.EqualTo((1, 50, "ALPHA")));
            model.Clear();
            model.Clear();
            Assert.That((count, model.Active), Is.EqualTo((2, false)));
        }

        [Test]
        public void Orbit_StartsAfterABump_FromTheEyeWhereItIs_AndCanBeReleased()
        {
            var orbit = new ObserverOrbit();
            orbit.Turn(new float2(1f, 0f), new float3(0f, 10f, -10f), 0.016f);
            Assert.That(orbit.Held, Is.False);
            orbit.Turn(new float2(5f, 0f), new float3(0f, 10f, -10f), 0.016f);
            Assert.That(orbit.Held, Is.True);
            Assert.That(math.cos(math.radians(orbit.Yaw - 185f)), Is.EqualTo(1f).Within(0.0001f));
            Assert.That(orbit.Pitch, Is.EqualTo(45f).Within(0.01f));
            orbit.Turn(new float2(0f, -500f), default, 0.016f);
            Assert.That(orbit.Pitch, Is.EqualTo(ObserverOrbit.MaxPitch));
            orbit.Zoom(-100f);
            Assert.That(math.length(orbit.Offset(10f * orbit.Scale)), Is.EqualTo(10f * ObserverOrbit.MaxZoom).Within(0.01f));
            orbit.Release();
            Assert.That((orbit.Held, orbit.Scale), Is.EqualTo((false, ObserverOrbit.MaxZoom)));
        }

        [Test]
        public void FreeCamera_StartsWithTheView_AndFliesWhereItLooks()
        {
            var free = new ObserverFreeCamera();
            var forward = math.normalize(new float3(1f, -0.5f, 0f));
            free.Start(new float3(1f, 2f, 3f), forward);
            Assert.That(math.distance(math.forward(free.Rotation), forward), Is.LessThan(0.001f));
            var way = float3.zero;
            for (var i = 0; i < 200; i++) way = free.Step(default, new float3(0f, 0f, 1f), false, 0.02f);
            Assert.That(math.distance(way, forward * ObserverFreeCamera.StartSpeed * 0.02f), Is.LessThan(0.01f));
            for (var i = 0; i < 200; i++) way = free.Step(default, default, false, 0.02f);
            Assert.That(math.length(way), Is.LessThan(0.001f));
            free.ChangeSpeed(100f);
            Assert.That(free.Speed, Is.EqualTo(ObserverFreeCamera.MaxSpeed));
        }

        [Test]
        public void Director_Hold_PutsOffTheNextCut()
        {
            var director = new ObserverDirector();
            director.Pick(Scene(), 0, 0f, out _, out _);
            director.Pick(Scene(), 0, ObserverDirector.ShotSeconds - 1f, out _, out _);
            director.Hold();
            director.Pick(Scene(), 0, 2f, out _, out var cut);
            Assert.That(cut, Is.False);
        }

        [Test]
        public void Server_HasRoomForAFewObservers()
        {
            Assert.That(ObserverRules.HasRoom(0), Is.True);
            Assert.That(ObserverRules.HasRoom(ObserverRules.MaxObservers), Is.False);
        }
    }
}
