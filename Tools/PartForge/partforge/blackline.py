"""Vanta Dynamics Blackline: sealed graphite hulls with open, modular rotor decks."""
import math

import bpy

from . import blackline_gear, parts, skin, sleek, styles
from .geo import Builder, chamfer_ring

C = parts.C

# z, half width, belly, roof. The four silhouettes share a chined monolith language but keep the
# proportions and socket roles of the game's Scout, Gunship, Assault and Lifter classes.
STATIONS = {
    "needle": [
        (3.25, .18, -.02, .18), (2.86, .68, -.28, .44), (2.18, 1.02, -.53, .75),
        (1.28, 1.12, -.62, .92), (.22, 1.08, -.65, .98), (-.95, .92, -.50, .80),
        (-2.10, .60, -.25, .48), (-3.35, .38, -.02, .31), (-5.60, .28, .08, .30),
        (-6.20, .10, .12, .28), (-6.35, .065, .13, .275), (-6.48, .025, .17, .265),
    ],
    "harrow": [
        (4.75, .08, -.08, .06), (4.48, .30, -.24, .16), (4.14, .52, -.35, .28),
        (3.90, .62, -.40, .38), (3.05, 1.00, -.72, .72),
        (1.80, 1.18, -.78, .96), (.20, 1.20, -.70, 1.03), (-1.20, 1.03, -.45, .77),
        (-2.40, .60, -.16, .46), (-3.70, .35, .08, .32), (-5.50, .26, .18, .30),
        (-6.10, .14, .20, .285), (-6.32, .09, .22, .275), (-6.44, .045, .235, .27),
        (-6.50, .020, .245, .265),
    ],
    "citadel": [
        (4.48, .07, -.08, .06), (4.25, .28, -.22, .17), (4.01, .52, -.37, .31),
        (3.76, .72, -.50, .46), (3.23, 1.08, -.72, .69), (2.70, 1.30, -.85, .80),
        (1.40, 1.55, -1.00, 1.15),
        (.10, 1.62, -1.05, 1.20), (-1.30, 1.45, -.86, 1.02), (-2.20, .90, -.48, .63),
        (-3.30, .62, -.24, .46), (-4.15, .42, -.15, .40), (-4.95, .24, -.01, .32),
        (-5.35, .15, .04, .29), (-5.52, .07, .05, .28), (-5.62, .025, .08, .27),
    ],
    "cargo": [
        (4.50, .34, -.04, .50), (4.14, .78, -.34, 1.06), (3.42, 1.07, -.61, 1.43),
        (2.82, 1.21, -.72, 1.56), (1.80, 1.32, -.78, 1.67), (.48, 1.28, -.58, 1.70),
        (-1.02, 1.36, -.65, 1.61), (-2.40, 1.28, -.48, 1.48), (-3.52, 1.04, -.31, 1.26),
        (-4.20, .70, -.12, .98), (-4.55, .34, .05, .72),
    ],
}

TOP_WIDTH = {"needle": .72, "harrow": .68, "citadel": .68, "cargo": .78}
EYES = {
    "needle": ((0, .36, 1.62), "scout"),
    "harrow": ((0, .49, 2.24), "military"),
    "citadel": ((0, .54, 1.88), "military"),
    "cargo": ((0, .63, 2.55), "cabin"),
}
# x, z and socket scale. The y height comes from the hull roof. These are bare top decks for modular
# rotor modules. A contained rotor can supply its own surround later without colliding with fixed chassis rings.
ROTOR_MOUNTS = {
    "needle": [(0, -.12, .90)],
    "harrow": [(-2.55, -.36, .50), (2.55, -.36, .50)],
    "citadel": [(-3.02, -.08, .52), (3.02, -.08, .52)],
    "cargo": [(x, z, .43) for z in (2.18, -2.22) for x in (-2.78, 2.78)],
}
BODIES = tuple(STATIONS)

# Outboard underwing hardpoints. Scout gets its own small shoulder wing. The other bodies use the existing rotor
# crosswings, with the stores carried under reinforced rails between the hull and the rotor bearings.
PYLON_Z = {"needle": .10, "harrow": -0.36, "citadel": -0.08, "cargo": 2.18}

