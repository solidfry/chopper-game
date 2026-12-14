"""Switchyard Mk III duct and Halo aero surfaces adapted from the isolated V7 snapshot."""
import math
from mathutils import Matrix,Vector
from forms.arcus import _surface,_shroud,_fan,_nav_lights,_lip,rot_x

from forms.materials import C

def duct(b,y,z,radius,facets):
    """Canted vanes inside a faceted annular housing.""" 
    def point(angle, radial, axial, armour=0):
        # The cowl has flat facets, while the bore and fan remain perfectly circular.
        pitch = math.tau / facets
        facet = math.cos(pitch / 2) / math.cos(angle % pitch - pitch / 2)
        outer_radius = radial * (1 + armour * (facet - 1))
        return (axial*min(1,radius/.78), y + outer_radius * radius * math.cos(angle),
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
                                              (.63, .086, .105, .014), (.665, .056, .155, .010)):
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


def halo_tail(b,style):
    hull,dark=C("hull"),C("hull_dark")
    # Tail: stabiliser with twin canted fins, ventral fin, large ducted pusher.
    for side in (1, -1):
        _surface(b, (side * 0.1, 0.40, -5.45), (side * 1.723, 0.455, -5.83), 1.13, 0.744, 0.183, hull)
        _surface(b, (side * 1.55, 0.29, -5.48), (side * 1.874, 1.71, -6.277), 1.147, 0.635, 0.137, hull)
        b.box((side * 1.874, 1.703, -6.57), (0.045, 0.035, 0.36), C("hazard"))
    _surface(b, (0, 0.14, -5.6), (0, -0.62, -5.95), 0.8, 0.4, 0.12, dark)
    pz, ty = -6.92, 0.34
    _shroud(b, (0, ty, pz), (0, 0, 1), _lip(0.46, 0.80, 0.64), hull,
            swatches=[dark, None, None, None, None, None, dark, dark])
    _fan(b, (0, ty, pz), (0, 0, -1), 0.62, 9, C("carbon"), hub=0.14, chord=0.15)
    for k in range(4):
        turn = Matrix.Rotation(math.radians(45 + 90 * k), 3, "Z")
        centre = Vector((0, ty, pz + 0.1)) + turn @ Vector((0, 0.40, 0))
        b.box(tuple(centre), (0.04, 0.5, 0.05), C("gunmetal"), rotation=turn)


def wisp_tail(b,style):
    tail_z=-5.29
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
        _surface(b, (side * 0.05, 0.18, -3.87), (side * 0.74, 0.21, -4.12), 0.46, 0.27, 0.12, hull)
        _surface(b, (side * 0.71, 0.13, -4.02), (side * 0.76, 0.42, -4.22), 0.3, 0.2, 0.1, dark)
    _nav_lights(b, style, (0.77, 0.44, -4.32), (-0.77, 0.44, -4.32))


def aegis_tail(b,style):
    hull,dark=C("hull"),C("hull_dark")
    # Tail: stabiliser with twin canted fins at its tips, ventral fin, ducted pusher.
    for side in (1, -1):
        # A broad shoulder seats each fin clear of the central duct.
        _surface(b,(side*.07,.316,-5.212),(side*1.386,.402,-5.742),
                 1.134,.812,.149,hull,rows=7,bands=[dark]+[None]*5+[dark])
        _surface(b,(side*1.236,.32,-5.538),(side*1.652,1.696,-6.392),
                 1.18,.467,.151,hull,rows=10,
                 bands=[dark,None,None,None,None,None,None,dark,dark,None])
        _surface(b,(side*1.242,.39,-5.72),(side*1.335,.107,-5.943),
                 .806,.555,.166,dark,rows=3)
        b.box((side*1.652,1.694,-6.609),(.038,.034,.309),C("neon_cyan"))
    _surface(b, (0, 0.16, -6.0), (0, -0.42, -6.45), 0.8, 0.4, 0.12, dark)
    pz, ty = -7.05, 0.27
    _shroud(b, (0, ty, pz), (0, 0, 1), _lip(0.40, 0.60, 0.47), hull,
            swatches=[dark, None, None, None, None, None, dark, dark])
    _fan(b, (0, ty, pz), (0, 0, -1), 0.46, 8, C("carbon"), hub=0.11, chord=0.12)
    for k in range(4):
        turn = Matrix.Rotation(math.radians(45 + 90 * k), 3, "Z")
        centre = Vector((0, ty, pz + 0.07)) + turn @ Vector((0, 0.29, 0))
        b.box(tuple(centre), (0.04, 0.436, 0.045), C("gunmetal"), rotation=turn)

# Lance empennage from the modular V5 Arcus snapshot.
def lance_tail(b,style):
    hull,dark=C("hull"),C("hull_dark")
    # Tail: swept fin out of the dorsal ridge, ventral fin, stabilisers with canted tips, ducted pusher.
    _surface(b, (0, 0.315, -5.45), (0, 1.78, -6.85), 1.55, 0.62, 0.11, hull)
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


