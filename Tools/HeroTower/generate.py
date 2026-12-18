"""
Meridian 9: a scripted hard-surface cyberpunk skyscraper.

Run with Blender 5.2:
  blender --background --factory-startup --python Tools/HeroTower/generate.py -- [--no-render]

The building is built in PartForge's Unity coordinate convention:
  +X right, +Y up, +Z front, distances in metres.
"""
import argparse
import json
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for folder in (os.path.join(ROOT, "Tools", "PartForge"), os.path.join(ROOT, "Tools", "CityForge")):
    if folder not in sys.path:
        sys.path.insert(0, folder)

from partforge import geo, palette  # noqa: E402
from cityforge import wear  # noqa: E402

SW = palette.swatch
L0 = (0,)
L01 = (0, 1)
ALL = (0, 1, 2)
EXPORT_COLLECTION = "HeroTower Export"
STAGE_COLLECTION = "Review Stage"
NIGHT_LIGHTS = "Review Night Lights"
DAY_LIGHTS = "Review Day Lights"
CONTEXT_COLLECTION = "Review Context"
SCALE_STREET_COLLECTION = "Review Scale Street"
SCALE_ELEVATION_COLLECTION = "Review Scale Elevation"
HUMAN_HEIGHT = 1.8
PODIUM_HEIGHT = 23.6
LANDING_DECK_HEIGHT = 129.4
SPIRE_HEIGHT = 369.8
PLAN_WIDTH_SCALE = 1.22
PLAN_DEPTH_SCALE = 1.20
PLOT_WIDTH = 104.0
PLOT_DEPTH = 88.0

PALETTE_OVERRIDES = {
    "hull": ("#222b34", None, 0.56, 0.40),
    "hull_light": ("#7c8993", None, 0.66, 0.55),
    "hull_dark": ("#0c1117", None, 0.60, 0.37),
    "concrete": ("#343b42", None, 0.10, 0.24),
    "glass": ("#0a1c25", None, 0.34, 0.89),
    "gunmetal": ("#303a43", None, 0.78, 0.52),
    "steel": ("#74818b", None, 0.86, 0.63),
    "carbon": ("#07090c", None, 0.15, 0.28),
    "hazard_faded": ("#ac8e39", None, 0.25, 0.36),
    "bare": ("#99a4ab", None, 0.84, 0.46),
    "spare": ("#d8bf9f", "#b16f3e", 0.0, 0.55),
    "missile": ("#9ebbc2", "#5c949e", 0.0, 0.58),
    "sodium": ("#e7a15b", "#bd672b", 0.0, 0.52),
    "warning": ("#df484a", "#b72528", 0.0, 0.52),
    "neon_pink": ("#b9405b", "#9b2742", 0.0, 0.56),
    "neon_cyan": ("#75d2dc", "#4caab5", 0.0, 0.58),
    "neon_green": ("#84c99f", "#579e76", 0.0, 0.54),
}


def clean_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for block in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
        for item in list(block):
            if item.users == 0:
                block.remove(item)


def collection(name):
    found = bpy.data.collections.get(name)
    if found is None:
        found = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(found)
    return found


def rect_profile(w, d, c, cx=0.0, cz=0.0):
    """Chamfered rectangle in the horizontal XZ plane, counter-clockwise from above."""
    hx, hz = w * 0.5, d * 0.5
    c = min(c, hx * 0.85, hz * 0.85)
    pts = [
        (-hx + c, -hz), (hx - c, -hz), (hx, -hz + c), (hx, hz - c),
        (hx - c, hz), (-hx + c, hz), (-hx, hz - c), (-hx, -hz + c),
    ]
    return [(cx + x, cz + z) for x, z in pts]


def prism_one(builder, profile, y0, y1, side, top=None, bottom=None):
    low = builder._verts([(x, y0, z) for x, z in profile])
    high = builder._verts([(x, y1, z) for x, z in profile])
    count = len(profile)
    side_i = SW(side)
    top_i = SW(top or side)
    bottom_i = SW(bottom or side)
    for i in range(count):
        j = (i + 1) % count
        builder._face([low[i], low[j], high[j], high[i]], side_i)
    builder._face(list(reversed(low)), bottom_i)
    builder._face(high, top_i)


def panel_one(builder, points, side):
    """Open zero-thickness facade quad. The input points wind outward.

    Builder.to_object runs recalc_face_normals, which reverses an isolated open face.
    Reversing before that call leaves the exported normal pointing outward.
    """
    builder._face(list(reversed(builder._verts(points))), SW(side))


def box_one(builder, centre, size, side, rotation=None, swatches=None):
    builder.box(tuple(centre), tuple(size), SW(side), rotation=rotation, swatches=swatches)


def beam_one(builder, a, b, thick, side):
    va, vb = Vector(a), Vector(b)
    axis = vb - va
    if axis.length < 1e-4:
        return
    rotation = axis.to_track_quat("Z", "Y").to_matrix()
    builder.box(tuple((va + vb) * 0.5), (thick, thick, axis.length), SW(side), rotation=rotation)


def ring_section(profile, y):
    return [(x, y, z) for x, z in profile]


class Tower:
    def __init__(self):
        self.lods = [geo.Builder() for _ in range(3)]
        self.colliders = []
        self.markers = []

    def prism(self, profile, y0, y1, side, top=None, bottom=None, at=ALL):
        for level in at:
            prism_one(self.lods[level], profile, y0, y1, side, top, bottom)

    def box(self, centre, size, side, at=ALL, rotation=None):
        for level in at:
            box_one(self.lods[level], centre, size, side, rotation)

    def beam(self, a, b, thick, side, at=ALL):
        for level in at:
            beam_one(self.lods[level], a, b, thick, side)

    def cylinder(self, start, end, radius, side, segments=10, at=ALL, end_radius=None, cap_start=None, cap_end=None):
        for level in at:
            self.lods[level].cylinder(
                tuple(start), tuple(end), radius, SW(side), segments=segments,
                end_radius=end_radius, cap_start=SW(cap_start) if cap_start else None,
                cap_end=SW(cap_end) if cap_end else None,
            )

    def ico(self, centre, radius, side, at=ALL, subdivisions=1):
        for level in at:
            self.lods[level].ico(tuple(centre), radius, SW(side), subdivisions=subdivisions)

    def raw_loft(self, rings, side, top=None, bottom=None, at=ALL):
        for level in at:
            builder = self.lods[level]
            builder.raw_loft(
                [ring_section(profile, y) for profile, y in rings],
                SW(side), cap_front=SW(bottom or side), cap_back=SW(top or side),
            )

    def panel(self, points, side, at=L0):
        for level in at:
            panel_one(self.lods[level], points, side)

    def collider(self, centre, size):
        self.colliders.append({"centre": list(centre), "size": list(size), "yaw": 0.0})

    def marker(self, kind, position, radius):
        index = sum(1 for marker in self.markers if marker["kind"] == kind)
        self.markers.append({"name": f"MARKER_{kind}_{index}", "kind": kind, "index": index,
                             "position": list(position), "radius": radius})

    def reshape_plan(self, width_scale, depth_scale):
        """Apply a final horizontal proportion pass without changing any height."""
        for builder in self.lods:
            for vertex in builder.bm.verts:
                vertex.co.x *= width_scale
                vertex.co.z *= depth_scale
        for collider in self.colliders:
            collider["centre"][0] *= width_scale
            collider["centre"][2] *= depth_scale
            collider["size"][0] *= width_scale
            collider["size"][2] *= depth_scale
        radius_scale = min(width_scale, depth_scale)
        for marker in self.markers:
            marker["position"][0] *= width_scale
            marker["position"][2] *= depth_scale
            marker["radius"] *= radius_scale


def hashed_swatch(seed, floor, bay, face, bonus=0.0):
    value = ((seed * 73856093) ^ (floor * 19349663) ^ (bay * 83492791) ^ (face * 2654435761)) & 0xffffffff
    value ^= value >> 13
    value = (value * 1274126177) & 0xffffffff
    value ^= value >> 16
    roll = value % 10000 / 100.0
    warm = 10.5 + bonus * 36.0
    cool = warm + 4.2 + bonus * 12.0
    if roll < warm:
        return "spare"
    if roll < cool:
        return "missile"
    return "glass"


def face_quad(builder, face, w, d, u0, u1, y0, y1, offset, side):
    if face == 0:
        z = d * 0.5 + offset
        points = [(u0, y0, z), (u1, y0, z), (u1, y1, z), (u0, y1, z)]
    elif face == 1:
        z = -d * 0.5 - offset
        points = [(u1, y0, z), (u0, y0, z), (u0, y1, z), (u1, y1, z)]
    elif face == 2:
        x = w * 0.5 + offset
        points = [(x, y0, u1), (x, y0, u0), (x, y1, u0), (x, y1, u1)]
    else:
        x = -w * 0.5 - offset
        points = [(x, y0, u0), (x, y0, u1), (x, y1, u1), (x, y1, u0)]
    panel_one(builder, points, side)


def louver_face(t, face, w, d, y_mid, span, depth, thickness=0.22):
    b = t.lods[0]
    if face in (0, 1):
        z = (d * 0.5 + depth) * (1 if face == 0 else -1)
        for offset in (-0.85, 0.0, 0.85):
            box_one(b, (0, y_mid + offset, z), (span, thickness, 0.44), "steel")
    else:
        x = (w * 0.5 + depth) * (1 if face == 2 else -1)
        for offset in (-0.85, 0.0, 0.85):
            box_one(b, (x, y_mid + offset, 0), (0.44, thickness, span), "steel")


