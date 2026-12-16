"""
Module builders (weapons, pods, racks, utilities, turret, winch, rotors, engines). Units are metres in Unity space
(x right, y up, z forward). Module origin = its attach point: it snaps onto any socket of its slot type with no offset,
pointing forward (+z), hanging down (-y).

The parts are machined, not blocked out: turned profiles (Builder.lathe) for barrels, nozzles, hubs and stores; bent
hoses and feed chutes (Builder.tube); swept fins; aerofoil rotor blades. Keep each module inside its old envelope: the
game reads the barrel tip (the model's largest z) as the muzzle, and the audit checks the ground clearance.
"""
import math

from mathutils import Matrix, Vector

from .geo import Builder, rot_x, rot_y, rot_z
from .parts import C, Part

Z = (0.0, 0.0, 1.0)
DOWN = (0.0, -1.0, 0.0)


def _turned(b, x, y, profile, swatch, segments=12, **caps):
    """Lathe along +z through (x, y): profile distances are z."""
    b.lathe((x, y, 0.0), Z, profile, swatch, segments=segments, **caps)


def _circle(count, radius, phase=0.0):
    return [(radius * math.cos(phase + 2 * math.pi * k / count), radius * math.sin(phase + 2 * math.pi * k / count))
            for k in range(count)]


def _mount(b, length=0.5, pads=None):
    """Hardpoint adapter under the socket that every hanging module shares: a pylon fairing (0 to 0.14 m down), an
    ejector rack beam (to 0.2 m: the module body starts at -0.18 or higher, so it always cuts into it) with two lug
    pins, and with pads = (x, y) four sway braces whose pads sit on the store at that point."""
    b.box((0, -0.07, 0), (0.13, 0.14, length), C("hull_dark"))
    b.box((0, -0.165, 0), (0.085, 0.07, length * 1.12), C("gunmetal"))
    for z in (-length * 0.3, length * 0.3):
        b.cylinder((-0.062, -0.15, z), (0.062, -0.15, z), 0.02, C("steel"), segments=6)
    if pads:
        px, py = pads
        for z in (-length * 0.44, length * 0.44):
            for side in (1, -1):
                b.cylinder((side * 0.03, -0.165, z), (side * px, py + 0.02, z), 0.016, C("gunmetal"), segments=6)
                b.cylinder((side * px, py + 0.035, z), (side * px, py - 0.012, z), 0.03, C("steel"), segments=8)


def _fins(b, x, y, z_back, root, span, sweep, inner, thickness, swatch, count=4, phase=45.0, tip=0.45):
    """Swept fins round a store on the z axis through (x, y): the root runs from z_back to z_back + root at radius
    `inner`; the tip is `span` further out, its leading edge `sweep` behind the root's and its length root * tip."""
    for k in range(count):
        turn = rot_z(phase + 360.0 * k / count)
        outline = ((inner, z_back), (inner, z_back + root), (inner + span, z_back + root - sweep),
                   (inner + span, z_back + root - sweep - root * tip))
        sides = []
        for half, squeeze in ((-thickness / 2, 1.0), (thickness / 2, 1.0)):
            ring = []
            for r, z in outline:
                # Thinner at the tip: a wedge section, not a plank.
                offset = turn @ Vector((half * (0.45 if r > inner else squeeze), r, 0.0))
                ring.append((x + offset.x, y + offset.y, z))
            sides.append(ring)
        b.raw_loft(sides, swatch)


# ---------------------------------------------------------------------------------------------------------------------
# Rotors
# ---------------------------------------------------------------------------------------------------------------------

# Aerofoil section: (along the chord, + = leading edge; thickness share, + = up).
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
    return Part(name, "module", b, slot="Rotor", module_ids=ids)


# ---------------------------------------------------------------------------------------------------------------------
# Nose guns
# ---------------------------------------------------------------------------------------------------------------------

def _cradle(b, y, z, half_width, drop_to):
    """Gun cradle: a cross plate under the mount and two cheek plates down to the trunnion pins at height y."""
    g = C("gunmetal")
    b.box((0, -0.15, z), (half_width * 2 + 0.025, 0.03, 0.22), g)
    for side in (1, -1):
        b.box((side * half_width, (-0.135 + drop_to) / 2, z), (0.025, -0.135 - drop_to, 0.22), g)
        b.cylinder((side * (half_width - 0.035), y, z), (side * (half_width + 0.03), y, z), 0.045, C("steel"),
                   segments=8)


def minigun():
    b = Builder()
    _mount(b, 0.4)
    y = -0.3
    g, s = C("gunmetal"), C("steel")
    _cradle(b, y, 0.05, 0.155, -0.34)
    # Drive motor, then the receiver housing with cooling ribs, then the rotor bearing.
    profile = [(-0.34, 0.05), (-0.33, 0.075), (-0.2, 0.075), (-0.2, 0.1), (-0.17, 0.125), (-0.12, 0.125),
               (-0.12, 0.138)]
    for i in range(5):
        z = -0.07 + i * 0.09
        profile += [(z, 0.138), (z, 0.147), (z + 0.03, 0.147), (z + 0.03, 0.138)]
    profile += [(0.36, 0.138), (0.36, 0.122), (0.4, 0.122), (0.4, 0.108, s), (0.46, 0.108), (0.46, 0.06)]
    _turned(b, 0, y, profile, g, segments=14)
    for ox, oy in _circle(6, 0.07):
        _turned(b, ox, y + oy, [(0.4, 0.022), (1.2, 0.022), (1.2, 0.028, g), (1.3, 0.028), (1.3, 0.017),
                                (1.27, 0.017)], s, segments=7, cap_end=C("rubber"))
    b.cylinder((0, y, 0.4), (0, y, 1.24), 0.03, g, segments=8)
    for z0, z1, radius in ((0.72, 0.755, 0.107), (1.1, 1.145, 0.107)):
        _turned(b, 0, y, [(z0, radius * 0.9), (z0 + 0.008, radius), (z1 - 0.008, radius), (z1, radius * 0.9)], g,
                segments=14)
    # Ammunition box on the right, lid, warning stripe, and the feed chute over the cheek into the receiver.
    b.box((0.25, y + 0.02, -0.05), (0.14, 0.24, 0.36), C("hull_dark"))
    b.box((0.25, y + 0.15, -0.05), (0.15, 0.025, 0.37), g)
    b.box((0.324, y + 0.02, -0.05), (0.012, 0.06, 0.3), C("hazard"))
    b.tube([(0.25, y + 0.13, 0.02), (0.24, y + 0.2, 0.1), (0.15, y + 0.2, 0.21), (0.06, y + 0.12, 0.25)], 0.036, s,
           segments=4)
    return Part("Gun_Minigun", "module", b, slot="Nose", module_ids=[101])