# The tail fin is a smooth vertical lobe in the hull section. Its crown and root use the same fillet as the
# other hull features, and the ellipse tapers the fin from a broad root to a rounded, thin top.
TAIL_FINS = {
    "needle": {
        "front": -3.45, "back": -6.48,
        "top": ((-3.45, .30), (-3.80, .46), (-4.35, .72), (-5.05, 1.02), (-5.75, 1.15),
                (-6.20, 1.08), (-6.48, .265)),
        "half": ((-3.45, .04), (-3.80, .115), (-4.40, .18), (-5.20, .135), (-5.90, .085),
                 (-6.25, .045), (-6.48, .015)),
    },
    "harrow": {
        "front": -2.65, "back": -6.50,
        "top": ((-2.65, .42), (-3.10, .53), (-3.90, .80), (-4.90, 1.10), (-5.75, 1.22),
                (-6.20, 1.14), (-6.50, .265)),
        "half": ((-2.65, .04), (-3.10, .13), (-3.90, .20), (-4.90, .16), (-5.80, .095),
                 (-6.20, .05), (-6.50, .010)),
    },
    "citadel": {
        "front": -2.40, "back": -5.62,
        "top": ((-2.40, .58), (-2.90, .78), (-3.50, 1.00), (-4.20, 1.13), (-4.90, 1.10),
                (-5.35, .92), (-5.62, .27)),
        "half": ((-2.40, .05), (-2.90, .14), (-3.50, .21), (-4.20, .18), (-4.90, .12),
                 (-5.35, .065), (-5.62, .02)),
    },
}
TAIL_FIN_TRACKS = {
    body: {**value, "top": skin.Track(*value["top"]), "half": skin.Track(*value["half"])}
    for body, value in TAIL_FINS.items()
}


def _section(body, tracks, z):
    width, floor, roof = (track(z) for track in tracks)
    mid = floor + (roof - floor) * .52
    shoulder = floor + (roof - floor) * .77
    top = width * TOP_WIDTH[body]
    points = [
        (top, roof), (width * .90, roof - .07), (width * .98, shoulder),
        (width, mid), (width * .82, floor + .13), (width * .60, floor),
        (-width * .60, floor), (-width * .82, floor + .13), (-width, mid),
        (-width * .98, shoulder), (-width * .90, roof - .07), (-top, roof),
    ]
    section = skin.Section(skin.poly(skin.rounded(points, [.08, .07, .06, .05, .06, .05,
                                                           .05, .06, .05, .06, .07, .08], arc=4)),
                           centre=(0, (roof + floor) * .5))
    if body == "cargo" and -3.55 < z < 2.95:
        # A raised cargo crown and softly attached side fairings break the old rectangular tube.
        taper = max(.18, math.sin(math.pi * (z + 3.55) / 6.50))
        section.union(skin.ellipse(0, roof - .015, width * .50, .09 * taper), .075)
        for side in (1, -1):
            section.union(skin.ellipse(side * width * .84, mid + .08, .14 * taper, .30 * taper), .07)
    if body in ("harrow", "citadel", "cargo"):
        # Broad shoulder lobes grow from the same skin as the hull. The wing shells start inside these
        # lobes, so the rotor mount has a continuous saddle instead of an open root seam.
        for mount_x, mount_z, _scale in ROTOR_MOUNTS[body]:
            distance = abs(z - mount_z)
            influence = max(0.0, 1.0 - distance / 1.05)
            influence = influence * influence * (3.0 - 2.0 * influence)
            if mount_x and influence > 0.0:
                side = 1 if mount_x > 0 else -1
                section.union(skin.ellipse(side * width * .76, roof - .10,
                                           .29 * influence, .17 * influence), .10)
    if body in ("harrow", "citadel"):
        leading_start = 3.40 if body == "harrow" else 2.95
        leading = min(1.0, max(0.0, (z - leading_start) / 1.10))
        section.union(skin.ellipse(0, roof - .015, .18 * leading, .055 * leading), .045)
    return section


