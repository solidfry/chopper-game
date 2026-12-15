"""Finds holes in the cockpits: places below the canopy where the pilot sees the world through the cockpit.

The game hides the hull in the cockpit view and culls back faces, so the interior must be closed by itself. Rays go
from the eye (and from small head movements) down and all round; a ray that meets nothing, or a face from behind, is a
hole. Exit code 1 when a cockpit has holes.

    blender -b --factory-startup --python-exit-code 1 --python Tools/PartForge/cockpit_gaps.py [-- Gunship,Scout]
"""
import math
import os
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from partforge import build, styles  # noqa: E402

HEADS = ((0, 0, 0), (0.07, 0, 0.03), (-0.07, 0, 0.03), (0, 0.05, 0), (0, -0.05, 0.06))
BELOW = dict(Light=44, Military=30, Cabin=30)   # degrees under the horizon: under the crest of the hood and side walls
SHARE = 0.0002       # of the rays: slivers between bevels


def holes(part, mesh):
    to_unity = lambda v: Vector((-v.x, v.z, -v.y))  # noqa: E731
    tree = BVHTree.FromPolygons([to_unity(v.co) for v in mesh.vertices], [tuple(p.vertices) for p in mesh.polygons])
    # to_unity may mirror, which turns every normal round: facing = the sign of (normal . ray) on a front face.
    facing = 1.0 if to_unity(Vector((1, 0, 0))).cross(to_unity(Vector((0, 1, 0)))).dot(to_unity(Vector((0, 0, 1)))) < 0 else -1.0
    screens = [i for i, m in enumerate(mesh.materials) if m and m.name.endswith("_Screen")]   # drawn from both sides
    missed, behind, count = [], [], 0
    for head in HEADS:
        eye = Vector(part.sockets[0][2]) + Vector(head)
        for pitch in range(BELOW[part.layout] * 2, 176):
            angle = math.radians(pitch / 2)
            turns = max(8, int(720 * math.cos(angle)))
            for i in range(turns):
                yaw = 2 * math.pi * i / turns
                ray = Vector((math.sin(yaw) * math.cos(angle), -math.sin(angle), math.cos(yaw) * math.cos(angle)))
                count += 1
                at, normal, face, _ = tree.ray_cast(eye, ray)
                if at is None:
                    missed.append((round(math.degrees(yaw)), -pitch / 2))
                elif normal.dot(ray) * facing < -1e-4 and mesh.polygons[face].material_index not in screens:
                    behind.append(tuple(round(c, 2) for c in at - eye))
    return missed, behind, count


def main():
    names = sys.argv[sys.argv.index("--") + 1].split(",") if "--" in sys.argv else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    state = build.generate(styles.get("dystopia"))
    bad = 0
    for name, (part, obj) in state.built.items():
        if part.kind != "cockpit" or (names and name[8:] not in names):
            continue
        missed, behind, count = holes(part, obj.data)
        fault = len(missed) + len(behind) > count * SHARE
        bad += fault
        print(f"PartForge: {name} {'HOLES' if fault else 'closed'}: {len(missed)} open, {len(behind)} from behind, of {count}",
              missed[:: max(1, len(missed) // 6)][:6], behind[:: max(1, len(behind) // 6)][:6])
    sys.exit(1 if bad else 0)


main()
