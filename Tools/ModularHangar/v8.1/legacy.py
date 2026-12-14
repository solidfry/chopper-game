"""Switchyard Mk III duct and Halo aero surfaces adapted from the isolated V7 snapshot."""
import math
from mathutils import Matrix,Vector
from forms.arcus import _surface,_shroud,_fan,_nav_lights,_lip,rot_x
from forms import skin
from forms.materials import C
from forms.detail import panel_lines
TAILS={"nightfreight_mk3":(1.02,-6.18,1.08)}
TAIL_FACETS={"nightfreight_mk3":20}
def _tail_duct(b, body):
    """A shallow circular fenestron with a faceted cowl, stators and six twisted blades."""
    y, z, radius = TAILS[body]
    facets = TAIL_FACETS[body]

    def point(angle, radial, axial, armour=0):
        # The cowl has flat facets, while the bore and fan remain perfectly circular.
        pitch = math.tau / facets
        facet = math.cos(pitch / 2) / math.cos(angle % pitch - pitch / 2)
        outer_radius = radial * (1 + armour * (facet - 1))
        return (axial, y + outer_radius * radius * math.cos(angle),
                z + outer_radius * radius * math.sin(angle))

    # This short, symmetrical cross-section reads as a pressure cowl instead of a thick wheel.
    profile = [(.68, -.11, 0), (.73, -.18, 0), (.84, -.21, 1), (.96, -.18, 1),
               (1.00, -.10, 1), (1.00, .10, 1), (.96, .18, 1), (.84, .21, 1),
               (.73, .18, 0), (.68, .11, 0)]
    bands = ("gunmetal", "carbon", "hull_dark", "hull", "hull_dark", "hull",
             "hull_dark", "hull", "carbon", "gunmetal")
    count = 64
    rows = [b._verts([point(math.tau * i / count, radial, axial, armour) for i in range(count)])
            for radial, axial, armour in profile]
    for j, row in enumerate(rows):
        other = rows[(j + 1) % len(rows)]
        for i, first in enumerate(row):
            nxt = (i + 1) % count
            finish = bands[j]
            if j in (4, 5) and 44 <= i <= 48:
                finish = "primer"
            b._face([first, row[nxt], other[nxt], other[i]], C(finish))

    for side in (-1, 1):
        for angle in (-2.55, -1.70, -.85, .60):
            pos = point(angle, .91, side * .205, 1)
            b.lathe(pos, (side, 0, 0), [(0, .030), (.014, .030), (.020, .022)],
                    C("bare"), segments=6)
        light_x, light_y, light_z = point(-.30, .91, side * .212, 1)
        b.box((light_x, light_y, light_z), (.075, .075, .18), C("carbon"))
        b.box((light_x + side * .041, light_y, light_z), (.012, .018, .072), C("sodium"))

    # Four fixed stators carry the centre hub. The rotor blades are pitched and swept, not flat paddles.
    for i in range(4):
        angle = math.tau * i / 4 + math.pi / 4
        b.cylinder(point(angle, .07, -.10), point(angle, .69, -.12),
                   .028, C("carbon"), segments=8, end_radius=.022)
    b.cylinder((-.17, y, z), (.17, y, z), .105, C("steel"), segments=16,
               end_radius=.085, cap_start=C("gunmetal"), cap_end=C("gunmetal"))
    for i in range(6):
        angle = math.tau * i / 6 + .18
        sections = []
        for rho, chord, twist, thickness in ((.17, .075, .00, .018), (.39, .092, .045, .017),
                                              (.63, .086, .105, .014), (.80, .056, .155, .010)):
            theta = angle + twist
            cy = y + radius * rho * math.cos(theta)
            cz = z + radius * rho * math.sin(theta)
            tangent_y, tangent_z = -math.sin(theta), math.cos(theta)
            lead, trail = chord * .55, -chord * .45
            sections.append([
                (-thickness, cy + tangent_y * lead, cz + tangent_z * lead),
                (-thickness, cy + tangent_y * trail, cz + tangent_z * trail),
                (thickness, cy + tangent_y * trail, cz + tangent_z * trail),
                (thickness, cy + tangent_y * lead, cz + tangent_z * lead),
            ])
        b.raw_loft(sections, C("gunmetal"), cap_front=C("steel"), cap_back=C("steel"))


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
