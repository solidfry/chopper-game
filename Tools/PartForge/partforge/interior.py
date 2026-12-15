"""
Cockpit interiors: everything that makes a baked cockpit hold up half a metre from the eye.

- Sharing: the 16 chassis use three layouts (light, military, cabin; parts.cockpit). Each layout is one texture set, made
  from one cockpit; the other cockpits of the layout take its UVs (copy_uvs).
- Texels where the pilot looks: `scale_by_view` shrinks the faces the eye cannot see (3 of 11 m2 are visible).
- Finish: `finish` adds the relief (grain, seams, stitches, screws, brushing) to the normal map and records the masks;
  `paint` colours them. Positions are relative to the pilot's eye, Unity axes, so one set of numbers fits each chassis.
"""
import math

import numpy as np

from . import skins

LAYOUTS = ("Light", "Military", "Cabin")
# Head room: the eye moves a little (camera shake, zoom), so what is visible from any of these counts.
EYE_OFFSETS = ((0, 0, 0), (0.06, 0, 0), (-0.06, 0, 0), (0, 0, 0.05), (0, -0.07, 0))  # Blender axes
HIDDEN_SCALE = 0.10     # texels per metre of unseen faces against seen ones
NEAR, FAR = 0.42, 1.1   # metres: full density up to NEAR, then less with the distance

# Paint of the interior (sRGB): swatch -> (colour, metallic, smoothness). The hull's own dark tones are near black
# inside, so no light ever showed the shapes.
PAINT = {
    "hull_dark": ("#51575a", 0.10, 0.30),   # dark gull grey powder coat
    "hull": ("#6a6d62", 0.10, 0.32),        # olive equipment boxes
    "hull_light": ("#8b8d84", 0.05, 0.35),
    "carbon": ("#2e3032", 0.00, 0.22),      # anti-glare vinyl
    "primer": ("#6b4231", 0.00, 0.38),      # seat leather
    "gunmetal": ("#4a4d50", 0.80, 0.48),
    "rubber": ("#1d1e1f", 0.00, 0.28),
}
LEGEND = "#e9e2cf"        # printed legends and lines
LEGEND_GLOW = "#ffb050"   # their backlight
INKS = ("legend", "lit", "dark", "hazard", "hole")   # on a panel; a lit readout; on a key cap; danger notices; cooling holes
THREAD = "#8a7a5c"

SEAM_HALF = 0.0011


def layout(part):
    return getattr(part, "layout", None)


# -- UVs ------------------------------------------------------------------------------------------------------------