def _tail_outline(body, tracks, z):
    """A fixed-count outline keeps the fin and hull rows aligned through the root curve."""
    width, floor, roof = (track(z) for track in tracks)
    span = max(roof - floor, .002)
    upper = roof - min(.07, span * .20)
    lower = floor + min(.13, span * .34)
    mid = floor + span * .52
    shoulder = floor + span * .77
    top = width * TOP_WIDTH[body]
    mount = 0.0
    if body == "needle":
        reach = max(0.0, 1.0 - abs(z + .12) / 1.10)
        mount = .14 * reach * reach * (3.0 - 2.0 * reach)
    base = [
        (width * .04, roof + mount), (top, roof + mount * .62), (width * .90, upper + mount * .18),
        (width * .98, shoulder), (width, (shoulder + mid) * .50), (width, mid),
        (width * .82, lower), (width * .60, floor), (width * .28, floor),
    ]
    fin = TAIL_FIN_TRACKS[body]
    height = fin["top"](z) - roof if fin["back"] <= z <= fin["front"] else 0.0
    height = max(height, 0.0)
    half_width = fin["half"](z)
    tip = roof + height
    root_width = min(width * .94, max(width * .86, half_width * 1.55))
    profile = [
        (half_width * .18, tip),
        (half_width * .75, tip - min(.035, height * .08)),
        (half_width * .94, roof + height * .62),
        (half_width, roof + height * .28),
        (root_width, roof + .012),
        (width * .98, shoulder), (width, mid),
        (width * .82, lower), (width * .60, floor),
    ]
    blend = min(1.0, height / .35)
    blend = blend * blend * (3.0 - 2.0 * blend)
    points = [(a[0] + (b[0] - a[0]) * blend, a[1] + (b[1] - a[1]) * blend)
              for a, b in zip(base, profile)]
    outline = points + [(-x, y) for x, y in reversed(points)]
    for _iteration in range(2):
        outline = [point for index in range(len(outline))
                   for point in (
                       (outline[index][0] * .75 + outline[(index + 1) % len(outline)][0] * .25,
                        outline[index][1] * .75 + outline[(index + 1) % len(outline)][1] * .25),
                       (outline[index][0] * .25 + outline[(index + 1) % len(outline)][0] * .75,
                        outline[index][1] * .25 + outline[(index + 1) % len(outline)][1] * .75))]
    return outline


