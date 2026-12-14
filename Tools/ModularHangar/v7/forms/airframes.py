"""Local Arcus skin and tail profiles from sleek.py at bf9498b6.
The modular carrier, flight hardware and seams are built independently.
"""
import math
from mathutils import Matrix, Vector
from .arcus import _surface, _shroud, _fan, _nav_lights, _lip, rot_x
from . import skin
from .materials import C
from .detail import panel_lines

AEGIS_NOSE = (2.4, 4.0, 4.7)  # stretch start, old nose tip, new nose tip (z); the spec's "front" is the new tip
WISP_NOSE = (1.3, 3.1, 3.6)
def _nose_z(z, nose):
    """The v2 nose stretch: z ahead of the start moves forward so the old tip lands on the new one."""
    start, old, new = nose
    return z if z <= start else start + (z - start) * (new - start) / (old - start)


def _stretched(table, nose):
    return {key: [(_nose_z(z, nose), v) for z, v in keys] for key, keys in table.items()}


def _aegis_z(z):
    return _nose_z(z, AEGIS_NOSE)


def _aegis_v2(table):
    table = _stretched(table, AEGIS_NOSE)
    # A lower, finer nose: the roof drops earlier and the nose cone comes to a sharper point.
    table["yt"] = [(4.7, 0.04), (4.35, 0.18), (3.75, 0.44), (3.0, 0.84), (2.3, 1.04), (1.6, 1.10), (0.6, 1.12),
                   (-0.2, 1.10), (-1.2, 1.02), (-2.2, 0.84), (-3.0, 0.62), (-4.0, 0.54), (-6.4, 0.50), (-7.0, 0.48)]
    # Engines: swept humps that grow out of the shoulders behind the cockpit, up against the rotor pylon.
    table["ex"] = [(0.4, 0.80), (-1.0, 0.84), (-2.6, 0.80)]
    table["ey"] = [(0.4, 0.66), (-1.0, 0.66), (-2.6, 0.60)]
    table["er"] = [(0.45, 0.0), (0.0, 0.17), (-0.5, 0.26), (-1.9, 0.27), (-2.4, 0.22), (-2.72, 0.14), (-2.84, 0.0)]
    return table


def _wisp_tracks():
    # v2 (owner, 1 Dec 2026): a longer nose and a lower roof, so the pod reads as a long teardrop, not a bubble.
    return skin.tracks(_stretched(dict(
        yt=[(3.1, -0.04), (2.92, 0.20), (2.55, 0.46), (2.0, 0.68), (1.3, 0.79), (0.5, 0.80), (-0.3, 0.72),
            (-1.1, 0.56), (-1.9, 0.36), (-2.8, 0.26), (-5.6, 0.24), (-6.0, 0.27), (-6.3, 0.30)],
        yb=[(3.1, -0.08), (2.9, -0.34), (2.4, -0.54), (1.6, -0.64), (0.6, -0.66), (-0.4, -0.58), (-1.2, -0.40),
            (-2.0, -0.16), (-2.8, -0.04), (-5.6, 0.04), (-6.0, 0.08), (-6.3, 0.12)],
        wt=[(3.1, 0.03), (2.8, 0.18), (2.2, 0.30), (1.3, 0.42), (0.3, 0.42), (-1.0, 0.26), (-2.0, 0.12), (-2.8, 0.09),
            (-6.3, 0.05)],
        wc=[(3.1, 0.05), (2.8, 0.36), (2.2, 0.56), (1.4, 0.66), (0.4, 0.66), (-0.6, 0.56), (-1.4, 0.38), (-2.2, 0.2),
            (-2.8, 0.15), (-5.6, 0.11), (-6.3, 0.09)],
        yc=[(3.1, -0.06), (2.4, 0.0), (1.0, 0.06), (-1.0, 0.08), (-2.2, 0.10), (-6.3, 0.2)],
        wb=[(3.1, 0.03), (2.6, 0.24), (1.6, 0.36), (0.4, 0.36), (-0.8, 0.26), (-2.0, 0.08), (-6.3, 0.04)],
        sp_top=[(0.7, 0.78), (0.3, 0.95), (-0.2, 1.0), (-0.9, 0.92), (-1.7, 0.62), (-2.3, 0.30)],
        sp_w=[(0.7, 0.12), (0.2, 0.26), (-0.9, 0.26), (-1.7, 0.14), (-2.3, 0.05)],
    ), WISP_NOSE))