def shaft(t, y0, y1, w, d, c, floors, seed, louver_floors=(), stronger_floors=(), lit_bonus=0.0):
    """Glass shaft with raised floor ribs, mullions and selectively lit window panels."""
    floor_h = (y1 - y0) / floors
    profile = rect_profile(w, d, c)
    for level in (0, 1):
        prism_one(t.lods[level], profile, y0, y1, "glass", "glass", "glass")
    prism_one(t.lods[2], profile, y0, y1, "glass", "hull_dark", "hull_dark")

    fx, fz = w * 0.5 - c, d * 0.5 - c
    n_front = max(2, round(2 * fx / 3.55))
    n_side = max(2, round(2 * fz / 3.25))

    # LOD0: every-floor spandrels.
    for floor in range(1, floors):
        y = y0 + floor * floor_h
        thick = 0.68 if floor in stronger_floors else 0.42
        side = "steel" if floor in stronger_floors else ("hull_light" if floor % 3 == 0 else "gunmetal")
        prism_one(t.lods[0], rect_profile(w + 0.46, d + 0.46, c + 0.16), y - thick * 0.5, y + thick * 0.5,
                  side, "hull_light")

    # LOD1: every-third-floor band.
    for floor in range(3, floors, 3):
        y = y0 + floor * floor_h
        prism_one(t.lods[1], rect_profile(w + 0.52, d + 0.52, c + 0.18), y - 0.34, y + 0.34,
                  "steel" if floor in stronger_floors else "gunmetal", "hull_light")

    # LOD0 facade panels.
    for floor in range(floors):
        py0 = y0 + floor * floor_h + 0.19
        py1 = y0 + (floor + 1) * floor_h - 0.19
        louver = floor in louver_floors
        for face in range(4):
            span = 2 * (fx if face < 2 else fz)
            bays = n_front if face < 2 else n_side
            bay_w = span / bays
            u_start = -(fx if face < 2 else fz)
            if louver:
                face_quad(t.lods[0], face, w, d, u_start, -u_start, py0 - 0.12, py1 + 0.12, 0.058, "hull_dark")
            else:
                for bay in range(bays):
                    u0 = u_start + bay * bay_w + 0.07
                    u1 = u_start + (bay + 1) * bay_w - 0.07
                    side = hashed_swatch(seed, floor, bay, face, lit_bonus)
                    face_quad(t.lods[0], face, w, d, u0, u1, py0, py1, 0.06, side)

    # LOD0 louver slats and mechanical floor light slots.
    for floor in louver_floors:
        mid = y0 + (floor + 0.5) * floor_h
        for face in range(4):
            span = 2 * (fx if face < 2 else fz)
            louver_face(t, face, w, d, mid, span * 0.94, 0.34)
            if face == 0:
                box_one(t.lods[0], (0, mid + 1.38, d * 0.5 + 0.25), (span * 0.88, 0.16, 0.22), "neon_cyan")
            elif face == 1:
                box_one(t.lods[0], (0, mid + 1.38, -d * 0.5 - 0.25), (span * 0.88, 0.16, 0.22), "neon_pink")
            elif face == 2:
                box_one(t.lods[0], (w * 0.5 + 0.25, mid + 1.38, 0), (0.22, 0.16, span * 0.88), "neon_cyan")
            else:
                box_one(t.lods[0], (-w * 0.5 - 0.25, mid + 1.38, 0), (0.22, 0.16, span * 0.88), "neon_pink")

    # LOD0 continuous mullions.
    for i in range(1, n_front):
        u = -fx + i * (2 * fx / n_front)
        box_one(t.lods[0], (u, (y0 + y1) * 0.5, d * 0.5 + 0.16), (0.16, y1 - y0, 0.24), "gunmetal")
        box_one(t.lods[0], (u, (y0 + y1) * 0.5, -d * 0.5 - 0.16), (0.16, y1 - y0, 0.24), "gunmetal")
    for i in range(1, n_side):
        u = -fz + i * (2 * fz / n_side)
        box_one(t.lods[0], (w * 0.5 + 0.16, (y0 + y1) * 0.5, u), (0.24, y1 - y0, 0.16), "gunmetal")
        box_one(t.lods[0], (-w * 0.5 - 0.16, (y0 + y1) * 0.5, u), (0.24, y1 - y0, 0.16), "gunmetal")

    # LOD1: fewer, larger window panels.
    n_front_l1 = max(2, n_front // 2)
    n_side_l1 = max(2, n_side // 2)
    group = 3
    for floor in range(0, floors, group):
        py0 = y0 + floor * floor_h + 0.24
        py1 = y0 + min(floors, floor + group) * floor_h - 0.24
        louver = any(index in louver_floors for index in range(floor, min(floors, floor + group)))
        for face in range(4):
            bays = n_front_l1 if face < 2 else n_side_l1
            limit = fx if face < 2 else fz
            span = 2 * limit
            bay_w = span / bays
            for bay in range(bays):
                u0 = -limit + bay * bay_w + 0.10
                u1 = -limit + (bay + 1) * bay_w - 0.10
                side = "hull_dark" if louver else hashed_swatch(seed + 9, floor // group, bay, face, lit_bonus * 0.7)
                face_quad(t.lods[1], face, w, d, u0, u1, py0, py1, 0.072, side)

    for i in range(1, n_front_l1):
        u = -fx + i * (2 * fx / n_front_l1)
        box_one(t.lods[1], (u, (y0 + y1) * 0.5, d * 0.5 + 0.17), (0.24, y1 - y0, 0.30), "gunmetal")
        box_one(t.lods[1], (u, (y0 + y1) * 0.5, -d * 0.5 - 0.17), (0.24, y1 - y0, 0.30), "gunmetal")
    for i in range(1, n_side_l1):
        u = -fz + i * (2 * fz / n_side_l1)
        box_one(t.lods[1], (w * 0.5 + 0.17, (y0 + y1) * 0.5, u), (0.30, y1 - y0, 0.24), "gunmetal")
        box_one(t.lods[1], (-w * 0.5 - 0.17, (y0 + y1) * 0.5, u), (0.30, y1 - y0, 0.24), "gunmetal")


def podium(t):
    # Ground terraces and podium masses.
    t.prism(rect_profile(56, 46, 6.0), 0.0, 1.35, "concrete", "hull_dark", at=L01)
    t.prism(rect_profile(52, 42, 5.0), 1.35, 3.35, "hull_dark", "concrete", at=L01)
    t.prism(rect_profile(46, 36, 4.0), 3.35, 22.4, "hull", "hull_dark", at=L01)
    t.prism(rect_profile(50, 40, 4.5), 22.4, 23.6, "hull_dark", "concrete", at=L01)

    # Podium corner buttresses.
    for sx in (-1, 1):
        for sz in (-1, 1):
            cx, cz = sx * 21.65, sz * 16.65
            t.prism(rect_profile(4.2, 4.2, 1.15, cx, cz), 3.2, 23.7, "gunmetal", "steel", "hull_dark", at=L01)
            t.box((cx, 23.8, cz), (4.45, 0.55, 4.45), "hull_light", at=L01)
            t.box((cx, 12.6, cz + sz * 2.15), (1.2, 0.28, 0.18), "neon_cyan" if sz > 0 else "neon_pink", at=L0)

    # Entrance podium, recessed lobby and canopy.
    t.box((0, 10.2, 18.12), (13.2, 12.8, 0.18), "glass", at=L01)
    for x in (-4.1, 0.0, 4.1):
        t.box((x, 10.2, 18.30), (0.24, 12.1, 0.32), "steel", at=L01)
    t.box((0, 15.65, 18.38), (11.2, 0.18, 0.30), "neon_cyan", at=L0)
    for sx in (-1, 1):
        t.prism(rect_profile(2.05, 2.3, 0.48, sx * 7.65, 19.3), 3.2, 18.0, "steel", "hull_light", "gunmetal", at=L01)
        t.box((sx * 6.6, 10.7, 20.48), (0.22, 12.2, 0.16), "neon_cyan" if sx < 0 else "neon_pink", at=L01)
    t.box((0, 17.1, 20.85), (19.6, 1.25, 6.2), "gunmetal", at=L01)
    t.box((0, 16.42, 21.05), (15.2, 0.14, 4.8), "neon_cyan", at=L01)
    for sx in (-1, 1):
        t.beam((sx * 8.7, 16.45, 23.35), (sx * 8.7, 20.9, 18.25), 0.36, "steel", at=L0)
    t.box((0, 20.1, 18.38), (17.2, 3.4, 1.0), "hull_dark", at=L01)
    t.box((0, 20.45, 18.94), (10.6, 0.26, 0.18), "neon_pink", at=L0)
    t.box((0, 19.45, 18.94), (7.4, 0.20, 0.18), "neon_cyan", at=L0)
    t.box((0, 18.65, 18.94), (4.6, 0.16, 0.18), "neon_pink", at=L0)

    # Street steps.
    for k, (width, zlen, y) in enumerate(((22, 4.0, 0.42), (25, 4.8, 0.78), (28, 5.6, 1.06))):
        t.box((0, y + 0.24, 21.0 + zlen * 0.25), (width, 0.48, zlen), "concrete", at=L0 if k else L01)

    # Podium shop/lobby bays, side glazing and frames.
    t.prism(rect_profile(46.82, 36.82, 4.22), 12.85, 13.35, "hull_light", "steel", at=L0)
    t.prism(rect_profile(46.64, 36.64, 4.15), 21.35, 21.80, "hull_light", "steel", at=L0)

    # Front outer bays, either side of the central portal.
    for index, (lo, hi) in enumerate(((-19.0, -9.1), (9.1, 19.0))):
        bays = 3
        bay_w = (hi - lo) / bays
        for row, (y0, y1, bonus) in enumerate(((4.2, 12.4, 0.10), (13.8, 21.1, 0.02))):
            for bay in range(bays):
                u0 = lo + bay * bay_w + 0.13
                u1 = lo + (bay + 1) * bay_w - 0.13
                side = hashed_swatch(17 + index, row, bay, 0, bonus)
                face_quad(t.lods[0], 0, 46, 36, u0, u1, y0, y1, 0.068, side)
    for x in (-18.8, -13.9, -9.0, 9.0, 13.9, 18.8):
        t.box((x, 12.72, 18.28), (0.36, 18.3, 0.52), "gunmetal", at=L0)
    for z in (-14.0, -9.35, -4.7, 0.0, 4.7, 9.35, 14.0):
        t.box((23.28, 12.72, z), (0.50, 18.3, 0.34), "gunmetal", at=L0)
        t.box((-23.28, 12.72, z), (0.50, 18.3, 0.34), "gunmetal", at=L0)
    # Side and back bays.
    for face in (1, 2, 3):
        # face_quad expects the core dimensions associated with this face.
        # Back uses w=46,d=36; sides use w=46,d=36 too because the builder keeps those
        # as the podium footprint axes. Front/back span X, sides span Z.
        bays = 7 if face == 1 else 5
        limit = 18.6 if face == 1 else 14.2
        bay_w = 2 * limit / bays
        for row, (y0, y1, bonus) in enumerate(((4.2, 12.4, 0.03), (13.8, 21.1, 0.01))):
            for bay in range(bays):
                u0 = -limit + bay * bay_w + 0.13
                u1 = -limit + (bay + 1) * bay_w - 0.13
                side = hashed_swatch(31 + face, row, bay, face, bonus)
                face_quad(t.lods[0], face, 46, 36, u0, u1, y0, y1, 0.068, side)

    # Rear service grilles and utility pipes.
    for x, width in ((-10.5, 12.0), (10.5, 12.0)):
        t.box((x, 10.0, -18.38), (width, 8.0, 0.52), "hull_dark", at=L0)
        for y in (7.6, 10.0, 12.4):
            t.box((x, y, -18.72), (width * 0.88, 0.30, 0.40), "steel", at=L0)
    for x, r in ((-20.0, 0.42), (-19.0, 0.26), (-18.1, 0.20)):
        t.cylinder((x, 3.4, -18.45), (x, 22.1, -18.45), r, "steel", segments=8, at=L0)
    for y in (7.0, 13.8, 20.6):
        t.box((-19.0, y, -18.72), (3.2, 0.28, 0.85), "gunmetal", at=L0)

    # LOD1 podium doors and large panels.
    for face, limit, bays in ((0, 14.4, 4), (1, 14.4, 4), (2, 10.4, 3), (3, 10.4, 3)):
        for row, (y0, y1) in enumerate(((4.5, 12.2), (14.0, 20.9))):
            for bay in range(bays):
                u0 = -limit + bay * (2 * limit / bays) + 0.2
                u1 = -limit + (bay + 1) * (2 * limit / bays) - 0.2
                side = "glass" if face == 0 and bay in (1, 2) else hashed_swatch(51 + face, row, bay, face)
                face_quad(t.lods[1], face, 46, 36, u0, u1, y0, y1, 0.075, side)
    # LOD2 podium is two clean masses plus canopy.
    t.prism(rect_profile(55.2, 45.2, 6.0), 0.0, 3.35, "hull_dark", "concrete", at=(2,))
    t.prism(rect_profile(46.4, 36.4, 4.0), 3.35, 23.45, "hull", "hull_dark", at=(2,))

    # Roof terrace parapets and plant.
    for z in (-19.62, 19.62):
        t.box((0, 24.08, z), (49.0, 0.96, 0.42), "hull_light", at=L01)
    for x in (-24.58, 24.58):
        t.box((x, 24.08, 0), (0.42, 0.96, 39.1), "hull_light", at=L01)
    t.box((0, 23.72, 20.02), (38.8, 0.12, 0.16), "neon_cyan", at=L0)
    t.box((24.95, 23.72, 0), (0.16, 0.12, 29.5), "neon_pink", at=L0)

    # Rooftop mechanical volumes, cooling stacks, dish mast and skylight.
    t.box((-12.2, 25.18, -8.2), (9.2, 3.2, 6.2), "hull_dark", at=L01)
    t.box((-12.2, 26.84, -8.2), (8.0, 0.20, 5.0), "steel", at=L01)
    t.box((-1.0, 24.95, -10.4), (7.6, 2.7, 4.4), "concrete", at=L01)
    t.box((12.6, 25.15, -10.0), (8.6, 3.1, 5.8), "gunmetal", at=L01)
    t.box((12.6, 26.78, -10.0), (7.2, 0.18, 4.6), "steel", at=L0)
    for x in (-14.0, -10.6):
        t.cylinder((x, 26.7, -6.8), (x, 29.8, -6.8), 0.86, "steel", segments=10, at=L0, cap_end="hull_dark")
        t.cylinder((x, 29.78, -6.8), (x, 29.98, -6.8), 0.99, "gunmetal", segments=10, at=L0)
    for z in (-10.8, -8.8):
        t.cylinder((11.2, 26.7, z), (11.2, 28.8, z), 1.6, "gunmetal", segments=10, at=L0, cap_end="steel")
    t.box((5.6, 24.4, 3.6), (11.0, 1.35, 10.8), "glass", at=L0)
    t.box((5.6, 25.08, 3.6), (11.3, 0.20, 11.1), "steel", at=L0)
    # Antenna mast.
    t.cylinder((15.8, 23.6, 12.2), (15.8, 36.5, 12.2), 0.24, "steel", segments=8, at=L01)
    for y, half in ((28.0, 2.4), (32.0, 1.8)):
        t.box((15.8, y, 12.2), (half * 2, 0.16, 0.16), "gunmetal", at=L0)
    t.box((15.8, 36.8, 12.2), (0.46, 0.46, 0.46), "warning", at=L01)
    t.box((-18.4, 34.4, -13.8), (1.1, 2.2, 1.1), "hull_dark", at=L0)
    t.box((-18.4, 35.6, -13.8), (0.28, 0.28, 0.28), "warning", at=L0)

    t.collider((0, 11.8, 0), (46.0, 23.6, 36.0))
    t.collider((0, 1.7, 0), (56.0, 3.4, 46.0))
    t.collider((0, 17.1, 21.0), (19.6, 1.25, 6.2))
    t.collider((0, 25.5, -8.4), (15.0, 5.2, 10.4))


def transfer_belt(t):
    # Flared mechanical collar under the sky deck.
    t.prism(rect_profile(38.0, 32.0, 4.5), 116.0, 119.0, "gunmetal", "hull_dark")
    t.prism(rect_profile(45.0, 38.0, 5.0), 118.3, 126.5, "hull", "hull_dark")
    t.prism(rect_profile(47.0, 40.0, 5.5), 126.5, 128.0, "hull_dark", "concrete")

    # Structural under-brackets.
    for sx in (-1, 1):
        for sz in (-1, 1):
            t.beam((sx * 14.2, 106.5, sz * 11.2), (sx * 19.0, 116.25, sz * 14.5), 0.72, "steel", at=L01)

    # Raised belt bands.
    for y, thick, side in ((120.3, 0.55, "steel"), (123.15, 0.46, "hull_light"), (125.55, 0.62, "steel")):
        t.prism(rect_profile(45.65, 38.65, 5.16), y - thick * 0.5, y + thick * 0.5, side, "hull_light", at=L0 if y < 125 else L01)

    # Long louver vents and neon belt lines on all four faces.
    for face in range(4):
        if face == 0:
            z = 19.42
            t.box((0, 121.8, z), (34.0, 1.5, 0.42), "hull_dark", at=L01)
            for y in (121.25, 121.8, 122.35):
                t.box((0, y, z + 0.26), (32.8, 0.18, 0.24), "steel", at=L0)
            t.box((0, 123.9, 19.25), (37.0, 0.18, 0.20), "neon_cyan", at=L01)
            t.box((9.8, 120.35, 19.36), (11.5, 0.65, 0.26), "neon_pink", at=L0)
        elif face == 1:
            z = -19.42
            t.box((0, 121.8, z), (34.0, 1.5, 0.42), "hull_dark", at=L01)
            for y in (121.25, 121.8, 122.35):
                t.box((0, y, z - 0.26), (32.8, 0.18, 0.24), "steel", at=L0)
            t.box((0, 123.9, -19.25), (37.0, 0.18, 0.20), "neon_pink", at=L01)
        elif face == 2:
            x = 22.92
            t.box((x, 121.8, 0), (0.42, 1.5, 28.4), "hull_dark", at=L01)
            for y in (121.25, 121.8, 122.35):
                t.box((x + 0.26, y, 0), (0.24, 0.18, 27.2), "steel", at=L0)
            t.box((22.78, 123.9, 0), (0.20, 0.18, 31.0), "neon_cyan", at=L01)
        else:
            x = -22.92
            t.box((x, 121.8, 0), (0.42, 1.5, 28.4), "hull_dark", at=L01)
            for y in (121.25, 121.8, 122.35):
                t.box((x - 0.26, y, 0), (0.24, 0.18, 27.2), "steel", at=L0)
            t.box((-22.78, 123.9, 0), (0.20, 0.18, 31.0), "neon_pink", at=L01)

    # Small machinery pods on the belt corners.
    for sx, cz in ((1, 1), (-1, -1)):
        t.box((sx * 19.2, 122.8, cz * 16.5), (4.2, 2.6, 2.6), "gunmetal", at=L01)
        t.box((sx * 19.2, 124.2, cz * 17.88), (3.0, 0.24, 0.26), "neon_cyan" if sx > 0 else "neon_pink", at=L0)

    t.collider((0, 122.0, 0), (45.0, 12.0, 38.0))


def landing_pad(t):
    # A generous east-side cantilever at the transfer-belt roof.
    cx, cz = 31.5, 0.0
    deck_profile = rect_profile(22.0, 19.0, 3.2, cx, cz)
    t.prism(deck_profile, 128.62, 129.34, "hull_dark", "concrete", "hull_dark", at=ALL)
    # Thin perimeter light rails replace a glowing solid underside.
    for z in (-9.58, 9.58):
        t.box((cx, 128.94, cz + z), (20.8, 0.18, 0.16), "neon_cyan", at=L01)
    t.box((cx + 11.08, 128.94, cz), (0.16, 0.18, 18.4), "neon_cyan", at=L01)
    t.box((cx - 10.78, 128.90, cz), (0.16, 0.18, 17.8), "neon_pink", at=L01)

    # Pad structure, under-beams and outer rail.
    for z in (-8.3, 8.3):
        t.beam((18.8, 105.5, z * 1.22), (29.0, 128.4, z), 0.72, "steel", at=L01)
        t.beam((23.1, 122.0, z * 0.75), (31.5, 128.42, z), 0.52, "gunmetal", at=L0)
    t.beam((18.7, 104.5, 0), (31.5, 128.4, 0), 0.85, "gunmetal", at=L0)

    # Landing H and edge markings.
    top = 129.39
    for x in (cx - 3.4, cx + 3.4):
        t.box((x, top, cz), (0.78, 0.07, 7.6), "sodium", at=L01)
    t.box((cx, top, cz), (6.0, 0.07, 0.78), "sodium", at=L01)
    # Perimeter dashes.
    for z in (-6.9, 6.9):
        for x in (cx - 6.0, cx, cx + 6.0):
            t.box((x, top + 0.01, cz + z), (3.2, 0.055, 0.34), "hazard_faded", at=L0)
    for x in (cx - 7.2, cx + 7.2):
        for z in (-4.2, 0.0, 4.2):
            t.box((x, top + 0.01, cz + z), (0.34, 0.055, 2.0), "hazard_faded", at=L0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            t.box((cx + sx * 8.8, top + 0.05, cz + sz * 7.45), (0.42, 0.16, 0.42), "neon_cyan", at=L01)

    # Rail on the outer three edges. The west side opens onto the sky deck.
    for z in (-9.15, 9.15):
        t.box((cx + 0.35, 129.95, cz + z), (21.0, 0.16, 0.20), "steel", at=L01)
        for x in (cx - 9.2, cx - 3.0, cx + 3.0, cx + 9.2):
            t.box((x, 129.72, cz + z), (0.18, 1.10, 0.18), "gunmetal", at=L01)
    t.box((cx + 10.55, 129.95, cz), (0.20, 0.16, 18.0), "steel", at=L01)
    for z in (-6.0, 0.0, 6.0):
        t.box((cx + 10.55, 129.72, cz + z), (0.18, 1.10, 0.18), "gunmetal", at=L01)

    # Pad beacons under each corner.
    for sx in (-1, 1):
        for sz in (-1, 1):
            t.box((cx + sx * 9.9, 128.48, cz + sz * 8.35), (0.42, 0.28, 0.42), "neon_pink", at=L0)

    t.marker("RoofPad", (cx, 129.44, cz), 8.3)
    t.collider((cx, 129.0, cz), (22.0, 1.0, 19.0))


def lower_shaft(t):
    shaft(t, 24.0, 116.0, 36.0, 30.0, 4.0, 23, seed=11, louver_floors=(5, 11, 17), stronger_floors=(0, 8, 16, 22), lit_bonus=0.0)
    # Four exposed corner mega-columns.
    for sx in (-1, 1):
        for sz in (-1, 1):
            cx, cz = sx * 16.15, sz * 13.15
            t.prism(rect_profile(4.2, 4.2, 1.08, cx, cz), 24.0, 118.2, "gunmetal", "steel", at=L01)
            for y in (39.2, 62.8, 85.6, 108.4):
                t.box((cx, y, cz), (4.42, 0.68, 4.42), "steel", at=L0)
            t.box((cx, 117.9, cz), (4.95, 1.28, 4.95), "hull_light", at=L01)
            t.box((cx, 118.9, cz + sz * 0.0), (3.2, 0.34, 3.2), "warning", at=L0)

    # Heavy chevron outriggers on both side faces.
    for sign in (-1, 1):
        x = sign * (18.36 if sign > 0 else 18.36)
        x = sign * 18.36
        for y0, y1 in ((29.0, 65.0), (72.0, 108.0)):
            t.beam((x, y0, -10.6), (x, y1, 10.6), 0.52, "steel", at=L01)
            t.beam((x, y0, 10.6), (x, y1, -10.6), 0.52, "steel", at=L01)
            t.box((x + sign * 0.32, (y0 + y1) * 0.5, 0), (0.55, 1.75, 1.75), "gunmetal", at=L0)
            t.box((x + sign * 0.62, (y0 + y1) * 0.5, 0), (0.18, 0.90, 0.30), "neon_cyan" if sign > 0 else "neon_pink", at=L0)
    # One forward diagonal brace under the mechanical floors.
    t.beam((-13.2, 73.0, 15.42), (13.2, 113.0, 15.42), 0.58, "steel", at=L01)
    t.box((0, 93.0, 15.80), (1.7, 1.7, 0.7), "gunmetal", at=L0)
    # Corner light channels.
    for sx in (-1, 1):
        z = 15.32
        t.box((sx * 14.35, 70.0, z), (0.20, 85.4, 0.20), "neon_cyan" if sx > 0 else "neon_pink", at=L01)
    for z in (-10.9, 10.9):
        t.box((18.48, 70.0, z), (0.20, 85.4, 0.20), "neon_cyan", at=L0)

    # Flare braces at the transition to the transfer belt.
    for sx in (-1, 1):
        t.beam((sx * 18.0, 112.2, 0), (sx * 21.0, 118.8, 0), 0.78, "steel", at=L0)
        t.beam((0, 112.2, 14.9), (0, 118.8, 18.0), 0.72, "steel", at=L0)

    # Obstruction beacons on the top corners.
    for sx in (-1, 1):
        for sz in (-1, 1):
            t.box((sx * 18.35, 116.7, sz * 15.35), (0.42, 0.42, 0.42), "warning", at=L01)

    t.collider((0, 70.0, 0), (36.0, 92.0, 30.0))


def upper_shaft(t):
    shaft(t, 128.0, 244.0, 30.0, 25.0, 3.5, 29, seed=47, louver_floors=(6, 14, 22), stronger_floors=(8, 16, 23, 28), lit_bonus=0.04)
    # Corner pylons.
    for sx in (-1, 1):
        for sz in (-1, 1):
            cx, cz = sx * 13.35, sz * 10.85
            t.prism(rect_profile(3.25, 3.25, 0.9, cx, cz), 128.0, 244.8, "gunmetal", "steel", at=L01)
            for y in (154.0, 183.0, 212.0, 238.0):
                t.box((cx, y, cz), (3.45, 0.58, 3.45), "steel", at=L0)
            t.box((cx, 244.9, cz), (3.85, 0.95, 3.85), "hull_light", at=L01)

    # Signature diagonal service spine on the front facade.
    t.beam((-13.0, 132.5, 13.03), (13.0, 240.5, 13.03), 1.02, "steel", at=L01)
    t.beam((-11.7, 139.2, 13.48), (11.7, 233.8, 13.48), 0.20, "neon_cyan", at=L01)
    for tpos in (0.02, 0.25, 0.50, 0.75, 0.98):
        x = -13.0 + 26.0 * tpos
        y = 132.5 + 108.0 * tpos
        t.box((x, y, 13.18), (1.55, 2.15, 1.15), "gunmetal", at=L01)
        if tpos in (0.25, 0.50, 0.75):
            t.box((x, y, 13.84), (0.40, 1.10, 0.18), "neon_pink", at=L0)

    # Diamond exoskeleton on the right face.
    xr = 15.38
    diamond = ((xr, 134.5, -10.3), (xr, 187.5, 0.0), (xr, 134.5, 10.3), (xr, 187.5, 0.0),
               (xr, 239.5, -10.3), (xr, 187.5, 0.0), (xr, 239.5, 10.3))
    t.beam(diamond[0], diamond[1], 0.72, "gunmetal", at=L01)
    t.beam(diamond[2], diamond[1], 0.72, "gunmetal", at=L01)
    t.beam((xr, 187.5, 0.0), diamond[4], 0.72, "gunmetal", at=L01)
    t.beam((xr, 187.5, 0.0), diamond[6], 0.72, "gunmetal", at=L01)
    t.box((xr + 0.44, 187.5, 0.0), (1.12, 2.35, 2.35), "steel", at=L01)
    t.box((xr + 0.82, 187.5, 0.0), (0.18, 1.15, 0.36), "neon_cyan", at=L01)
    for z, y in ((-10.3, 134.5), (10.3, 134.5), (-10.3, 239.5), (10.3, 239.5)):
        t.box((xr + 0.36, y, z), (0.95, 1.35, 1.35), "steel", at=L0)

    # Left-side data spine with physical pipes, brackets and an illuminated conduit.
    for z, r, side in ((-3.5, 0.43, "steel"), (-2.25, 0.27, "gunmetal"), (3.8, 0.48, "steel")):
        t.cylinder((-16.2, 130.0, z), (-16.2, 242.0, z), r, side, segments=8, at=L01)
    t.cylinder((-16.55, 131.0, 0.8), (-16.55, 241.0, 0.8), 0.13, "neon_cyan", segments=6, at=L0)
    for y in range(135, 240, 16):
        t.box((-16.05, y, 0.0), (1.15, 0.32, 9.5), "hull_dark", at=L0)
        t.box((-16.72, y, 0.8), (0.24, 0.48, 0.48), "neon_cyan", at=L0)

    # Back mechanical pods.
    for cx, cy, swatch in ((-7.4, 157.5, "gunmetal"), (6.2, 201.5, "hull_dark")):
        t.box((cx, cy, -13.16), (10.4, 15.0, 1.25), "hull_dark", at=L01)
        for probe_y in (cy - 4.7, cy, cy + 4.7):
            t.box((cx, probe_y, -13.92), (9.3, 0.42, 0.36), "steel", at=L0)
        t.box((cx, cy + 6.5, -13.68), (7.6, 0.18, 0.22), "neon_pink", at=L01)
        for sx in (-1, 1):
            t.beam((cx + sx * 4.7, cy + 6.7, -13.0), (cx + sx * 4.7, cy + 10.0, -12.55), 0.42, "steel", at=L0)

    # Maintenance terrace on the left.
    t.prism(rect_profile(8.0, 14.0, 1.5, -18.9, 0.5), 195.8, 196.55, "hull_dark", "steel", at=L01)
    t.box((-22.9, 197.75, 0.5), (0.16, 0.16, 12.7), "steel", at=L01)
    for z in (-5.25, 0.5, 6.25):
        t.box((-22.9, 197.14, z), (0.18, 1.18, 0.18), "gunmetal", at=L0)
    t.beam((-15.2, 187.0, 0.5), (-22.4, 196.0, 0.5), 0.42, "steel", at=L01)
    t.box((-22.8, 197.0, 0.5), (0.44, 0.44, 0.44), "neon_cyan", at=L01)
    t.box((-23.1, 196.0, 0.5), (0.18, 0.16, 9.8), "neon_pink", at=L0)

    # Tall holographic "M9" billboard on the front-left facade.
    bx, by, bz = -6.55, 190.0, 13.22
    t.box((bx, by, bz), (10.4, 43.0, 1.0), "hull_dark", at=L01)
    for x in (bx - 5.25, bx + 5.25):
        t.box((x, by, bz + 0.16), (0.48, 43.8, 1.24), "steel", at=L01)
    for y in (by - 21.7, by + 21.7):
        t.box((bx, y, bz + 0.16), (10.9, 0.48, 1.24), "steel", at=L01)
    # Side neon rails.
    t.box((bx - 4.94, by, bz + 0.83), (0.14, 40.2, 0.14), "neon_cyan", at=L01)
    t.box((bx + 4.94, by, bz + 0.83), (0.14, 40.2, 0.14), "neon_pink", at=L01)
    # Mounting brackets back to the facade.
    for y in (by - 19.0, by, by + 19.0):
        for x in (bx - 4.9, bx + 4.9):
            t.beam((x, y, 12.56), (x, y, bz), 0.34, "gunmetal", at=L0)
    # Large M glyph.
    zf = bz + 0.63
    thick = 0.46
    t.beam((bx - 3.15, 194.4, zf), (bx - 3.15, 208.4, zf), thick, "neon_pink", at=L01)
    t.beam((bx + 3.15, 194.4, zf), (bx + 3.15, 208.4, zf), thick, "neon_pink", at=L01)
    t.beam((bx - 3.15, 208.4, zf), (bx, 200.8, zf), thick, "neon_pink", at=L01)
    t.beam((bx + 3.15, 208.4, zf), (bx, 200.8, zf), thick, "neon_pink", at=L01)
    # Large 9 glyph, drawn as an upper loop and a continuous descending right stem.
    gx0, gx1, gy0, gy1 = bx - 2.55, bx + 2.55, 172.0, 186.2
    loop_bottom = gy0 + 9.2
    t.beam((gx0, gy1, zf), (gx1, gy1, zf), thick, "neon_cyan", at=L01)
    t.beam((gx0, gy1, zf), (gx0, loop_bottom, zf), thick, "neon_cyan", at=L01)
    t.beam((gx0, loop_bottom, zf), (gx1, loop_bottom, zf), thick, "neon_cyan", at=L01)
    t.beam((gx1, gy1, zf), (gx1, gy0, zf), thick, "neon_cyan", at=L01)
    # Signal bars and corner pips around the glyphs.
    for y in (168.9, 170.1, 213.1, 214.6):
        t.box((bx, y, zf), (7.6, 0.22, 0.16), "neon_pink" if y > 200 else "neon_cyan", at=L0)
    for sx in (-1, 1):
        for y in (173.3, 181.5, 188.8, 211.8):
            t.box((bx + sx * 4.35, y, zf), (0.48, 0.48, 0.18), "neon_cyan" if y < 190 else "neon_pink", at=L0)

    # Small horizontal sign on the belt-facing right-front corner of shaft B.
    t.box((10.0, 149.2, 12.82), (9.8, 2.7, 0.72), "hull_dark", at=L01)
    t.box((10.0, 149.2, 13.26), (8.2, 0.56, 0.16), "neon_pink", at=L01)
    t.box((8.0, 150.15, 13.26), (3.0, 0.20, 0.16), "neon_cyan", at=L0)

    # Obstruction beacons around the top corners.
    for sx in (-1, 1):
        for sz in (-1, 1):
            t.box((sx * 15.15, 244.1, sz * 12.65), (0.42, 0.42, 0.42), "warning", at=L01)

    t.collider((0, 186.0, 0), (30.0, 116.0, 25.0))


def crown(t):
    # Flared crown collar and observation roof.
    t.prism(rect_profile(35.0, 29.0, 4.0), 240.0, 249.4, "hull", "hull_dark")
    for y, thick, side in ((242.0, 0.55, "steel"), (246.0, 0.44, "hull_light"), (248.9, 0.72, "steel")):
        t.prism(rect_profile(35.58, 29.58, 4.16), y - thick * 0.5, y + thick * 0.5, side, "hull_light", at=L01)
    t.prism(rect_profile(33.4, 27.4, 4.0), 249.4, 251.0, "hull_dark", "concrete")

    # Louver band and neon split around the collar.
    for face in (0, 1, 2, 3):
        if face == 0:
            t.box((0, 245.1, 14.86), (26.0, 1.4, 0.42), "hull_dark", at=L01)
            t.box((0, 247.55, 14.84), (25.0, 0.18, 0.20), "neon_cyan", at=L01)
        elif face == 2:
            t.box((17.85, 245.1, 0), (0.42, 1.4, 20.5), "hull_dark", at=L01)
            t.box((17.84, 247.55, 0), (0.20, 0.18, 20.5), "neon_pink", at=L01)

    # Lantern shaft.
    shaft(t, 251.0, 303.0, 20.0, 17.0, 3.0, 10, seed=73, louver_floors=(2, 7), stronger_floors=(0, 9), lit_bonus=0.19)
    # Crown exoskeleton columns.
    for sx in (-1, 1):
        for sz in (-1, 1):
            cx, cz = sx * 10.45, sz * 9.0
            t.prism(rect_profile(2.45, 2.45, 0.68, cx, cz), 249.5, 303.8, "gunmetal", "steel", at=L01)
            for y in (264.0, 283.0, 300.0):
                t.box((cx, y, cz), (2.65, 0.55, 2.65), "steel", at=L0)
            t.box((cx, 303.9, cz), (2.85, 0.66, 2.85), "hull_light", at=L01)
    # X braces on the front and back of the lantern.
    for z in (9.97, -9.97):
        t.beam((-10.3, 253.0, z), (10.3, 298.0, z), 0.48, "steel", at=L01)
        t.beam((10.3, 253.0, z), (-10.3, 298.0, z), 0.48, "steel", at=L0)
    # Vertical glowing channels on the four chamfer shoulders.
    for sx in (-1, 1):
        for sz in (-1, 1):
            t.box((sx * 7.0, 277.0, sz * 8.67), (0.17, 48.0, 0.17), "neon_cyan" if sx * sz > 0 else "neon_pink", at=L01)

    # Asymmetric tapered blades.
    left_sections = [
        (rect_profile(3.8, 17.4, 1.25, -11.3, -0.8), 250.0),
        (rect_profile(3.3, 15.2, 1.15, -12.35, -1.15), 292.0),
        (rect_profile(2.6, 11.2, 0.9, -11.9, -1.8), 326.0),
        (rect_profile(1.6, 6.4, 0.56, -10.6, -2.2), 347.0),
        (rect_profile(0.7, 2.4, 0.22, -9.6, -2.3), 356.0),
    ]
    right_sections = [
        (rect_profile(3.35, 15.4, 1.12, 11.25, 0.9), 250.0),
        (rect_profile(2.85, 12.7, 1.0, 12.05, 1.25), 286.0),
        (rect_profile(2.1, 8.8, 0.76, 11.3, 1.55), 315.0),
        (rect_profile(1.15, 4.4, 0.42, 10.35, 1.75), 331.0),
    ]
    t.raw_loft(left_sections, "hull", "steel", "hull_dark", at=L01)
    t.raw_loft(right_sections, "gunmetal", "steel", "hull_dark", at=L01)
    # Simplifed two-section blades for LOD2.
    t.raw_loft([(rect_profile(3.7, 17.2, 1.2, -11.45, -0.9), 250.0),
                (rect_profile(1.0, 4.0, 0.35, -10.0, -2.25), 354.0)], "hull", "steel", "hull_dark", at=(2,))
    t.raw_loft([(rect_profile(3.3, 15.3, 1.1, 11.3, 0.95), 250.0),
                (rect_profile(0.9, 3.2, 0.3, 10.55, 1.72), 330.0)], "gunmetal", "steel", "hull_dark", at=(2,))

    # Structural collars and edge lights on the blades.
    for profile, y in ((rect_profile(3.95, 17.55, 1.3, -11.3, -0.8), 270.0),
                       (rect_profile(3.46, 15.55, 1.2, -12.15, -1.05), 302.0),
                       (rect_profile(2.68, 11.4, 0.94, -11.9, -1.8), 326.0)):
        t.prism(profile, y - 0.27, y + 0.27, "steel", "hull_light", at=L01)
    for profile, y in ((rect_profile(3.45, 15.65, 1.15, 11.25, 0.9), 269.0),
                       (rect_profile(2.64, 11.6, 0.9, 11.82, 1.4), 298.0),
                       (rect_profile(2.15, 9.0, 0.78, 11.3, 1.55), 315.0)):
        t.prism(profile, y - 0.25, y + 0.25, "steel", "hull_light", at=L01)

    # Emissive leading strips on the blades.
    left_light = [(-11.2, 254.0, 7.55), (-12.3, 291.5, 6.15), (-11.8, 325.5, 3.42), (-10.5, 346.0, 0.52)]
    right_light = [(11.2, 254.0, 8.1), (12.0, 285.5, 7.12), (11.2, 314.5, 5.68), (10.3, 330.5, 3.55)]
    for path, side in ((left_light, "neon_cyan"), (right_light, "neon_pink")):
        for a, c in zip(path, path[1:]):
            t.beam(a, c, 0.24, side, at=L01)

    # Central tapered spire and luminous collar rings.
    cx, cz = 1.15, -1.35
    spire_sections = [(2.75, 302.0), (2.15, 320.0), (1.4, 339.0), (0.68, 353.0), (0.22, 363.0), (0.08, 369.0)]

    def oct_ring(radius, y):
        return [(cx + radius * math.cos(math.pi / 8 + k * math.pi / 4), y,
                 cz + radius * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]

    for level, sections in ((0, spire_sections), (1, [spire_sections[0], spire_sections[2], spire_sections[4], spire_sections[5]])):
        t.lods[level].raw_loft([oct_ring(r, y) for r, y in sections], SW("gunmetal"), cap_front=SW("hull_dark"), cap_back=SW("steel"))
    t.lods[2].raw_loft([oct_ring(2.75, 302.0), oct_ring(0.08, 369.0)], SW("gunmetal"), cap_front=SW("hull_dark"), cap_back=SW("steel"))
    for y, outer, inner, side, height in ((310.0, 2.72, 2.22, "steel", 0.48), (319.0, 2.50, 2.15, "neon_cyan", 0.16),
                                         (330.0, 1.93, 1.55, "steel", 0.44), (341.0, 1.45, 1.20, "neon_pink", 0.15),
                                         (350.5, 0.96, 0.74, "steel", 0.36)):
        t.lods[0].duct((cx, y, cz), outer, inner, height, SW(side))
        if side != "steel":
            t.lods[1].duct((cx, y, cz), outer + 0.03, inner, height * 1.2, SW(side))

    # Exterior flying buttresses tying blades to lantern and spire.
    t.beam((-10.1, 275.0, -1.2), (-8.8, 275.0, -1.25), 0.64, "steel", at=L01)
    t.beam((10.1, 276.0, 1.1), (8.8, 276.0, 1.1), 0.64, "steel", at=L01)
    t.beam((-12.35, 303.0, -1.2), (cx - 1.5, 301.0, cz), 0.72, "steel", at=L01)
    t.beam((11.9, 300.0, 1.45), (cx + 1.7, 299.0, cz), 0.68, "steel", at=L01)
    t.beam((-11.85, 326.0, -1.9), (cx - 0.8, 324.0, cz), 0.50, "steel", at=L0)
    t.beam((11.1, 317.0, 1.55), (cx + 0.7, 316.0, cz), 0.50, "steel", at=L0)

    # Roof antennas and beacons.
    for ax, az, top in ((-5.5, 5.8, 286.0), (5.8, -5.2, 296.0), (-12.4, 5.2, 278.0)):
        t.cylinder((ax, 250.0, az), (ax, top, az), 0.18, "steel", segments=6, at=L01)
        t.box((ax, top + 0.25, az), (0.46, 0.46, 0.46), "warning", at=L01)
    t.ico((cx, 369.25, cz), 0.62, "warning", at=L01, subdivisions=1)
    t.box((-9.6, 356.3, -2.3), (0.55, 0.55, 0.55), "warning", at=L01)
    t.box((10.35, 331.4, 1.75), (0.52, 0.52, 0.52), "warning", at=L01)
    t.box((-12.35, 292.0, 6.4), (0.36, 0.36, 0.36), "neon_cyan", at=L01)
    t.box((12.05, 286.0, 7.1), (0.36, 0.36, 0.36), "neon_pink", at=L01)

    # LOD2 crown collar and lantern already come from the prisms and shaft.
    t.collider((0, 245.0, 0), (35.0, 10.0, 29.0))
    t.collider((0, 277.0, 0), (20.0, 52.0, 17.0))
    # Blade and spire collision proxies.
    t.collider((-11.5, 274.0, -1.0), (4.1, 48.0, 17.6))
    t.collider((-11.8, 323.0, -1.8), (3.2, 54.0, 14.4))
    t.collider((11.5, 273.0, 1.0), (3.6, 46.0, 15.6))
    t.collider((11.1, 314.0, 1.5), (2.8, 36.0, 10.8))
    t.collider((cx, 335.5, cz), (4.4, 67.0, 4.4))


def build_tower():
    geo.configure({"form": {"corner_segments": 1, "edge_segments": 1, "curve_detail": 1.0}})
    t = Tower()
    podium(t)
    lower_shaft(t)
    transfer_belt(t)
    landing_pad(t)
    upper_shaft(t)
    crown(t)
    t.reshape_plan(PLAN_WIDTH_SCALE, PLAN_DEPTH_SCALE)
    return t


def make_palette():
    images = palette.make_images("HeroTower", PALETTE_OVERRIDES)
    material = palette.make_material("HeroTower", images)
    wear.add_preview_nodes(material, dust="#8f806b", wear=0.72, rain=0.20)
    bsdf = material.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        bsdf.inputs["Emission Strength"].default_value = 2.15
    return material, images


def mesh_triangles(obj):
    return sum(len(poly.vertices) - 2 for poly in obj.data.polygons)


def export_objects(tower, material, images, preview_dir, render=True, samples=48):
    export_col = collection(EXPORT_COLLECTION)
    models_dir = os.path.join(HERE, "exports")
    textures_dir = os.path.join(models_dir, "Textures")
    os.makedirs(textures_dir, exist_ok=True)
    os.makedirs(preview_dir, exist_ok=True)
    saved_images = palette.save_images(images, textures_dir)
    for image in images:
        try:
            image.pack()
        except RuntimeError:
            pass

    objects = []
    triangles = []
    for level in range(3):
        builder = tower.lods[level]
        obj = builder.to_object(f"HeroTower_LOD{level}", export_col, bevel_width=0.0)
        palette.apply_uvs(obj, palette_only=True)
        obj.data.materials.clear()
        obj.data.materials.append(material)
        for poly in obj.data.polygons:
            poly.material_index = 0
        wear.bake(obj)
        objects.append(obj)
        triangles.append(mesh_triangles(obj))

    for marker in tower.markers:
        empty = bpy.data.objects.new(marker["name"], None)
        empty.empty_display_type = "CIRCLE"
        empty.empty_display_size = max(0.5, marker["radius"])
        export_col.objects.link(empty)
        empty.parent = objects[0]
        empty.location = geo.to_blender(marker["position"])
        empty.rotation_euler = (math.radians(90), 0, 0)

    budgets = [24000, 6000, 500]
    if any(count > limit for count, limit in zip(triangles, budgets)):
        raise RuntimeError(f"Meridian 9 exceeded its LOD budget: {triangles} against {budgets}")

    manifest = {
        "name": "Meridian 9 Spire",
        "kit": "HeroTower",
        "generator": "Tools/HeroTower/generate.py",
        "units": "metres",
        "axes": "Unity space, +X right, +Y up, +Z front. Origin at plaza centre.",
        "plot": [PLOT_WIDTH, PLOT_DEPTH],
        "planScale": [PLAN_WIDTH_SCALE, PLAN_DEPTH_SCALE],
        "horizontalDimensions": {
            "plinth": [round(56.0 * PLAN_WIDTH_SCALE, 2), round(46.0 * PLAN_DEPTH_SCALE, 2)],
            "podium": [round(46.0 * PLAN_WIDTH_SCALE, 2), round(36.0 * PLAN_DEPTH_SCALE, 2)],
            "lowerShaft": [round(36.0 * PLAN_WIDTH_SCALE, 2), round(30.0 * PLAN_DEPTH_SCALE, 2)],
            "transferBelt": [round(45.0 * PLAN_WIDTH_SCALE, 2), round(38.0 * PLAN_DEPTH_SCALE, 2)],
            "upperShaft": [round(30.0 * PLAN_WIDTH_SCALE, 2), round(25.0 * PLAN_DEPTH_SCALE, 2)],
            "crownLantern": [round(20.0 * PLAN_WIDTH_SCALE, 2), round(17.0 * PLAN_DEPTH_SCALE, 2)],
        },
        "height": max(vertex.co.z for vertex in objects[0].data.vertices),
        "triangles": triangles,
        "lod": {
            "levels": 3,
            "naming": "HeroTower_LOD0..HeroTower_LOD2",
            "screenHeights": [0.32, 0.075, 0.012],
            "budget": budgets,
        },
        "palette": {
            "material": palette.material_name("HeroTower"),
            "colour": "Textures/HeroTower_Colour.png",
            "emission": "Textures/HeroTower_Emission.png",
            "metalSmooth": "Textures/HeroTower_MetalSmooth.png",
        },
        "colliders": tower.colliders,
        "markers": tower.markers,
        "renders": [
            "hero_night.png", "hero_day.png", "street_night.png", "human_scale_night.png",
            "human_vs_tower.png", "crown_night.png", "rear_night.png", "lods.png",
        ],
    }

    # FBX: selected export objects only, with the marker empties under LOD0.
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    for child in objects[0].children:
        child.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    fbx_path = os.path.join(models_dir, "HeroTower.fbx")
    bpy.ops.export_scene.fbx(
        filepath=fbx_path, use_selection=True, object_types={"MESH", "EMPTY"},
        axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL",
        mesh_smooth_type="EDGE", use_triangles=True, add_leaf_bones=False, bake_anim=False,
        path_mode="STRIP", use_mesh_modifiers=False, colors_type="LINEAR",
    )
    with open(os.path.join(models_dir, "HeroTower.manifest.json"), "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2)

    return objects, triangles, manifest, fbx_path, saved_images


def material_simple(name, colour, metallic=0.0, roughness=0.6, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*colour, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    elif "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.0
    return mat


def make_box_object(name, loc, size, material, col, bevel=0.0):
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for vertex in bm.verts:
        vertex.co.x *= size[0]
        vertex.co.y *= size[1]
        vertex.co.z *= size[2]
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    col.objects.link(obj)
    return obj


def make_beam_object(name, a, b, thickness, material, col):
    va, vb = Vector(a), Vector(b)
    axis = vb - va
    obj = make_box_object(name, (va + vb) * 0.5, (thickness, thickness, axis.length), material, col)
    obj.rotation_euler = axis.to_track_quat("Z", "Y").to_euler()
    return obj


def add_human_primitive(bm, shape, centre, size, radius=None, subdivisions=2):
    if shape == "box":
        result = bmesh.ops.create_cube(bm, size=1.0)
        for vertex in result["verts"]:
            vertex.co.x = vertex.co.x * size[0] + centre[0]
            vertex.co.y = vertex.co.y * size[1] + centre[1]
            vertex.co.z = vertex.co.z * size[2] + centre[2]
        return result["verts"]
    result = bmesh.ops.create_icosphere(bm, subdivisions=subdivisions, radius=radius)
    for vertex in result["verts"]:
        vertex.co.x = vertex.co.x * (size[0] / max(radius, 1e-5)) + centre[0]
        vertex.co.y = vertex.co.y * (size[1] / max(radius, 1e-5)) + centre[1]
        vertex.co.z = vertex.co.z * (size[2] / max(radius, 1e-5)) + centre[2]
    return result["verts"]


def make_human_object(name, loc, material, col):
    """A 1.8 m review-only mannequin built from angular hard-surface parts."""
    bm = bmesh.new()
    for sx in (-1, 1):
        # Boots, lower legs, thighs and hanging arms.
        add_human_primitive(bm, "box", (sx * 0.115, -0.035, 0.075), (0.18, 0.34, 0.15))
        add_human_primitive(bm, "box", (sx * 0.115, 0.0, 0.45), (0.145, 0.18, 0.60))
        add_human_primitive(bm, "box", (sx * 0.115, 0.0, 0.915), (0.18, 0.21, 0.33))
        add_human_primitive(bm, "box", (sx * 0.345, 0.0, 1.21), (0.115, 0.16, 0.55))
    add_human_primitive(bm, "box", (0.0, 0.0, 1.10), (0.38, 0.24, 0.22))
    add_human_primitive(bm, "box", (0.0, 0.0, 1.33), (0.43, 0.26, 0.39))
    add_human_primitive(bm, "box", (0.0, 0.0, 1.505), (0.56, 0.25, 0.11))
    add_human_primitive(bm, "box", (0.0, 0.0, 1.565), (0.11, 0.11, 0.11))
    add_human_primitive(bm, "ellipsoid", (0.0, 0.0, 1.68), (0.25, 0.25, 0.24), radius=0.125)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.018, segments=1, affect="EDGES", clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    col.objects.link(obj)
    return obj


def make_text_object(name, body, loc, size, material, col, align_x="LEFT"):
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = body
    curve.align_x = align_x
    curve.align_y = "CENTER"
    curve.size = size
    curve.extrude = max(0.006, size * 0.006)
    text = bpy.data.objects.new(name, curve)
    text.location = loc
    text.data.materials.append(material)
    col.objects.link(text)
    return text


def make_prism_object(name, profile_xz, z0, z1, material, col):
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    low = [bm.verts.new((x, y, z0)) for x, y in profile_xz]
    high = [bm.verts.new((x, y, z1)) for x, y in profile_xz]
    for i in range(len(profile_xz)):
        j = (i + 1) % len(profile_xz)
        bm.faces.new((low[i], low[j], high[j], high[i]))
    bm.faces.new(list(reversed(low)))
    bm.faces.new(high)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    return obj


def make_review_stage():
    stage = collection(STAGE_COLLECTION)
    context = collection(CONTEXT_COLLECTION)
    scale_street = collection(SCALE_STREET_COLLECTION)
    scale_elevation = collection(SCALE_ELEVATION_COLLECTION)
    night = collection(NIGHT_LIGHTS)
    day = collection(DAY_LIGHTS)

    asphalt = material_simple("Review_Asphalt", (0.018, 0.022, 0.030), 0.22, 0.25)
    # Subtle wet surface variation.
    nodes, links = asphalt.node_tree.nodes, asphalt.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.035
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Roughness"].default_value = 0.72
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.28
    ramp.color_ramp.elements[0].color = (0.010, 0.014, 0.022, 1)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.030, 0.036, 0.050, 1)
    links.new(noise.outputs["Fac"], ramp.inputs[0])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    plaza_mat = material_simple("Review_Plaza", (0.035, 0.042, 0.055), 0.28, 0.32)
    silhouette_mat = material_simple("Review_Silhouette", (0.014, 0.020, 0.030), 0.25, 0.42)
    neon_cyan = material_simple("Review_Cyan", (0.12, 0.35, 0.40), 0.0, 0.32, (0.30, 0.68, 0.76), 2.3)
    neon_pink = material_simple("Review_Rose", (0.34, 0.08, 0.13), 0.0, 0.34, (0.62, 0.20, 0.27), 1.7)
    neon_amber = material_simple("Review_Amber", (0.38, 0.23, 0.10), 0.0, 0.34, (0.76, 0.43, 0.20), 1.5)
    context_cool = material_simple("Context_Cool", (0.14, 0.25, 0.30), 0.0, 0.38, (0.28, 0.55, 0.63), 1.1)
    context_warm = material_simple("Context_Warm", (0.32, 0.22, 0.13), 0.0, 0.38, (0.62, 0.40, 0.22), 1.0)
    context_red = material_simple("Context_Red", (0.28, 0.13, 0.16), 0.0, 0.38, (0.52, 0.22, 0.26), 0.9)
    human_mat = material_simple("Review_Human", (0.41, 0.43, 0.44), 0.08, 0.58, (0.18, 0.20, 0.21), 0.18)
    scale_label_mat = material_simple("Review_ScaleLabel", (0.82, 0.88, 0.92), 0.0, 0.28, (0.60, 0.78, 0.86), 1.5)
    scale_human_label_mat = material_simple("Review_HumanLabel", (0.83, 0.66, 0.43), 0.0, 0.28, (0.75, 0.43, 0.20), 1.3)

    # Three 1.8 m humans at the entrance for the close scale view.
    plaza_z = 0.38
    street_human_locs = [(-10.4, -35.2, plaza_z), (-12.0, -36.4, plaza_z), (-13.3, -35.4, plaza_z)]
    for index, loc in enumerate(street_human_locs):
        make_human_object(f"Street Scale Human {index}", loc, human_mat, scale_street)
    hx, hy, hz = street_human_locs[0]
    gauge_x = hx + 0.72
    make_box_object("Human Gauge Line", (gauge_x, hy - 0.08, hz + HUMAN_HEIGHT * 0.5),
                    (0.028, 0.028, HUMAN_HEIGHT), neon_cyan, scale_street)
    for z in (hz, hz + HUMAN_HEIGHT):
        make_box_object("Human Gauge Tick", (gauge_x, hy - 0.08, z), (0.42, 0.035, 0.035), neon_cyan, scale_street)
    street_labels = [
        make_text_object("Street Scale Human Label", "1.8 m HUMAN", (gauge_x + 0.28, hy - 0.10, hz + HUMAN_HEIGHT + 0.38),
                         0.48, scale_label_mat, scale_street),
    ]

    # Full-height comparison sheet, aligned at the building's base.
    elevation_human_x = 38.0
    make_human_object("Elevation Scale Human", (elevation_human_x, -10.0, plaza_z), human_mat, scale_elevation)
    make_beam_object("Human Callout A", (elevation_human_x + 0.35, -10.0, plaza_z + HUMAN_HEIGHT + 0.35),
                     (54.0, -10.0, 52.0), 0.34, neon_cyan, scale_elevation)
    make_box_object("Human Callout B", (62.0, -10.0, 52.0), (16.0, 0.34, 0.34), neon_cyan, scale_elevation)
    for z, colour in ((PODIUM_HEIGHT, neon_cyan), (LANDING_DECK_HEIGHT, scale_human_label_mat), (SPIRE_HEIGHT, neon_cyan)):
        make_box_object("Scale Level Marker", (47.0, -10.0, z), (16.0, 0.32, 0.36), colour, scale_elevation)
    elevation_labels = [
        make_text_object("Human Scale Label", "HUMAN 1.8 m", (75.0, -10.0, 52.0), 9.5,
                         scale_human_label_mat, scale_elevation),
        make_text_object("Podium Scale Label", "PODIUM 23.6 m = 13 humans", (58.0, -10.0, PODIUM_HEIGHT + 5.4), 9.2,
                         scale_label_mat, scale_elevation),
        make_text_object("Landing Scale Label", "LANDING DECK 129.4 m = 72 humans", (58.0, -10.0, LANDING_DECK_HEIGHT + 5.4), 9.2,
                         scale_label_mat, scale_elevation),
        make_text_object("Spire Scale Label", "SPIRE 369.8 m = 205 humans", (58.0, -10.0, SPIRE_HEIGHT + 5.4), 9.2,
                         scale_label_mat, scale_elevation),
    ]

    # Big ground plane, in Blender coordinates (Z up).
    ground = bpy.data.objects.new("Review Ground", bpy.data.meshes.new("Review Ground_mesh"))
    stage.objects.link(ground)
    ground.data.from_pydata([(-700, -700, -0.03), (700, -700, -0.03), (700, 700, -0.03), (-700, 700, -0.03)], [], [(0, 1, 2, 3)])
    ground.data.materials.append(asphalt)

    # Paved chamfered plaza below the building. Unity X -> Blender -X, Unity Z -> Blender -Y.
    profile = [(-x, -z) for x, z in rect_profile(106, 90, 8)]
    make_prism_object("Review Plaza", profile, -0.02, 0.38, plaza_mat, stage)

    # Simple city context blocks behind and to the sides. They give scale and reflected colour.
    blocks = [
        ((-108, 0, -82), (58, 84, 62), context_cool),
        ((-165, 0, -24), (54, 112, 56), context_red),
        ((-52, 0, -164), (70, 132, 64), context_warm),
        ((38, 0, -170), (56, 96, 60), context_cool),
        ((-148, 0, -155), (72, 122, 68), context_red),
        ((112, 0, -158), (62, 106, 60), context_cool),
        ((-218, 0, 92), (60, 92, 64), context_warm),
    ]
    for index, (centre_u, size_u, accent) in enumerate(blocks):
        loc = geo.to_blender((centre_u[0], size_u[1] * 0.5, centre_u[2]))
        # Blender X/Y dimensions map from Unity X/Z. Height stays Blender Z.
        obj = make_box_object(f"Context {index:02d}", (loc.x, loc.y, size_u[1] * 0.5), (size_u[0], size_u[2], size_u[1]),
                              silhouette_mat, context, bevel=1.1)
        # One or two lit bands on the faces toward the camera.
        band_count = 2 if size_u[1] > 90 else 1
        for band in range(band_count):
            height = loc.z + (band + 1) * size_u[1] / (band_count + 1) - size_u[1] * 0.12
            band_obj = make_box_object(
                f"Context {index:02d} band {band}",
                (loc.x, loc.y - size_u[2] * 0.5 - 0.12, height),
                (size_u[0] * 0.72, 0.16, 1.25), accent, context,
            )

    # Camera.
    camera_data = bpy.data.cameras.new("Review Camera")
    camera = bpy.data.objects.new("Review Camera", camera_data)
    stage.objects.link(camera)
    bpy.context.scene.camera = camera
    camera_data.sensor_fit = "VERTICAL"
    camera_data.sensor_height = 32.0
    camera_data.clip_start = 0.2
    camera_data.clip_end = 2500.0

    def point_camera(blender_pos, blender_target, lens, ortho=None):
        camera.location = blender_pos
        direction = Vector(blender_target) - Vector(blender_pos)
        camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        camera_data.lens = lens
        if ortho is None:
            camera_data.type = "PERSP"
        else:
            camera_data.type = "ORTHO"
            camera_data.ortho_scale = ortho

    def add_sun(col, name, energy, colour, pos_u, target_u=(0, 180, 0), angle=1.5):
        data = bpy.data.lights.new(name, "SUN")
        data.energy = energy
        data.color = colour
        data.angle = math.radians(angle)
        obj = bpy.data.objects.new(name, data)
        direction = Vector(geo.to_blender(target_u)) - Vector(geo.to_blender(pos_u))
        obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        col.objects.link(obj)
        return obj

    def add_area(col, name, pos_u, target_u, energy, colour, size):
        data = bpy.data.lights.new(name, "AREA")
        data.energy = energy
        data.color = colour
        data.shape = "DISK"
        data.size = size
        obj = bpy.data.objects.new(name, data)
        obj.location = geo.to_blender(pos_u)
        direction = Vector(geo.to_blender(target_u)) - Vector(obj.location)
        obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        col.objects.link(obj)
        return obj

    # Day rig.
    add_sun(day, "Day Key Sun", 5.4, (1.0, 0.88, 0.72), (220, 520, 280), angle=1.0)
    add_sun(day, "Day Fill Sun", 2.0, (0.48, 0.70, 1.0), (-260, 300, 120), angle=4.0)
    add_sun(day, "Day Rim Sun", 0.80, (0.95, 0.55, 0.78), (-180, 360, -230), angle=5.0)

    # Night rig.
    add_sun(night, "Night Moon", 2.45, (0.58, 0.72, 0.90), (180, 500, 250), angle=1.4)
    add_sun(night, "Night Cool Rim", 0.82, (0.48, 0.62, 0.82), (-210, 360, -220), angle=4.0)
    add_sun(night, "Night Amber Low", 0.40, (1.0, 0.57, 0.32), (140, 180, 180), angle=5.0)
    add_area(night, "Night Cool Spill", (54, 180, 34), (0, 180, 0), 88000, (0.36, 0.67, 0.78), 30)
    add_area(night, "Night Warm Spill", (-48, 112, 42), (0, 112, 0), 52000, (1.0, 0.56, 0.30), 36)
    add_area(night, "Night Amber Pool", (28, 9, 33), (0, 12, 18), 24000, (1.0, 0.50, 0.25), 20)
    add_area(night, "Night Pad Glow", (40, 132, 0), (34, 130, 0), 30000, (0.46, 0.70, 0.78), 16)
    add_area(night, "Night Crown Cool", (62, 305, 56), (0, 297, 0), 72000, (0.42, 0.68, 0.80), 26)
    add_area(night, "Night Crown Warm", (-54, 274, 44), (0, 282, 0), 48000, (1.0, 0.56, 0.32), 25)

    return {
        "stage": stage, "context": context, "scale_street": scale_street, "scale_elevation": scale_elevation,
        "street_labels": street_labels, "elevation_labels": elevation_labels,
        "night": night, "day": day, "camera": camera,
        "point_camera": point_camera,
        "neon_materials": [neon_cyan, neon_pink, neon_amber], "silhouette": silhouette_mat,
    }


def setup_world(scene, night):
    world = scene.world or bpy.data.worlds.new("Meridian 9 World")
    scene.world = world
    world.use_nodes = True
    nodes, links = world.node_tree.nodes, world.node_tree.links
    nodes.clear()
    output = nodes.new("ShaderNodeOutputWorld")
    bg = nodes.new("ShaderNodeBackground")
    coord = nodes.new("ShaderNodeTexCoord")
    separate = nodes.new("ShaderNodeSeparateXYZ")
    remap = nodes.new("ShaderNodeMapRange")
    remap.inputs["From Min"].default_value = -1.0
    remap.inputs["From Max"].default_value = 1.0
    ramp = nodes.new("ShaderNodeValToRGB")
    links.new(coord.outputs["Generated"], separate.inputs[0])
    links.new(separate.outputs["Z"], remap.inputs["Value"])
    links.new(remap.outputs["Result"], ramp.inputs[0])
    links.new(ramp.outputs["Color"], bg.inputs["Color"])
    links.new(bg.outputs["Background"], output.inputs["Surface"])
    elements = ramp.color_ramp.elements
    elements[0].position = 0.30
    elements[1].position = 0.72
    if night:
        elements[0].color = (0.018, 0.012, 0.047, 1.0)
        elements[1].color = (0.002, 0.005, 0.016, 1.0)
        glow = elements.new(0.485)
        glow.color = (0.020, 0.018, 0.068, 1.0)
        bg.inputs["Strength"].default_value = 0.58
    else:
        elements[0].color = (0.16, 0.23, 0.31, 1.0)
        elements[1].color = (0.07, 0.15, 0.28, 1.0)
        horizon = elements.new(0.49)
        horizon.color = (0.34, 0.46, 0.58, 1.0)
        bg.inputs["Strength"].default_value = 0.86


def setup_compositor(scene):
    try:
        group = bpy.data.node_groups.new("Meridian9 Compositor", "CompositorNodeTree")
        group.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        layers = group.nodes.new("CompositorNodeRLayers")
        glare = group.nodes.new("CompositorNodeGlare")
        glare.name = "M9 Bloom"
        glare.inputs["Type"].default_value = "Fog Glow"
        glare.inputs["Quality"].default_value = "High"
        glare.inputs["Threshold"].default_value = 1.55
        glare.inputs["Strength"].default_value = 0.20
        glare.inputs["Size"].default_value = 0.50
        output = group.nodes.new("NodeGroupOutput")
        group.links.new(layers.outputs["Image"], glare.inputs["Image"])
        group.links.new(glare.outputs["Image"], output.inputs["Image"])
        scene.compositing_node_group = group
        scene.render.use_compositing = True
        return glare
    except Exception as error:
        print("Compositor setup skipped:", error)
        scene.render.use_compositing = False
        return None


def render_image(scene, path, resolution, samples=48):
    scene.render.resolution_x, scene.render.resolution_y = resolution
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.eevee.taa_render_samples = samples
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def render_reviews(export_objects, triangles, preview_dir, samples):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.film_transparent = False
    scene.eevee.taa_render_samples = samples
    scene.eevee.use_shadows = True
    scene.eevee.use_raytracing = True
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.25

    stage = make_review_stage()
    bloom = setup_compositor(scene)
    camera = stage["camera"]
    point = stage["point_camera"]

    def show_group(col, visible):
        for obj in col.objects:
            obj.hide_render = not visible

    def face_camera(labels):
        for label in labels:
            label.rotation_euler = camera.rotation_euler.copy()

    show_group(stage["scale_street"], False)
    show_group(stage["scale_elevation"], False)

    # Night hero 3/4 view.
    show_group(stage["night"], True)
    show_group(stage["day"], False)
    show_group(stage["context"], True)
    setup_world(scene, night=True)
    if bloom:
        bloom.inputs["Strength"].default_value = 0.20
    point((-260, -350, 180), (0, 0, 184), 35)
    render_image(scene, os.path.join(preview_dir, "hero_night.png"), (960, 1280), samples)

    # Street view, showing the entrance canopy, scale, and landing deck overhead.
    show_group(stage["context"], False)
    point((-47, -106, 15), (0, 0, 48), 21)
    if bloom:
        bloom.inputs["Strength"].default_value = 0.22
    render_image(scene, os.path.join(preview_dir, "street_night.png"), (1100, 900), samples)

    # Human close-up at the entrance, with an exact 1.8 m dimension gauge.
    show_group(stage["scale_street"], True)
    point((-21, -60, 2.35), (-5, -25, 11.0), 30)
    face_camera(stage["street_labels"])
    if bloom:
        bloom.inputs["Strength"].default_value = 0.14
    render_image(scene, os.path.join(preview_dir, "human_scale_night.png"), (1100, 900), samples)
    show_group(stage["scale_street"], False)

    # Crown close-up.
    point((-170, -215, 306), (0, 0, 302), 42)
    if bloom:
        bloom.inputs["Strength"].default_value = 0.18
    render_image(scene, os.path.join(preview_dir, "crown_night.png"), (1000, 1100), samples)

    # Rear three-quarter view to evaluate the service spine and back faces.
    point((300, 335, 170), (0, 0, 184), 36)
    if bloom:
        bloom.inputs["Strength"].default_value = 0.14
    render_image(scene, os.path.join(preview_dir, "rear_night.png"), (960, 1280), samples)

    # Day beauty view.
    show_group(stage["night"], False)
    show_group(stage["day"], True)
    show_group(stage["context"], True)
    setup_world(scene, night=False)
    if bloom:
        bloom.inputs["Strength"].default_value = 0.035
    point((-260, -350, 180), (0, 0, 184), 35)
    render_image(scene, os.path.join(preview_dir, "hero_day.png"), (960, 1280), samples)

    # Full-height elevation: a 1.8 m human and architectural level comparisons.
    for index, original in enumerate(export_objects):
        original.hide_render = index != 0
    show_group(stage["context"], False)
    show_group(stage["scale_elevation"], True)
    setup_world(scene, night=False)
    if bloom:
        bloom.inputs["Strength"].default_value = 0.025
    point((0, -900, 180), (0, 0, 180), 45, ortho=440)
    face_camera(stage["elevation_labels"])
    render_image(scene, os.path.join(preview_dir, "human_vs_tower.png"), (1500, 920), max(32, samples - 12))
    show_group(stage["scale_elevation"], False)
    for original in export_objects:
        original.hide_render = False

    # LOD comparison in a clean studio-like view.
    lineup = collection("Review Lineup")
    copies = []
    xs = (-100, 0, 100)
    for index, original in enumerate(export_objects):
        copy = original.copy()
        copy.data = original.data
        copy.name = f"Lineup LOD{index}"
        copy.parent = None
        copy.location = (xs[index], 0, 0)
        copy.hide_render = False
        lineup.objects.link(copy)
        copies.append(copy)
    for original in export_objects:
        original.hide_render = True

    # Labels as mesh text.
    label_mat = material_simple("Review_Label", (0.9, 0.95, 1.0), 0.0, 0.3, (0.35, 0.85, 1.0), 1.8)
    for index, (x, label) in enumerate(zip(xs, ("LOD 0", "LOD 1", "LOD 2"))):
        curve = bpy.data.curves.new(f"Label {index}", "FONT")
        curve.body = f"{label}   {triangles[index]:,} tris"
        curve.align_x = "CENTER"
        curve.align_y = "CENTER"
        curve.size = 9.0
        curve.extrude = 0.12
        text = bpy.data.objects.new(f"Label {index}", curve)
        text.location = (x, -52, -13)
        text.rotation_euler = (math.radians(90), 0, 0)
        text.data.materials.append(label_mat)
        lineup.objects.link(text)
        copies.append(text)

    # Hide context blocks and ground for a simple neutral diagram.
    for obj in list(stage["stage"].objects) + list(stage["context"].objects):
        obj.hide_render = True
    setup_world(scene, night=False)
    scene.render.resolution_x, scene.render.resolution_y = 1500, 920
    if bloom:
        bloom.inputs["Strength"].default_value = 0.02
    point((0, -900, 180), (0, 0, 180), 45, ortho=440)
    render_image(scene, os.path.join(preview_dir, "lods.png"), (1500, 920), max(32, samples - 12))

    # Remove review duplicates, restore the building and stage for saving the blend.
    for copy in copies:
        bpy.data.objects.remove(copy, do_unlink=True)
    for original in export_objects:
        original.hide_render = False
    for obj in list(stage["stage"].objects) + list(stage["context"].objects):
        obj.hide_render = False
    show_group(stage["night"], True)
    show_group(stage["day"], False)
    show_group(stage["context"], True)
    show_group(stage["scale_street"], False)
    show_group(stage["scale_elevation"], False)
    setup_world(scene, night=True)
    point((-260, -350, 180), (0, 0, 184), 35)
    return stage


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-render", action="store_true")
    parser.add_argument("--samples", type=int, default=48)
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    args = parser.parse_args(argv)

    clean_scene()
    material, images = make_palette()
    tower = build_tower()
    preview_dir = os.path.join(HERE, "previews")
    objects, triangles, manifest, fbx_path, _images = export_objects(
        tower, material, images, preview_dir, render=not args.no_render, samples=args.samples,
    )

    print("Meridian 9 triangles:", triangles)
    print("Colliders:", len(tower.colliders), "markers:", len(tower.markers))
    print("FBX:", fbx_path)

    if not args.no_render:
        stage = render_reviews(objects, triangles, preview_dir, args.samples)
    else:
        # Still create the stage and save a usable lighting setup in the blend.
        stage = make_review_stage()
        setup_compositor(bpy.context.scene)
        setup_world(bpy.context.scene, night=True)
        for obj in stage["day"].objects:
            obj.hide_render = True
        for obj in list(stage["scale_street"].objects) + list(stage["scale_elevation"].objects):
            obj.hide_render = True
        stage["point_camera"]((-260, -350, 180), (0, 0, 184), 35)

    blend_path = os.path.join(HERE, "HeroTower.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print("Blend:", blend_path)
    print("Renders:", preview_dir)


if __name__ == "__main__":
    main()

