"""
Capture the Nuke team bases, built for their own site (owner, 11 Dec 2026: "they feel like they've just been slapped
into the environment ... the hard rectangle base ... they haven't been properly designed into the map").

A base is a heat-tap station (City04: pipes lift heat from the lava river and feed the refinery) or a fuel depot
(City01) at the end of a city street. It stands on a raised terrace with an irregular outline that follows the bays,
the taxiways and the yards, with an earth slope down to the real terrain. The street runs in through the gate arch, the
pipe rack runs out to the city's industry. It is made of the city's own parts in the city's own material, so it wears,
lights and fogs like the buildings next to it.

Local frame: origin = the dock centre on the terrace top; +z = to the city (the gate), -z = the wild side (lava river or
canyon wall), +x = right. Unity turns the base object to this frame. The landing bays must match NukeBaseSpawn in
Assets/Chopper/Simulation/Match/NukeAuthoring.cs (BAYS below; the radii and angles are the same numbers).

Team colour: faces with the GLOW swatch get a second material slot (GLOW_MATERIAL); Unity puts the team's material on it.
One model serves both teams.
"""
import json
import math
import os

import numpy as np
import shapely
import shapely.affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from mathutils import Matrix

from . import buildings, kit, roads
from .kit import ALL, L0, L01, Rect

GLOW = "neon_cyan"
GLOW_MATERIAL = "Base_Glow"

# The landing bays: (radius from the dock, angles from the gate direction). Same as NukeBaseSpawn.
BAY_RINGS = ((50.0, (62.0, 90.0, 118.0)), (76.0, (76.0, 104.0, 132.0)))
BAY_RADIUS = 8.6
DOCK_RADIUS = 10.0

# A site: world position of the dock (x, z), the direction to the city (x, z), metres from the dock to the edge of the
# city's perimeter road, the wild side's feature, and which side the process yard stands on (+1 right, -1 left).
# The x / z of a city street that ends at the perimeter road is in the dock position: the street runs straight in.
SITES = {
    "City04": (
        dict(name="Base_City04_A", dock=(805.0, -173.0), city=(-1.0, 0.0), gate=115.0, wild="lava", yard=-1, seed=41),
        dict(name="Base_City04_B", dock=(-802.0, 7.0), city=(1.0, 0.0), gate=112.0, wild="lava", yard=1, seed=42),
    ),
    "City01": (
        dict(name="Base_City01_A", dock=(176.0, 782.0), city=(0.0, -1.0), gate=102.0, wild="depot", yard=1, seed=11),
        dict(name="Base_City01_B", dock=(-160.0, -782.0), city=(0.0, 1.0), gate=102.0, wild="depot", yard=-1, seed=12),
        # The Training Range has flat ground and no city: the same base without a street to meet.
        dict(name="Base_Range", dock=None, city=(0.0, 1.0), gate=104.0, wild="depot", yard=1, seed=13),
    ),
}


def bays():
    """(x, z) of every bay: the left and the right wing."""
    out = []
    for radius, angles in BAY_RINGS:
        for angle in angles:
            a = math.radians(angle)
            for side in (-1, 1):
                out.append((side * math.sin(a) * radius, math.cos(a) * radius))
    return out


class Ground:
    """Terrain height in the base's own frame (0 = the terrace top, set by level())."""

    def __init__(self, site, kit_dir, kit_name):
        self.site = site
        self.top = 0.0
        self.h = None
        if site["dock"] is None:
            return
        with open(os.path.join(kit_dir, f"{kit_name}.terrain.json")) as handle:
            data = json.load(handle)
        info = data["heightmap"]
        n = info["resolution"]
        raw = np.fromfile(os.path.join(kit_dir, info["file"]), dtype="<u2").reshape(n, n)
        self.h = raw / 65535.0 * (info["max"] - info["min"]) + info["min"]
        self.size = data["size"]
        self.lava = [np.array(stream["points"]).reshape(-1, 3) for stream in data.get("lava", [])]
        self.lava_width = [stream["width"] for stream in data.get("lava", [])]

    def world(self, x, z):
        fx, fz = self.site["city"]
        dx, dz = self.site["dock"] or (0.0, 0.0)
        return dx + fz * x + fx * z, dz - fx * x + fz * z

    def raw(self, x, z):
        if self.h is None:
            return 0.0
        wx, wz = self.world(x, z)
        n = self.h.shape[0]
        u, v = (wx / self.size + 0.5) * (n - 1), (wz / self.size + 0.5) * (n - 1)
        i, j = int(np.clip(u, 0, n - 2)), int(np.clip(v, 0, n - 2))
        a, b = u - i, v - j
        h = self.h
        return float((h[j, i] * (1 - a) + h[j, i + 1] * a) * (1 - b) + (h[j + 1, i] * (1 - a) + h[j + 1, i + 1] * a) * b)

    def __call__(self, x, z):
        return self.raw(x, z) - self.top

    def level(self, shape):
        """The terrace top: just over the highest ground under the terrace."""
        x0, z0, x1, z1 = shape.bounds
        highest = max((self.raw(x, z) for x in np.arange(x0, x1, 4.0) for z in np.arange(z0, z1, 4.0)
                       if shape.contains(Point(x, z))), default=0.0)
        self.top = round(max(0.9, highest + 0.3), 2)

    def river(self, x):
        """z of the near lava edge straight behind (x, 0) on the wild side, or None."""
        best = None
        for points, width in zip(getattr(self, "lava", ()), getattr(self, "lava_width", ())):
            fx, fz = self.site["city"]
            dx, dz = self.site["dock"]
            rel = points[:, [0, 2]] - np.array([dx, dz])
            lx, lz = rel[:, 0] * fz - rel[:, 1] * fx, rel[:, 0] * fx + rel[:, 1] * fz
            near = (np.abs(lx - x) < 6.0) & (lz < 0)
            if near.any():
                edge = float(lz[near].max()) + width / 2
                best = edge if best is None else max(best, edge)
        return best


