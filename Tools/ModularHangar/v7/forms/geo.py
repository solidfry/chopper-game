# Standalone adaptation of the PartForge geometry at 20214f32. Unity-space metres.
"""
Geometry building blocks. Everything is built in **Unity space** (x = right, y = up, z = forward, metres) and mapped to
Blender space only when a mesh is finished (see `to_blender`). The FBX exporter maps it back, so the game sees the same
numbers that are written here and in the manifest.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


# Form (art direction, style key "form"): how soft the shapes are. Set by configure() before a build.
DEFAULT_FORM = dict(
    corner_segments=1,   # arc segments per section corner: 1 = a straight 45° cut, 3-4 = rounded corners
    loft_smooth=0,       # extra interpolated sections between two sections: curved silhouettes instead of kinks
    curve_detail=1.0,    # multiplier on cylinder and duct segments
    skin_half=1.0,       # skin.py hulls: multiplier on the points per half section (lower = fewer triangles)
    skin_tolerance=1.0,  # skin.py hulls: multiplier on the row-thinning tolerance (higher = fewer rows kept)
    edge_radius=0.025,   # bevel width on hard edges (m)
    edge_segments=1,     # bevel segments: 1 = chamfer (soft-shaded with hardened normals), 2-3 = real fillets (costly)
    edge_profile=0.5,    # bevel profile: 0.5 = round, higher = fuller
    box_rounding=0.0,    # boxes: long edges rounded with this share of the smaller cross size (0 = square boxes)
    box_min=0.1,         # boxes thinner than this (m) stay square (slats, vents, bars: cheap)
    sharp_angle=35.0,    # soft forms: edges sharper than this shade hard (rounded corners step 30° or less)
)
FORM = dict(DEFAULT_FORM)
CORNER_RATIO = 3.0       # a piece's widest chamfer over its smallest (see Builder._scaled_bevel)
COMPLEX_CHAMFER = 0.012  # largest chamfer on a piece with inside corners or open rims (see Builder._scaled_bevel)


def configure(style):
    FORM.clear()
    FORM.update(DEFAULT_FORM)
    FORM.update(style.get("form") or {})


def _smooth_sections(sections, extra, tension=0.35):
    """Cardinal spline through the sections (point by point): `extra` new sections between each pair."""
    result = []
    count = len(sections)
    for i in range(count - 1):
        p0, p1, p2, p3 = sections[max(i - 1, 0)], sections[i], sections[i + 1], sections[min(i + 2, count - 1)]
        result.append(p1)
        for step in range(1, extra + 1):
            t = step / (extra + 1)
            t2, t3 = t * t, t * t * t
            h00, h10, h01, h11 = 2 * t3 - 3 * t2 + 1, t3 - 2 * t2 + t, -2 * t3 + 3 * t2, t3 - t2
            k = (1 - tension) / 2
            ring = []
            for a, b, c, d in zip(p0, p1, p2, p3):
                ring.append(tuple(h00 * b[n] + h10 * k * (c[n] - a[n]) + h01 * c[n] + h11 * k * (d[n] - b[n])
                                  for n in range(3)))
            result.append(ring)
    result.append(sections[-1])
    return result


def _place_key(face):
    """A fixed sort key from a face's place: rounded centre, then corner count."""
    c = face.calc_center_median()
    return (round(c.x, 5), round(c.y, 5), round(c.z, 5), len(face.verts))