def _wisp_section(t, z):
    yt, yb = t["yt"](z), t["yb"](z)
    # v2: tighter corner radii give a crisper chine (less bubble).
    sec = skin.Section(skin.poly(skin.chined(yt, t["wt"](z), t["yc"](z), t["wc"](z), yb, t["wb"](z),
                                             r_top=0.15, r_chine=0.15, r_bottom=0.16)),
                       centre=(0.0, (yt + yb) / 2))
    if -2.3 <= z <= 0.7:
        top, w = t["sp_top"](z), t["sp_w"](z)
        if top > yt - 0.02:
            sec.union(skin.poly(skin.box(0.0, (top + yt - 0.12) / 2, w, (top - yt + 0.12) / 2, 0.08, top_w=w * 0.6)),
                      0.14)
    return sec


def _wisp_v2_section(tracks, z):
    section = _wisp_section(tracks, z)
    # An elliptical shoulder grows out of each side of the pod and tapers back into the boom.
    # Ease the ends to zero below the original shell to avoid seams at the first and last ring.
    if -2.5 < z < 0.72:
        blend = math.sin(math.pi * (z + 2.5) / 3.22) ** 1.3
        for sign in (-1, 1):
            x = sign * tracks["wc"](z) * (0.55 + 0.34 * blend)
            section.union(skin.ellipse(x, 0.18 + 0.08 * blend,
                                      0.012 + 0.27 * blend, 0.012 + 0.29 * blend), 0.09 * blend)
    return section


def _wisp_n(points):
    """Wisp v2: panel and glass outlines follow the nose stretch."""
    return [(_nose_z(z, WISP_NOSE), y) for z, y in points]


def _wisp_v2_panels(s):
    glass, seal, paint = C("glass"), C("rubber"), C("hull")
    # A painted nose with a low glazing sill. A swept post divides the windshield and door glass.
    glazing = _wisp_n([(3.18, 0.30), (2.65, 0.14), (1.50, -0.02), (1.12, -0.02),
               (0.79, 0.19), (0.61, 0.76), (0.67, 1.20), (3.18, 1.20)])
    s.recess("side", glazing, glass, 0.004, wall=0.028, rim=seal, rim_width=0.037)
    pillar = _wisp_n([(1.98, -0.11), (1.70, 0.26), (1.37, 0.92)])
    s.band("side", pillar, 0.083, seal)
    s.band("side", pillar, 0.046, paint)
    # v2 family line (as Aegis and Halo): an armoured roof spine and a windscreen post split the glass into panes.
    s.band("top", [(0.0, _nose_z(3.2, WISP_NOSE)), (0.0, 0.6)], 0.24, paint, facing=0.3)
    s.band("front", [(0.0, -0.2), (0.0, 1.2)], 0.05, paint, facing=0.3, depth=(1.6, 3.7))
    # Shoulder intake: a stepped surround and a bank of raked ribs within the dark throat.
    intake = [(0.30, 0.40), (0.16, 0.12), (-0.73, 0.13), (-1.03, 0.36), (-0.92, 0.43)]
    s.recess("side", intake, seal, 0.014, wall=0.04, rim=C("hull_dark"), rim_width=0.05)
    for z in (0.04, -0.12, -0.28, -0.44, -0.60):
        s.band("side", [(z, 0.16), (z - 0.11, 0.386)], 0.038, C("gunmetal"), depth_cut=-0.009)
    s.groove("side", _wisp_n([(1.96, -0.16), (1.73, -0.48), (0.94, -0.48), (0.62, -0.17), (0.60, 0.14)]),
             width=0.022, swatch=seal)
    # Tapered livery flash keys the door sill to the boom. Both are cut into the skin.
    s.paint("side", _wisp_n([(2.95, -0.16), (1.38, -0.20), (0.64, -0.06), (-1.91, 0.08),
                     (-0.05, -0.16), (1.42, -0.32)]), C("hazard"))
    s.paint("side", [(-2.04, 0.17), (-5.95, 0.22), (-5.95, 0.18), (-2.65, 0.098)], C("hazard"))
    for z in (-3.15, -3.27):
        s.band("side", [(z, -0.12), (z - 0.14, 0.4)], 0.055, C("hull_dark"))



