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

def _lance_tracks():
    return skin.tracks(dict(
        # Hull: roof, its half-width, chine height and half-width (the widest line, crisp), belly and its half-width.
        yt=[(4.2, -0.2), (3.9, 0.06), (3.4, 0.40), (2.95, 0.62), (2.5, 0.70), (2.32, 0.72), (2.02, 0.90),
            (1.6, 1.0), (0.9, 1.02), (0.3, 1.0), (-0.6, 0.92), (-1.6, 0.74), (-2.6, 0.44), (-3.6, 0.32),
            (-5.5, 0.30), (-7.4, 0.30), (-7.9, 0.27)],
        wt=[(4.2, 0.02), (3.6, 0.10), (2.8, 0.19), (2.2, 0.25), (1.7, 0.37), (0.75, 0.37), (0.35, 0.22), (-1.2, 0.20),
            (-2.6, 0.14), (-4.0, 0.08), (-7.4, 0.07), (-7.9, 0.04)],
        yc=[(4.2, -0.22), (3.6, -0.16), (2.6, -0.08), (1.4, -0.02), (0.0, 0.0), (-1.4, 0.02), (-2.6, 0.12),
            (-4.0, 0.16), (-7.4, 0.18), (-7.9, 0.18)],
        wc=[(4.2, 0.03), (3.8, 0.20), (3.2, 0.40), (2.4, 0.58), (1.4, 0.70), (0.75, 0.72), (0.3, 0.62), (-1.2, 0.60),
            (-2.2, 0.42), (-3.2, 0.24), (-4.5, 0.17), (-7.4, 0.13), (-7.9, 0.08)],
        yb=[(4.2, -0.24), (3.8, -0.36), (3.0, -0.52), (2.0, -0.62), (0.5, -0.66), (-1.0, -0.62), (-2.0, -0.42),
            (-3.0, -0.12), (-4.5, 0.0), (-7.4, 0.06), (-7.9, 0.1)],
        wb=[(4.2, 0.02), (3.6, 0.14), (2.6, 0.26), (1.0, 0.34), (-0.8, 0.32), (-2.2, 0.16), (-3.4, 0.08),
            (-7.4, 0.06), (-7.9, 0.04)],
        # Rotor pylon on the spine.
        sp_top=[(0.9, 0.88), (0.5, 1.06), (0.0, 1.15), (-0.6, 1.13), (-1.4, 0.98), (-2.3, 0.68), (-3.0, 0.36)],
        sp_w=[(0.9, 0.14), (0.3, 0.30), (-1.0, 0.31), (-2.3, 0.18), (-3.0, 0.08)],
        # Engines: one hump each side, faired into the shoulder (steep front for the intake, round nozzle behind).
        ex=[(0.3, 0.47), (-1.0, 0.47), (-2.3, 0.40)],
        ey=[(0.3, 0.68), (-1.0, 0.68), (-2.3, 0.58)],
        er=[(0.30, 0.0), (0.26, 0.205), (0.18, 0.215), (-1.6, 0.215), (-2.1, 0.17), (-2.36, 0.12), (-2.46, 0.0)],
        # Wing glove (the stub wing root fillet).
        gr=[(0.4, 0.0), (0.12, 0.2), (-1.05, 0.2), (-1.45, 0.0)],
        # Dorsal ridge the fin grows out of.
        dr=[(-4.5, 0.0), (-5.3, 0.09), (-6.9, 0.13), (-7.4, 0.10), (-7.6, 0.0)],
    ))