def autocannon():
    b = Builder()
    _mount(b, 0.5)
    y = -0.3
    g, s = C("gunmetal"), C("steel")
    _cradle(b, y, 0.1, 0.135, -0.33)
    b.box((0, y, 0.12), (0.24, 0.26, 0.74), g)
    b.box((0, y + 0.135, 0.1), (0.16, 0.03, 0.5), C("hull_dark"))
    _turned(b, 0, y, [(-0.36, 0.05), (-0.34, 0.07), (-0.28, 0.07), (-0.28, 0.09), (-0.22, 0.09)], g, segments=10)
    # Barrel: jacket, stepped tube, muzzle brake with three ports.
    _turned(b, 0, y, [(0.45, 0.095, g), (0.62, 0.095), (0.62, 0.075, g), (1.0, 0.07), (1.0, 0.055, s), (1.86, 0.047),
                      (1.86, 0.07, g), (1.9, 0.085), (2.12, 0.085), (2.14, 0.07), (2.14, 0.036), (2.08, 0.036)], g,
            segments=12, cap_end=C("rubber"))
    for z in (1.95, 2.01, 2.07):
        b.box((0, y, z), (0.19, 0.05, 0.03), C("rubber"))
    # Recoil cylinders above the barrel and their yoke.
    for side in (1, -1):
        _turned(b, side * 0.07, y + 0.09, [(0.4, 0.03, g), (0.7, 0.03), (0.7, 0.02, s), (1.0, 0.02)], g, segments=7)
    b.box((0, y + 0.05, 0.99), (0.2, 0.12, 0.04), g)
    # Ammunition drum on the left with its warning band, the feed bridge, an optical sight on the right.
    _turned(b, -0.21, y, [(-0.19, 0.08), (-0.16, 0.13), (-0.02, 0.13), (-0.02, 0.134, C("hazard")), (0.06, 0.134),
                          (0.06, 0.13), (0.24, 0.13), (0.27, 0.08)], C("hull_dark"), segments=12)
    b.box((-0.14, y + 0.11, 0.3), (0.16, 0.05, 0.12), s)
    b.box((0.15, y + 0.05, 0.3), (0.07, 0.09, 0.2), C("hull_dark"))
    b.cylinder((0.15, y + 0.05, 0.39), (0.15, y + 0.05, 0.43), 0.03, g, segments=8, cap_end=C("glass"))
    return Part("Gun_Autocannon", "module", b, slot="Nose", module_ids=[102])


def pulse_laser():
    b = Builder()
    _mount(b, 0.5)
    y = -0.3
    g, s, glow = C("gunmetal"), C("steel"), C("neon_cyan")
    b.box((0, y, 0.12), (0.28, 0.24, 0.66), C("hull_dark"))
    # Heat sink fins on the rear half, capacitor banks on the front half of both sides.
    for side in (1, -1):
        for i in range(5):
            b.box((side * 0.145, y, -0.16 + i * 0.055), (0.03, 0.2, 0.022), g)
        _turned(b, side * 0.165, y - 0.02, [(0.1, 0.035), (0.12, 0.055), (0.22, 0.055), (0.22, 0.059, glow),
                                             (0.25, 0.059), (0.25, 0.055), (0.4, 0.055), (0.43, 0.035)], g,
                segments=8)
    # Emitter: a dark core tube between two rails, four focusing coils (holder + glowing ring), the lens head.
    b.cylinder((0, y, 0.4), (0, y, 1.64), 0.042, g, segments=10)
    for dy in (0.1, -0.1):
        b.box((0, y + dy, 1.05), (0.035, 0.03, 1.24), s)
    for z in (0.66, 0.92, 1.18, 1.44):
        _turned(b, 0, y, [(z - 0.03, 0.06), (z - 0.03, 0.096), (z, 0.096), (z, 0.086, glow), (z + 0.045, 0.086),
                          (z + 0.045, 0.06)], g, segments=12)
    _turned(b, 0, y, [(1.6, 0.05), (1.64, 0.088), (1.74, 0.088), (1.76, 0.076), (1.76, 0.062, C("rubber")),
                      (1.71, 0.055)], g, segments=12, cap_end=glow)
    for side in (1, -1):
        b.tube([(side * 0.08, y + 0.1, 0.38), (side * 0.11, y + 0.15, 0.62), (side * 0.07, y + 0.13, 0.82),
                (side * 0.02, y + 0.1, 0.95)], 0.017, C("rubber"), segments=6)
    return Part("Gun_PulseLaser", "module", b, slot="Nose", module_ids=[103])


# ---------------------------------------------------------------------------------------------------------------------
# Pylon stores
# ---------------------------------------------------------------------------------------------------------------------

def rocket_pod():
    b = Builder()
    y, radius = -0.48, 0.3
    _mount(b, 0.7, pads=(0.17, y + math.sqrt(radius ** 2 - 0.17 ** 2)))
    g = C("gunmetal")
    # Body: tail cone, two straps, warning band, a nose lip round the recessed tube face.
    _turned(b, 0, y, [(-0.92, 0.12, C("hull_dark")), (-0.78, 0.27), (-0.7, radius), (-0.5, radius),
                      (-0.5, 0.305, g), (-0.44, 0.305), (-0.44, radius), (0.1, radius), (0.1, 0.305, g),
                      (0.16, 0.305), (0.16, radius), (0.36, radius), (0.36, 0.305, C("hazard")), (0.5, 0.305),
                      (0.5, radius), (0.69, radius), (0.75, 0.288), (0.75, 0.258, C("rubber")), (0.7, 0.258)],
            C("hull"), segments=16, cap_start=C("rubber"), cap_end=C("rubber"))
    tubes = [(0.0, 0.0)] + _circle(6, 0.105) + _circle(12, 0.205, math.pi / 12)
    for ox, oy in tubes:
        _turned(b, ox, y + oy, [(0.69, 0.042), (0.722, 0.042), (0.722, 0.031, C("rubber")), (0.7, 0.031)], g,
                segments=7, cap_end=C("rubber"))
    for z in (-0.25, 0.25):
        b.box((0, y + radius + 0.005, z), (0.06, 0.06, 0.09), C("steel"))
    return Part("Pod_Rockets", "module", b, slot="Pylon", module_ids=[111])


def swarm_pod():
    b = Builder()
    y = -0.38
    _mount(b, 0.7, pads=(0.16, y + 0.21))
    g = C("gunmetal")
    square = {"front": C("rubber")}  # per-side swatches also keep the box square (a launcher, not a moulded shell)
    b.box((0, y, 0), (0.5, 0.42, 1.24), C("hull"), swatches=square)
    for z in (-0.38, 0.3):
        b.box((0, y, z), (0.52, 0.425, 0.04), g)
    for side in (1, -1):
        b.box((side * 0.255, y - 0.02, -0.03), (0.03, 0.3, 0.6), C("hull_light"))
        b.box((side * 0.272, y + 0.09, -0.03), (0.012, 0.03, 0.52), C("neon_pink"))
    # Tube face: a bezel, twelve tubes, two of them still sealed with frangible covers.
    for dy in (0.195, -0.195):
        b.box((0, y + dy, 0.63), (0.5, 0.03, 0.06), C("hull_dark"))
    for side in (1, -1):
        b.box((side * 0.235, y, 0.63), (0.03, 0.42, 0.06), C("hull_dark"))
    for row in range(3):
        for col in range(4):
            x = -0.165 + col * 0.11
            yy = y - 0.12 + row * 0.12
            sealed = (row, col) in ((0, 3), (2, 1))
            _turned(b, x, yy, [(0.6, 0.046), (0.655, 0.046), (0.655, 0.036, C("rubber")), (0.63, 0.036)], g,
                    segments=7, cap_end=C("missile") if sealed else C("rubber"))
    # Rear blast door with louvres, suspension lugs.
    b.box((0, y, -0.63), (0.44, 0.36, 0.04), g)
    for i in range(4):
        b.box((0, y - 0.12 + i * 0.08, -0.655), (0.38, 0.03, 0.02), C("rubber"))
    for z in (-0.25, 0.25):
        b.box((0, y + 0.225, z), (0.1, 0.04, 0.12), C("steel"))
    return Part("Pod_Swarm", "module", b, slot="Pylon", module_ids=[117])