def build(site, style, kit_dir, kit_name):
    """The base as a kit.Building (meshes in its builders), its Ground and the terrace outline."""
    b = kit.Building(dict(name=site["name"], type="base", seed=site["seed"], plot=(260.0, 260.0)), style)
    ground = Ground(site, kit_dir, kit_name)
    # The collision model (solid_mesh): the ground as a coarse sheet, then every collider box. Never the visible mesh: a
    # chopper parked on its thousands of small triangles cost 15 ms of contact work a frame (profiled 11 Dec 2026).
    b.solid = kit.Building(dict(name=site["name"] + "_Solid", type="props", seed=1, plot=(260.0, 260.0)), style)
    m = site["yard"]
    plan = _plan(b, site, m)
    ground.level(plan["terrace"])
    _terrace(b, plan, ground)
    _road(b, site, ground, plan)
    _markings(b)
    _dock(b)
    _tower(b, -m * 25.0, -47.0)
    _hangars(b, m)
    rack_in = _process_yard(b, m)
    _rack_to_city(b, site, ground, rack_in, m)
    if site["wild"] == "lava":
        _heat_taps(b, plan, ground, rack_in, m)
    else:
        _depot(b, m)
    _gate(b, plan)
    _walls(b, plan, ground)
    _clutter(b, m)
    _solid_boxes(b)
    return b, ground, plan


def _solid_boxes(b):
    """The collider boxes as geometry in the collision model."""
    builder = b.solid.lods[0]
    for centre, size, yaw in b.colliders:
        if min(size) > 0.05:
            builder.box(tuple(centre), tuple(size), kit.sw("concrete"), rotation=Matrix.Rotation(math.radians(yaw), 3, "Y"))


# -- ground ------------------------------------------------------------------------------------------------------------

def _arc(radius, a0, a1, side, step=4.0):
    count = max(2, int(abs(a1 - a0) / step))
    return [(side * math.sin(math.radians(a)) * radius, math.cos(math.radians(a)) * radius)
            for a in np.linspace(a0, a1, count + 1)]


def _plan(b, site, m):
    """Plan shapes: taxiways and bays (asphalt), the yards, and the terrace outline round all of them."""
    taxi = [Point(0, 0).buffer(19.0, 24), LineString([(0, 0), (0, 70)]).buffer(8.5, cap_style="flat")]
    for side in (-1, 1):
        taxi.append(LineString(_arc(50.0, 48.0, 124.0, side)).buffer(6.5))
        taxi.append(LineString(_arc(76.0, 72.0, 138.0, side)).buffer(6.5))
        taxi.append(LineString([(0, 0), (side * 74.0, 0)]).buffer(6.5))
        # From the gate road round to the wing: a curved slip lane.
        taxi.append(LineString([(0, 62), (side * 14, 50), (side * 30, 41), (side * 40, 32)]).buffer(6.0))
    spots = [Point(x, z).buffer(BAY_RADIUS + 3.0, 16) for x, z in bays()]
    taxi = unary_union(taxi + spots).buffer(3.0, 8).buffer(-3.0, 8)
    yards = [_turned_box(-m * 52.0, 66.0, 48.0, 34.0, -m * 24.0),        # hangars
             _turned_box(m * 62.0, 60.0, 56.0, 42.0, m * 20.0),          # process yard
             box(-34.0, -62.0, 34.0, -20.0)]                             # tower and stores behind the dock
    if site["wild"] == "depot":
        yards += [Point(-18, -72).buffer(14), Point(12, -76).buffer(14)]
    yards = unary_union(yards)
    edge = site["gate"] - 18.0
    road = box(-10.0, 40.0, 10.0, edge)
    raw = unary_union([taxi.buffer(5.0), yards, road])
    # Round off every inside and outside corner, then push the outline in and out so that no edge is ruler-straight.
    smooth = raw.buffer(9.0, 12).buffer(-15.0, 12).buffer(6.0, 12)
    if smooth.geom_type != "Polygon":
        smooth = max(smooth.geoms, key=lambda g: g.area)
    smooth = Polygon(smooth.exterior)
    phases = [b.rng.uniform(0, math.tau) for _ in range(3)]
    line = smooth.exterior
    out = []
    count = int(line.length / 4.5)
    for k in range(count):
        d = k * line.length / count
        p, q = line.interpolate(d), line.interpolate((d + 0.5) % line.length)
        nx, nz = -(q.y - p.y) * 2.0, (q.x - p.x) * 2.0
        if smooth.contains(Point(p.x + nx * 0.2, p.y + nz * 0.2)):
            nx, nz = -nx, -nz
        t = d / line.length * math.tau
        push = 1.6 * math.sin(5 * t + phases[0]) + 1.1 * math.sin(11 * t + phases[1]) + 0.6 * math.sin(23 * t + phases[2])
        push += 1.6
        if abs(p.x) < 18.0 and p.y > 50.0:
            push = 0.0         # the gate keeps its line
        out.append((p.x + nx * push, p.y + nz * push))
    terrace = Polygon(out).buffer(0)
    if terrace.geom_type != "Polygon":
        terrace = max(terrace.geoms, key=lambda g: g.area)
    return dict(taxi=taxi.intersection(terrace), terrace=terrace, yards=yards)


def _turned_box(x, z, w, d, degrees):
    return shapely.affinity.rotate(box(x - w / 2, z - d / 2, x + w / 2, z + d / 2), -degrees, origin=(x, z))