class Builder:
    """Collects faces in one bmesh, each face tagged with a palette swatch."""

    def __init__(self):
        self.bm = bmesh.new()
        self.swatch = self.bm.faces.layers.int.new("swatch")
        # Live cockpit screens (palette.apply_screens): the page a face shows (0 = none) and its atlas UVs.
        self.screen = self.bm.faces.layers.int.new("screen")
        self.screen_uv = self.bm.loops.layers.uv.new("Screen")
        # Build order (1, 2, 3...; 0 = not set). bmesh puts a new face in the slot of a deleted one (a bevel deletes
        # and remakes faces, in an order that changes from run to run), so the face sequence is not build order and
        # was not the same in two runs. Face ranges (gear legs) use these numbers; canonical_order() sorts by them.
        self.order = self.bm.faces.layers.int.new("order")
        self._made = 0
        self._surface = None
        self._covered = []
        self._everything = None

    # -- low level -------------------------------------------------------------------------------------------------
    def _verts(self, points):
        return [self.bm.verts.new(Vector(p)) for p in points]

    def _face(self, verts, swatch):
        face = self.bm.faces.new(verts)
        face[self.swatch] = swatch
        self._stamp(face)
        return face

    def _stamp(self, face):
        self._made += 1
        face[self.order] = self._made

    def mark(self):
        """The build order number the next face gets: range(mark_before, mark_after) holds the faces made between."""
        return self._made + 1

    def _stamp_new(self, faces, fallback=None):
        """Faces a bmesh op made: unset ones get fallback (a bevel's new faces: their piece's number), or new numbers
        in a fixed order (by position; the op's own output order is not fixed)."""
        if fallback is not None:
            for face in faces:
                if not face[self.order]:
                    face[self.order] = fallback
            return
        for face in sorted(faces, key=_place_key):
            if not face[self.order]:
                self._stamp(face)

    def canonical_order(self):
        """Sorts the faces into build order (same build = same face order, run after run). Faces of one number (a
        bevelled piece) are ordered by position."""
        # BMElemSeq.sort wants a number key: rank in Python, then sort by the index (its documented use).
        ranked = sorted(self.bm.faces, key=lambda face: (face[self.order],) + _place_key(face))
        for rank, face in enumerate(ranked):
            face.index = rank
        self.bm.faces.sort()
        self.bm.faces.index_update()
        self.bm.faces.ensure_lookup_table()

    def screen_quad(self, points, uvs, page, swatch):
        """One flat quad that shows a live page of the cockpit screen atlas (palette.SCREEN_PAGES)."""
        face = self._face(self._verts(points), swatch)
        face[self.screen] = page + 1
        for loop, uv in zip(face.loops, uvs):
            loop[self.screen_uv].uv = uv
        return face

    def split_off(self, face_groups, origins):
        """Moves each group of faces (build order numbers, see mark()) into a Builder of its own, its points shifted so
        that its origin (Unity space) is (0, 0, 0) there, and deletes them here (with verts left loose). For parts that
        move on their own in the game (landing gear legs). Call before to_object."""
        self.canonical_order()
        swatch = self.swatch
        parts, doomed = [], []
        for numbers, origin in zip(face_groups, origins):
            part = Builder()
            shift = Vector(origin)
            made = {}
            wanted = set(numbers)
            for face in [f for f in self.bm.faces if f[self.order] in wanted]:
                verts = []
                for vert in face.verts:
                    copy = made.get(vert)
                    if copy is None:
                        copy = part.bm.verts.new(vert.co - shift)
                        made[vert] = copy
                    verts.append(copy)
                part._face(verts, face[swatch])
                doomed.append(face)
            parts.append(part)
        bmesh.ops.delete(self.bm, geom=doomed, context="FACES")
        loose = [v for v in self.bm.verts if not v.link_faces]
        if loose:
            bmesh.ops.delete(self.bm, geom=loose, context="VERTS")
        return parts

    # -- surface placement ----------------------------------------------------------------------------------------
    def snapshot_surface(self):
        """Remembers the hull built so far; on_surface() lays parts flat on it. Call right after the main hull."""
        self.bm.normal_update()
        self._surface = BVHTree.FromBMesh(self.bm)
        self._covered = []

    def _tree(self, everything):
        """The hull snapshot, or (everything=True) a tree of every face built so far (rebuilt when faces were added)."""
        if not everything:
            if self._surface is None:
                raise RuntimeError("snapshot_surface() first")
            return self._surface
        count = len(self.bm.faces)
        if self._everything is None or self._everything[0] != count:
            self._everything = (count, BVHTree.FromBMesh(self.bm))
        return self._everything[1]

    def hit(self, origin, direction, everything=False, distance=100.0):
        """First point where a ray meets the hull (or everything): (point, normal pointing back at the ray) or
        (None, None)."""
        direction = Vector(direction).normalized()
        point, normal, _index, _distance = self._tree(everything).ray_cast(Vector(origin), direction, distance)
        if point is None:
            return None, None
        normal = normal.normalized()
        if normal.dot(direction) > 0:
            normal = -normal
        return point, normal

    def hull_x(self, side, y, z, default=None, everything=False):
        """|x| of the outer surface on the right (side 1) or left (-1) at height y, forward position z."""
        point, _normal = self.hit((side * 50.0, y, z), (-side, 0.0, 0.0), everything)
        return abs(point.x) if point is not None else default

    def hull_y(self, x, z, top=True, default=None, everything=False):
        """y of the top (or bottom) surface at (x, z)."""
        point, _normal = self.hit((x, 50.0 if top else -50.0, z), (0.0, -1.0 if top else 1.0, 0.0), everything)
        return point.y if point is not None else default

    def lay(self, origin, direction, size, swatch, forward=(0.0, 0.0, 1.0), lift=0.0, embed=0.006, everything=False):
        """A thin part laid flat where a ray from `origin` along `direction` meets the surface, turned to its slope.
        size = (thickness along the surface normal, width across, length along `forward` projected on the surface).
        Use forward (0, 1, 0) on front and back faces. Returns the hit point, or None (nothing placed)."""
        point, n = self.hit(origin, direction, everything)
        if point is None:
            return None
        hint = Vector(forward)
        along = hint - n * hint.dot(n)
        if along.length < 1e-4:
            along = Vector((0.0, 1.0, 0.0)) - n * n.y
        along.normalize()
        across = along.cross(n)
        rotation = Matrix((n, across, along)).transposed()  # columns: thickness along the normal, width, length
        self.box(tuple(point + n * (size[0] / 2 - embed + lift)), size, swatch, rotation=rotation)
        return point

    def on_surface(self, side, y, z, size, swatch, avoid=False, lift=0.0, embed=0.006, register=True):
        """A thin part (size = thickness, height, length) laid flat on the hull's right (side 1) or left (-1) side at
        height y, forward position z: a ray from outside finds the surface and its slope, and the part follows it.
        avoid: skip it when it overlaps an earlier registered part. lift: extra distance off the surface (a second
        layer, ladder rungs). Returns True when placed."""
        rect = (side, y - size[1] / 2, y + size[1] / 2, z - size[2] / 2, z + size[2] / 2)
        if avoid and any(other[0] == side and rect[1] < other[2] + 0.02 and other[1] < rect[2] + 0.02
                         and rect[3] < other[4] + 0.02 and other[3] < rect[4] + 0.02 for other in self._covered):
            return False
        placed = self.lay((side * 50.0, y, z), (-side, 0.0, 0.0), size, swatch, lift=lift, embed=embed)
        if placed is not None and register:
            self._covered.append(rect)
        return placed is not None

    # -- primitives ------------------------------------------------------------------------------------------------
    def loft(self, sections, swatch, cap_front=None, cap_back=None, open_back=False):
        """Connects rings of points (same count each) in order; caps both ends.

        sections: list of rings, each a list of (x, y, z). cap_front/cap_back: swatch for the first/last cap
        (default = swatch). open_back: no last cap (an end hidden inside another part that a cockpit view looks
        through). With form "loft_smooth", three or more sections get curved in between."""
        if FORM["loft_smooth"] > 0 and len(sections) >= 3:
            sections = _smooth_sections(sections, int(FORM["loft_smooth"]))
        rings = [self._verts(ring) for ring in sections]
        count = len(rings[0])
        for a, b in zip(rings, rings[1:]):
            for i in range(count):
                j = (i + 1) % count
                self._face([a[i], a[j], b[j], b[i]], swatch)
        self._face(list(reversed(rings[0])), swatch if cap_front is None else cap_front)
        if not open_back:
            self._face(rings[-1], swatch if cap_back is None else cap_back)

    def raw_loft(self, sections, swatch, cap_front=None, cap_back=None, swatches=None):
        """Connects rings exactly as given (never smoothed: machined parts keep their steps). swatches: one per band
        (between section i and i + 1; None = swatch)."""
        rings = [self._verts(ring) for ring in sections]
        count = len(rings[0])
        for k, (a, c) in enumerate(zip(rings, rings[1:])):
            band = swatch if swatches is None or swatches[k] is None else swatches[k]
            for i in range(count):
                j = (i + 1) % count
                self._face([a[i], a[j], c[j], c[i]], band)
        self._face(list(reversed(rings[0])), swatch if cap_front is None else cap_front)
        self._face(rings[-1], swatch if cap_back is None else cap_back)

    @staticmethod
    def _frame(axis):
        helper = Vector((0, 1, 0)) if abs(axis.y) < 0.9 else Vector((1, 0, 0))
        u = axis.cross(helper).normalized()
        return u, axis.cross(u).normalized()

    def lathe(self, origin, axis, profile, swatch, segments=12, phase=0.0, cap_start=None, cap_end=None):
        """Turned part (barrels, nozzles, hubs, missile bodies): `profile` is a list of (distance along the axis,
        radius[, swatch of the band that starts here]) from `origin`. Two entries at one distance make a step; the
        distance may go back (a hollow nozzle: out to the lip, then back inside)."""
        segments = max(segments, round(segments * FORM["curve_detail"]))
        o, axis = Vector(origin), Vector(axis).normalized()
        u, w = self._frame(axis)
        sections, swatches = [], []
        for entry in profile:
            centre, radius = o + axis * entry[0], max(entry[1], 0.002)
            sections.append([tuple(centre + (u * math.cos(t) + w * math.sin(t)) * radius)
                             for t in (phase + 2 * math.pi * i / segments for i in range(segments))])
            swatches.append(entry[2] if len(entry) > 2 else None)
        self.raw_loft(sections, swatch, cap_front=cap_start, cap_back=cap_end, swatches=swatches[:-1])

    def tube(self, points, radius, swatch, segments=6, cap=None):
        """Round pipe or hose through `points` (a bent path); radius: one number or one per point."""
        segments = max(segments, round(segments * FORM["curve_detail"]))
        path = [Vector(p) for p in points]
        radii = list(radius) if isinstance(radius, (list, tuple)) else [radius] * len(path)
        sections, u = [], None
        for i, point in enumerate(path):
            tangent = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            if u is None:
                u, _w = self._frame(tangent)
            else:
                u = (u - tangent * u.dot(tangent)).normalized()  # carry the frame along the path: no twist
            w = tangent.cross(u).normalized()
            sections.append([tuple(point + (u * math.cos(t) + w * math.sin(t)) * radii[i])
                             for t in (2 * math.pi * k / segments for k in range(segments))])
        self.raw_loft(sections, swatch, cap_front=cap, cap_back=cap)

    def box(self, centre, size, swatch, rotation=None, swatches=None):
        """Axis box (optionally rotated about its centre). swatches: optional dict per side
        ('right','left','top','bottom','front','back'). With form box_rounding, boxes that are not thin get all edges
        and corners rounded (a moulded part, not a brick)."""
        cross = sorted(size)[:2]
        if swatches is None and FORM["box_rounding"] > 0 and cross[0] >= FORM["box_min"]:
            self._rounded_box(centre, size, swatch, rotation)
            return
        cx, cy, cz = centre
        hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
        corners = [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
                   (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]
        if rotation is not None:
            corners = [tuple(rotation @ Vector(c)) for c in corners]
        v = self._verts([(cx + x, cy + y, cz + z) for x, y, z in corners])
        sides = {
            "back": [v[0], v[3], v[2], v[1]], "front": [v[4], v[5], v[6], v[7]],
            "bottom": [v[0], v[1], v[5], v[4]], "top": [v[3], v[7], v[6], v[2]],
            "left": [v[0], v[4], v[7], v[3]], "right": [v[1], v[2], v[6], v[5]],
        }
        for name, verts in sides.items():
            self._face(verts, (swatches or {}).get(name, swatch))

    def _rounded_box(self, centre, size, swatch, rotation):
        """Box with every edge and corner rounded (a bmesh bevel on its own 12 edges): reads as a moulded part,
        not a brick. The radius is a share of the smallest side."""
        cx, cy, cz = centre
        hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
        corners = [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
                   (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]
        if rotation is not None:
            corners = [tuple(rotation @ Vector(c)) for c in corners]
        v = self._verts([(cx + x, cy + y, cz + z) for x, y, z in corners])
        faces = [self._face(quad, swatch) for quad in (
            [v[0], v[3], v[2], v[1]], [v[4], v[5], v[6], v[7]], [v[0], v[1], v[5], v[4]],
            [v[3], v[7], v[6], v[2]], [v[0], v[4], v[7], v[3]], [v[1], v[2], v[6], v[5]])]
        edges = list(dict.fromkeys(edge for face in faces for edge in face.edges))
        radius = min(size) * FORM["box_rounding"]
        first = faces[0][self.order]
        made = bmesh.ops.bevel(self.bm, geom=edges + v, offset=radius, offset_type="OFFSET",
                               segments=max(2, int(FORM["corner_segments"]) - 1), profile=0.5, affect="EDGES",
                               clamp_overlap=True)
        self._stamp_new(made["faces"], fallback=first)

    def block(self, centre, size, swatch, taper=0.85, taper_depth=0.95, rotation=None, top=None, front=None, back=None):
        """Box whose top face is smaller than its base (taper across x, taper_depth along z): the blocky,
        slightly pyramidal element of the assault body. Optional swatches for the top, front and back faces."""
        cx, cy, cz = centre
        hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
        tx, tz = hx * taper, hz * taper_depth
        corners = [(-hx, -hy, -hz), (hx, -hy, -hz), (tx, hy, -tz), (-tx, hy, -tz),
                   (-hx, -hy, hz), (hx, -hy, hz), (tx, hy, tz), (-tx, hy, tz)]
        if rotation is not None:
            corners = [tuple(rotation @ Vector(c)) for c in corners]
        v = self._verts([(cx + x, cy + y, cz + z) for x, y, z in corners])
        faces = [
            self._face([v[0], v[3], v[2], v[1]], swatch if back is None else back),
            self._face([v[4], v[5], v[6], v[7]], swatch if front is None else front),
            self._face([v[0], v[1], v[5], v[4]], swatch),
            self._face([v[3], v[7], v[6], v[2]], swatch if top is None else top),
            self._face([v[0], v[4], v[7], v[3]], swatch),
            self._face([v[1], v[2], v[6], v[5]], swatch),
        ]
        if FORM["box_rounding"] > 0 and min(size) >= FORM["box_min"]:
            edges = list(dict.fromkeys(edge for face in faces for edge in face.edges))
            first = faces[0][self.order]
            made = bmesh.ops.bevel(self.bm, geom=edges + v, offset=min(size) * FORM["box_rounding"] * 0.6,
                                   offset_type="OFFSET", segments=max(2, int(FORM["corner_segments"]) - 1),
                                   profile=0.5, affect="EDGES", clamp_overlap=True)
            self._stamp_new(made["faces"], fallback=first)

    def duct(self, centre, outer, inner, height, swatch, segments=24, inner_swatch=None):
        """Upright ring (a ducted-fan shroud): annulus of radii outer/inner, `height` tall, centred on `centre`."""
        segments = max(segments, round(segments * FORM["curve_detail"]))
        cx, cy, cz = centre
        rings = []
        for y in (cy - height / 2, cy + height / 2):
            for radius in (outer, inner):
                rings.append([self.bm.verts.new(Vector((cx + radius * math.cos(t), y, cz + radius * math.sin(t))))
                              for t in (2 * math.pi * i / segments for i in range(segments))])
        bottom_out, bottom_in, top_out, top_in = rings
        for i in range(segments):
            j = (i + 1) % segments
            self._face([bottom_out[i], bottom_out[j], top_out[j], top_out[i]], swatch)
            self._face([bottom_in[i], top_in[i], top_in[j], bottom_in[j]], swatch if inner_swatch is None else inner_swatch)
            self._face([top_out[i], top_out[j], top_in[j], top_in[i]], swatch)
            self._face([bottom_out[i], bottom_in[i], bottom_in[j], bottom_out[j]], swatch)

    def cylinder(self, start, end, radius, swatch, segments=12, end_radius=None, cap_start=None, cap_end=None,
                 phase=0.0):
        """Cylinder or cone from `start` to `end` (Unity points)."""
        segments = max(segments, round(segments * FORM["curve_detail"]))
        a, b = Vector(start), Vector(end)
        axis = (b - a).normalized()
        helper = Vector((0, 1, 0)) if abs(axis.y) < 0.9 else Vector((1, 0, 0))
        u = axis.cross(helper).normalized()
        w = axis.cross(u).normalized()
        r2 = radius if end_radius is None else end_radius

        def ring(centre, r):
            return [tuple(centre + (u * math.cos(t) + w * math.sin(t)) * r)
                    for t in (phase + 2 * math.pi * i / segments for i in range(segments))]

        self.loft([ring(a, radius), ring(b, r2)], swatch, cap_front=cap_start, cap_back=cap_end)

    def ico(self, centre, radius, swatch, subdivisions=1):
        """Low-poly ball (sensor, turret)."""
        if FORM["curve_detail"] >= 1.4:
            subdivisions += 1
        result = bmesh.ops.create_icosphere(self.bm, subdivisions=subdivisions, radius=radius)
        for vert in result["verts"]:
            vert.co += Vector(centre)
        made = list(dict.fromkeys(f for v in result["verts"] for f in v.link_faces))
        for face in made:
            face[self.swatch] = swatch
        self._stamp_new(made)

    def fin(self, outline_zy, x, thickness, swatch, cant=0.0):
        """Flat plate from a 2D outline in the (z, y) plane, `thickness` across x, centred on `x`. cant: sideways
        lean, metres of x per metre of height above the outline's lowest point (an end plate leaning out)."""
        y0 = min(y for _z, y in outline_zy)
        front = [(x + cant * (y - y0) - thickness / 2, y, z) for z, y in outline_zy]
        back = [(x + cant * (y - y0) + thickness / 2, y, z) for z, y in outline_zy]
        self.loft([front, back], swatch)

    # -- finish ----------------------------------------------------------------------------------------------------

def _rounded_rect(hw, hh, rx, ry, n):
    """Rounded rectangle (half sizes hw, hh; corner radii rx, ry; n arc segments per corner) as (a, b) points."""
    rx, ry = min(rx, hw * 0.95), min(ry, hh * 0.95)
    corners = ((hw - rx, -hh + ry, 0.0, -90.0), (-hw + rx, -hh + ry, -90.0, -180.0),
               (-hw + rx, hh - ry, 180.0, 90.0), (hw - rx, hh - ry, 90.0, 0.0))
    points = []
    for cx, cy, start, end in corners:
        for step in range(n + 1):
            angle = math.radians(start + (end - start) * step / n)
            points.append((cx + rx * math.cos(angle), cy + ry * math.sin(angle)))
    return points


def chamfer_ring(z, width, height, chamfer=0.25, y=0.0, x=0.0, top_scale=1.0):
    """Section at forward position z: a rectangle whose corners are cut (form corner_segments 1: eight points, a 45°
    chamfer) or rounded (2+: elliptical arcs, the chamfer is the corner radius). top_scale < 1 narrows the top.
    Every ring has 4 x (corner_segments + 1) points, so rings of one build always loft together."""
    hw, hh = width / 2, height / 2
    cw, ch = hw * chamfer, hh * chamfer
    tw = hw * top_scale
    tcw = cw * top_scale
    n = max(1, int(FORM["corner_segments"]))
    corners = (
        (x + hw - cw, y - hh + ch, cw, 0.0, -90.0),            # bottom right: right side -> bottom
        (x - hw + cw, y - hh + ch, cw, -90.0, -180.0),         # bottom left: bottom -> left side
        (x - tw + tcw, y + hh - ch, tcw, 180.0, 90.0),         # top left: left side -> top
        (x + tw - tcw, y + hh - ch, tcw, 90.0, 0.0),           # top right: top -> right side
    )
    points = []
    for cx, cy, rx, start, end in corners:
        for step in range(n + 1):
            angle = math.radians(start + (end - start) * step / n)
            points.append((cx + rx * math.cos(angle), cy + ch * math.sin(angle), z))
    return points


def rot_y(degrees):
    return Matrix.Rotation(math.radians(degrees), 3, "Y")


def rot_x(degrees):
    return Matrix.Rotation(math.radians(degrees), 3, "X")


def rot_z(degrees):
    return Matrix.Rotation(math.radians(degrees), 3, "Z")
