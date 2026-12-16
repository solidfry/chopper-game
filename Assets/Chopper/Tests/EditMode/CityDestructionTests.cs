using Chopper.Simulation.City;
using NUnit.Framework;
using Unity.Collections;
using Unity.Mathematics;
using Unity.Physics;

namespace Chopper.Tests.EditMode
{
    /// <summary>Building destruction, step 2: the state bits, what the nuke breaks, and the ruin's collision.</summary>
    public class CityDestructionTests
    {
        private static readonly CityDamageRules Rules = CityDamageRules.Default;

        [Test]
        public void Bits_KeepEveryBuildingApart()
        {
            var word = 0u;
            for (var id = 0; id < 16; id++) word = CityStates.Write(word, id, (CityBuildingState)(id % 3));
            for (var id = 0; id < 16; id++) Assert.AreEqual((CityBuildingState)(id % 3), CityStates.Read(word, id), $"building {id}");
            word = CityStates.Write(word, 5, CityBuildingState.Whole);
            Assert.AreEqual(CityBuildingState.Whole, CityStates.Read(word, 5));
            Assert.AreEqual(CityBuildingState.Damaged, CityStates.Read(word, 4));
        }

        [Test]
        public void Nuke_NearFallsFartherIsDamagedFarIsWhole()
        {
            CityBuildingState At(float distance, CityBuildingKind kind) =>
                CityStates.AfterNuke(CityBuildingState.Whole, kind, distance, false, Rules);
            Assert.AreEqual(CityBuildingState.Ruin, At(200f, CityBuildingKind.Small));
            Assert.AreEqual(CityBuildingState.Ruin, At(200f, CityBuildingKind.Tower));
            Assert.AreEqual(CityBuildingState.Damaged, At(200f, CityBuildingKind.Landmark), "a landmark never falls");
            Assert.AreEqual(CityBuildingState.Damaged, At(450f, CityBuildingKind.Small));
            Assert.AreEqual(CityBuildingState.Whole, At(700f, CityBuildingKind.Small));
        }

        [Test]
        public void Nuke_SpawnBuildingStandsAndARuinStaysARuin()
        {
            Assert.AreEqual(CityBuildingState.Damaged, CityStates.AfterNuke(CityBuildingState.Whole, CityBuildingKind.Small, 100f, true, Rules));
            Assert.AreEqual(CityBuildingState.Ruin, CityStates.AfterNuke(CityBuildingState.Ruin, CityBuildingKind.Small, 450f, false, Rules));
            Assert.AreEqual(CityBuildingState.Ruin, CityStates.AfterNuke(CityBuildingState.Damaged, CityBuildingKind.Small, 100f, false, Rules));
        }

        [Test]
        public void Weapons_AFullLoadOfBombsBringsDownABlock()
        {
            var block = BuildingHits.Health(30f, Rules);
            Assert.That(block, Is.InRange(250f, 4 * 90f), "four direct bombs");
            Assert.AreEqual(400f, BuildingHits.Health(53f, Rules));
            Assert.AreEqual(250f, BuildingHits.Health(8f, Rules));
            Assert.AreEqual(10f, BuildingHits.Amount(Chopper.Simulation.Combat.DamageKind.Bullet, 40f, Rules));
            Assert.AreEqual(90f, BuildingHits.Amount(Chopper.Simulation.Combat.DamageKind.Explosion, 90f, Rules));
            Assert.AreEqual(0f, BuildingHits.Amount(Chopper.Simulation.Combat.DamageKind.Impact, 90f, Rules), "a crash");
        }

        [Test]
        public void Weapons_DamageThenFallButNotASpawnBuilding()
        {
            Assert.AreEqual(CityBuildingState.Whole, BuildingHits.After(CityBuildingState.Whole, 300f, 400f, false, Rules));
            Assert.AreEqual(CityBuildingState.Damaged, BuildingHits.After(CityBuildingState.Whole, 150f, 400f, false, Rules));
            Assert.AreEqual(CityBuildingState.Ruin, BuildingHits.After(CityBuildingState.Damaged, -5f, 400f, false, Rules));
            Assert.AreEqual(CityBuildingState.Damaged, BuildingHits.After(CityBuildingState.Damaged, -5f, 400f, true, Rules));
        }