def _missile(b, centre, length, radius, kind="homing"):
    """One missile along z. kind: homing (glass seeker dome, canards, swept tail fins), ground (blunt seeker, long
    strakes, clipped fins) or cluster (fat ogive, warning band, submunition ports, stub fins)."""
    x, y, z = centre
    tail, nose = z - length / 2, z + length / 2
    r, m, g = radius, C("missile"), C("gunmetal")
    body = [(tail, r * 0.62, g), (tail + 0.05, r * 0.74), (tail + 0.05, r, m)]
    if kind == "homing":
        body += [(nose - 4.9 * r, r), (nose - 4.9 * r, r * 1.01, C("warhead")), (nose - 3.9 * r, r * 1.01),
                 (nose - 3.9 * r, r), (nose - 3.3 * r, r), (nose - 3.3 * r, r * 0.95, C("steel")),
                 (nose - 1.4 * r, r * 0.92), (nose - 1.4 * r, r * 0.9, C("glass")), (nose - 0.7 * r, r * 0.74),
                 (nose - 0.25 * r, r * 0.44), (nose, r * 0.1)]
        _fins(b, x, y, nose - 3.2 * r, 1.5 * r, 0.075, 0.1, r * 0.8, 0.012, C("steel"), tip=0.3)
        _fins(b, x, y, tail + 0.04, 0.34, 0.15, 0.2, r * 0.8, 0.016, C("hull_dark"), tip=0.5)
    elif kind == "ground":
        body += [(nose - 5.2 * r, r), (nose - 5.2 * r, r * 1.01, C("warhead")), (nose - 4.6 * r, r * 1.01),
                 (nose - 4.6 * r, r), (nose - 1.5 * r, r), (nose - 1.5 * r, r * 1.03, g), (nose - 1.1 * r, r * 1.03),
                 (nose - 1.1 * r, r * 0.97, C("glass")), (nose - 0.5 * r, r * 0.84), (nose - 0.15 * r, r * 0.52),
                 (nose, r * 0.12)]
        _fins(b, x, y, z - 0.42, 0.72, 0.05, 0.12, r * 0.85, 0.014, C("hull_dark"), tip=0.75)
        _fins(b, x, y, tail + 0.04, 0.26, 0.14, 0.1, r * 0.8, 0.018, C("hull_dark"), tip=0.62)
    else:
        body += [(nose - 5.0 * r, r), (nose - 5.0 * r, r * 1.01, C("hazard")), (nose - 4.3 * r, r * 1.01),
                 (nose - 4.3 * r, r), (nose - 2.6 * r, r), (nose - 1.7 * r, r * 0.9), (nose - 0.9 * r, r * 0.66),
                 (nose - 0.35 * r, r * 0.36), (nose - 0.35 * r, r * 0.3, C("steel")), (nose, r * 0.12)]
        for station in (nose - 3.1 * r, nose - 3.8 * r):
            for k in range(6):
                turn = rot_z(30 + 60 * k + (30 if station < nose - 3.5 * r else 0))
                inner, outer = turn @ Vector((0, r * 0.8, 0)), turn @ Vector((0, r * 1.015, 0))
                b.cylinder((x + inner.x, y + inner.y, station), (x + outer.x, y + outer.y, station), r * 0.17,
                           C("rubber"), segments=6)
        _fins(b, x, y, tail + 0.04, 0.3, 0.1, 0.12, r * 0.8, 0.02, C("hull_dark"), tip=0.6)
    _turned(b, x, y, body, m, segments=12, cap_start=C("rubber"))


def missile_rack(name, ids, count, length, radius, kind="homing"):
    b = Builder()
    _mount(b, 0.6)
    g = C("gunmetal")
    b.box((0, -0.21, 0), (0.09, 0.07, length * 0.78), g)
    xs = [0.0] if count == 1 else [-(radius + 0.04), radius + 0.04]
    for x in xs:
        _missile(b, (x, -0.3 - radius, 0.1), length, radius, kind)
        # Launch rail over the missile, its nose fairing, two hangers down to the body.
        b.box((x, -0.27, 0.05), (0.05, 0.07, length * 0.6), C("steel"))
        b.box((x, -0.262, 0.05 + length * 0.3 + 0.03), (0.04, 0.05, 0.08), g, rotation=rot_x(-28))
        for z in (-0.25, 0.45):
            b.box((x, -0.285, z), (0.07, 0.06, 0.09), g)
    if count > 1:
        for z in (-0.3, 0.4):
            b.box((0, -0.24, z), (xs[-1] * 2 + 0.06, 0.05, 0.1), g)
        # Umbilical from the rack to each rail.
        for x in xs:
            b.tube([(0.0, -0.19, 0.62), (x * 0.5, -0.2, 0.7), (x, -0.24, 0.62)], 0.012, C("rubber"), segments=5)
    return Part(name, "module", b, slot="Pylon", module_ids=ids)


def bomb_rack():
    b = Builder()
    _mount(b, 0.6)
    g = C("gunmetal")
    b.box((0, -0.22, 0), (0.5, 0.06, 0.7), g)
    for x in (-0.16, 0.16):
        y = -0.36
        _turned(b, x, y, [(-0.62, 0.035, g), (-0.5, 0.06, C("hull_dark")), (-0.3, 0.128), (-0.1, 0.14), (0.2, 0.14),
                          (0.2, 0.143, C("hazard")), (0.28, 0.143), (0.28, 0.14), (0.38, 0.126), (0.5, 0.086),
                          (0.57, 0.042), (0.57, 0.03, C("steel")), (0.62, 0.02)], C("hull_dark"), segments=12)
        _fins(b, x, y, -0.62, 0.26, 0.12, 0.1, 0.03, 0.014, g, tip=0.55)
        for z in (-0.2, 0.2):
            b.box((x, -0.235, z), (0.07, 0.06, 0.06), C("steel"))
    for z in (-0.3, 0.3):
        b.box((0, -0.262, z), (0.26, 0.03, 0.05), g)
    return Part("Rack_Bombs", "module", b, slot="Pylon", module_ids=[113])


# ---------------------------------------------------------------------------------------------------------------------
# Utilities, turret, winch
# ---------------------------------------------------------------------------------------------------------------------

def dispenser(name, ids, accent, rows=2, cols=4):
    """Countermeasure box (flares, smoke, mines): a flange on the hull, a housing, a block of tubes on the back face
    (most loaded: caps in the accent colour; some fired: dark), a status light and a cable."""
    b = Builder()
    g = C("gunmetal")
    b.box((0, -0.02, 0), (0.4, 0.04, 0.54), g)
    b.box((0, -0.13, 0.02), (0.34, 0.2, 0.46), C("hull_dark"))
    b.box((0, -0.135, -0.235), (0.31, 0.18, 0.08), g)
    dx, dy = 0.27 / cols, 0.15 / rows
    radius = min(dx, dy) * 0.4
    for row in range(rows):
        for col in range(cols):
            x = -0.135 + dx * (col + 0.5)
            y = -0.21 + dy * (row + 0.5)
            fired = (row * 3 + col * 5) % 4 == 0
            _turned(b, x, y, [(-0.3, radius * 0.8), (-0.3, radius), (-0.27, radius)], g, segments=7,
                    cap_start=C("rubber") if fired else C(accent))
    for side in (1, -1):
        b.box((side * 0.172, -0.12, 0.05), (0.02, 0.08, 0.1), g)
    b.box((-0.07, -0.09, 0.252), (0.12, 0.04, 0.012), C(accent))
    b.box((0.1, -0.09, 0.254), (0.045, 0.022, 0.014), C("neon_green"))
    b.tube([(0.165, -0.16, 0.16), (0.2, -0.12, 0.17), (0.19, -0.03, 0.2)], 0.014, C("rubber"), segments=5)
    return Part(name, "module", b, slot="Utility", module_ids=ids)


