using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;
using Unity.Physics;

namespace Chopper.Simulation.City
{
    /// <summary>One upright box of a building's collision, in building space (m, degrees).</summary>
    public struct RuinBox
    {
        public float3 Centre;
        public float3 Size;
        public float Yaw;
    }

    /// <summary>Makes the collision of a ruin: the building's upright boxes, cut off at one height. Pure: tests.</summary>
    public static class CityRuinShape
    {
        /// <summary>A box lower than this (m) after the cut is left out.</summary>
        private const float MinBox = 0.25f;

        /// <summary>Cuts a box's height span at <paramref name="cut"/>. False = nothing is left.</summary>
        public static bool CutSpan(ref float centre, ref float size, float cut)
        {
            var bottom = centre - size * 0.5f;
            var top = math.min(centre + size * 0.5f, cut);
            if (top - bottom < MinBox) return false;
            centre = (top + bottom) * 0.5f;
            size = top - bottom;
            return true;
        }

        /// <summary>
        /// A new compound with the boxes of <paramref name="whole"/> below <paramref name="cut"/> (m, building space).
        /// Parts that are not upright boxes stay when their centre is below the cut. Not created = nothing is left.
        /// </summary>
        public static unsafe BlobAssetReference<Collider> Cut(BlobAssetReference<Collider> whole, float cut)
        {
            var root = (Collider*)whole.GetUnsafePtr();
            var parts = new NativeList<CompoundCollider.ColliderBlobInstance>(16, Allocator.Temp);
            if (root->Type == ColliderType.Compound)
            {
                var compound = (CompoundCollider*)root;
                for (var i = 0; i < compound->NumChildren; i++)
                {
                    ref var child = ref compound->Children[i];
                    Add(child.Collider, child.CompoundFromChild, cut, ref parts);
                }
            }
            else Add(root, RigidTransform.identity, cut, ref parts);

            var result = parts.Length > 0 ? CompoundCollider.Create(parts.AsArray()) : default;
            // The compound holds its own copies.
            for (var i = 0; i < parts.Length; i++)
            {
                var shape = parts[i].Collider;
                shape.Dispose();
            }
            parts.Dispose();
            return result;
        }

        /// <summary>The boxes of a ruin, for its rubble.</summary>
        public static unsafe void Boxes(BlobAssetReference<Collider> ruin, System.Collections.Generic.List<RuinBox> into)
        {
            into.Clear();
            if (!ruin.IsCreated) return;
            var root = (Collider*)ruin.GetUnsafePtr();
            if (root->Type != ColliderType.Compound) return;
            var compound = (CompoundCollider*)root;
            for (var i = 0; i < compound->NumChildren; i++)
            {
                ref var child = ref compound->Children[i];
                if (child.Collider->Type != ColliderType.Box) continue;
                var geometry = ((BoxCollider*)child.Collider)->Geometry;
                var pose = math.mul(child.CompoundFromChild, new RigidTransform(geometry.Orientation, geometry.Center));
                var forward = math.rotate(pose.rot, math.forward());
                into.Add(new RuinBox { Centre = pose.pos, Size = geometry.Size, Yaw = math.degrees(math.atan2(forward.x, forward.z)) });
            }
        }

        private static unsafe void Add(Collider* part, RigidTransform pose, float cut, ref NativeList<CompoundCollider.ColliderBlobInstance> parts)
        {
            if (part->Type == ColliderType.Box)
            {
                var box = (BoxCollider*)part;
                var geometry = box->Geometry;
                var inBuilding = math.mul(pose, new RigidTransform(geometry.Orientation, geometry.Center));
                if (math.abs(math.rotate(inBuilding.rot, math.up()).y) > 0.999f)
                {
                    var size = geometry.Size;
                    if (!CutSpan(ref inBuilding.pos.y, ref size.y, cut)) return;
                    var lower = new BoxGeometry
                    {
                        Center = float3.zero,
                        Orientation = quaternion.identity,
                        Size = size,
                        BevelRadius = math.min(geometry.BevelRadius, math.cmin(size) * 0.49f),
                    };
                    parts.Add(new CompoundCollider.ColliderBlobInstance
                    {
                        Collider = BoxCollider.Create(lower, box->GetCollisionFilter(), box->Material),
                        CompoundFromChild = inBuilding,
                    });
                    return;
                }
            }
            if (part->CalculateAabb(pose).Center.y > cut) return;
            parts.Add(new CompoundCollider.ColliderBlobInstance
            {
                Collider = BlobAssetReference<Collider>.Create(part, part->MemorySize),
                CompoundFromChild = pose,
            });
        }
    }
}