        [Test]
        public void Bites_GrowWithDamage()
        {
            Assert.AreEqual(0f, BuildingHits.BiteRadius(59f, Rules));
            Assert.AreEqual(5f, BuildingHits.BiteRadius(60f, Rules));
            Assert.AreEqual(7.5f, BuildingHits.BiteRadius(900f, Rules));
        }

        [Test]
        public void Fall_HitsBesideTheWallsAndUnderTheRoofOnly()
        {
            var min = new float3(-10f, 0f, -10f);
            var max = new float3(10f, 40f, 10f);
            Assert.IsTrue(BuildingHits.Struck(new float3(12f, 20f, 0f), min, max, 40f, 4f));
            Assert.IsFalse(BuildingHits.Struck(new float3(15f, 20f, 0f), min, max, 40f, 4f), "too far beside");
            Assert.IsFalse(BuildingHits.Struck(new float3(0f, 45f, 0f), min, max, 40f, 4f), "over the roof");
            Assert.IsFalse(BuildingHits.Struck(new float3(12f, 20f, 0f), min, max, 15f, 4f), "the roof is already below it");
        }

        [Test]
        public void CutHeight_IsAShareWithinLimits()
        {
            Assert.AreEqual(6f, Rules.CutHeight(12f));
            Assert.AreEqual(10f, Rules.CutHeight(40f));
            Assert.AreEqual(25f, Rules.CutHeight(400f));
            Assert.AreEqual(4f, Rules.CutHeight(4f), "never higher than the building");
        }

        [Test]
        public void Cut_LowersTheBoxesAndDropsTheOnesAbove()
        {
            var filter = new CollisionFilter { BelongsTo = 4u, CollidesWith = 9u };
            var tall = BoxCollider.Create(new BoxGeometry { Size = new float3(20f, 40f, 10f), Orientation = quaternion.identity }, filter);
            var roof = BoxCollider.Create(new BoxGeometry { Size = new float3(4f, 6f, 4f), Orientation = quaternion.identity }, filter);
            var turn = quaternion.RotateY(0.4f);
            var children = new NativeArray<CompoundCollider.ColliderBlobInstance>(2, Allocator.Temp);
            children[0] = new CompoundCollider.ColliderBlobInstance { Collider = tall, CompoundFromChild = new RigidTransform(turn, new float3(3f, 20f, 0f)) };
            children[1] = new CompoundCollider.ColliderBlobInstance { Collider = roof, CompoundFromChild = new RigidTransform(turn, new float3(0f, 43f, 0f)) };
            var whole = CompoundCollider.Create(children);
            var ruin = CityRuinShape.Cut(whole, 10f);
            try
            {
                var before = whole.Value.CalculateAabb();
                var after = ruin.Value.CalculateAabb();
                Assert.AreEqual(46f, before.Max.y, 0.05f);
                Assert.AreEqual(10f, after.Max.y, 0.05f);
                Assert.AreEqual(0f, after.Min.y, 0.05f);
                Assert.AreEqual(before.Min.x, after.Min.x, 0.05f, "same footprint");
                Assert.AreEqual(before.Max.z, after.Max.z, 0.05f, "same footprint");
                var boxes = new System.Collections.Generic.List<RuinBox>();
                CityRuinShape.Boxes(ruin, boxes);
                Assert.AreEqual(1, boxes.Count, "the roof box is gone");
                Assert.AreEqual(10f, boxes[0].Size.y, 0.05f);
                Assert.AreEqual(5f, boxes[0].Centre.y, 0.05f);
                Assert.AreEqual(math.degrees(0.4f), boxes[0].Yaw, 0.1f, "the rubble turns with the building");
                Assert.AreEqual(4u, ruin.Value.GetCollisionFilter().BelongsTo);
            }
            finally
            {
                ruin.Dispose();
                whole.Dispose();
                tall.Dispose();
                roof.Dispose();
            }
        }
    }
}