def _hull(b, body):
    stations = STATIONS[body]
    tracks = [skin.Track(*[(row[0], row[i]) for row in stations]) for i in (1, 2, 3)]
    front, rear = stations[0][0], stations[-1][0]
    outline_at = (lambda z: _tail_outline(body, tracks, z)) if body in TAIL_FIN_TRACKS else None
    surface = skin.Skin(C("hull")).build(lambda z: _section(body, tracks, z), front - .03, rear,
                                           half_count=36, step=.025 if outline_at else .04,
                                           tolerance=.002 if outline_at else .006,
                                           max_gap=.20 if outline_at else .52, outline_at=outline_at)
    eye_y, eye_z = EYES[body][0][1], EYES[body][0][2]
    roof, floor = tracks[2], tracks[1]

    # One flush wraparound canopy. Side and top cuts share the same high rear shoulder so the glazing
    # reads as one sealed volume instead of a bubble stuck onto the shell.
    back = eye_z - .72
    front_cut = front - .34
    low = eye_y - .30
    high = roof(back) - .045
    side_glass = [
        (front_cut, low + .18), (front_cut - .28, low + .02), (back + .20, low),
        (back, low + .28), (back + .08, high - .18), (front_cut + .04, high - .05),
    ]
    surface.recess("side", side_glass, C("glass"), .012, wall=.030,
                   rim=C("carbon"), rim_width=.022, facing=.30)
    top_glass = [
        (0.0, front_cut + .03), (tracks[0](front_cut) * .60, front_cut - .42),
        (tracks[0](back) * .58, back + .24), (0.0, back - .02),
    ]
    surface.recess("top", top_glass, C("glass"), .010, wall=.026,
                   rim=C("carbon"), rim_width=.020, facing=.30)
    surface.band("side", [(z, y - .035) for z, y in skin.sample(lambda z: eye_y - .30, front_cut - .1, back, .09)],
                 .045, C("hull_dark"), facing=.25)
    surface.band("side", [(back + .10, low + .31), (back + .18, high - .20)], .052, C("hull_dark"), facing=.25)

    # A dark dorsal keel and a fine illuminated edge tie the canopy to the top rotor decks.
    keel_start = back - .10
    keel_end = min(back - .5, -1.2)
    surface.paint("top", [(0.0, keel_start), (.22, keel_start - .35), (.28, keel_end),
                           (0.0, keel_end - .15)], C("carbon"), facing=.45)
    surface.band("side", [(front_cut - .18, low + .02), (back + .2, low - .015)], .018,
                 C("neon_green"), facing=.55)
    surface.band("side", [(back + .04, low + .04), (back - .16, low + .24), (back - .2, high - .42)],
                 .042, C("hazard"), facing=.28)

    # Doors and equipment bays are planned mesh cuts. They stay quiet between the major forms.
    door_z = eye_z + .05
    door = skin.round_rect(door_z, low + .34, .54, .19, .04)
    surface.groove("side", door, width=.018, swatch=C("gunmetal"), facing=.32)
    bay_z = back - .62
    surface.groove("side", skin.round_rect(bay_z, low + .22, .38, .13, .035), closed=True,
                   width=.017, swatch=C("gunmetal"), facing=.35)
    for z in (back - .15, back - .78):
        surface.groove("side", [(z, low + .08), (z - .03, high - .34)], width=.013,
                       swatch=C("gunmetal"), facing=.22)
    surface.vents("side", (back - .48, low + .42), (.25, .12), 4, C("carbon"), facing=.34)

    if body == "citadel":
        # Broad shield cheeks and layered brow strakes preserve the heavy class without primitive slabs.
        surface.paint("side", [(front_cut - .52, low + .44), (back + .28, low + .35),
                                (back + .22, low - .10), (front_cut - .8, low - .02)], C("hull_dark"), facing=.32)
        surface.band("side", [(front_cut - .55, low + .41), (back + .26, low + .34)], .055, C("hull_light"), facing=.35)
    if body == "cargo":
        surface.paint("side", [(front_cut - .68, floor(back) + .55), (back + .1, floor(back) + .62),
                                (back + .1, floor(back) + .18), (front_cut - .5, floor(back) + .12)],
                      C("hull_dark"), facing=.30)
        # Tapered cargo bays and a wave-shaped ivory shoulder replace a single flat side panel.
        shoulder = [(front_cut - .72, low + .24), (back + .18, low + .34),
                    (back - .38, low + .50), (back - 1.18, low + .46), (back - 1.42, low + .12)]
        surface.paint("side", shoulder + [(back - 1.42, low - .16), (front_cut - .72, low - .10)],
                      C("hull_light"), facing=.34)
        for z in (back + .1, back - .78, back - 1.65):
            surface.groove("side", [(z, low - .24), (z - .04, high - .16)], width=.016,
                           swatch=C("gunmetal"), facing=.25)
            surface.vents("side", (z - .18, low - .05), (.16, .09), 3, C("carbon"), facing=.32)
    if body in ("harrow", "citadel"):
        surface.paint("top", [(0.0, front + .03), (.18, front - .56), (.28, 3.70), (0.0, 3.62)],
                      C("carbon"), facing=.26)
        surface.band("top", [(.045, front - .04), (.12, front - .54), (.12, 3.74)], .032,
                     C("hazard"), facing=.32)
        surface.band("top", [(.075, front - .12), (.17, front - .62), (.17, 3.82)], .016,
                     C("neon_green"), facing=.30)
        surface.groove("side", [(front - .18, -.08), (front - .48, -.24), (4.02, -.20)],
                       width=.018, swatch=C("gunmetal"), facing=.22)

    surface.into(b)
    b.snapshot_surface()

    # Nose marker, amber port light and green starboard light are flush inset strips.
    nose_y = (floor(front_cut) + roof(front_cut)) * .5
    if body in ("harrow", "citadel"):
        b.lay((0, nose_y + .015, front + 2), (0, 0, -1), (.020, .10, .035), C("neon_green"),
              forward=(0, 1, 0), embed=.028)
    else:
        b.lay((0, nose_y, front + 2), (0, 0, -1), (.035, .38, .055), C("neon_green"),
              forward=(0, 1, 0), embed=.025)
        b.lay((-.48 * tracks[0](front_cut), nose_y + .16, front + 2), (0, 0, -1),
              (.028, .15, .035), C("warning"), forward=(0, 1, 0), embed=.025)
        b.lay((.48 * tracks[0](front_cut), nose_y + .16, front + 2), (0, 0, -1),
              (.028, .15, .035), C("neon_green"), forward=(0, 1, 0), embed=.025)
    return tracks, front, rear