def repair_drone():
    b = Builder()
    g = C("gunmetal")
    b.box((0, -0.03, 0), (0.5, 0.06, 0.5), C("hull_dark"))
    for side in (1, -1):
        b.box((side * 0.2, -0.09, 0), (0.04, 0.08, 0.3), g)
    # A small quad drone parked on its dock: body, four arms, ducted fans, a camera eye.
    b.box((0, -0.14, 0), (0.2, 0.09, 0.24), C("hull_light"))
    b.box((0, -0.19, -0.02), (0.12, 0.02, 0.14), g)
    for k in range(4):
        turn = rot_y(45 + 90 * k)
        b.box(tuple(turn @ Vector((0.155, -0.14, 0))), (0.23, 0.03, 0.035), g, rotation=turn)
        tip = turn @ Vector((0.26, -0.14, 0))
        b.duct((tip.x, -0.14, tip.z), 0.085, 0.07, 0.045, C("carbon"), segments=12)
        b.cylinder((tip.x, -0.165, tip.z), (tip.x, -0.12, tip.z), 0.024, C("steel"), segments=6)
        b.cylinder((tip.x, -0.146, tip.z), (tip.x, -0.138, tip.z), 0.066, C("carbon"), segments=8)
    b.box((0, -0.15, 0.13), (0.07, 0.05, 0.04), g)
    b.cylinder((0, -0.15, 0.14), (0, -0.15, 0.165), 0.02, g, segments=8, cap_end=C("glass"))
    b.box((0.06, -0.12, 0.122), (0.03, 0.015, 0.012), C("neon_green"))
    return Part("Utility_RepairDrone", "module", b, slot="Utility", module_ids=[133])


def emitter(name, ids, glow, kind="coil"):
    """EMP coil (a stack of glowing windings between insulator discs, in a cage of three struts) or shield projector
    (a wide dish with a glowing rim and a short horn)."""
    b = Builder()
    g, glow = C("gunmetal"), C(glow)
    b.box((0, -0.06, 0), (0.3, 0.12, 0.3), C("hull_dark"))
    origin = (0, -0.1, 0)
    if kind == "coil":
        b.lathe(origin, DOWN, [(0.0, 0.12), (0.03, 0.2), (0.05, 0.26), (0.07, 0.26), (0.07, 0.1), (0.1, 0.1),
                               (0.1, 0.2, glow), (0.125, 0.2), (0.125, 0.09), (0.16, 0.09), (0.16, 0.17, glow),
                               (0.185, 0.17), (0.185, 0.08), (0.22, 0.08), (0.22, 0.14, glow), (0.24, 0.14),
                               (0.24, 0.07), (0.3, 0.05), (0.3, 0.03)], g, segments=14)
        for k in range(3):
            turn = rot_y(120 * k + 30)
            top, bottom = turn @ Vector((0.23, -0.16, 0)), turn @ Vector((0.045, -0.395, 0))
            b.cylinder(tuple(top), tuple(bottom), 0.012, C("steel"), segments=5)
        b.ico((0, -0.43, 0), 0.07, glow, subdivisions=1)
    else:
        b.lathe(origin, DOWN, [(0.0, 0.12), (0.03, 0.16), (0.07, 0.3, C("hull_dark")), (0.1, 0.3),
                               (0.1, 0.27, glow), (0.085, 0.24), (0.085, 0.2, g), (0.07, 0.07), (0.2, 0.05),
                               (0.2, 0.1, glow), (0.23, 0.1), (0.23, 0.045, g), (0.3, 0.03)], g, segments=16)
        for k in range(4):
            turn = rot_y(90 * k + 45)
            top, bottom = turn @ Vector((0.25, -0.185, 0)), turn @ Vector((0.07, -0.31, 0))
            b.cylinder(tuple(top), tuple(bottom), 0.012, C("steel"), segments=5)
        b.ico((0, -0.43, 0), 0.06, glow, subdivisions=1)
    b.tube([(0.1, -0.08, -0.15), (0.13, -0.05, -0.2), (0.1, -0.01, -0.17)], 0.014, C("rubber"), segments=5)
    return Part(name, "module", b, slot="Utility", module_ids=ids)


def flak_turret():
    b = Builder()
    g, s = C("gunmetal"), C("steel")
    # Compact ball (about 0.6 m deep): belly turrets must clear the ground on every chassis (audit).
    b.lathe((0, 0, 0), DOWN, [(0.0, 0.36), (0.04, 0.36), (0.04, 0.33), (0.1, 0.3), (0.13, 0.25)], g, segments=16)
    b.ico((0, -0.36, 0), 0.26, C("hull"), subdivisions=1)
    for side in (1, -1):
        b.box((side * 0.215, -0.36, 0.03), (0.06, 0.3, 0.34), C("hull_dark"))
        b.cylinder((side * 0.2, -0.36, 0.03), (side * 0.262, -0.36, 0.03), 0.06, s, segments=8)
        b.box((side * 0.2, -0.33, -0.17), (0.1, 0.18, 0.16), C("hull_dark"))
        b.box((side * 0.253, -0.33, -0.17), (0.01, 0.05, 0.12), C("hazard"))
    b.box((0, -0.36, 0.23), (0.3, 0.15, 0.1), g)
    for x in (-0.09, 0.09):
        _turned(b, x, -0.36, [(0.14, 0.06, g), (0.32, 0.06), (0.32, 0.045, g), (0.55, 0.045), (0.55, 0.034, s),
                              (0.93, 0.031), (0.93, 0.05, g), (1.08, 0.05), (1.1, 0.042), (1.1, 0.024),
                              (1.05, 0.024)], s, segments=8, cap_end=C("rubber"))
        b.box((x, -0.36, 1.0), (0.11, 0.025, 0.03), C("rubber"))
    b.box((0, -0.19, 0.2), (0.12, 0.08, 0.1), C("hull_dark"))
    b.cylinder((0, -0.19, 0.24), (0, -0.19, 0.262), 0.028, g, segments=8, cap_end=C("neon_cyan"))
    return Part("Turret_Flak", "module", b, slot="Turret", module_ids=[121])


def winch():
    b = Builder()
    g, s = C("gunmetal"), C("steel")
    # Low profile (about 0.5 m): it hangs under the belly, between the wheels, and must clear the ground (audit).
    b.box((0, -0.03, 0), (0.6, 0.06, 0.6), C("hull_dark"))
    for side in (1, -1):
        b.box((side * 0.27, -0.22, 0), (0.04, 0.36, 0.36), g)
    # Drum: two flanges, the wound cable between them.
    profile = [(0.0, 0.15, s), (0.02, 0.15), (0.02, 0.1, C("rubber"))]
    for i in range(10):
        d = 0.02 + i * 0.046
        profile += [(d + 0.023, 0.106), (d + 0.046, 0.1)]
    profile += [(0.48, 0.15, s), (0.5, 0.15)]
    b.lathe((-0.25, -0.24, 0), (1, 0, 0), profile, C("rubber"), segments=14)
    b.lathe((-0.3, -0.24, 0), (1, 0, 0), [(0.0, 0.04), (0.6, 0.04)], s, segments=8)
    # Motor behind the drum on its bracket, warning band.
    b.box((0, -0.1, -0.21), (0.24, 0.1, 0.1), g)
    b.lathe((-0.17, -0.165, -0.21), (1, 0, 0), [(0.0, 0.05), (0.02, 0.07), (0.12, 0.07), (0.12, 0.073, C("hazard")),
                                                (0.18, 0.073), (0.18, 0.07), (0.32, 0.07), (0.34, 0.05)],
            C("hull_dark"), segments=10)
    # Fairlead bar under the drum; the hook stowed just under it: the cable pays out in game, not on the model.
    b.box((0, -0.385, 0), (0.58, 0.03, 0.1), g)
    b.cylinder((0, -0.3, 0), (0, -0.45, 0), 0.013, s, segments=5)
    b.box((0, -0.47, 0), (0.16, 0.07, 0.06), C("hazard"))
    return Part("Winch_Heavy", "module", b, slot="Winch", module_ids=[141])


# ---------------------------------------------------------------------------------------------------------------------
# Engines
# ---------------------------------------------------------------------------------------------------------------------