def _flat(b, shape, y, swatch, at=ALL):
    for part in getattr(shape, "geoms", [shape]):
        if part.geom_type != "Polygon" or part.area < 0.5:
            continue
        for triangle in shapely.constrained_delaunay_triangles(part).geoms:
            points = list(triangle.exterior.coords)[:3]
            (ax, az), (bx, bz), (cx, cz) = points
            if (bx - ax) * (cz - az) - (bz - az) * (cx - ax) > 0:    # face up in Unity space (left-handed)
                points.reverse()
            roads._polygon(b, [(x, y, z) for x, z in points], swatch, at)


def _terrace(b, plan, ground):
    """The terrace top (asphalt lanes, concrete yards), a kerb, and the earth slope down to the terrain."""
    terrace, taxi = plan["terrace"], plan["taxi"].simplify(0.15)
    dock = Point(0, 0).buffer(DOCK_RADIUS - 0.5, 16)
    lanes = taxi.difference(dock)
    rest = terrace.difference(taxi)
    # Yard slabs: a 12 m grid of two close greys, so the concrete reads as poured bays and not as one sheet.
    grid_a, grid_b = [], []
    x0, z0, x1, z1 = terrace.bounds
    for i, x in enumerate(np.arange(math.floor(x0 / 12) * 12, x1, 12.0)):
        for j, z in enumerate(np.arange(math.floor(z0 / 12) * 12, z1, 12.0)):
            (grid_a if b.rng.random() < 0.72 else grid_b).append(box(x, z, x + 12.0, z + 12.0))
    worn = unary_union(grid_b)
    _flat(b, lanes, 0.0, "dark")
    _flat(b, rest.difference(worn), 0.0, "concrete")
    _flat(b, rest.intersection(worn), 0.0, "wall")
    # Collision: one sheet in 24 m squares, so a parked chopper touches a few big triangles.
    for x in np.arange(math.floor(x0 / 24) * 24, x1, 24.0):
        for z in np.arange(math.floor(z0 / 24) * 24, z1, 24.0):
            _flat(b.solid, terrace.simplify(0.4).intersection(box(x, z, x + 24.0, z + 24.0)), 0.05, "concrete", L0)
    # The slope: kerb, then two rings out to the terrain with an uneven foot.
    ring = list(terrace.exterior.coords)[:-1]
    if not terrace.exterior.is_ccw:
        ring.reverse()
    count = len(ring)
    rings = [[], [], [], []]
    for k, (x, z) in enumerate(ring):
        (px, pz), (qx, qz) = ring[k - 1], ring[(k + 1) % count]
        length = math.hypot(qx - px, qz - pz) or 1.0
        nx, nz = (qz - pz) / length, -(qx - px) / length
        rings[0].append((x, 0.0, z))
        rings[1].append((x + nx * 0.5, -0.12, z + nz * 0.5))
        drop = max(0.6, -ground(x + nx * 6.0, z + nz * 6.0))
        wide = 2.0 + drop * 2.4 + b.rng.uniform(0.0, 2.2)
        mid = 0.5 + wide * 0.45
        rings[2].append((x + nx * mid, -drop * b.rng.uniform(0.42, 0.62), z + nz * mid))
        fx, fz = x + nx * (0.5 + wide), z + nz * (0.5 + wide)
        rings[3].append((fx, ground(fx, fz) - 0.35, fz))
    for upper, lower, swatch in ((rings[0], rings[1], "trim"), (rings[1], rings[2], "concrete"), (rings[2], rings[3], "sand")):
        for k in range(count):
            j = (k + 1) % count
            # Counter-clockwise ring (x, z), outside on the right of travel.
            roads._polygon(b, [upper[k], upper[j], lower[j], lower[k]], swatch, ALL)
    for k in range(0, count, 2):
        j = (k + 2) % count if k + 2 <= count else 0
        roads._polygon(b.solid, [rings[0][k], rings[0][j], rings[3][j], rings[3][k]], "concrete", L0)


def _road(b, site, ground, plan):
    """The city street comes in: from the perimeter road's edge up to the terrace top, with kerbs, dashes and lamps."""
    edge = max(z for x, z in plan["terrace"].exterior.coords if abs(x) < 8.0)
    end = site["gate"] + 1.5
    street = (0.05 if site["dock"] else 0.04) - ground.top
    path = [(0.0, 0.01, edge - 2.0)]
    steps = 8
    for k in range(1, steps + 1):
        t = k / steps
        path.append((0.0, 0.01 + (street - 0.01) * (t * t * (3 - 2 * t)), edge - 2.0 + (end - edge + 2.0) * t))
    thick = ground.top + 1.0
    roads.sweep(b, path, 14.0, thick, ("dark", "concrete", "concrete", "concrete"), ALL, lift=0.04)
    roads.sweep(b.solid, path[::2] + ([path[-1]] if len(path) % 2 == 0 else []), 14.0, thick, ("concrete",) * 4, L0, lift=0.04)
    for side in (-1, 1):
        roads.sweep(b, path, 0.5, thick, ("trim", "concrete", "concrete", "concrete"), L01, offset=side * 7.2, lift=0.28)
        for z, y in ((edge + 6.0, None), (end - 6.0, None)):
            y = float(np.interp(z, [p[2] for p in path], [p[1] for p in path]))
            roads.lamp(b, side * 8.6, y - 0.8, z, (-side, 0.0), 7.8)
    z = 21.0
    while z < edge - 2.0:
        b.span(-0.15, 0.15, 0.0, 0.03, z, z + 3.0, "trim", L0)
        z += 9.0