def visible_faces(mesh, eye):
    """Per face: distance to the eye, or None when nothing of the face can be seen from it (Blender space)."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    tree = BVHTree.FromPolygons([v.co for v in mesh.vertices], [p.vertices[:] for p in mesh.polygons])
    eyes = [eye + Vector(offset) for offset in EYE_OFFSETS]
    out = []
    for polygon in mesh.polygons:
        centre = polygon.center
        corners = [mesh.vertices[i].co for i in polygon.vertices]
        points = [centre] + [centre.lerp(c, 0.85) for c in corners]
        points += [centre.lerp((a + b) / 2, 0.85) for a, b in zip(corners, corners[1:] + corners[:1])]
        seen = False
        for e in eyes:
            if polygon.normal.dot(e - centre) <= 0:
                continue
            for point in points:
                start = point + polygon.normal * 0.0008
                ray = e - start
                if tree.ray_cast(start, ray.normalized(), ray.length)[0] is None:
                    seen = True
                    break
            if seen:
                break
        out.append((eye - centre).length if seen else None)
    return out


def scale_by_view(obj, flags, view, project):
    """Unwraps the seen and the unseen faces on their own (no island holds both) and scales every island to the same
    metres per UV unit, times its need: nearer faces more, unseen faces HIDDEN_SCALE. `project(face_flags)` selects the
    faces and runs the smart projection (edit mode round trip)."""
    import bmesh

    count = len(obj.data.polygons)
    seen = [flags[i] and view[i] is not None for i in range(count)]
    unseen = [flags[i] and view[i] is None for i in range(count)]
    for group in (seen, unseen):
        if not any(group):
            continue
        project(group)
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.faces.ensure_lookup_table()
        uv = bm.loops.layers.uv["UVMap"]
        for island in _islands(bm, uv, group):
            area = sum(face.calc_area() for face in island)
            uv_area = sum(_uv_area(face, uv) for face in island)
            if area <= 0 or uv_area <= 0:
                continue
            need = HIDDEN_SCALE
            if group is seen:
                distance = sum(view[f.index] * f.calc_area() for f in island) / area
                need = NEAR / min(max(distance, NEAR), FAR)
            factor = need * math.sqrt(area / uv_area)
            for face in island:
                for loop in face.loops:
                    loop[uv].uv = loop[uv].uv * factor
        bm.to_mesh(obj.data)
        bm.free()


def _uv_area(face, uv):
    points = [loop[uv].uv for loop in face.loops]
    return abs(sum(a.x * b.y - b.x * a.y for a, b in zip(points, points[1:] + points[:1]))) / 2


def _islands(bm, uv, group):
    """Faces of the group joined where they share an edge with the same UVs on both sides."""
    left = {i for i, on in enumerate(group) if on}
    while left:
        stack, island = [left.pop()], []
        while stack:
            face = bm.faces[stack.pop()]
            island.append(face)
            for loop in face.loops:
                a, b = loop[uv].uv, loop.link_loop_next[uv].uv
                other = loop.link_loop_radial_next
                if other is loop or other.face.index not in left:
                    continue
                c, d = other.link_loop_next[uv].uv, other[uv].uv
                if (a - c).length < 1e-5 and (b - d).length < 1e-5:
                    left.discard(other.face.index)
                    stack.append(other.face.index)
        yield island


def copy_uvs(source, source_eye, source_flags, target, target_eye, target_flags):
    """Gives the target cockpit's baked faces the UVs of the same surface of the source (same layout, other eye). The
    bevel may split a face differently, so a face with no twin reads the flat UV map of the source face below it."""
    from mathutils.bvhtree import BVHTree
    from mathutils.kdtree import KDTree

    baked = [polygon for polygon in source.polygons if source_flags[polygon.index]]
    tree = KDTree(len(baked))
    for k, polygon in enumerate(baked):
        tree.insert(polygon.center - source_eye, k)
    tree.balance()
    surface = BVHTree.FromPolygons([v.co - source_eye for v in source.vertices], [p.vertices[:] for p in baked])
    uv_in, uv_out = source.uv_layers["UVMap"].data, target.uv_layers["UVMap"].data

    def corners(polygon):
        return [(source.vertices[source.loops[i].vertex_index].co - source_eye, uv_in[i].uv.copy())
                for i in polygon.loop_indices]

    split, worst = 0, 0.0
    for polygon in target.polygons:
        if not target_flags[polygon.index]:
            continue
        centre = polygon.center - target_eye
        twin = next((baked[k] for _co, k, distance in tree.find_n(centre, 4)
                     if distance < 0.0005 and baked[k].normal.dot(polygon.normal) > 0.99
                     and len(baked[k].vertices) == len(polygon.vertices)), None)
        points = [(i, target.vertices[target.loops[i].vertex_index].co - target_eye) for i in polygon.loop_indices]
        if twin is not None:
            known = corners(twin)
            for i, co in points:
                uv_out[i].uv = min(known, key=lambda corner: (corner[0] - co).length)[1]
            continue
        near = [(distance, k) for _co, normal, k, distance in surface.find_nearest_range(centre, 0.03)
                if baked[k].normal.dot(polygon.normal) > 0.9 and baked[k].area > 1e-8]
        if not near:  # nothing like it on the source: the closest face of any direction
            _co, _normal, k, distance = surface.find_nearest(centre)
            near = [(distance, k)]
        distance, k = min(near)
        split, worst = split + 1, max(worst, distance)
        known = corners(baked[k])
        places = np.array([[*co, 1.0] for co, _uv in known])
        mapping, *_rest = np.linalg.lstsq(places, np.array([uv[:] for _co, uv in known]), rcond=1e-5)
        for i, co in points:
            uv_out[i].uv = np.array([*co, 1.0]) @ mapping
    print(f"PartForge: {target.name} takes the UVs of {source.name}; {split} faces split differently, "
          f"furthest {worst * 1000:.1f} mm")


# -- relief ---------------------------------------------------------------------------------------------------------

def _smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _groove(distance, half=SEAM_HALF):
    return 1.0 - _smooth(half * 0.4, half * 1.6, np.abs(distance))


# Glare shield: the dash plan is three facets at these headings, r0 from the eye (parts._military_cockpit).


def _shield(p):
    """Glare shield coordinates: metres from the pilot's edge outward, distance to the nearest cross seam."""
    x = np.abs(p[:, 0])
    out = p[:, 2] - np.interp(x, (0.0, 0.150, 0.165, 0.365, 0.50, 0.64), (0.462, 0.462, 0.470, 0.462, 0.395, 0.345)) - 0.026
    cross = np.minimum(np.abs(x - 0.180), np.abs(x - 0.350))  # beside the gaps of the hood's segments
    return out, cross