def engine(name, ids, nozzles, glow, radius):
    """Exhaust stack that sits on the chassis' engine socket (the deck at the back of the engines): per nozzle a
    collar, a heat-shield band, a cone with petals, and the glow deep inside the dark throat."""
    b = Builder()
    g = C("gunmetal")
    xs = [0.0] if nozzles == 1 else [(-0.28 + 0.56 * i / (nozzles - 1)) for i in range(nozzles)]
    span = xs[-1] - xs[0]
    b.box((0, -0.02, 0.1), (span + radius * (1.0 if nozzles > 1 else 2.3), radius * 1.2, 0.24), C("hull_dark"))
    r = radius
    for x in xs:
        b.lathe((x, 0, 0.2), (0, 0, -1), [
            (0.0, r * 0.9, C("hull_dark")), (0.04, r * 1.08), (0.14, r * 1.08), (0.14, r, g), (0.3, r * 1.02),
            (0.3, r * 1.1, C("steel")), (0.34, r * 1.1), (0.34, r, g), (0.6, r * 0.84), (0.65, r * 0.82),
            (0.65, r * 0.7, C("soot")), (0.5, r * 0.62)], g, segments=12, cap_end=C(glow))
        for ox, oy in _circle(8, r * 0.95):
            angle = math.degrees(math.atan2(oy, ox)) - 90
            b.box((x + ox, oy, -0.27), (r * 0.5, 0.012, 0.3), C("hull_dark"), rotation=rot_z(angle) @ rot_x(0))
    if nozzles > 1:
        b.tube([(xs[0], r * 0.9, 0.12), (0.0, r * 1.25, 0.1), (xs[-1], r * 0.9, 0.12)], 0.02, C("steel"), segments=5)
    # One "Exhaust" socket per nozzle mouth (the cone ends 0.65 behind its 0.2 start): the game's boost jets, damage
    # smoke and fire come from here. Scale = nozzle size against the standard engine's (radius 0.13).
    sockets = [("Exhaust", i, (round(x, 4), 0.0, -0.45), round(radius / 0.13, 3)) for i, x in enumerate(xs)]
    return Part(name, "module", b, slot="Engine", module_ids=ids, sockets=sockets)


# -- ground props (not chopper modules: no slot type, no module ids) --------------------------------------------------
# The Capture the Nuke pad turret is three parts so the game can turn them: the base (origin on the ground), the head
# (origin = yaw pivot, on top of the base ring: TURRET_YAW_HEIGHT) and the guns (origin = pitch pivot, the trunnions:
# TURRET_PITCH_HEIGHT above the yaw pivot; barrels along +z). Muzzle height above the ground = the two added
# (TurretAuthoring's muzzle offset, 2.5 m).
TURRET_YAW_HEIGHT = 1.2
TURRET_PITCH_HEIGHT = 1.3


def turret_base():
    b = Builder()
    g, s, d = C("gunmetal"), C("steel"), C("hull_dark")
    UP = (0.0, 1.0, 0.0)
    # Octagonal armoured plinth with a sloped skirt, a bolt ring and the slew bearing on top.
    b.lathe((0, 0, 0), UP, [(0.0, 1.75), (0.18, 1.75), (0.3, 1.55, d), (0.85, 1.4), (0.85, 1.1, g), (0.95, 1.1),
                            (0.95, 0.95, s), (1.1, 0.95), (1.1, 0.88, g), (TURRET_YAW_HEIGHT, 0.88)], C("hull"),
            segments=8, phase=math.pi / 8, cap_end=g)
    for x, z in _circle(16, 1.0):
        b.cylinder((x, 0.95, z), (x, 0.99, z), 0.035, s, segments=6)
    # Hazard bands on four faces, ammo bins and a cable run to the pad.
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        c, n = math.cos(a), math.sin(a)
        b.box((c * 1.5, 0.45, n * 1.5), (0.9, 0.12, 0.05), C("hazard"), rotation=rot_y(-math.degrees(a) + 90))
    for side in (1, -1):
        b.box((side * 1.2, 0.35, -0.9), (0.5, 0.5, 0.7), d)
        b.box((side * 1.2, 0.62, -0.9), (0.54, 0.05, 0.74), g)
    b.tube([(0, 0.15, -1.7), (0, 0.15, -2.2), (0.2, 0.05, -2.6)], 0.07, C("rubber"), segments=6)
    return Part("Prop_Turret_Base", "module", b, slot="Prop")


def turret_head():
    b = Builder()
    g, s, d = C("gunmetal"), C("steel"), C("hull_dark")
    # Turntable, then an angular armoured housing that carries the gun cradle; sensor mast with a glowing eye.
    b.lathe((0, 0, 0), (0.0, 1.0, 0.0), [(0.0, 0.85), (0.12, 0.85), (0.12, 0.7, s), (0.2, 0.7)], g, segments=16,
            cap_end=d)
    b.box((0, 0.65, -0.15), (1.5, 0.9, 1.7), C("hull"))
    b.box((0, 1.15, -0.25), (1.2, 0.12, 1.3), d)
    for side in (1, -1):
        b.box((side * 0.62, TURRET_PITCH_HEIGHT, 0.2), (0.2, 0.75, 0.9), d)  # cradle cheeks
        b.box((side * 0.78, 0.6, -0.2), (0.08, 0.7, 1.4), g)                   # side armour
        b.box((side * 0.83, 0.85, -0.2), (0.01, 0.08, 1.2), C("hazard"))
    b.box((0, 0.5, -1.05), (1.1, 0.6, 0.3), g)                                 # rear counterweight
    b.cylinder((0.5, 1.2, -0.7), (0.5, 1.9, -0.7), 0.05, s, segments=6)         # sensor mast
    b.box((0.5, 1.95, -0.7), (0.22, 0.14, 0.18), d)
    b.cylinder((0.5, 1.95, -0.6), (0.5, 1.95, -0.58), 0.045, g, segments=8, cap_end=C("neon_pink"))
    return Part("Prop_Turret_Head", "module", b, slot="Prop")


def turret_guns():
    b = Builder()
    g, s = C("gunmetal"), C("steel")
    # Trunnion axle, a breech block, twin barrels with cooling jackets and muzzle brakes; barrels along +z.
    b.cylinder((-0.55, 0, 0), (0.55, 0, 0), 0.11, s, segments=10)
    b.box((0, 0, -0.05), (0.8, 0.5, 0.9), C("hull_dark"))
    b.box((0, 0.27, -0.05), (0.6, 0.05, 0.7), g)
    for x in (-0.2, 0.2):
        _turned(b, x, 0, [(0.4, 0.11, g), (0.75, 0.11), (0.75, 0.085, s), (1.1, 0.085), (1.1, 0.1, g), (1.3, 0.1),
                          (1.3, 0.06, s), (2.1, 0.055), (2.1, 0.085, g), (2.35, 0.085), (2.37, 0.07), (2.37, 0.035),
                          (2.3, 0.035)], s, segments=10, cap_end=C("rubber"))
        for z in (1.45, 1.75):
            _turned(b, x, 0, [(z, 0.07), (z + 0.04, 0.07)], g, segments=10)
    b.box((0, -0.3, 0.1), (0.3, 0.15, 0.5), C("hull_dark"))  # feed housing under the guns
    return Part("Prop_Turret_Guns", "module", b, slot="Prop")


# The mobile AA truck: a heavy eight-wheel armoured hull that carries the pad turret's head and guns (owner, 15 Dec 2026:
# "heavier"). Origin on the ground in the middle of the wheel base, nose +z. The head stands on the rear deck
# (GroundVehicleAssets in Unity uses the same numbers).
AA_YAW_HEIGHT = 2.36
AA_YAW_Z = -1.0
AA_WHEELS_Z = (2.65, 1.05, -1.2, -2.8)
AA_WHEEL_RADIUS = 0.74
AA_WHEEL_X = 1.25