def wisp(b):
    F=3.6
    t=_wisp_tracks()
    hull,dark=C("hull"),C("hull_dark")
    section=_wisp_v2_section
    s = skin.Skin(hull).build(lambda z: section(t, z), F - 0.03, -6.3, half_count=34, step=0.035,
                              nose=(0.0, -0.06, F + 0.02), tail=(0.0, 0.21, -6.4), tolerance=0.003, corner=0.2)

    s.paint("side", skin.sample(t["yc"], F + 0.1, -6.5, 0.08) + [(-6.5, -2.0), (F + 0.1, -2.0)], dark)
    _wisp_v2_panels(s)
    panel_lines(s,True)
    s.into(b)


def wisp_tail(b,style):
    tail_z=-6.4
    revised=True
    hull,dark=C("hull"),C("hull_dark")
    # Fan-in-fin tail.
    yc, zc = 0.40, tail_z - 0.35
    _shroud(b, (0, yc, zc), (1, 0, 0), _lip(0.28, 0.66, 0.5), hull,
            swatches=[dark, None, None, None, None, None, dark, dark])
    _fan(b, (0, yc, zc), (1, 0, 0), 0.48, 9, C("carbon"), hub=0.11, chord=0.12)
    for k in range(3):
        turn = rot_x(90 + 120 * k)
        centre = Vector((0.04, yc, zc)) + turn @ Vector((0, 0.3, 0))
        b.box(tuple(centre), (0.02, 0.4, 0.05), C("gunmetal"), rotation=turn)
    _surface(b, (0, yc + 0.45, zc + 0.55), (0, yc + 1.42, zc - 0.5), 1.0, 0.45, 0.11, hull,
             bands=[None, None, C("hazard"), C("hull_dark")] if revised else None)
    b.box((0, yc + 1.41, zc - 0.72), (0.05, 0.03, 0.3), C("neon_cyan"))
    _surface(b, (0, yc - 0.5, zc + 0.25), (0, yc - 0.86, zc - 0.25), 0.6, 0.3, 0.12, dark)
    for side in (1, -1):
        _surface(b, (side * 0.05, 0.18, -4.85), (side * 0.74, 0.21, -5.1), 0.46, 0.27, 0.12, hull)
        _surface(b, (side * 0.71, 0.13, -5.0), (side * 0.76, 0.42, -5.2), 0.3, 0.2, 0.1, dark)
    _nav_lights(b, style, (0.77, 0.44, -5.3), (-0.77, 0.44, -5.3))