def _voronoi(q, seed):
    """Distance between the two nearest cell points (0 on the creases), for leather grain. q: scaled positions."""
    base = np.floor(q).astype(np.int64)
    first = np.full(len(q), 9.0, dtype=np.float32)
    second = first.copy()
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = base + np.array([dx, dy, dz])
                point = np.stack([skins._hash(c[:, 0], c[:, 1], c[:, 2], seed + k) for k in range(3)], axis=1) + c
                d = np.linalg.norm(q - point, axis=1).astype(np.float32)
                closer = d < first
                second = np.where(closer, first, np.minimum(second, d))
                first = np.where(closer, d, first)
    return second - first


def _stitch(across, along, pitch=0.0062, length=0.0042, half=0.0007):
    """A row of thread stitches: 0..1 dome. across: distance from the row, along: metres along it."""
    s = along / pitch
    ds = np.abs(s - np.round(s)) * pitch
    return np.clip(1 - (across / half) ** 2, 0, 1) ** 0.5 * (ds < length / 2)


def _tread(p):
    """Raised diamond bars of a floor plate, alternating direction (0..1)."""
    pitch = 0.030
    u, v = (p[:, 0] + p[:, 2]) / pitch, (p[:, 0] - p[:, 2]) / pitch
    turn = (np.floor(u) + np.floor(v)) % 2 < 1
    a, c = u - np.floor(u) - 0.5, v - np.floor(v) - 0.5
    along, across = np.where(turn, a, c), np.where(turn, c, a)
    return 1 - _smooth(0.75, 1.0, np.sqrt((along / 0.42) ** 2 + (across / 0.13) ** 2))


def _relief(kind, p, n):
    """Height (m) and masks of one surface kind at eye-relative points."""
    zero = np.zeros(len(p), dtype=np.float32)
    if kind == "coat":      # powder coat: orange peel only; the lines are the edges of real plates
        peel = skins.value_noise(p * 420.0, 3) * 0.00007 + skins.value_noise(p * 900.0, 5) * 0.00003
        return peel, dict(seam=zero, screw=zero, thread=zero, pick=skins.value_noise(p * 7.0, 13))
    if kind == "vinyl":     # glare shield: pebbled vinyl, stitched seams along the pilot's edge and the corners
        crease = _voronoi(p * 330.0, 21)
        height = np.clip(crease, 0, 0.35) * 0.0011
        out, cross = _shield(p)
        top = n[:, 1] > 0.6
        along_edge = p[:, 0]
        edge_seam = np.where(top, np.abs(out - 0.030), 9.0)
        cross_seam = np.where(top & (out > 0.030), cross, 9.0)
        groove = np.maximum(_groove(edge_seam, 0.0014), _groove(cross_seam, 0.0014))
        pillow = np.clip(1 - np.minimum(edge_seam, cross_seam) / 0.012, 0, 1) ** 2 * 0.0011
        thread = zero
        for offset in (-0.0055, 0.0055):
            thread = np.maximum(thread, np.where(top, _stitch(out - 0.030 - offset, along_edge), 0))
        row = np.where(top & (out > 0.038), _stitch(cross - 0.0055, p[:, 2]), 0)
        thread = np.maximum(thread, row).astype(np.float32)
        return height - pillow - groove * 0.0012 + thread * 0.0009, dict(seam=groove, screw=zero, thread=thread, pick=zero)
    if kind == "leather":   # seat pads: bigger grain, soft wrinkles
        crease = _voronoi(p * 260.0, 31)
        fold = skins.fbm(p * np.array([9.0, 30.0, 30.0], dtype=np.float32), 2, 33)
        return np.clip(crease, 0, 0.4) * 0.0013 + fold * 0.004, dict(seam=zero, screw=zero, thread=zero, pick=zero)
    if kind == "brushed":   # bare metal: fine lines along x
        lines = skins.value_noise(p * np.array([35.0, 1400.0, 1400.0], dtype=np.float32), 41)
        floor = (n[:, 1] > 0.9) & (p[:, 1] < -0.440)
        bars = np.where(floor, _tread(p), 0.0)
        return lines * 0.00007 + bars * 0.0011, dict(seam=zero, screw=zero, thread=zero, pick=np.where(
            floor, 0.25 + bars * 2.2, lines).astype(np.float32))
    return skins.value_noise(p * 700.0, 51) * 0.00009, dict(seam=zero, screw=zero, thread=zero, pick=zero)