def _rotor_bearing(b, x, z, socket_y, root_radius=.55):
    """A low, flared rotor bearing that beds into the wing tip and reaches the socket plane."""
    origin_y = socket_y - .30
    b.lathe((x, origin_y, z), (0, 1, 0),
            [(0, root_radius * 1.24), (.025, root_radius * 1.24), (.065, root_radius * 1.08),
             (.12, root_radius * .84), (.19, root_radius * .54), (.255, .18), (.29, .15)],
            C("hull_dark"), segments=24)


def _side_rotor_bearing(b, x, z, socket_y, rotor_scale):
    """A compact mast collar recessed into the top of the wing."""
    root = max(.34, rotor_scale * .78)
    b.lathe((x, socket_y - .075, z), (0, 1, 0),
            [(0, root * .58), (.012, root * .58), (.025, root * .45),
             (.050, root * .28), (.075, .15)], C("hull_dark"), segments=24,
            cap_end=C("gunmetal"))


def _rotor_crosswing(b, mounts, roof):
    """One continuous left-to-right wing rooted through the hull and tapering into both bearings."""
    z = mounts[0][1]
    socket_y = roof(z) + .33
    width = max(abs(mount[0]) for mount in mounts)
    rotor_scale = max(mount[2] for mount in mounts)
    # The wing itself rises to the socket plane, so the mast collar has no exposed support disk.
    tip_half = .16 + rotor_scale * .04
    tip_chord = .34 + rotor_scale * .36
    tip_reach = .16 + rotor_scale * .30
    hull_half = max(.28, b.hull_x(1, roof(z) - .15, z, default=.72))

    def wing_ring(x, y, centre_z, ry, rz):
        return [(x, y + ry * math.cos(angle), centre_z + rz * math.sin(angle))
                for angle in (2 * math.pi * i / 24 for i in range(24))]

    rings = [
        wing_ring(-width - tip_reach, socket_y - .22, z, tip_half * .36, tip_chord * .54),
        wing_ring(-width - tip_reach * .50, socket_y - .21, z, tip_half * .72, tip_chord * .79),
        wing_ring(-width, socket_y - .18, z, tip_half, tip_chord),
        wing_ring(-width * .88, socket_y - .20, z + .02, tip_half * 1.05, tip_chord * 1.08),
        wing_ring(-width * .80, socket_y - .21, z + .02, .25, .58),
        wing_ring(-hull_half * 1.22, roof(z) - .08, z + .02, .33, .73),
        wing_ring(-hull_half * .56, roof(z) - .11, z, .31, .72),
        wing_ring(0, roof(z) - .13, z, .27, .65),
        wing_ring(hull_half * .56, roof(z) - .11, z, .31, .72),
        wing_ring(hull_half * 1.22, roof(z) - .08, z + .02, .33, .73),
        wing_ring(width * .80, socket_y - .21, z + .02, .25, .58),
        wing_ring(width * .88, socket_y - .20, z + .02, tip_half * 1.05, tip_chord * 1.08),
        wing_ring(width, socket_y - .18, z, tip_half, tip_chord),
        wing_ring(width + tip_reach * .50, socket_y - .21, z, tip_half * .72, tip_chord * .79),
        wing_ring(width + tip_reach, socket_y - .22, z, tip_half * .36, tip_chord * .54),
    ]
    b.raw_loft(rings, C("hull_dark"))