def _aegis_tracks():
    return skin.tracks(_aegis_v2(dict(
        # Four facets a side: roof, upper flank down to the shoulder chine, a near-vertical side down to the lower
        # chine, the lower flank in to the belly. Broad and blunt: the assault hull.
        yt=[(4.0, 0.06), (3.75, 0.24), (3.35, 0.50), (2.7, 0.98), (2.3, 1.10), (1.6, 1.16), (0.6, 1.16), (-0.2, 1.12),
            (-1.2, 1.02), (-2.2, 0.84), (-3.0, 0.62), (-4.0, 0.54), (-6.4, 0.50), (-7.0, 0.48)],
        rw=[(4.0, 0.10), (3.4, 0.20), (2.6, 0.30), (1.7, 0.40), (0.8, 0.40), (0.3, 0.28), (-1.0, 0.26), (-2.4, 0.2),
            (-3.4, 0.16), (-7.0, 0.13)],
        sy=[(4.0, -0.04), (3.4, 0.08), (2.4, 0.22), (1.0, 0.30), (-1.0, 0.32), (-2.4, 0.34), (-3.4, 0.34),
            (-7.0, 0.33)],
        sw=[(4.0, 0.16), (3.6, 0.40), (2.8, 0.70), (2.0, 0.82), (1.35, 0.78), (0.95, 0.78), (0.45, 0.98), (-0.8, 1.0),
            (-2.0, 0.74),
            (-3.0, 0.36),
            (-4.0, 0.26), (-7.0, 0.22)],
        ly=[(4.0, -0.26), (3.4, -0.34), (2.4, -0.42), (1.0, -0.48), (-1.2, -0.46), (-2.4, -0.22), (-3.4, 0.12),
            (-7.0, 0.16)],
        lw=[(4.0, 0.14), (3.6, 0.36), (2.6, 0.66), (1.6, 0.80), (1.0, 0.80), (0.4, 0.94), (-1.0, 0.92), (-2.2, 0.62),
            (-3.2, 0.28),
            (-4.0, 0.22), (-7.0, 0.18)],
        yb=[(4.0, -0.34), (3.5, -0.56), (2.6, -0.76), (1.4, -0.86), (0.0, -0.88), (-1.2, -0.82), (-2.4, -0.48),
            (-3.4, 0.0), (-4.4, 0.08), (-7.0, 0.10)],
        bw=[(4.0, 0.08), (3.4, 0.26), (2.4, 0.44), (1.0, 0.54), (-1.0, 0.52), (-2.2, 0.34), (-3.4, 0.12),
            (-7.0, 0.10)],
        # Rotor pylon.
        sp_top=[(1.0, 1.0), (0.5, 1.24), (0.0, 1.33), (-0.7, 1.30), (-1.6, 1.12), (-2.5, 0.80), (-3.2, 0.48)],
        sp_w=[(1.0, 0.16), (0.4, 0.30), (-1.2, 0.30), (-2.4, 0.18), (-3.2, 0.08)],
        # Engine pods on the shoulders.
        ex=[(0.9, 0.98), (-1.0, 0.98), (-2.3, 0.88)],
        ey=[(0.9, 0.50), (-1.0, 0.50), (-2.3, 0.48)],
        er=[(1.0, 0.0), (0.93, 0.31), (0.85, 0.33), (-1.6, 0.33), (-2.1, 0.27), (-2.38, 0.19), (-2.48, 0.0)],
        # Wing glove.
        gr=[(0.45, 0.0), (0.2, 0.24), (-1.15, 0.24), (-1.55, 0.0)],
    )))


def _aegis_section(t, z):
    yt, yb = t["yt"](z), t["yb"](z)
    half = [(t["rw"](z), yt), (t["sw"](z), t["sy"](z)), (t["lw"](z), t["ly"](z)), (t["bw"](z), yb)]
    sec = skin.Section(skin.poly(skin.faceted(half, [0.08, 0.04, 0.05, 0.10])), centre=(0.0, (yt + yb) / 2))
    if -3.2 <= z <= 1.0:
        top, w = t["sp_top"](z), t["sp_w"](z)
        if top > yt - 0.02:
            sec.union(skin.poly(skin.box(0.0, (top + yt - 0.14) / 2, w, (top - yt + 0.14) / 2, 0.08, top_w=w * 0.6)),
                      0.14)

    g = t["gr"](z)
    if g > 0.002:
        for s in (1, -1):
            sec.union(skin.ellipse(s * 1.0, 0.22, g, min(0.10, g)), min(0.14, g * 0.7))
    return sec