def aa_hull():
    b = Builder()
    h, l, d = C("hull"), C("hull_light"), C("hull_dark")
    g, s, r = C("gunmetal"), C("steel"), C("rubber")
    R = AA_WHEEL_RADIUS
    # The tub: a deep mine-proof belly, then the upper hull: tall slab sides, a blunt wedge nose, a cut-off tail.
    b.fin([(-3.6, 1.25), (-3.2, 0.72), (3.0, 0.72), (3.75, 1.3), (3.75, 1.5), (-3.6, 1.5)], 0, 1.9, d)
    b.fin([(-3.85, 1.3), (3.85, 1.3), (4.0, 1.62), (3.1, 2.1), (-3.6, 2.1), (-3.95, 1.8)], 0, 2.9, h)
    # A second armour layer on the nose, bolted on.
    b.fin([(3.2, 2.02), (4.03, 1.6), (4.12, 1.66), (3.26, 2.13)], 0, 2.3, l)
    for x in (-1.0, -0.35, 0.35, 1.0):
        for z, y in ((3.42, 2.06), (3.95, 1.76)):
            b.cylinder((x, y - 0.03, z - 0.02), (x, y + 0.025, z + 0.012), 0.04, s, segments=6)
    # The cab: full width, thick pillars, narrow window slits under an armoured brow.
    b.fin([(1.0, 2.05), (3.0, 2.05), (2.5, 2.88), (1.2, 2.88)], 0, 2.5, h)
    b.fin([(1.1, 2.86), (2.66, 2.86), (2.6, 3.02), (1.2, 3.02)], 0, 2.2, d)
    b.box((0, 2.56, 2.72), (2.0, 0.17, 0.06), C("glass"), rotation=rot_x(-31))
    for x in (-0.36, 0.36):
        b.box((x, 2.56, 2.74), (0.1, 0.26, 0.08), g, rotation=rot_x(-31))     # window bars
    for side in (1, -1):
        b.box((side * 1.255, 2.58, 1.85), (0.03, 0.15, 0.55), C("glass"))
        b.box((side * 1.28, 2.3, 1.75), (0.1, 0.28, 1.2), l)                  # door armour
    b.lathe((0.6, 0, 1.75), (0.0, 1.0, 0.0), [(3.0, 0.34), (3.1, 0.34), (3.14, 0.26)], g, segments=12, cap_end=d)  # hatch
    b.box((-0.6, 3.1, 2.25), (0.5, 0.16, 0.14), g)                            # light bar
    b.box((-0.6, 3.1, 2.325), (0.42, 0.08, 0.02), C("sodium"))
    b.cylinder((-0.95, 3.0, 1.35), (-0.95, 4.3, 1.1), 0.018, g, segments=5)    # whip aerial
    # The gun ring: a thick armoured collar on the rear deck.
    b.lathe((0, 0, AA_YAW_Z), (0.0, 1.0, 0.0), [(2.05, 1.38), (2.2, 1.34), (2.26, 1.18, g), (2.26, 1.02),
                                                (AA_YAW_HEIGHT, 0.96, s)], d, segments=12, cap_end=g)
    for x, z in _circle(12, 1.1):
        b.cylinder((x, 2.25, z + AA_YAW_Z), (x, 2.295, z + AA_YAW_Z), 0.035, s, segments=6)
    for side in (1, -1):
        # Thick side armour in separate blocks that hang over the wheels.
        for k, (z0, z1) in enumerate(((1.9, 3.45), (0.15, 1.8), (-1.9, 0.05), (-3.6, -2.0))):
            b.block((side * 1.56, 1.66, (z0 + z1) / 2), (0.26, 0.72, z1 - z0), h if k % 2 else l, taper=0.75, taper_depth=0.97)
            for z in (z0 + 0.18, z1 - 0.18):
                b.cylinder((side * 1.66, 1.5, z), (side * 1.715, 1.5, z), 0.045, s, segments=6)
        b.box((side * 1.705, 1.62, 2.7), (0.02, 0.2, 0.8), C("hazard_faded"))
        # The axles. The wheels (aa_wheel) and team lights (aa_lights) are their own parts.
        for z in AA_WHEELS_Z:
            b.cylinder((side * 0.6, 0.85, z), (side * 0.98, R, z), 0.1, s, segments=6)
        # Ammunition lockers on the tail, smoke tubes by the cab, lamps.
        b.box((side * 1.0, 2.28, -3.05), (0.78, 0.4, 0.95), d)
        b.box((side * 1.0, 2.5, -3.05), (0.84, 0.06, 1.0), g)
        b.box((side * 1.0, 2.3, -2.565), (0.4, 0.12, 0.02), C("hazard"))
        for k in range(3):
            b.cylinder((side * 1.32, 2.2, 0.75 - k * 0.2), (side * 1.52, 2.46, 0.82 - k * 0.2), 0.07, g, segments=8, cap_end=r)
        b.box((side * 1.1, 1.5, 3.93), (0.4, 0.13, 0.1), C("sodium"))
        b.box((side * 1.1, 1.6, -3.93), (0.36, 0.1, 0.08), C("warning"))
        # The arms of the ram.
        b.box((side * 0.75, 1.12, 3.85), (0.2, 0.34, 0.7), g)
    # The ram: a thick bevelled beam with a hazard band and two upright guards.
    b.fin([(4.1, 0.82), (4.36, 0.96), (4.36, 1.28), (4.1, 1.42)], 0, 2.9, g)
    b.box((0, 1.12, 4.368), (1.5, 0.14, 0.02), C("hazard"))
    for x in (-0.55, 0.55):
        b.fin([(4.1, 1.35), (4.26, 1.35), (4.2, 1.86), (4.04, 1.86)], x, 0.13, g)
    # Engine louvres between the lockers, and two exhaust stacks behind the cab.
    for k in range(4):
        b.box((0, 2.13, -2.65 - k * 0.22), (0.95, 0.07, 0.1), g)
    for side in (1, -1):
        b.cylinder((side * 0.85, 2.05, 0.72), (side * 0.85, 3.15, 0.72), 0.1, g, segments=8)
        b.cylinder((side * 0.85, 3.15, 0.72), (side * 0.85, 3.4, 0.6), 0.1, s, segments=8, cap_end=C("soot"))
    return Part("Prop_AA_Hull", "module", b, slot="Prop")


def aa_wheel():
    """One wheel: origin in its middle, axle along x, outer face +x. Tread blocks and an open six-spoke rim, so you can see
    it turn."""
    b = Builder()
    g, s, r = C("gunmetal"), C("steel"), C("rubber")
    R = AA_WHEEL_RADIUS
    b.cylinder((-0.27, 0, 0), (0.27, 0, 0), R - 0.05, r, segments=24)
    for k in range(18):
        for x, half in ((-0.135, 0.0), (0.135, 0.5)):
            angle = (k + half) * 2 * math.pi / 18
            b.box((x, math.cos(angle) * (R - 0.04), math.sin(angle) * (R - 0.04)), (0.23, 0.08, 0.15), r,
                  rotation=rot_x(math.degrees(angle)))
    b.cylinder((0.25, 0, 0), (0.285, 0, 0), 0.46, g, segments=18)
    for k in range(6):
        angle = k * math.pi / 3
        b.box((0.3, math.cos(angle) * 0.28, math.sin(angle) * 0.28), (0.05, 0.3, 0.09), s, rotation=rot_x(math.degrees(angle)))
    b.cylinder((0.28, 0, 0), (0.37, 0, 0), 0.17, s, segments=10)
    return Part("Prop_AA_Wheel", "module", b, slot="Prop")