def _center_rotor_mount(b, z, socket_y):
    """A central bearing rising from the Scout's continuous rotor saddle."""
    _rotor_bearing(b, 0, z, socket_y, root_radius=.38)


def _service_pod(b, roof, z, width, length=.78):
    """The Blackline cassette language: tapered forging, recessed fan collar and embedded service lights."""
    y = roof(z) - .025
    sections = [
        chamfer_ring(z + length * .50, width * .62, .075, .50, y=y + .02, top_scale=.70),
        chamfer_ring(z + length * .29, width, .135, .38, y=y + .055, top_scale=.78),
        chamfer_ring(z - length * .28, width * .94, .12, .34, y=y + .055, top_scale=.78),
        chamfer_ring(z - length * .49, width * .58, .07, .50, y=y + .015, top_scale=.68),
    ]
    b.raw_loft(sections, C("hull_dark"), cap_front=C("hull_light"), cap_back=C("carbon"))
    top = y + .125
    b.duct((0, top + .015, z), .235, .172, .032, C("gunmetal"), segments=26,
           inner_swatch=C("carbon"))
    for index in range(5):
        angle = 2 * math.pi * index / 5
        b.cylinder((0, top, z), (.145 * math.cos(angle), top, z + .145 * math.sin(angle)),
                   .012, C("steel"), segments=5)
    b.box((0, top - .006, z + length * .28), (.22, .026, .018), C("neon_green"))
    for side in (-1, 1):
        b.box((side * width * .27, y + .105, z + length * .26), (.07, .026, .022), C("hazard"))


def _service_panel(b, roof, z, width, length=.86, fan_count=3):
    """A wide rear service panel with its fan cells arranged across the hull in one line."""
    y = roof(z) - .035
    body = [
        chamfer_ring(z + length * .52, width * .55, .075, .48, y=y - .01, top_scale=.72),
        chamfer_ring(z + length * .34, width * .88, .16, .30, y=y + .03, top_scale=.90),
        chamfer_ring(z, width, .20, .22, y=y + .05, top_scale=.94),
        chamfer_ring(z - length * .34, width * .90, .16, .30, y=y + .03, top_scale=.90),
        chamfer_ring(z - length * .52, width * .52, .07, .48, y=y - .01, top_scale=.70),
    ]
    b.raw_loft(body, C("hull_dark"), cap_front=C("hull_light"), cap_back=C("carbon"))
    fan_y = y + .165
    spacing = width * (.40 if fan_count >= 3 else .36)
    radius = .21 if fan_count == 2 else min(.238, width / (fan_count * 2.0) * .84)
    for index in range(fan_count):
        x = (index - (fan_count - 1) * .5) * spacing
        b.lathe((x, fan_y - .025, z), (0, 1, 0),
                [(0, radius * 1.20), (.018, radius * 1.20), (.030, radius), (.038, .19)],
                C("gunmetal"), segments=24)
        b.duct((x, fan_y + .010, z), radius, .173, .030, C("carbon"), segments=24,
               inner_swatch=C("gunmetal"))
        for blade in range(5):
            angle = 2 * math.pi * blade / 5
            b.cylinder((x, fan_y, z), (x + .145 * math.cos(angle), fan_y, z + .145 * math.sin(angle)),
                       .012, C("steel"), segments=5)
        b.lathe((x, fan_y - .005, z), (0, 1, 0),
                [(0, .058), (.026, .058), (.026, .035)], C("steel"), segments=12)
        b.box((x, fan_y + .043, z - .20), (.11, .014, .018), C("neon_green"))
        if fan_count != 2:
            for side in (-1, 1):
                b.box((x + side * .205, fan_y - .026, z + .22), (.035, .012, .025), C("hazard"))
    for side in (-1, 1):
        for offset in (-.30, 0, .30):
            b.box((side * width * .47, y + .04, z + offset),
                  (width * .10, .075, .14), C("steel"))
        b.box((side * width * .47, y + .14, z),
              (width * .08, .025, length * .44), C("hull_light"))