def aegis(b):
    F=4.7
    t = _aegis_tracks()
    hull, dark, groove, glass = C("hull"), C("hull_dark"), C("rubber"), C("glass")
    s = skin.Skin(hull).build(lambda z: _aegis_section(t, z), F - 0.03, -7.0, half_count=38, step=0.035,
                              nose=(0.0, -0.12, F + 0.07), tail=(0.0, 0.3, -7.12), tolerance=0.003, corner=0.22)

    # Two-tone: dark below the lower chine.
    low = skin.sample(t["ly"], F + 0.1, -7.2, 0.08)
    s.paint("side", low + [(-7.2, -2.0), (F + 0.1, -2.0)], dark)
    # Armoured glass: a smaller canopy in a thick frame, windscreen split from the side windows, a roof bar.
    # v2: a long, low canopy that follows the hull line and stops short of an armoured nose cone.
    canopy = [(3.62, 0.30), (2.9, 0.48), (1.15, 0.60), (0.95, 0.68), (0.80, 1.7), (3.92, 1.7)]
    s.recess("side", canopy, glass, 0.01, wall=0.02, rim=dark, rim_width=0.05)
    s.band("side", [(2.55, 0.48), (2.30, 1.7)], 0.07, dark)
    # An armoured roof spine and a windscreen centre post split the glass into framed panes (no single bubble).
    s.band("top", [(0.0, 4.0), (0.0, 0.7)], 0.30, hull, facing=0.3)
    s.band("front", [(0.0, 0.0), (0.0, 1.4)], 0.06, hull, facing=0.3, depth=(2.6, 4.2))
    # Light line along the shoulder chine.
    s.band("side", [(z, y - 0.07) for z, y in skin.sample(t["sy"], 3.1, -2.1, 0.1)], 0.024, C("neon_cyan"),
           facing=0.3)

    # Armour plates and structure.
    g = dict(swatch=groove, facing=0.25)
    s.groove("side", [(_aegis_z(3.15), -0.62), (_aegis_z(3.32), 0.30)], **g)           # nose cone joint
    s.groove("side", skin.round_rect(1.85, -0.04, 0.80, 0.16, 0.04), closed=True, **g)  # side armour plate
    s.groove("side", skin.round_rect(1.85, -0.30, 0.80, 0.06, 0.03), closed=True, **g)
    s.groove("side", [(0.75, -0.80), (0.75, 0.66)], **g)                                # cabin rear
    s.groove("side", [(0.62, 0.30), (-1.9, 0.30)], swatch=groove, facing=0.25)         # shoulder seam
    for z in (-0.2, -1.2):
        s.groove("side", [(z, 0.34), (z, 0.82)], swatch=groove, facing=0.25, depth=(0.55, 2.0))  # pod cowlings
    s.groove("side", skin.round_rect(-0.55, -0.12, 0.7, 0.18, 0.04), closed=True, **g)  # bay door
    s.groove("side", [(-2.4, -0.5), (-2.4, 1.0)], **g)                                  # boom joint
    for z in (-4.2, -5.4):
        s.groove("side", [(z, 0.0), (z, 0.6)], swatch=groove, facing=0.2)
    s.groove("side", [(-2.6, 0.30), (-6.6, 0.29)], swatch=groove, facing=0.4)
    s.groove("top", [(0.16, 1.0), (0.16, -2.4)], swatch=groove, facing=0.5)
    s.groove("top", [(0.0, -0.7), (0.16, -0.7)], swatch=groove, facing=0.5)
    s.groove("top", [(0.0, -1.7), (0.16, -1.7)], swatch=groove, facing=0.5)
    s.vents("side", (-1.85, 0.60), (0.34, 0.2), 5, groove, facing=0.3, depth=(0.6, 2.0))
    panel_lines(s,True)
    s.into(b)


