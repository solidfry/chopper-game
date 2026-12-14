"""Switchyard fan and rim, based on the modular Hangar V7/V9.5 housing."""
import math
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
            pos = point(angle, .91, side * .174, 1)
            b.lathe(pos, (side, 0, 0), [(0, .030), (.014, .030), (.020, .022)],
                    C("bare"), segments=6)
        light_x, light_y, light_z = point(-.30, .91, side * .191, 1)
        b.box((light_x, light_y, light_z), (.075, .075, .18), C("carbon"))
        b.box((light_x + side * .039, light_y, light_z), (.012, .018, .072), C("sodium"))

    # Four fixed stators carry the centre hub. The rotor blades are pitched and swept, not flat paddles.
    for i in range(4):
        angle = math.tau * i / 4 + math.pi / 4
        b.cylinder(point(angle, .07, -.10), point(angle, .764, -.12),
                   .028, C("carbon"), segments=8, end_radius=.022)
    b.cylinder((-.17, y, z), (.17, y, z), .105, C("steel"), segments=16,
               end_radius=.085, cap_start=C("gunmetal"), cap_end=C("gunmetal"))
    for i in range(6):
        angle = math.tau * i / 6 + .18
        sections = []
        for rho, chord, twist, thickness in ((.068/radius, .075, .00, .018), (.39, .092, .045, .017),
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