def _markings(b):
    """Bays: worn hazard ring, H and four team lights. Taxi lanes: a faded centre line with small amber studs."""
    for x, z in bays():
        b.cylinder((x, -0.2, z), (x, 0.06, z), BAY_RADIUS, "hazard", segments=32, at=L01)
        b.cylinder((x, -0.2, z), (x, 0.1, z), BAY_RADIUS - 0.5, "dark", segments=32, at=L01)
        # The H turns to the dock, so each bay points its crew at the nuke.
        with b.turned(x, z, math.degrees(math.atan2(-x, -z))):
            for side in (-1, 1):
                b.span(x + side * 1.8 - 0.3, x + side * 1.8 + 0.3, 0.0, 0.13, z - 2.3, z + 2.3, "trim", L01)
            b.span(x - 1.5, x + 1.5, 0.0, 0.13, z - 0.3, z + 0.3, "trim", L01)
            for k in range(4):
                a = math.radians(45.0 + 90.0 * k)
                cx, cz = x + math.sin(a) * (BAY_RADIUS + 0.9), z + math.cos(a) * (BAY_RADIUS + 0.9)
                with_turn = 45.0 + 90.0 * k
                _turned_span(b, cx, cz, with_turn, 2.4, 0.16, 0.35, GLOW, L01)
    for side in (-1, 1):
        for radius, a0, a1 in ((50.0, 50.0, 122.0), (76.0, 74.0, 136.0)):
            for x, z in _arc(radius, a0, a1, side, step=5.0 if radius < 60 else 3.4):
                if all(math.hypot(x - bx, z - bz) > BAY_RADIUS + 1.5 for bx, bz in bays()):
                    b.span(x - 0.18, x + 0.18, 0.0, 0.08, z - 0.18, z + 0.18, "sodium", L0)
        for x in np.arange(22.0, 40.0, 4.0):
            b.span(side * x - 0.9, side * x + 0.9, 0.0, 0.03, -0.12, 0.12, "hazard", L0)


def _turned_span(b, x, z, yaw, width, height, depth, swatch, at=L0, y=0.0, solid=False):
    """A bar centred at (x, z), its long side across the yaw direction (works inside another turned frame: raw yaw)."""
    previous = b._turn
    point = b._tp((x, y, z))
    base = previous[2] if previous else 0.0
    b._turn = None
    with b.turned(point[0], point[2], base + yaw):
        b.span(point[0] - width / 2, point[0] + width / 2, y, y + height, point[2] - depth / 2, point[2] + depth / 2,
               swatch, at)
        if solid:
            b.collider(point[0] - width / 2, point[0] + width / 2, y, y + height, point[2] - depth / 2, point[2] + depth / 2)
    b._turn = previous


# -- the dock (same shape and heights as before: NukeDockRig's arms and drones stand on it) ----------------------------------

def _dock(b):
    b.solid.cylinder((0, -0.3, 0), (0, 1.0, 0), DOCK_RADIUS, "concrete", segments=16, at=L0)
    b.collider(-1.0, 1.0, 1.0, 1.5, -1.3, 1.3)
    for x in (-4.5, 4.5):
        for z in (-4.5, 4.5):
            b.collider(x - 0.7, x + 0.7, 1.0, 1.6, z - 0.7, z + 0.7)
    b.cylinder((0, -0.3, 0), (0, 0.9, 0), DOCK_RADIUS, "dark", segments=40, at=ALL, cap_end="concrete")
    b.cylinder((0, 0.85, 0), (0, 0.96, 0), DOCK_RADIUS + 0.05, "hazard", segments=40, at=L01)
    b.cylinder((0, 0.9, 0), (0, 0.98, 0), DOCK_RADIUS - 0.6, "concrete", segments=40, at=L01)
    b.cylinder((0, 0.9, 0), (0, 1.0, 0), 4.2, GLOW, segments=32, at=L01)
    b.cylinder((0, 0.9, 0), (0, 1.04, 0), 3.8, "dark", segments=32, at=L01)
    for k in range(8):
        t = k * math.pi / 4
        b.box((math.sin(t) * 9.7, 1.0, math.cos(t) * 9.7), (0.5, 0.16, 0.5), GLOW, L01)
    for z in (-1.0, 1.0):
        b.box((0, 1.25, z), (1.6, 0.5, 0.35), "steel")
        b.box((-0.75, 1.65, z), (0.25, 0.6, 0.35), "steel")
        b.box((0.75, 1.65, z), (0.25, 0.6, 0.35), "steel")
    b.box((0, 1.1, 0), (0.5, 0.2, 2.6), "metal")
    for x in (-4.5, 4.5):
        for z in (-4.5, 4.5):
            b.cylinder((x, 0.9, z), (x, 1.6, z), 0.9, "metal", segments=16, at=L01, cap_end="dark")
            b.cylinder((x, 1.0, z), (x, 1.1, z), 0.95, GLOW, segments=16)
    for x in (-6.0, 6.0):
        b.box((x, 1.2, -8.2), (2.2, 0.6, 1.4), "dark", L01)
        b.box((x, 1.52, -8.2), (1.8, 0.05, 1.0), GLOW)
    # Ramps up to the deck on the taxi axes and a ring of low blast kerbs between them.
    for yaw in (0.0, 90.0, 180.0, 270.0):
        with b.turned(0.0, 0.0, yaw):
            b.prism([(9.2, 0.0), (9.2, 0.9), (13.5, 0.0)], "x", -3.2, 3.2, ["dark", "dark", "dark"], "concrete", L01)
        with b.solid.turned(0.0, 0.0, yaw):
            b.solid.prism([(9.2, 0.0), (9.2, 0.9), (13.5, 0.0)], "x", -3.2, 3.2, ["concrete"] * 3, "concrete", L0)
    for k in range(8):
        yaw = 22.5 + 45.0 * k
        a = math.radians(yaw)
        x, z = math.sin(a) * 16.6, math.cos(a) * 16.6
        _turned_span(b, x, z, yaw, 5.2, 0.9, 0.7, "concrete", L01, y=0.0, solid=True)
        _turned_span(b, x, z, yaw, 5.0, 0.12, 0.2, GLOW, L01, y=0.9)