KINDS = {"hull_dark": "coat", "hull": "coat", "hull_light": "fine", "carbon": "vinyl", "primer": "leather",
         "gunmetal": "brushed", "steel": "brushed", "bare": "brushed", "rubber": "fine"}


def finish(surface, names, tangent_map, valid, normal_b, tangent_b, texel, eye, layout_name, legends=None,
           chunk=400_000):
    """Bends the baked normal map (flat (n, 4), changed in place at `valid`) and fills surface["seam"/"screw"/"thread"/
    "pick"/"legend"]. normal_b, tangent_b: Blender space over the valid texels; eye: Unity model space."""
    count = len(valid)
    for key in ("seam", "screw", "thread", "pick"):
        surface[key] = np.zeros(count, dtype=np.float32)
    p = surface["position"] - np.asarray(eye, dtype=np.float32)
    n = surface["normal"]
    t = tangent_b - normal_b * np.sum(tangent_b * normal_b, axis=1, keepdims=True)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-6)
    bitangent = np.cross(normal_b, t)
    to_unity = lambda v: np.stack([-v[:, 0], v[:, 2], -v[:, 1]], axis=1).astype(np.float32)  # noqa: E731
    tu, bu = to_unity(t), to_unity(bitangent)
    step = max(texel, 0.0004)
    jobs = [(kind, surface["swatch"] == names.index(name)) for name, kind in KINDS.items()]
    # The instrument faces under the vinyl are the same swatch, but painted metal.
    upright = np.abs(n[:, 2]) > 0.6
    reach = np.abs(p[:, 0])
    over_panel = p[:, 1] > p[:, 2] * (-0.52 if layout_name == "Light" else -0.36)
    upright |= ~(((p[:, 2] > 0.415) & ((reach > 0.36) | over_panel)) | ((p[:, 2] > 0.33) & (reach > 0.446)))  # only the hood is vinyl; console plates are painted metal
    jobs = [job for kind, mask in jobs
            for job in ([(kind, mask & ~upright), ("fine", mask & upright)] if kind == "vinyl" else [(kind, mask)])]
    for kind, mask in jobs:
        rows = np.nonzero(mask)[0]
        for start in range(0, len(rows), chunk):
            at = rows[start:start + chunk]
            height, masks = _relief(kind, p[at], n[at])
            dx = -(_relief(kind, p[at] + tu[at] * step, n[at])[0] - height) / step
            dy = -(_relief(kind, p[at] + bu[at] * step, n[at])[0] - height) / step
            for key, value in masks.items():
                surface[key][at] = value
            base = tangent_map[valid[at], :3] * 2.0 - 1.0
            bent = np.stack([base[:, 0] + np.clip(dx, -1.2, 1.2), base[:, 1] + np.clip(dy, -1.2, 1.2), base[:, 2]], axis=1)
            bent /= np.maximum(np.linalg.norm(bent, axis=1, keepdims=True), 1e-6)
            tangent_map[valid[at], :3] = bent * 0.5 + 0.5
    printed = _printed(p, n, legends or [], eye)
    for ink in INKS:
        surface[ink] = printed.get(ink, np.zeros(count, dtype=np.float32))
    surface["legend"] = surface["legend"] * (surface["edge"] < 0.5)


# -- legends --------------------------------------------------------------------------------------------------------

