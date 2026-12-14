# Standalone adaptation of the PartForge geometry at 20214f32. Unity-space metres.
import math
from mathutils import Vector, Matrix
from .geo import Builder, FORM, rot_x, rot_y, chamfer_ring
from . import skin
from .materials import C
def _frame(axis):
    a = Vector(axis).normalized()
    helper = Vector((0, 1, 0)) if abs(a.y) < 0.9 else Vector((1, 0, 0))
    u = a.cross(helper).normalized()
    return a, u, a.cross(u).normalized()

def _shroud(b, centre, axis, section, swatch, swatches=None, segments=28):
    """A ring swept round `axis` through `centre`: `section` is a closed outline of (along the axis, radius) points
    (a duct lip, a fan shroud). swatches: one per band (band k = section[k] to section[k + 1])."""
    segments = max(segments, round(segments * FORM["curve_detail"]))
    o = Vector(centre)
    a, u, w = _frame(axis)
    rings = []
    for d, r in section:
        rings.append(b._verts([tuple(o + a * d + (u * math.cos(t) + w * math.sin(t)) * r)
                               for t in (2 * math.pi * i / segments for i in range(segments))]))
    count = len(rings)
    for k in range(count):
        ring, nxt = rings[k], rings[(k + 1) % count]
        band = swatch if swatches is None or swatches[k] is None else swatches[k]
        for i in range(segments):
            j = (i + 1) % segments
            b._face([ring[i], ring[j], nxt[j], nxt[i]], band)

def _lip(depth, r_out, r_in, round_share=0.35):
    """Duct section: a rounded lip in front, a fuller outer skin, a straight inner wall (along, radius)."""
    d = depth / 2
    t = r_out - r_in
    k = round_share * t
    return [(-d, r_in), (-d + k * 0.3, r_in + t * 0.55), (-d + k, r_out - t * 0.1), (-d + k * 2.2, r_out),
            (d - k, r_out), (d, r_out - t * 0.35), (d, r_in + t * 0.2), (d - k * 0.5, r_in)]

def _fan(b, centre, axis, radius, blades, swatch, hub=0.12, pitch=28.0, chord=0.16, phase=0.0, tip=None):
    """Fan blades round `axis` (thin twisted blades, a cone hub)."""
    o = Vector(centre)
    a, u, w = _frame(axis)
    for k in range(blades):
        t = phase + 2 * math.pi * k / blades
        radial = u * math.cos(t) + w * math.sin(t)
        tangent = -u * math.sin(t) + w * math.cos(t)
        sections = []
        for r, c, th, p in ((hub * 0.8, chord * 0.9, 0.03, pitch + 12), (radius * 0.55, chord, 0.022, pitch),
                            (radius, chord * 0.75, 0.012, pitch - 10)):
            along = tangent * math.cos(math.radians(p)) + a * math.sin(math.radians(p))
            thick = along.cross(radial).normalized()
            centre_r = o + radial * r
            sections.append([tuple(centre_r + along * c / 2), tuple(centre_r + thick * th / 2),
                             tuple(centre_r - along * c / 2), tuple(centre_r - thick * th / 2)])
        b.raw_loft(sections, swatch, swatches=[None, tip])
    b.lathe(tuple(o - a * 0.12), tuple(a), [(0.0, hub * 0.9), (0.08, hub), (0.2, hub * 0.85), (0.3, hub * 0.3),
                                            (0.32, 0.01)], C("steel"), segments=12)

def _mast(b, top, hub_y, z=0.0, radius=0.13):
    """Rotor mast out of a rounded collar."""
    b.lathe((0, top - 0.15, z), (0, 1, 0), [(0.0, radius * 2.4), (0.1, radius * 2.3), (0.2, radius * 1.7),
                                            (0.26, radius * 1.2)], C("hull_dark"), segments=14)
    b.cylinder((0, top, z), (0, hub_y, z), radius, C("steel"), segments=10)
    b.lathe((0, hub_y - 0.2, z), (0, 1, 0), [(0.0, radius * 1.05), (0.06, radius * 1.5), (0.14, radius * 1.5),
                                             (0.2, radius * 1.1)], C("gunmetal"), segments=12)

def _nav_lights(b, style, right, left):
    """Nav lights: small glowing pods at two points (right is +x)."""
    lights = style["lights"]
    for point, key in ((right, "right"), (left, "left")):
        b.ico(point, 0.045, C(lights[key]), subdivisions=1)

def _airfoil(count=9, blunt=0.004):
    """Symmetric airfoil loop: (share of chord from the leading edge, half thickness share, absolute half thickness
    at the trailing edge)."""
    xs = [(1 - math.cos(math.pi * i / count)) / 2 for i in range(count + 1)]

    def half(x):
        return 5 * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1036 * x ** 4)

    upper = [(x, half(x), blunt * x) for x in xs]
    lower = [(x, -half(x), -blunt * x) for x in reversed(xs[1:])]
    return upper + lower

def _surface(b, root_le, tip_le, root_chord, tip_chord, thickness, swatch, chord_dir=(0, 0, -1), rows=4,
             tip_swatch=None, bands=None):
    """An airfoil surface from the root leading edge to the tip leading edge (chords run along chord_dir; thickness
    is a share of the chord). The root end is meant to sit inside the hull or a fillet."""
    root_le, tip_le = Vector(root_le), Vector(tip_le)
    span = (tip_le - root_le).normalized()
    # Chords stay streamwise (a swept fin keeps level sections); thickness is square to span and chord.
    chord = Vector(chord_dir).normalized()
    side = span.cross(chord).normalized()
    loop = _airfoil()
    sections = []
    for i in range(rows + 1):
        t = i / rows
        le = root_le.lerp(tip_le, t)
        c = root_chord + (tip_chord - root_chord) * t
        th = thickness * c * (1.0 - 0.25 * t)
        sections.append([tuple(le + chord * (u * c) + side * (s * th + e)) for u, s, e in loop])
    b.raw_loft(sections, swatch, swatches=bands, cap_back=swatch if tip_swatch is None else tip_swatch)