def _lance_section(t, z):
    yt, yb = t["yt"](z), t["yb"](z)
    sec = skin.Section(skin.poly(skin.chined(yt, t["wt"](z), t["yc"](z), t["wc"](z), yb, t["wb"](z),
                                             r_top=0.07, r_chine=0.035, r_bottom=0.09)),
                       centre=(0.0, (yt + yb) / 2))
    if -3.0 <= z <= 0.9:
        top, w = t["sp_top"](z), t["sp_w"](z)
        if top > yt - 0.02:
            sec.union(skin.poly(skin.box(0.0, (top + yt - 0.12) / 2, w, (top - yt + 0.12) / 2, 0.07, top_w=w * 0.55)),
                      0.12)
    r = 0.0  # The shoulder cowling is an independent module in M2.
    if r > 0.002:
        for s in (1, -1):
            sec.union(skin.ellipse(s * t["ex"](z), t["ey"](z), r, r * 0.92), min(0.16, r * 0.8))
    g = t["gr"](z)
    if g > 0.002:
        for s in (1, -1):
            sec.union(skin.ellipse(s * 0.60, -0.06, g, min(0.10, g)), min(0.12, g * 0.7))
    d = t["dr"](z)
    if d > 0.002:
        sec.union(skin.poly(skin.box(0.0, yt + d / 2 - 0.03, 0.055, d / 2 + 0.03, 0.02, top_w=0.035)), 0.07)
    return sec

def _lance(b, spec, style, legs):
    F = spec["front"]
    t = _lance_tracks()
    hull, dark, groove, glass = C("hull"), C("hull_dark"), C("rubber"), C("glass")
    s = skin.Skin(hull).build(lambda z: _lance_section(t, z), F - 0.03, -7.9, half_count=36, step=0.035,
                              nose=(0.0, -0.21, F + 0.02), tail=(0.0, 0.19, -8.02), tolerance=0.003, corner=0.25)

    # Two-tone: dark below the chine, nose to tail.
    chine = skin.sample(t["yc"], F + 0.1, -8.1, 0.08)
    s.paint("side", chine + [(-8.1, -2.0), (F + 0.1, -2.0)], dark)
    # Glass: flush, wraps the roof, set in a dark frame; a frame bar at the step and down the middle.
    canopy = [(3.52, 0.10), (3.0, 0.25), (2.45, 0.33), (2.2, 0.40), (1.02, 0.44), (0.86, 0.50), (0.70, 1.4),
              (3.80, 1.4)]
    s.recess("side", canopy, glass, 0.012, wall=0.02, rim=dark, rim_width=0.04)
    s.band("side", [(2.33, 0.30), (2.13, 1.4)], 0.05, dark)
    # v2 family line: a hull-coloured roof spine and a windscreen post split the glass into framed panes.
    s.band("top", [(0.0, 3.7), (0.0, 0.5)], 0.22, hull, facing=0.3)
    s.band("front", [(0.0, -0.1), (0.0, 1.3)], 0.05, hull, facing=0.3, depth=(2.4, 4.0))
    # Light line along the upper flank, just over the chine.
    s.band("side", [(z, y + 0.06) for z, y in skin.sample(t["yc"], 3.3, -2.2, 0.1)], 0.022, C("neon_cyan"),
           facing=0.3)

    # Panel lines (intentional: structure stations, doors, hatches, cowlings).
    g = dict(swatch=groove, facing=0.25)
    s.groove("side", [(3.30, -0.62), (3.47, 0.06)], **g)                               # nose cone joint
    s.groove("side", [(2.16, 0.40), (2.16, 0.10), (0.92, 0.10), (0.92, 0.44)], **g)    # pilot door
    s.groove("side", [(3.05, 0.22), (3.05, 0.06), (2.42, 0.06), (2.42, 0.30)], **g)    # gunner door
    s.groove("side", skin.round_rect(2.75, -0.30, 0.34, 0.10, 0.03), closed=True, **g)  # avionics bay
    s.groove("side", skin.round_rect(1.45, -0.30, 0.40, 0.10, 0.03), closed=True, **g)
    s.groove("side", [(0.56, -0.70), (0.56, 0.48)], **g)                               # cabin / engine bay
    s.groove("side", [(0.12, 0.50), (-1.95, 0.50)], **g)                               # cowling lower edge
    for z in (-0.55, -1.35):
        s.groove("side", [(z, 0.50), (z, 0.92)], **g)                                   # cowling doors
    s.groove("side", skin.round_rect(-0.45, -0.32, 0.55, 0.12, 0.03), closed=True, **g)  # fuel bay
    s.groove("side", [(-2.25, -0.6), (-2.25, 0.85)], **g)                              # boom joint
    for z in (-4.0, -5.6):
        s.groove("side", [(z, -0.2), (z, 0.6)], swatch=groove, facing=0.2)
    s.groove("side", [(-2.4, 0.21), (-7.3, 0.24)], swatch=groove, facing=0.4)        # boom seam
    s.groove("top", [(0.13, 0.55), (0.13, -2.1)], swatch=groove, facing=0.5)            # spine panel
    s.groove("top", [(0.0, -0.55), (0.13, -0.55)], swatch=groove, facing=0.5)
    s.vents("side", (-2.0, 0.66), (0.26, 0.15), 4, groove, facing=0.3, depth=(0.25, 1.0))
    s.vents("side", (-3.1, 0.20), (0.36, 0.10), 3, groove, facing=0.4)
    from .detail import panel_lines
    panel_lines(s, True)
    s.into(b)
    b.snapshot_surface()

    # Nose probe.
    b.cylinder((0, -0.21, F - 0.05), (0, -0.21, F + 0.45), 0.018, C("steel"), segments=8, end_radius=0.008)
    return t