# -- buildings --------------------------------------------------------------------------------------------------------

def _tower(b, x, z):
    """Control tower: a tapered shaft over a low office, a wide glass cab, mast and dish."""
    office = Rect.centred(x, z, 18.0, 12.0)
    b.span(office.x0, office.x1, 0.0, 5.2, office.z0, office.z1, "wall", ALL, swatches={"top": "tar"})
    b.collider(office.x0, office.x1, 0.0, 5.2, office.z0, office.z1)
    b.round_collider(x, z, 3.6, 5.2, 19.0)
    b.round_collider(x, z, 6.2, 19.0, 24.2)
    sides = kit.faces(office)
    kit.shopfront(b, sides["front"], 4.2, lit=0.8, signs=False)
    kit.parapet(b, office, 5.2, 0.7)
    for side in ("left", "right", "back"):
        kit.punched(b, sides[side], 1.0, 1, 3.6, spacing=3.0, win=(1.8, 1.4), sill=0.8)
    b.cylinder((x, 5.0, z), (x, 19.0, z), 3.6, "concrete", segments=12, at=ALL, end_radius=2.7)
    for k in range(6):
        a = math.tau * k / 6
        b.box((x + math.cos(a) * 3.1, 12.0, z + math.sin(a) * 3.1), (0.3, 13.0, 0.3), "trim")
    b.cylinder((x, 16.4, z), (x, 17.2, z), 3.1, GLOW, segments=12, at=L01)
    b.cylinder((x, 18.6, z), (x, 20.0, z), 3.4, "dark", segments=8, at=ALL, end_radius=5.6)
    b.cylinder((x, 20.0, z), (x, 23.2, z), 5.2, "glass", segments=8, at=ALL, end_radius=6.0)
    b.cylinder((x, 20.9, z), (x, 21.2, z), 5.2, "lit_cool", segments=8, at=L0, end_radius=5.3)
    b.cylinder((x, 23.2, z), (x, 24.0, z), 6.4, "dark", segments=8, at=ALL)
    b.cylinder((x, 24.0, z), (x, 24.4, z), 2.4, "metal", segments=8, at=L01)
    kit.mast(b, x + 1.0, z, 24.0, 8.0)
    kit.dish(b, x - 2.4, z - 1.6, 24.0)
    kit.ladder(b, x, z + 3.3, 5.2, 18.6, (0.0, 1.0))


def _hangars(b, m):
    """Two city sheds side by side at the gate end of one wing, doors to the bays, a team strip over each door."""
    with b.turned(-m * 52.0, 66.0, 180.0 - m * 24.0):
        x, z = -m * 52.0, 66.0
        for k, (w, d, h, dx, dz) in enumerate(((23.0, 20.0, 9.5, -12.0, -2.0), (19.0, 16.0, 7.5, 10.0, -4.0))):
            rect = Rect.centred(x + dx, z + dz, w, d)
            buildings._hall(b, rect, h)
            b.span(rect.x0 + 1.0, rect.x1 - 1.0, h - 1.0, h - 0.6, rect.z1 + 0.2, rect.z1 + 0.45, GLOW, L01)
    kit_spots = ((-m * 30.0, 56.0, 90.0, "truck"), (-m * 74.0, 46.0, 20.0, "van"))
    for x, z, yaw, kind in kit_spots:
        kit.vehicle(b, kind, x, z, yaw)


def _process_yard(b, m):
    """The heat plant: two columns, tanks, a gas sphere and the pump house. Returns the manifold point of its rack."""
    buildings._column(b, m * 52.0, 66.0, 2.2, 26.0)
    buildings._column(b, m * 60.0, 70.0, 1.7, 19.0)
    tanks = ((m * 70.0, 58.0, 5.0, 9.0), (m * 82.0, 52.0, 4.2, 7.5))
    for x, z, radius, height in tanks:
        buildings._tank(b, x, z, radius, height)
    buildings._pipe_run(b, (m * 70.0, 58.0), 5.0, (m * 82.0, 52.0), 4.2, 3.4)
    buildings._pipe_run(b, (m * 60.0, 70.0), 1.7, (m * 70.0, 58.0), 5.0, 4.2)
    buildings._sphere_tank(b, m * 76.0, 72.0, 5.0)
    pump = Rect.centred(m * 50.0, 52.0, 12.0, 8.0)
    b.span(pump.x0, pump.x1, 0.0, 4.4, pump.z0, pump.z1, "wall", ALL, swatches={"top": "tar"})
    b.collider(pump.x0, pump.x1, 0.0, 4.6, pump.z0, pump.z1)
    for side in kit.faces(pump).values():
        b.on_face(side, side.length / 2, 3.4, 0.02, side.length - 1.2, 0.7, 0.06, "glass", L01)
        b.on_face(side, side.length / 2, 0.5, 0.05, side.length, 1.0, 0.1, "dark", L01)
    kit.parapet(b, pump, 4.4, 0.6)
    for k in range(3):
        kit.ac_unit(b, Rect.centred(pump.cx - 3.5 + k * 3.5, pump.cz, 2.6, 2.6), 4.4)
    return (m * 92.0, 50.0)


RACK_Y = 6.2