def _printed(p, n, legends, eye):
    """The words and outlines the builder placed (flightdeck: b.legends), on the plate they were placed on."""
    from . import lettering

    inks = {ink: np.zeros(len(p), dtype=np.float32) for ink in INKS}
    soft = 0.00035                # half a texel of anti-aliasing
    order = np.argsort(p[:, 2])  # only look at the texels near each word
    depth = p[order, 2]
    for item in legends:
        at = np.asarray(item["at"], dtype=np.float32) - np.asarray(eye, dtype=np.float32)
        x, y = np.asarray(item["x"], dtype=np.float32), np.asarray(item["y"], dtype=np.float32)
        out_of = np.cross(y, x)
        half = (max(item["rect"][:2]) + 0.002 if "rect" in item else item["ticks"][0] + 0.002 if "ticks" in item
                else max(item["hexes"][:2]) * item["hexes"][2] * 1.2 + 0.004 if "hexes" in item
                else max(item["stripes"]) + 0.002 if "stripes" in item else len(item["text"]) * item["height"] * 0.6 + 0.004)
        rows = order[np.searchsorted(depth, at[2] - half):np.searchsorted(depth, at[2] + half)]
        d = p[rows] - at
        near = (np.abs(d @ out_of) < 0.0022) & (n[rows] @ out_of > 0.9) & (np.abs(d @ x) < half) & (np.abs(d @ y) < half)
        rows, d = rows[near], d[near]
        u, v = d @ x, d @ y
        if "rect" in item:
            half_x, half_y, gap = item["rect"]
            edge = np.maximum(np.abs(u) - half_x, np.abs(v) - half_y)
            ink = (1 - _smooth(0.0005 - soft, 0.0005 + soft, np.abs(edge))) * ~((np.abs(u) < gap) & (v > 0))
        elif "hexes" in item:
            cols, count, radius = item["hexes"]
            dy, dx = radius * 1.88, radius * 2.15
            ink = np.zeros(len(u), dtype=np.float32)
            for row in range(count):
                y0, n_cols = (row - (count - 1) / 2) * dy, cols - row % 2
                first = -(n_cols - 1) / 2 * dx
                k = np.clip(np.round((u - first) / dx), 0, n_cols - 1)
                a, c = np.abs(u - first - k * dx), np.abs(v - y0)
                reach = np.maximum(a, a * 0.5 + c * 0.866)             # a hexagon with its points up
                ink = np.maximum(ink, 1 - _smooth(radius * 0.86 - soft, radius * 0.86 + soft, reach))
        elif "stripes" in item:
            half_x, half_y = item["stripes"]
            inside = np.maximum(np.abs(u) - half_x, np.abs(v) - half_y)
            phase = ((u + v) / (half_y * 1.9)) % 1.0
            ink = (1 - _smooth(-soft, soft, inside)) * _smooth(0.02, 0.10, phase) * (1 - _smooth(0.50, 0.58, phase))
        elif "ticks" in item:
            radius, start, sweep, count, major = item["ticks"]
            reach = np.hypot(u, v)
            turn = (start - np.degrees(np.arctan2(v, u))) % 360.0
            step = sweep / (count - 1)
            k = np.round(turn / step)
            off = np.radians(np.abs(turn - k * step)) * reach
            long = k % major == 0
            inner, thick = np.where(long, 0.74, 0.84) * radius, np.where(long, 0.00055, 0.00035)
            ink = ((1 - _smooth(thick - soft, thick + soft, off)) * _smooth(inner - soft, inner + soft, reach)
                   * (1 - _smooth(radius - soft, radius + soft, reach)) * (k < count))
        else:
            ink = lettering.coverage(u, v, item["text"], item["height"])
        target = inks[item.get("ink", "legend")]
        target[rows] = np.maximum(target[rows], ink)
    return inks


# -- paint ----------------------------------------------------------------------------------------------------------

def palette(rows, names):
    """The palette rows with the interior's own paint."""
    rows = list(rows)
    for name, (colour, metallic, smoothness) in PAINT.items():
        i = names.index(name)
        rows[i] = (skins.hex_linear(colour), rows[i][1], metallic, smoothness)
    return rows


def paint(surface, colour, emission, metallic, smoothness):
    """After skins.compose: seams, screws, thread, panel tones and the legends with their backlight."""
    seam, screw, thread, legend = (surface[key][:, None] for key in ("seam", "screw", "thread", "legend"))
    colour = colour * (0.93 + 0.14 * surface["pick"][:, None])           # every panel its own batch of paint
    colour = colour * (1 - 0.55 * seam)
    colour = colour * (1 - screw) + skins.hex_linear("#75777a") * screw
    metallic = np.where(surface["screw"] > 0.5, 0.85, metallic)
    smoothness = np.where(surface["screw"] > 0.5, 0.5, smoothness * (1 - 0.4 * surface["seam"]))
    colour = colour * (1 - thread) + skins.hex_linear(THREAD) * thread
    colour = colour * (1 - legend) + skins.hex_linear(LEGEND) * legend
    emission = emission + skins.hex_linear(LEGEND_GLOW) * legend * 0.35
    lit, dark = surface["lit"][:, None], surface["dark"][:, None]
    colour = colour * (1 - lit) + skins.hex_linear(LEGEND_GLOW) * lit
    emission = emission + skins.hex_linear(LEGEND_GLOW) * lit * 1.6
    colour = colour * (1 - dark) + skins.hex_linear("#121314") * dark
    emission = emission * (1 - 0.9 * dark)
    hole = surface["hole"][:, None]
    colour = colour * (1 - 0.94 * hole)
    smoothness = smoothness * (1 - 0.8 * surface["hole"])
    hazard = surface["hazard"][:, None] * (0.82 + 0.18 * surface["pick"][:, None])
    colour = colour * (1 - hazard) + skins.hex_linear("#d9a21b") * hazard
    return colour, emission, metallic, smoothness