def tail(b,style):
    hull,dark=C("hull"),C("hull_dark")
    # Tail: swept fin out of the dorsal ridge, ventral fin, stabilisers with canted tips, ducted pusher.
    _surface(b, (0, 0.38, -5.45), (0, 1.78, -6.85), 1.55, 0.62, 0.11, hull)
    b.box((0, 1.775, -7.12), (0.05, 0.03, 0.4), C("neon_cyan"))
    _surface(b, (0, 0.12, -6.15), (0, -0.48, -6.7), 0.85, 0.38, 0.12, dark)
    for side in (1, -1):
        _surface(b, (side * 0.06, 0.22, -5.85), (side * 0.98, 0.25, -6.25), 0.66, 0.36, 0.12, hull)
        _surface(b, (side * 0.95, 0.12, -6.15), (side * 1.02, 0.52, -6.42), 0.42, 0.26, 0.10, dark)
    pz, ty = -7.66, 0.19
    _shroud(b, (0, ty, pz), (0, 0, 1), _lip(0.34, 0.52, 0.40), hull,
            swatches=[dark, None, None, None, None, None, dark, dark])
    _fan(b, (0, ty, pz), (0, 0, -1), 0.39, 7, C("carbon"), hub=0.1, chord=0.11)
    for k in range(4):
        turn = Matrix.Rotation(math.radians(45 + 90 * k), 3, "Z")
        centre = Vector((0, ty, pz + 0.06)) + turn @ Vector((0, 0.26, 0))
        b.box(tuple(centre), (0.03, 0.30, 0.04), C("gunmetal"), rotation=turn)
    _nav_lights(b, style, (1.02, 0.54, -6.55), (-1.02, 0.54, -6.55))


def wing(b):
    hull,dark=C("hull"),C("hull_dark")
    span = 1.25
    root, tip = 0.514, 0.66 + span
    share = 0.62
    zle = 0.08 + (-0.42 - 0.08) * share
    chord = 1.05 + (0.52 - 1.05) * share
    for side in (1,):
        _surface(b, (side * root, -0.05, 0.08), (side * tip, -0.13, -0.42), 1.05, 0.52, 0.13, hull)
        x = root + span * share
        b.block((side * x, -0.19, zle - chord * 0.45), (0.08, 0.09, chord * 0.75), dark, taper=1.0,
                taper_depth=0.8, rotation=rot_x(180))
        b.box((side * (tip + 0.005), -0.13, -0.42 - 0.2), (0.025, 0.025, 0.3), C("neon_cyan"))
