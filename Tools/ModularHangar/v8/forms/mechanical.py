# Standalone adaptation of the PartForge geometry at 20214f32. Unity-space metres.
import math
from mathutils import Vector, Matrix
from .geo import Builder, FORM, rot_x, rot_y, chamfer_ring
from . import skin
from .materials import C
def _wheel(b, centre, radius, width, segments=16):
    """A wheel on an axle along x: a tyre with rounded shoulders, a dished rim with a lip on both sides, hub nuts."""
    x, y, z = centre
    r = radius
    b.lathe((x - width / 2, y, z), (1, 0, 0), [
        (0.0, r * 0.62), (width * 0.1, r * 0.88), (width * 0.28, r), (width * 0.72, r), (width * 0.9, r * 0.88),
        (width, r * 0.62)], C("rubber"), segments=segments)
    w = width + 0.024
    b.lathe((x - w / 2, y, z), (1, 0, 0), [
        (0.03, r * 0.2, C("steel")), (0.03, r * 0.5), (0.0, r * 0.58), (0.0, r * 0.65), (0.02, r * 0.65),
        (w - 0.02, r * 0.65), (w, r * 0.65), (w, r * 0.58), (w - 0.03, r * 0.5), (w - 0.03, r * 0.2)], C("steel"),
        segments=16)
    b.cylinder((x - w / 2 - 0.012, y, z), (x + w / 2 + 0.012, y, z), r * 0.16, C("gunmetal"), segments=6)

def _strut(b, top, bottom, radius):
    """Landing gear leg: the outer cylinder, then the polished oleo piston down to the axle."""
    top, bottom = Vector(top), Vector(bottom)
    knee = top + (bottom - top) * 0.58
    b.cylinder(tuple(top), tuple(knee), radius, C("gunmetal"), segments=8)
    b.cylinder(tuple(top + (bottom - top) * 0.5), tuple(bottom), radius * 0.68, C("steel"), segments=8)
    b.cylinder(tuple(knee - Vector((0, radius * 0.5, 0))), tuple(knee + Vector((0, radius * 0.5, 0))), radius * 1.25,
               C("gunmetal"), segments=8)

AEROFOIL = ((0.30, 0.0), (0.22, 0.42), (0.02, 0.5), (-0.32, 0.36), (-0.70, 0.06), (-0.70, -0.06), (-0.32, -0.22),
            (0.02, -0.34), (0.22, -0.3))


def _blade(b, turn, y, stations, swatch, tip_swatch, tip_bands=2):
    """One blade along the turned +x: stations = (radius, chord, thickness, twist degrees, sweep back)."""
    sections = []
    for radius, chord, thickness, twist, back in stations:
        roll = rot_x(twist)
        ring = []
        for along, up in AEROFOIL:
            local = roll @ Vector((0.0, up * thickness, along * chord))
            ring.append(tuple(turn @ Vector((radius, y + local.y, local.z - back))))
        sections.append(ring)
    bands = len(sections) - 1
    b.raw_loft(sections, swatch, swatches=[None] * (bands - tip_bands) + [tip_swatch] * tip_bands)


def rotor(name, ids, blades, length, chord, tip):
    """Articulated rotor head: mast collar, swashplate, two hub plates that clamp the blade grips, pitch links and
    lead-lag dampers, a dome on top; blades with a root cuff, washout twist and a swept, painted tip."""
    b = Builder()
    g, s = C("gunmetal"), C("steel")
    b.lathe((0, 0, 0), (0, 1, 0), [
        (0.0, 0.15, s), (0.03, 0.15), (0.03, 0.23, g), (0.06, 0.23), (0.06, 0.12, s), (0.1, 0.12),
        (0.1, 0.27, g), (0.125, 0.27), (0.125, 0.17, s), (0.195, 0.17), (0.195, 0.27, g), (0.22, 0.27),
        (0.22, 0.15, C("hull_dark")), (0.3, 0.13), (0.36, 0.09), (0.4, 0.03)], s, segments=16)
    y = 0.16
    reach = 0.22 + length
    half = chord * 0.275
    for k in range(blades):
        turn = rot_y(360.0 * k / blades)
        b.box(tuple(turn @ Vector((0.36, y, 0))), (0.34, 0.085, half * 2), g, rotation=turn)
        for z in (-0.05, 0.05):
            b.cylinder(tuple(turn @ Vector((0.23, 0.095, z))), tuple(turn @ Vector((0.23, 0.235, z))), 0.018, s,
                       segments=6)
        # Pitch horn on the leading side of the grip, its link down to the swashplate.
        b.box(tuple(turn @ Vector((0.42, y - 0.01, half + 0.03))), (0.05, 0.04, 0.1), g, rotation=turn)
        b.cylinder(tuple(turn @ Vector((0.18, 0.045, 0.12))), tuple(turn @ Vector((0.42, y - 0.01, half + 0.05))),
                   0.012, s, segments=5)
        # Lead-lag damper from the trailing side of the grip back to the hub.
        b.cylinder(tuple(turn @ Vector((0.47, y, -half * 0.9))), tuple(turn @ Vector((0.19, y, -0.16))), 0.022,
                   C("hull_dark"), segments=6)
        _blade(b, turn, y, [
            (0.30, chord * 0.42, 0.085, 0.0, 0.0),
            (0.52, chord * 0.5, 0.075, 9.0, 0.0),
            (0.85, chord, 0.055, 8.0, 0.0),
            (reach - 0.62, chord, 0.046, 3.5, 0.0),
            (reach - 0.60, chord, 0.046, 3.5, 0.0),
            (reach - 0.16, chord * 0.86, 0.04, 2.5, chord * 0.14),
            (reach, chord * 0.5, 0.026, 2.0, chord * 0.42),
        ], C("carbon"), C(tip))
        # Leading-edge erosion strip (bare metal) on the outer half.
        b.box(tuple(turn @ Vector((reach * 0.68, y, chord * 0.292))), (reach * 0.5, 0.02, chord * 0.035), s,
              rotation=turn @ rot_x(5))
    return b