def aa_lights():
    """The truck's team lights, one part: the game gives it its own material and colours it for friend or enemy. Long bars on
    the deck and the cab roof (choppers see it from above), strips on the flanks and the tail."""
    b = Builder()
    n = C("neon_green")
    for side in (1, -1):
        b.box((side * 1.47, 2.08, -0.9), (0.06, 0.07, 4.6), n)
        b.box((side * 1.0, 2.535, -3.05), (0.16, 0.03, 0.84), n)
        b.box((side * 0.92, 3.03, 1.9), (0.1, 0.03, 1.2), n)
        b.box((side * 1.705, 1.62, -2.8), (0.025, 0.12, 1.1), n)
        b.box((side * 0.5, 1.66, -3.93), (0.6, 0.07, 0.06), n)
    return Part("Prop_AA_Lights", "module", b, slot="Prop")


def nuke():
    """Capture the Nuke warhead: a fat finned bomb on a carry cradle. Origin = the hook eye on top (a chopper's rope
    clips on here); the body hangs below, nose +z. About 3.6 m long."""
    b = Builder()
    g, s = C("gunmetal"), C("steel")
    y = -0.75
    # Body: blunt nose, warhead section with hazard bands, tail cone; turned along +z.
    _turned(b, 0, y, [(-1.9, 0.08), (-1.75, 0.3), (-1.4, 0.5, C("hull_dark")), (-0.9, 0.55), (-0.9, 0.57, C("hazard")),
                      (-0.75, 0.57), (-0.75, 0.55, C("warhead")), (0.9, 0.55), (0.9, 0.57, C("hazard")), (1.05, 0.57),
                      (1.05, 0.55, C("warhead")), (1.4, 0.5), (1.65, 0.36), (1.75, 0.2), (1.78, 0.0)], C("warhead"),
            segments=16)
    _fins(b, 0, y, -1.85, 0.6, 0.42, 0.2, 0.32, 0.03, C("hull_dark"))
    # Carry cradle: two straps round the body, a spreader bar and the hook eye.
    for z in (-0.6, 0.6):
        _turned(b, 0, y, [(z - 0.05, 0.585), (z + 0.05, 0.585)], g, segments=16)
        b.cylinder((0, y + 0.58, z), (0, -0.12, z * 0.4), 0.035, s, segments=6)
    b.box((0, -0.12, 0), (0.12, 0.1, 0.7), g)
    _turned(b, 0, -0.06, [(-0.05, 0.1), (0.05, 0.1)], s, segments=10)
    # Arming panel with a glowing status light (reads from far away).
    b.box((0.4, y + 0.3, 0.2), (0.06, 0.3, 0.45), C("hull_dark"))
    b.cylinder((0.43, y + 0.3, 0.2), (0.47, y + 0.3, 0.2), 0.07, g, segments=8, cap_end=C("neon_pink"))
    return Part("Prop_Nuke", "module", b, slot="Prop")


def team_base(name, accent):
    """Capture the Nuke team base as a facility (owner, 25 Nov: "the base needs to be much larger so helicopters spawn
    in the base, but not right on the nuke ... a facility with landing bays and other elements"). Origin = the dock at
    the base centre on the ground; +z faces the nuke pad. The dock: a raised round deck with a cradle (the nuke rests on
    it, origin 1.4 m up) and four arm plinths (Prop_DockArm turns on them in Unity). Landing bays in two wings left and
    right (NukeBaseSpawn: 48 m out, 24 m apart, 2 x 3 each); blast walls between dock and wings; control tower,
    hangars, fuel tanks and light masts round the edge. accent: the team glow swatch."""
    b = Builder()
    con, dark, haz, steel, a = C("concrete"), C("hull_dark"), C("hazard"), C("steel"), C(accent)
    spacing, offset, cols, rows = 24.0, 48.0, 2, 3
    # Ground: a dark plinth over the whole site, a concrete apron for each wing and a taxi cross through the dock.
    b.box((0, 0.08, -6.0), (200.0, 0.16, 132.0), dark)
    wing_x = offset + (cols - 1) * spacing / 2
    for side in (-1, 1):
        b.box((side * wing_x, 0.15, 0), (cols * spacing + 14.0, 0.3, rows * spacing + 14.0), con)
        # Team edge lights round each wing apron.
        for dz in (-1, 1):
            b.box((side * wing_x, 0.36, dz * (rows * spacing + 13.0) / 2), (cols * spacing + 12.0, 0.1, 0.25), a)
        for dx in (-1, 1):
            b.box((side * wing_x + dx * (cols * spacing + 13.0) / 2, 0.36, 0), (0.25, 0.1, rows * spacing + 12.0), a)
    b.box((0, 0.14, 0), (2 * offset - 20.0, 0.28, 18.0), con)
    b.box((0, 0.14, 0), (18.0, 0.28, 110.0), con)
    # Chevrons on the taxi lane in front of the dock, pointing at the pad.
    for k in range(4):
        z = 16.0 + k * 3.2
        for side in (-1, 1):
            b.box((side * 1.4, 0.31, z), (3.0, 0.03, 0.55), a, rotation=Matrix.Rotation(math.radians(side * 35), 3, 'Y'))

    # Landing bays: a dark disc, a hazard ring, an H, a team light at four points.
    for side in (-1, 1):
        for c in range(cols):
            for r in range(rows):
                x = side * (offset + c * spacing)
                z = ((rows - 1) * 0.5 - r) * spacing
                b.cylinder((x, 0.3, z), (x, 0.36, z), 8.6, haz, segments=28)
                b.cylinder((x, 0.36, z), (x, 0.4, z), 8.0, dark, segments=28)
                b.box((x - 1.8, 0.42, z), (0.6, 0.03, 4.6), haz)
                b.box((x + 1.8, 0.42, z), (0.6, 0.03, 4.6), haz)
                b.box((x, 0.42, z), (3.0, 0.03, 0.6), haz)
                for dx, dz in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                    b.box((x + dx * 8.9, 0.36, z + dz * 8.9), (0.5, 0.14, 0.5), a)

    # Blast walls between the dock and each wing, with a gap on the taxi cross.
    for side in (-1, 1):
        for dz in (-1, 1):
            b.box((side * 26.0, 2.0, dz * 24.0), (1.6, 4.0, 30.0), con)
            b.box((side * 26.0, 4.1, dz * 24.0), (1.8, 0.25, 30.2), a)

    # The dock: a raised round deck, a hazard ring, team lights, the cradle and four arm plinths.
    b.cylinder((0, 0.0, 0), (0, 0.9, 0), 10.0, dark, segments=40, cap_end=con)
    b.cylinder((0, 0.9, 0), (0, 0.96, 0), 10.05, haz, segments=40)
    b.cylinder((0, 0.96, 0), (0, 1.0, 0), 4.2, a, segments=32)
    b.cylinder((0, 1.0, 0), (0, 1.04, 0), 3.8, dark, segments=32)
    for ang in range(8):
        t = ang * math.pi / 4
        b.box((math.sin(t) * 9.7, 1.0, math.cos(t) * 9.7), (0.5, 0.16, 0.5), a)
    # Cradle: two saddles the nuke body sits in (the nuke lies along z, its body 0.55 m round, centre 0.65 m up).
    for z in (-1.0, 1.0):
        b.box((0, 1.25, z), (1.6, 0.5, 0.35), steel)
        b.box((-0.75, 1.65, z), (0.25, 0.6, 0.35), steel)
        b.box((0.75, 1.65, z), (0.25, 0.6, 0.35), steel)
    b.box((0, 1.1, 0), (0.5, 0.2, 2.6), C("gunmetal"))
    # Arm plinths at the four corners of the cradle (Prop_DockArm stands on each, 1.6 m up).
    for x in (-4.5, 4.5):
        for z in (-4.5, 4.5):
            b.cylinder((x, 0.9, z), (x, 1.6, z), 0.9, C("gunmetal"), segments=16, cap_end=dark)
            b.cylinder((x, 1.0, z), (x, 1.1, z), 0.95, a, segments=16)
    # Drone racks behind the dock: two charging pads where the drones rest.
    for x in (-6.0, 6.0):
        b.box((x, 1.2, -8.2), (2.2, 0.6, 1.4), dark)
        b.box((x, 1.52, -8.2), (1.8, 0.05, 1.0), a)

    # Control tower behind the dock: shaft, glass cab, a team band, mast and beacon.
    tz = -52.0
    b.box((0, 9.0, tz), (8.0, 18.0, 8.0), con)
    b.box((0, 18.2, tz), (10.0, 0.4, 10.0), dark)
    b.box((0, 20.0, tz), (9.4, 3.2, 9.4), C("glass"))
    b.box((0, 21.8, tz), (10.2, 0.5, 10.2), dark)
    b.box((0, 17.2, tz), (8.1, 0.6, 8.1), a)
    b.cylinder((0, 21.9, tz), (0, 29.0, tz), 0.18, steel, segments=6, cap_end=C("warning"))
    # Hangars behind each wing: long sheds with a dark door facing the bays and a team strip.
    for side in (-1, 1):
        hx, hz = side * wing_x, -(rows * spacing) / 2 - 18.0
        b.box((hx, 7.0, hz), (44.0, 14.0, 18.0), C("hull"))
        b.box((hx, 14.6, hz), (45.0, 1.2, 19.0), dark)
        b.box((hx, 5.5, hz + 9.05), (28.0, 11.0, 0.2), dark)
        b.box((hx, 11.1, hz + 9.05), (28.0, 0.4, 0.3), a)
    # Fuel tanks at the outer front corners with hazard bands.
    for side in (-1, 1):
        for i, z in enumerate((18.0, 32.0)):
            fx = side * (offset + spacing + 22.0)
            b.cylinder((fx, 0.0, z), (fx, 8.0, z), 4.0, C("hull_light"), segments=20, cap_end=C("hull_light"))
            b.cylinder((fx, 4.0, z), (fx, 4.9, z), 4.05, haz, segments=20)
    # Light masts round the site, sodium lamps facing in.
    for x in (-96.0, -30.0, 30.0, 96.0):
        for z in (46.0, -46.0):
            b.cylinder((x, 0.0, z), (x, 16.0, z), 0.28, steel, segments=8)
            b.box((x, 16.2, z), (1.6, 0.6, 1.6), dark)
            b.box((x, 15.85, z), (1.3, 0.1, 1.3), C("sodium"))
    return Part(name, "module", b, slot="Prop")