def _rack(b, points, ground, y=RACK_Y, spacing=9.0):
    """A pipe rack along ground points with posts down to the real terrain (roads._rack stands on y = 0)."""
    line = LineString(points)
    for p, q in zip(points, points[1:]):
        roads._rack_pipes(b, p, q, y)
        length = math.hypot(q[0] - p[0], q[1] - p[1])
        b.colliders.append((((p[0] + q[0]) / 2, y + 0.85, (p[1] + q[1]) / 2), (2.2, 1.9, length),
                            math.degrees(math.atan2(q[0] - p[0], q[1] - p[1]))))
    d = 0.0
    while d <= line.length + 0.01:
        p = line.interpolate(d)
        q, o = line.interpolate(min(line.length, d + 1.0)), line.interpolate(max(0.0, d - 1.0))
        n = math.hypot(q.x - o.x, q.y - o.y) or 1.0
        rx, rz = (q.y - o.y) / n, -(q.x - o.x) / n
        foot = min(0.0, ground(p.x, p.y)) - 0.8
        for side in (-1, 1):
            sx, sz = p.x + rx * side * 1.0, p.y + rz * side * 1.0
            b.cylinder((sx, foot, sz), (sx, y + 1.3, sz), 0.18, "steel", segments=6, at=L01)
        b.collider(p.x - 0.9, p.x + 0.9, foot, y, p.y - 0.9, p.y + 0.9)
        b.span(p.x - 1.4, p.x + 1.4, foot, foot + 1.1, p.y - 1.4, p.y + 1.4, "concrete", L01)
        for level in (y - 0.15, y + 1.15):
            b.beam((p.x - rx * 1.2, level, p.y - rz * 1.2), (p.x + rx * 1.2, level, p.y + rz * 1.2), 0.22, "steel", L01)
        d += spacing


def _rack_to_city(b, site, ground, start, m):
    """The product line: from the process yard over the slope to a valve house at the city's edge."""
    x, z = start
    end = site["gate"] - 6.0
    points = [(x, z), (x, z + 22.0), (m * 78.0, end - 12.0), (m * 78.0, end)]
    _rack(b, points, ground)
    y = ground(m * 78.0, end)
    house = Rect.centred(m * 78.0, end + 1.0, 7.0, 6.0)
    b.span(house.x0, house.x1, y - 1.0, y + 8.6, house.z0, house.z1, "concrete", ALL, swatches={"top": "tar"})
    b.collider(house.x0, house.x1, y - 1.0, y + 8.7, house.z0, house.z1)
    b.span(house.x0 - 0.2, house.x1 + 0.2, y + 8.2, y + 8.7, house.z0 - 0.2, house.z1 + 0.2, "trim", L01)
    b.span(house.cx - 1.4, house.cx + 1.4, y, y + 3.0, house.z1, house.z1 + 0.08, "dark", L01)
    b.span(house.cx - 0.6, house.cx + 0.6, y + 3.2, y + 3.4, house.z1, house.z1 + 0.5, "sodium", L01)


def _heat_taps(b, plan, ground, yard, m):
    """The reason the station is here: three intake towers on the lava bank, their booms over the river with glowing
    intakes, and the rack that carries the heat along the bank and up the side of the base to the process yard."""
    banks = []
    for x in (-m * 34.0, m * 6.0, m * 46.0):
        edge = ground.river(x)
        if edge is None:
            edge = -135.0
        z = edge + 17.0
        foot = ground(x, z)
        banks.append((x, z + 7.0))
        b.span(x - 4.0, x + 4.0, foot - 3.0, foot + 1.4, z - 4.0, z + 4.0, "concrete", ALL)
        b.span(x - 4.2, x + 4.2, foot + 1.4, foot + 1.7, z - 4.2, z + 4.2, "hazard", L01)
        top = foot + 15.0
        b.collider(x - 4.0, x + 4.0, foot - 3.0, foot + 1.6, z - 4.0, z + 4.0)
        b.collider(x - 2.2, x + 2.2, foot + 1.6, top + 2.0, z - 2.4, z + 2.4)
        for dx in (-2.6, 2.6):
            for dz in (-2.6, 2.6):
                b.beam((x + dx, foot + 1.0, z + dz), (x + dx * 0.55, top, z + dz * 0.55), 0.45, "steel", ALL)
        for level in (0.33, 0.66, 1.0):
            h = foot + 1.0 + (top - foot - 1.0) * level
            r = 2.6 * (1.0 - 0.45 * level)
            for p, q in (((-r, -r), (r, -r)), ((r, -r), (r, r)), ((r, r), (-r, r)), ((-r, r), (-r, -r))):
                b.beam((x + p[0], h, z + p[1]), (x + q[0], h, z + q[1]), 0.22, "metal", L01)
        b.box((x, top + 0.9, z), (4.4, 1.8, 5.0), "primer", ALL)
        b.box((x, top + 0.2, z), (4.8, 0.35, 5.4), "dark", L01)
        tip = (x, top + 0.6, edge - 5.0)
        b.collider(x - 1.2, x + 1.2, top + 0.1, top + 1.1, tip[2], z)
        b.collider(x - 1.0, x + 1.0, foot + 2.2, top + 1.2, tip[2] - 1.0, tip[2] + 1.0)
        # Boom: two pipes out over the river, a stay, the intake hanging down with a hot end.
        for dx in (-0.8, 0.8):
            b.cylinder((x + dx, top + 0.6, z), (x + dx, tip[1], tip[2]), 0.42, "metal", segments=8, at=L01)
        b.beam((x, top + 5.0, z + 1.0), tip, 0.16, "steel", L01)
        b.beam((x, top + 1.5, z + 1.0), (x, top + 5.0, z + 1.0), 0.3, "steel", L01)
        low = foot + 2.0
        b.cylinder((x, tip[1] + 0.6, tip[2]), (x, low + 3.2, tip[2]), 1.0, "steel", segments=10, at=ALL)
        b.cylinder((x, low + 3.2, tip[2]), (x, low + 0.4, tip[2]), 1.0, "soot", segments=10, at=ALL, end_radius=1.5)
        b.cylinder((x, low + 0.45, tip[2]), (x, low + 0.2, tip[2]), 1.42, "flame", segments=10, at=L01)
        b.box((x, top + 2.0, z + 2.0), (0.4, 0.4, 0.4), "warning", L01)
        # Downcomer from the tower head to the bank rack.
        b.cylinder((x, top + 0.4, z + 2.6), (x, RACK_Y + 0.5, z + 7.0), 0.4, "metal", segments=8, at=L01)
        b.light("flood", (x, top - 1.0, z + 5.0), "#ffae52", 30.0, 2.0)
        b.emitter("steam", (x, top + 2.0, z), 0.8)
    corner_x = yard[0] + m * 6.0
    last = banks[-1]
    points = banks + [(corner_x - m * 12.0, last[1] + 4.0), (corner_x, last[1] + 18.0), (corner_x, 30.0), yard]
    _rack(b, points, ground)
    _service_track(b, plan, ground, banks, m)