def aegis_tail(b,style):
    hull,dark=C("hull"),C("hull_dark")
    # Tail: stabiliser with twin canted fins at its tips, ventral fin, ducted pusher.
    for side in (1, -1):
        _surface(b, (side * 0.08, 0.36, -5.55), (side * 1.10, 0.40, -5.95), 0.80, 0.48, 0.12, hull)
        _surface(b, (side * 1.02, 0.30, -5.75), (side * 1.30, 1.22, -6.30), 0.70, 0.38, 0.11, hull)
        b.box((side * 1.30, 1.21, -6.48), (0.04, 0.03, 0.3), C("neon_cyan"))
    _surface(b, (0, 0.16, -6.0), (0, -0.42, -6.45), 0.8, 0.4, 0.12, dark)
    pz, ty = -7.05, 0.27
    _shroud(b, (0, ty, pz), (0, 0, 1), _lip(0.40, 0.60, 0.47), hull,
            swatches=[dark, None, None, None, None, None, dark, dark])
    _fan(b, (0, ty, pz), (0, 0, -1), 0.46, 8, C("carbon"), hub=0.11, chord=0.12)
    for k in range(4):
        turn = Matrix.Rotation(math.radians(45 + 90 * k), 3, "Z")
        centre = Vector((0, ty, pz + 0.07)) + turn @ Vector((0, 0.30, 0))
        b.box(tuple(centre), (0.035, 0.36, 0.045), C("gunmetal"), rotation=turn)
def _halo_tracks():
    return skin.tracks(dict(
        # Long pointed nose like the Lance's: the chines run to a point, the glass slopes up from it.
        yt=[(4.6, -0.30), (4.3, -0.04), (3.9, 0.36), (3.3, 0.84), (2.7, 1.02), (2.05, 1.06), (1.55, 1.2), (0.0, 1.20),
            (-1.6, 1.15), (-2.6, 0.98), (-3.4, 0.70), (-4.4, 0.56), (-6.2, 0.52), (-6.8, 0.50)],
        rw=[(4.6, 0.02), (4.0, 0.18), (3.2, 0.44), (2.4, 0.54), (0.0, 0.56), (-1.6, 0.52), (-2.8, 0.32), (-3.6, 0.18),
            (-6.8, 0.14)],
        sy=[(4.6, -0.32), (4.0, -0.16), (3.2, 0.12), (2.4, 0.38), (0.0, 0.52), (-1.6, 0.52), (-2.8, 0.48),
            (-3.6, 0.44), (-6.8, 0.40)],
        sw=[(4.6, 0.03), (4.2, 0.28), (3.6, 0.62), (2.8, 1.0), (2.0, 1.20), (1.6, 1.24), (-1.2, 1.24), (-2.2, 1.06),
            (-3.0, 0.60), (-3.8, 0.30), (-6.8, 0.22)],
        ly=[(4.6, -0.34), (4.0, -0.48), (3.2, -0.64), (2.2, -0.74), (-1.6, -0.74), (-2.6, -0.40), (-3.4, 0.0),
            (-4.0, 0.16), (-6.8, 0.20)],
        lw=[(4.6, 0.03), (4.2, 0.26), (3.6, 0.58), (2.8, 0.96), (2.0, 1.14), (1.6, 1.18), (-1.2, 1.18), (-2.2, 1.0),
            (-3.0, 0.56), (-3.8, 0.26), (-6.8, 0.18)],
        yb=[(4.6, -0.36), (4.1, -0.64), (3.4, -0.92), (2.6, -1.10), (1.6, -1.20), (-1.4, -1.20), (-2.4, -0.95),
            (-3.2, -0.40), (-4.0, 0.06), (-6.8, 0.14)],
        bw=[(4.6, 0.02), (4.0, 0.18), (3.2, 0.44), (2.2, 0.70), (-1.4, 0.74), (-2.4, 0.56), (-3.2, 0.24), (-4.0, 0.10),
            (-6.8, 0.08)],
        sp_top=[(1.6, 1.2), (1.0, 1.45), (0.2, 1.56), (-0.6, 1.54), (-1.6, 1.36), (-2.6, 1.0), (-3.2, 0.72)],
        sp_w=[(1.6, 0.14), (0.8, 0.36), (-1.0, 0.36), (-2.6, 0.2), (-3.2, 0.1)],
        # v2: the nacelles grow out of the roof shoulders in a long sweep (no round intake face to the front).
        er=[(1.75, 0.0), (1.1, 0.20), (0.45, 0.31), (-1.3, 0.33), (-1.9, 0.29), (-2.35, 0.21), (-2.45, 0.0)],
        # Delta: how far the lower chine flange reaches past the hull side (owner, 28 Nov: "expand out into a delta
        # wing"): grows from under the nose, widest at the rear, ends in a steep trailing edge.
        dw=[(4.35, 0.0), (3.6, 0.12), (2.6, 0.28), (1.4, 0.50), (-0.4, 0.76), (-1.55, 0.90), (-1.95, 0.70),
            (-2.15, 0.0)],
    ))