def _cargo_deck(b, tracks):
    roof = tracks[2]
    # Three tapered service pods follow the crown. Their fan rings sit in shallow collars, not in floating boxes.
    for z, width in ((.72, .70), (-.32, .78), (-1.36, .74)):
        _service_pod(b, roof, z, width)

    _service_panel(b, roof, -2.90, 1.70, length=1.06, fan_count=3)


def _cargo_side_fairings(b, tracks):
    roof, floor = tracks[2], tracks[1]
    for side in (-1, 1):
        sections = []
        for z, width, height, share in (
                (2.50, .13, .28, .40), (1.95, .22, .52, .38), (.55, .25, .62, .36),
                (-1.10, .24, .58, .37), (-2.35, .20, .48, .42), (-2.76, .12, .26, .46)):
            y = floor(z) + (roof(z) - floor(z)) * share
            x = b.hull_x(side, y, z, default=tracks[0](z) * .78)
            sections.append(chamfer_ring(z, width, height, .50, x=side * (x - .035), y=y, top_scale=.82))
        b.raw_loft(sections, C("hull_dark"), cap_front=C("hull_light"), cap_back=C("carbon"))
        for z in (1.76, .16, -1.48):
            y = floor(z) + (roof(z) - floor(z)) * .36 - .02
            x = b.hull_x(side, y, z, default=tracks[0](z) * .82) + .07
            b.box((side * x, y, z), (.026, .08, .30), C("hazard"))
            b.box((side * (x + .014), y + .08, z - .02), (.014, .025, .15), C("neon_green"))


def _spine_package(b, body, tracks):
    roof = tracks[2]
    if body == "needle":
        _service_pod(b, roof, -.72, .60, length=.72)
    elif body == "harrow":
        _service_panel(b, roof, -1.22, 1.45, length=.74, fan_count=2)
    elif body == "citadel":
        _service_panel(b, roof, -1.25, 1.58, length=.84, fan_count=3)


def _fins(b, body):
    if body == "cargo":
        for side in (-1, 1):
            b.fin([(-3.15, .30), (-4.15, .78), (-4.58, 1.62), (-4.05, 1.50), (-3.52, .28)],
                  side * .55, .13, C("hull_dark"), cant=side * .13)


def _pylon_mounts(b, body, tracks):
    """Add visible underwing hardpoints and return the matching outboard socket points."""
    roof = tracks[2]
    z = PYLON_Z[body]
    if body == "needle":
        # A compact shoulder wing gives the single scout pylon a real structural attachment on the marked right side.
        wing_y = .61
        outer_x = 1.26

        def ring(x, y, vertical_half, chord_half):
            return [(x, y + vertical_half * math.cos(angle), z + chord_half * math.sin(angle))
                    for angle in (2 * math.pi * i / 20 for i in range(20))]

        for side in (-1, 1):
            rings = [
                ring(side * tracks[0](z) * .62, wing_y - .02, .15, .34),
                ring(side * 1.04, wing_y + .01, .11, .30),
                ring(side * outer_x, wing_y + .025, .065, .20),
            ]
            b.raw_loft(rings, C("hull_dark"), swatches=[C("hull_dark"), C("carbon")])
    else:
        wing_span = max(abs(mount[0]) for mount in ROTOR_MOUNTS[body])
        outer_x = wing_span * .68

    positions = []
    # Positive Unity X is the game's right-hand Pylon_0 station; keep that socket-order convention.
    for side in (1, -1):
        x = side * outer_x
        # Seat the rail from the real wing underside. The upper part of the shallow pad disappears into the aerofoil,
        # producing a clean fairing without a mast projecting through the wing.
        underside, _normal = b.hit((x, -50, z), (0, 1, 0), everything=True)
        surface_y = underside.y if underside is not None else roof(z) - .20
        socket_y = surface_y - .045
        b.box((x, surface_y - .020, z), (.20, .090, .40), C("hull_dark"))
        b.box((x, socket_y - .004, z), (.12, .022, .18), C("hazard"))
        b.box((x, socket_y - .016, z + .055), (.05, .010, .045), C("neon_green"))
        positions.append((x, socket_y, z))
    return positions