def _drape(b, points, width, ground, swatch, lift=0.22):
    """A worn track on the real terrain: a ribbon that follows the ground across and along."""
    line = LineString(points)
    count = max(2, int(line.length / 5.0))
    rows = []
    for k in range(count + 1):
        d = line.length * k / count
        p = line.interpolate(d)
        q, o = line.interpolate(min(line.length, d + 1.0)), line.interpolate(max(0.0, d - 1.0))
        n = math.hypot(q.x - o.x, q.y - o.y) or 1.0
        rx, rz = (q.y - o.y) / n, -(q.x - o.x) / n
        half = width / 2 + b.rng.uniform(-0.5, 0.5)
        row = []
        for side in (-1.0, 0.0, 1.0):
            x, z = p.x + rx * side * half, p.y + rz * side * half
            row.append((x, max(ground(x, z) + lift, ground(p.x, p.y) + lift * 0.5), z))
        rows.append(row)
    for r0, r1 in zip(rows, rows[1:]):
        for k in range(2):
            roads._polygon(b, [r0[k], r1[k], r1[k + 1], r0[k + 1]], swatch, ALL)


def _service_track(b, plan, ground, banks, m):
    """Crews drive from the terrace to the taps: a track down the slope and along the bank, a blast bank of concrete
    blocks on the river side, bollard lights and a parked crane truck."""
    low = min(z for _x, z in banks) + 14.0
    inner = min(z for x, z in plan["terrace"].exterior.coords if abs(x - m * 8.0) < 6.0)
    path = [(m * 8.0, inner + 3.0), (m * 8.0, (inner + low) / 2), (m * 2.0, low + 4.0), (-m * 12.0, low), (banks[0][0], banks[0][1] + 6.0)]
    _drape(b, path, 7.0, ground, "dark")
    _drape(b, [(m * 2.0, low + 4.0), (m * 22.0, low - 1.0), (banks[-1][0], banks[-1][1] + 6.0)], 7.0, ground, "dark")
    for k in range(34):
        x = -84.0 + k * 5.1
        edge = ground.river(x)
        if edge is None or b.rng.random() < 0.14 or any(abs(x - bx) < 7.0 for bx, _bz in banks):
            continue
        z = edge + 12.0 + b.rng.uniform(-0.6, 0.6)
        y = ground(x, z)
        yaw = b.rng.uniform(-6.0, 6.0)
        _turned_span(b, x, z, yaw, 4.7, 2.9, 1.5, "concrete" if b.rng.random() < 0.6 else "soot", ALL, y=y - 0.9, solid=True)
        if k % 4 == 0:
            _turned_span(b, x, z + 0.9, yaw, 0.5, 0.3, 0.3, "sodium", L01, y=y + 1.4)


def _depot(b, m):
    """City01: no lava. The wild side holds the fuel spheres and a listening array against the canyon wall."""
    for x, z in ((-18.0, -72.0), (12.0, -76.0)):
        buildings._sphere_tank(b, x, z, 7.0)
    buildings._pipe_run(b, (-18.0, -72.0), 7.0, (12.0, -76.0), 7.0, 3.0)
    buildings._containers(b, m * 14.0, -46.0, 1, 4, 3)


def _gate(b, plan):
    """The gate arch over the street, with the guard hut. Wide and high enough to fly a Lifter through."""
    edge = max(z for x, z in plan["terrace"].exterior.coords if abs(x) < 8.0)
    z = edge - 7.0
    for side in (-1, 1):
        x = side * 13.0
        b.prism([(x - 1.6, -1.5), (x + 1.6, -1.5), (x + 1.2 - side * 0.8, 15.0), (x - 1.2 - side * 0.8, 15.0)], "z",
                z - 1.8, z + 1.8, ["concrete"] * 4, "concrete", ALL)
        b.collider(x - 1.7, x + 1.7, -1.5, 14.0, z - 1.8, z + 1.8)
        b.span(x - 2.2, x + 2.2, -1.5, 1.2, z - 2.6, z + 2.6, "concrete", L01)
        b.span(x - 2.25, x + 2.25, 0.8, 1.1, z - 2.65, z + 2.65, "hazard", L01)
        b.span(x - side * 1.75 - 0.12, x - side * 1.75 + 0.12, 2.0, 13.0, z - 0.4, z + 0.4, GLOW, L01)
    b.collider(-14.4, 14.4, 14.0, 17.0, z - 1.6, z + 1.6)
    b.span(-14.2, 14.2, 14.0, 16.6, z - 1.4, z + 1.4, "dark", ALL)
    b.span(-14.6, 14.6, 16.6, 17.0, z - 1.8, z + 1.8, "trim", L01)
    for face in (-1.45, 1.45):
        b.span(-11.0, 11.0, 14.6, 15.0, z + face - 0.05, z + face + 0.05, GLOW, L01)
    for x in (-8.0, 0.0, 8.0):
        b.span(x - 0.9, x + 0.9, 13.8, 14.0, z - 0.4, z + 0.4, "sodium", L01)
        b.light("flood", (x, 13.0, z), "#ffae52", 24.0, 1.6)
    for side in (-1, 1):
        b.box((side * 13.0, 17.4, z), (0.4, 0.4, 0.4), "warning", L01)
    hut = Rect.centred(19.5, z - 3.0, 5.0, 4.0)
    b.collider(hut.x0, hut.x1, 0.0, 3.4, hut.z0, hut.z1)
    b.span(hut.x0, hut.x1, 0.0, 3.2, hut.z0, hut.z1, "wall", L01, swatches={"top": "tar"})
    b.span(hut.x0 - 0.05, hut.x1 + 0.05, 1.3, 2.4, hut.z0 - 0.05, hut.z1 + 0.05, "glass", L01)
    b.span(hut.x0 - 0.4, hut.x1 + 0.4, 3.2, 3.5, hut.z0 - 0.4, hut.z1 + 0.4, "dark", L01)