ENGINE_X, ENGINE_Y = 0.72, 1.22


def _halo_delta(t, z):
    """Half-width of the delta's tip line at z (the hull's lower chine when there is no delta)."""
    return t["lw"](z) + max(0.0, t["dw"](z))


def _halo_section(t, z):
    yt, yb, ly = t["yt"](z), t["yb"](z), t["ly"](z)
    half = [(t["rw"](z), yt), (t["sw"](z), t["sy"](z)), (t["lw"](z), ly), (t["bw"](z), yb)]
    # Rays start on the lower chine line: the hull and the thin delta are both star-shaped round it.
    sec = skin.Section(skin.poly(skin.faceted(half, [0.10, 0.05, 0.06, 0.12])), centre=(0.0, ly))
    if -3.2 <= z <= 1.6:
        top, w = t["sp_top"](z), t["sp_w"](z)
        if top > yt - 0.02:
            sec.union(skin.poly(skin.box(0.0, (top + yt - 0.14) / 2, w, (top - yt + 0.14) / 2, 0.09, top_w=w * 0.6)),
                      0.16)
    return sec


def halo(b):
    F=4.6
    t = _halo_tracks()
    hull, dark, groove, glass = C("hull"), C("hull_dark"), C("rubber"), C("glass")
    s = skin.Skin(hull).build(lambda z: _halo_section(t, z), F - 0.03, -6.8, half_count=40, step=0.035,
                              nose=(0.0, -0.33, F + 0.03), tail=(0.0, 0.33, -6.92), tolerance=0.003, corner=0.22)

    # Two-tone: dark below the line through the delta's edge (its top keeps the hull colour).
    s.paint("side", [(z, y - 0.03) for z, y in skin.sample(t["ly"], F + 0.1, -7.0, 0.08)]
            + [(-7.0, -3.0), (F + 0.1, -3.0)], dark)
    # Cockpit glass sloping up from the pointed nose (as the Lance), split by frame bars.
    canopy = [(4.02, -0.24), (3.3, -0.02), (2.2, 0.14), (1.98, 1.7), (4.4, 1.7)]
    s.recess("side", canopy, glass, 0.012, wall=0.02, rim=dark, rim_width=0.045)
    s.band("side", [(3.0, 0.0), (2.8, 1.7)], 0.07, dark)
    # v2: armoured roof spine and a windscreen post (framed panes, not one bubble), as on the Aegis.
    s.band("top", [(0.0, 4.2), (0.0, 2.0)], 0.30, hull, facing=0.3)
    s.band("front", [(0.0, -0.4), (0.0, 1.4)], 0.06, hull, facing=0.3, depth=(2.4, 4.5))
    # A light line along the delta's edge.
    s.band("top", [(_halo_delta(t, z) - 0.07, z) for z in [3.6 - 0.1 * i for i in range(55)]], 0.026,
           C("neon_cyan"), facing=0.3, depth=(-1.0, -0.45))
    # Big sliding door with two windows, its rail, cabin windows further back.
    door = skin.round_rect(0.55, -0.12, 0.85, 0.55, 0.06)
    s.groove("side", door, closed=True, width=0.02, swatch=groove, facing=0.3)
    # v2: one long, raked window strip down the cabin (was three round portholes), split by frame posts.
    strip = [(1.42, 0.06), (-1.22, 0.06), (-1.02, 0.36), (1.62, 0.36)]
    s.recess("side", strip, glass, 0.01, wall=0.015, rim=dark, rim_width=0.035, facing=0.5)
    for zc in (0.72, -0.02, -0.68):
        s.band("side", [(zc, 0.04), (zc + 0.13, 0.38)], 0.05, dark, facing=0.5)
    s.groove("side", [(1.55, 0.52), (-1.45, 0.52)], width=0.03, swatch=dark, facing=0.3)
    # Light line along the shoulder chine.
    s.band("side", [(z, y - 0.08) for z, y in skin.sample(t["sy"], 4.0, -2.6, 0.1)], 0.026, C("neon_cyan"),
           facing=0.3)
    # Hazard band round the boom.
    s.band("side", [(-4.3, -1.0), (-4.3, 1.5)], 0.2, C("hazard"))

    # Panel lines.
    g = dict(swatch=groove, facing=0.25)
    s.groove("side", [(4.06, -0.64), (4.18, -0.30)], **g)                               # nose cone
    s.groove("side", [(2.1, -0.70), (2.1, 0.12)], **g)                                  # cockpit / cabin
    s.groove("side", [(-1.55, -1.15), (-1.55, 0.95)], **g)                              # cabin rear
    s.groove("side", skin.round_rect(1.8, -0.36, 0.2, 0.24, 0.04), closed=True, **g)    # cockpit hatch
    s.groove("side", skin.round_rect(-2.1, -0.15, 0.35, 0.26, 0.04), closed=True, **g)  # avionics bay
    for z in (0.9, -0.3, -1.3):
        s.groove("side", [(z, 0.98), (z, 1.72)], swatch=groove, facing=0.25, depth=(0.7, 2.0))  # nacelle cowls
    s.groove("side", [(1.6, 0.98), (-2.1, 0.98)], swatch=groove, facing=0.25, depth=(0.7, 2.0))
    # Delta: a spar line and two access panels on its top.
    s.groove("top", [(_halo_delta(t, z) - 0.32, z) for z in [2.2 - 0.1 * i for i in range(38)]],
             swatch=groove, facing=0.4, depth=(-1.0, -0.45))
    panel_lines(s,True)
    s.into(b)