def dock_arm_base():
    """Dock robot arm, part 1 (Unity turns it about y): a turntable on the plinth and the shoulder. Origin = plinth
    top; the shoulder pivot is 1.1 m up."""
    b = Builder()
    g, d, h = C("gunmetal"), C("hull_dark"), C("hazard")
    b.cylinder((0, 0, 0), (0, 0.35, 0), 0.75, d, segments=16, cap_end=g)
    b.cylinder((0, 0.35, 0), (0, 0.45, 0), 0.7, h, segments=16)
    b.box((0, 0.8, 0), (0.7, 0.8, 0.6), g)
    b.cylinder((-0.45, 1.1, 0), (0.45, 1.1, 0), 0.32, d, segments=12)
    return Part("Prop_DockArm_Base", "module", b, slot="Prop")


def dock_arm_upper():
    """Dock robot arm, part 2: the upper arm along +z, 2.4 m. Origin = the shoulder pivot (Unity tilts it about x);
    the elbow pivot at z = 2.4."""
    b = Builder()
    g, d, h = C("gunmetal"), C("hull_dark"), C("hazard")
    b.box((0, 0, 1.2), (0.45, 0.45, 2.3), C("hull_light"))
    b.box((0, 0.24, 1.2), (0.3, 0.05, 1.6), h)
    b.cylinder((0, 0.1, 0.2), (0, 0.1, 2.2), 0.08, d, segments=6)
    b.cylinder((-0.35, 0, 2.4), (0.35, 0, 2.4), 0.26, d, segments=12)
    return Part("Prop_DockArm_Upper", "module", b, slot="Prop")


def dock_arm_fore():
    """Dock robot arm, part 3: the forearm along +z, 2 m, with a tool head and a glowing tip (the welding light).
    Origin = the elbow pivot."""
    b = Builder()
    g, d = C("gunmetal"), C("hull_dark")
    b.box((0, 0, 1.0), (0.34, 0.34, 1.9), C("hull_light"))
    b.cylinder((0, 0, 1.95), (0, 0, 2.25), 0.2, g, segments=10)
    b.cylinder((0, 0, 2.25), (0, 0, 2.45), 0.1, d, segments=8, cap_end=C("neon_cyan"))
    for side in (-1, 1):
        b.box((side * 0.14, 0, 2.5), (0.05, 0.08, 0.25), g)
    return Part("Prop_DockArm_Fore", "module", b, slot="Prop")


def dock_drone():
    """Dock work drone: a small quad with a tool and a team-free status light. Origin = its centre."""
    b = Builder()
    g, d, h = C("gunmetal"), C("hull_dark"), C("hazard")
    b.box((0, 0, 0), (0.5, 0.18, 0.5), C("hull_light"))
    b.box((0, 0.1, 0), (0.3, 0.05, 0.3), d)
    for dx, dz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        b.box((dx * 0.32, 0.02, dz * 0.32), (0.32, 0.05, 0.06), d, rotation=Matrix.Rotation(math.radians(45 * dx * dz), 3, 'Y'))
        b.cylinder((dx * 0.45, 0.02, dz * 0.45), (dx * 0.45, 0.08, dz * 0.45), 0.2, h, segments=12)
    b.cylinder((0, -0.09, 0), (0, -0.3, 0), 0.04, g, segments=6, cap_end=C("neon_cyan"))
    return Part("Prop_DockDrone", "module", b, slot="Prop")


def all_modules():
    return [
        minigun(), autocannon(), pulse_laser(),
        rocket_pod(), missile_rack("Rack_HomingMissiles", [112], 2, 2.0, 0.09),
        missile_rack("Rack_GroundSeeker", [115], 1, 2.3, 0.13, kind="ground"),
        missile_rack("Rack_ClusterMissile", [116], 1, 2.1, 0.16, kind="cluster"),
        swarm_pod(), bomb_rack(),
        dispenser("Utility_AirMines", [114], "warhead", rows=1, cols=3),
        flak_turret(),
        dispenser("Utility_Flares", [131], "hazard"),
        dispenser("Utility_Smoke", [132], "hull_light", rows=2, cols=3),
        repair_drone(),
        emitter("Utility_EMP", [134], "neon_cyan", kind="coil"),
        emitter("Utility_Shield", [135], "neon_pink", kind="dish"),
        winch(),
        rotor("Rotor_Standard", [151], blades=4, length=5.2, chord=0.36, tip="hazard"),
        rotor("Rotor_Agile", [152], blades=5, length=4.6, chord=0.3, tip="neon_green"),
        rotor("Rotor_HeavyLift", [153], blades=3, length=7.2, chord=0.62, tip="hazard"),
        engine("Engine_Standard", [161], 2, "exhaust", 0.13),
        engine("Engine_Boost", [162], 2, "neon_pink", 0.15),
        engine("Engine_Turbine", [163], 1, "exhaust", 0.22),
        turret_base(), turret_head(), turret_guns(), aa_hull(), aa_wheel(), aa_lights(), nuke(),
        team_base("Prop_Base_Team1", "neon_cyan"), team_base("Prop_Base_Team2", "warning"),
        dock_arm_base(), dock_arm_upper(), dock_arm_fore(), dock_drone(),
    ]