def _gear(b, body, tracks, legs):
    ground = blackline_gear.GROUND[body]
    layouts = {
        "needle": ((.50, 1.55), (.37, -0.10)),
        "harrow": ((.62, 1.70), (.54, -0.45)),
        "citadel": ((.76, 1.65), (.76, -0.55)),
        "cargo": ((.80, 2.15), (.78, -0.75)),
    }
    for x_abs, z in layouts[body]:
        for side in (-1, 1):
            x = side * x_abs
            hinge_y = b.hull_y(x, z, top=False, default=tracks[1](z))
            hinge = (x, hinge_y + .055, z)
            with parts._Leg(b, legs, hinge, degrees=90.0):
                blackline_gear.build_leg(b, hinge, ground, side, body)
    return ground


def chassis(spec, style):
    body = spec["body"]
    # Per chassis in a mixed kit (kits.py), else the style's (blackline / blackline_skids review kits).
    landing_gear = spec.get("landing_gear", style.get("landing_gear", "wheels"))
    look = styles.with_maker(style, "blackline")
    parts.use_style(look)
    try:
        b, legs = Builder(), []
        tracks, front, rear = _hull(b, body)
        if body == "cargo":
            _cargo_side_fairings(b, tracks)
        roof = tracks[2]
        floor = tracks[1]
        rotors = []
        made_wings = set()
        for x, z, scale in ROTOR_MOUNTS[body]:
            socket_y = roof(z) + .33
            if x:
                if z not in made_wings:
                    pair = [mount for mount in ROTOR_MOUNTS[body] if mount[1] == z]
                    _rotor_crosswing(b, pair, roof)
                    made_wings.add(z)
                _side_rotor_bearing(b, x, z, socket_y, scale)
            else:
                _center_rotor_mount(b, z, socket_y)
            rotors.append(((x, socket_y, z), scale))
        _spine_package(b, body, tracks)
        if body == "cargo":
            _cargo_deck(b, tracks)
        _fins(b, body)
        pylon_points = _pylon_mounts(b, body, tracks)
        if landing_gear == "skids":
            ground = blackline_gear.GROUND[body]
        else:
            ground = _gear(b, body, tracks, legs)

        # The sockets use the game's class slots; extra top decks become repeated Rotor indices.
        def belly(x, z):
            return (x, b.hull_y(x, z, top=False, default=floor(z)), z)
        positions = {
            "Nose": [belly(0, front - .72)],
            "Pylon": pylon_points,
            "Turret": [belly(0, .72)],
            "Utility": [belly(s * tracks[0](-.75) * .60, -.75) for s in (1, -1)],
            "Winch": [belly(0, -1.18)],
            "Rotor": [point for point, _scale in rotors],
            "Engine": [(0, roof(-1.95) + .02, -1.95)],
            "Armour": [(0, 0, 0)],
        }
        sockets = parts._seat_sockets(b, sleek._make_sockets(spec, positions, rotors))
        # Add skids after socket seating so belly utilities raycast onto the hull instead of parking on a skid runner.
        if landing_gear == "skids":
            blackline_gear.build_skids(b, body, ground, tracks)
        b.bm.verts.index_update()
        b.bm.edges.index_update()
        b.bm.faces.index_update()
        low_gear = [face[b.order] for face in b.bm.faces if face.calc_center_median().y < ground + .65]
        part = parts.Part("Chassis_" + spec["name"], "chassis", b, sockets=sockets, seed=spec["seed"],
                          ground=ground, gear_faces=low_gear, gear_legs=legs)
        part.form, part.detail, part.planned_lines = look["form"], {}, True
        return part
    finally:
        parts.use_style(style)