def _walls(b, plan, ground):
    """T-walls along the terrace edge on the city side and the flanks, with gaps and some panels missing. Kerb lights
    in team colour mark the open edges, so a pilot reads the outline at night."""
    line = plan["terrace"].buffer(-2.2).exterior
    step = 4.6
    count = int(line.length / step)
    gap = 0
    for k in range(count):
        p, q = line.interpolate(k * step), line.interpolate(k * step + step * 0.5)
        r = line.interpolate(min(line.length, (k + 1) * step))
        x, z = q.x, q.y
        yaw = math.degrees(math.atan2(r.x - p.x, r.y - p.y)) + 90.0
        near_gate = abs(x) < 24.0 and z > 40.0
        if gap > 0:
            gap -= 1
        elif b.rng.random() < 0.1:
            gap = b.rng.randint(1, 3)
        if z > 14.0 and not near_gate and gap == 0:
            high = 3.6 if b.rng.random() < 0.85 else 2.6
            _turned_span(b, x, z, yaw, 4.3, 0.5, 1.6, "concrete", L01)
            _turned_span(b, x, z, yaw, 4.3, high, 0.4, "concrete" if b.rng.random() < 0.7 else "wall", ALL, solid=True)
            if k % 3 == 0:
                _turned_span(b, x, z, yaw, 4.0, 0.14, 0.46, GLOW, L01, y=high - 0.5)
        elif k % 2 == 0 and not near_gate:
            _turned_span(b, x, z, yaw, 2.2, 0.5, 0.5, "concrete", L01)
            _turned_span(b, x, z, yaw, 1.8, 0.1, 0.25, GLOW, L01, y=0.5)


def _clutter(b, m):
    """Flood masts where crews work, containers and trucks, so the yards look used."""
    for x, z, fx, fz in ((-31.0, 24.0, 0.0, -1.0), (31.0, 24.0, 0.0, -1.0), (-34.0, -36.0, -1.0, 0.0), (34.0, -36.0, 1.0, 0.0),
                         (-m * 24.0, 72.0, -m, 0.0), (m * 40.0, 60.0, m, 0.0)):
        kit.floodlight(b, x, z, 13.0, facing=(fx, fz))
    # High masts over the bay rings: the pools of light that make the base readable from the air at night.
    for side in (-1, 1):
        for x, z in ((62.0, 8.0), (57.0, -35.0)):
            _mast_light(b, side * x, z)
    with b.turned(m * 20.0, -32.0, m * 18.0):
        buildings._containers(b, m * 20.0, -32.0, 1, 3, 2)
    kit.vehicle(b, "tanker", m * 36.0, 52.0, m * 30.0)
    kit.vehicle(b, "barrier", 11.5, 66.0, 0.0)
    kit.vehicle(b, "barrier", -11.5, 66.0, 0.0)
    kit.vehicle(b, "van", -m * 8.0, -38.0, 90.0)


def _mast_light(b, x, z, height=17.0):
    """A high mast with a ring of lamps."""
    b.collider(x - 0.3, x + 0.3, 0.0, height, z - 0.3, z + 0.3)
    b.span(x - 0.9, x + 0.9, 0.0, 0.7, z - 0.9, z + 0.9, "concrete", L01)
    b.cylinder((x, 0.5, z), (x, height, z), 0.26, "steel", segments=8, at=ALL, end_radius=0.16)
    b.cylinder((x, height - 0.3, z), (x, height, z), 1.3, "dark", segments=8, at=L01)
    for k in range(4):
        a = math.radians(45.0 + 90.0 * k)
        b.box((x + math.sin(a) * 1.3, height - 0.35, z + math.cos(a) * 1.3), (0.7, 0.25, 0.7), "sodium", L01)
    b.light("mast", (x, height - 1.0, z), "#ffb765", 46.0, 3.0)


def manifest(site, b, ground, kit_name):
    """What Unity needs to place the base (Setup step 4)."""
    return dict(name=site["name"], kit=kit_name, file=f"Models/{site['name']}.fbx", placed=site["dock"] is not None,
                position=list((site["dock"][0], ground.top, site["dock"][1])) if site["dock"] else [0.0, ground.top, 0.0],
                forward=[site["city"][0], 0.0, site["city"][1]],
                lights=[dict(kind=k, position=[round(v, 3) for v in p], colour=c, range=r, intensity=i)
                        for k, p, c, r, i in b.lights],
                bays=[[round(x, 3), round(z, 3)] for x, z in bays()])