def halo_tail(b,style):
    hull,dark=C("hull"),C("hull_dark")
    # Tail: stabiliser with twin canted fins, ventral fin, large ducted pusher.
    for side in (1, -1):
        _surface(b, (side * 0.1, 0.40, -5.45), (side * 1.38, 0.44, -5.85), 0.95, 0.56, 0.12, hull)
        _surface(b, (side * 1.28, 0.32, -5.62), (side * 1.58, 1.62, -6.3), 0.85, 0.48, 0.11, hull)
        b.box((side * 1.58, 1.61, -6.52), (0.045, 0.035, 0.36), C("hazard"))
    _surface(b, (0, 0.14, -5.6), (0, -0.62, -5.95), 0.8, 0.4, 0.12, dark)
    pz, ty = -6.92, 0.34
    _shroud(b, (0, ty, pz), (0, 0, 1), _lip(0.46, 0.80, 0.64), hull,
            swatches=[dark, None, None, None, None, None, dark, dark])
    _fan(b, (0, ty, pz), (0, 0, -1), 0.62, 9, C("carbon"), hub=0.14, chord=0.15)
    for k in range(4):
        turn = Matrix.Rotation(math.radians(45 + 90 * k), 3, "Z")
        centre = Vector((0, ty, pz + 0.1)) + turn @ Vector((0, 0.40, 0))
        b.box(tuple(centre), (0.04, 0.5, 0.05), C("gunmetal"), rotation=turn)
