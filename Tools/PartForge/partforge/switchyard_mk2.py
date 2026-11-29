"""Switchyard Mk II. Denser silhouettes, armoured rotor mounts and class-specific fittings.

Kept as a separate body family so the original Switchyard concept and kit remain unchanged.
"""
import math

from . import parts, skin, sleek, styles
from .geo import Builder, chamfer_ring

C = parts.C
# z, half width, floor, roof. The full cab surrounds a standard PartForge interior.
STATIONS = {
    "turnstile_mk2": [(3.07, 0.493, -.39, -.16), (2.72, 0.730, -.58, .11), (2.18, 0.818, -.71, .37),
                  (1.41, 0.871, -.81, .85), (.32, 0.862, -.80, .91), (-.69, 0.722, -.59, .65),
                  (-1.44, 0.475, -.36, .33), (-1.89, 0.317, -.23, .23)],
    "thirdrail_mk2": [(4.50, 0.220, -.35, -.12), (4.02, 0.390, -.51, .03), (3.03, 0.575, -.67, .26),
                  (2.35, 0.660, -.79, .49), (1.38, 0.750, -.89, .92), (.01, 0.826, -.78, .93),
                  (-1.69, 0.760, -.57, .67), (-3.34, 0.342, -.25, .42), (-4.24, 0.218, -.15, .30)],
    "lockgate_mk2": [(3.28, 0.801, -.46, .13), (3.00, 1.047, -.72, .53), (2.40, 1.179, -.84, .86),
                 (1.48, 1.285, -.98, 1.05), (.11, 1.311, -1.0, 1.13), (-1.55, 1.170, -.83, 1.01),
                 (-2.35, 0.730, -.53, .65), (-2.71, 0.414, -.32, .46)],
    "nightfreight_mk2": [(4.38, 0.745, -.39, .25), (4.03, 0.975, -.62, .90), (3.25, 1.113, -.67, 1.40),
                     (2.11, 1.113, -.60, 1.45), (1.18, 0.948, -.18, 1.16), (.1, 0.846, .12, 1.03),
                     (-2.9, 1.010, -.02, 1.08), (-3.75, 0.955, -.04, .94), (-4.31, 0.750, .02, .67)],
}
# Centre height, centre z, radius of the transverse tail duct in Unity model space.
TAILS = {"turnstile_mk2": (.62, -2.94, .76), "thirdrail_mk2": (.69, -5.05, .90),
         "lockgate_mk2": (.76, -4.04, 1.13), "nightfreight_mk2": (1.00, -5.52, 1.28)}
# The larger classes get a broader casing. Eight facets keep every body in the same family.
TAIL_FACETS = {"turnstile_mk2": 8, "thirdrail_mk2": 10, "lockgate_mk2": 10,
               "nightfreight_mk2": 12}
# Width at the pylon, shoulder height, shoulder length, pylon z.
SHOULDERS = {"turnstile_mk2": (1.32, .25, 2.36, .42), "thirdrail_mk2": (1.48, .31, 3.54, -.37),
             "lockgate_mk2": (1.98, .46, 3.38, .32), "nightfreight_mk2": (2.05, .55, 2.95, .83)}
EYES = {"turnstile_mk2": ((0, .23, .91), "scout"), "thirdrail_mk2": ((0, .18, 1.08), "military"),
        "lockgate_mk2": ((0, .19, .96), "military"), "nightfreight_mk2": ((0, .57, 2.58), "cabin")}
BODIES = tuple(STATIONS)


def _shell(b, body):
    tail_y, tail_z, radius = TAILS[body]
    stations = STATIONS[body] + [(tail_z + radius * .79, .21, tail_y - radius * .47, tail_y + radius * .22)]
    tracks = [skin.Track(*[(row[0], row[i]) for row in stations]) for i in (1, 2, 3)]

    def section(z):
        w, floor, roof = (track(z) for track in tracks)
        mast_z = .80 if body == "nightfreight_mk2" else -.21
        blend = max(0.0, 1.0 - abs(z - mast_z) / (1.10 if body == "nightfreight_mk2" else .92))
        blend = blend * blend * (3.0 - 2.0 * blend)
        roof += blend * (.20 if body in ("lockgate_mk2", "nightfreight_mk2") else .15)
        mid = floor + (roof - floor) * .59
        outline = skin.chined(roof, w * .68, mid, w, floor, w * .77, .032, .026, .041)
        return skin.Section(skin.poly(outline), centre=(0, (roof + floor) * .5))
    front, rear = stations[0][0], stations[-1][0]
    shell = skin.Skin(C("hull")).build(section, front, rear, half_count=18, step=.09,
                                        tolerance=.009, max_gap=.62)
    eye = EYES[body][0]
    # The panes follow the pilot's sightline inside a shallow armoured opening.
    back = eye[2] - .41
    sill, brow = eye[1] - .05, eye[1] + (.34 if body == "nightfreight_mk2" else .24)
    visor = [(front + .10, sill - .12), (back + .15, sill), (back, brow - .04),
             (back + .19, brow), (front + .10, brow)]
    shell.paint("side", skin.offset(visor, .036), C("carbon"))
    shell.paint("side", visor, C("glass"))
    # A diagonal mullion breaks the long glazing into a roof pane and a lower lookout pane.
    shell.band("side", [(back + .24, sill + .01), (back - .03, brow - .055)],
               .022, C("carbon"), facing=.28, depth=(eye[2] + .24, front + .1), ends=False)
    shell.band("front", [(0, sill - .09), (0, brow + .03)], .068, C("carbon"), facing=.22,
               depth=(eye[2] + .35, front + .1), ends=False)
    shell.band("side", [(eye[2] + .57, sill - .04), (eye[2] + .31, brow + .035)], .044, C("hull_dark"))
    lower = [(z, lo + (hi - lo) * .28) for z, w, lo, hi in stations]
    shell.paint("side", lower + [(rear, -3), (front, -3)], C("hull_dark"))
    # Two removable roof lids meet at a raised insulated busbar. Leave the glass and door code clear.
    deck = {"turnstile_mk2": (-.85, .48), "thirdrail_mk2": (-2.65, .40),
            "lockgate_mk2": (-1.63, .58), "nightfreight_mk2": (-3.36, 1.76)}[body]
    aft, fore = deck
    spine = [(0.07, aft), (.28, aft + .22), (.36, fore - .22), (.19, fore), (.07, fore)]
    shell.paint("top", spine, C("hull_dark"), facing=.67)
    shell.groove("side", [(back + .12, sill - .10), (back - .04, sill - .21),
                          (back - .04, sill - .41), (back + .30, sill - .47)],
                 width=.018, swatch=C("gunmetal"), facing=.50)
    shell.into(b)
    b.snapshot_surface()
    crown = {"turnstile_mk2": 1.68, "thirdrail_mk2": 2.38, "lockgate_mk2": 2.46, "nightfreight_mk2": 3.42}[body]
    for side in (-1, 1):
        bounds = STATIONS[body][2][1]
        for dz, span in ((0, .45), (-.34, .36)):
            # A forward-canted brow blade sits on two raised mounting ribs.
            x = side * bounds * .36
            b.lay((x, 6, crown + dz), (0, -1, 0), (.086, bounds * .65, span),
                  C("hull_dark"), embed=.026)
            b.lay((x, 6, crown + dz + .04), (0, -1, 0), (.066, bounds * .69, span),
                  C("hull"), lift=.041)
        # Two-piece roof heat exchanger sitting on the access lid.
        for i in range(5):
            z = aft + .26 + i * (fore - aft - .54) / 5
            b.lay((side * .22, 6, z), (0, -1, 0), (.055, .20, .071), C("gunmetal"))
        # Cab marker assembly mounted into the front bulkhead.
        x = side * stations[0][1] * .57
        y = (stations[0][2] + stations[0][3]) * .5
        b.lay((x, y, front + 2), (0, 0, -1), (.046, .15, .15), C("carbon"), forward=(0, 1, 0))
        b.lay((x, y, front + 2), (0, 0, -1), (.046, .105, .05), C("sodium"), forward=(0, 1, 0), lift=.029)


def _tail_duct(b, body):
    """A faceted armour casing around a round, open transverse fan throat."""
    y, z, radius = TAILS[body]
    facets = TAIL_FACETS[body]

    def point(angle, radial, axial, armour=0):
        # The outer ring rakes back at the top. The fan and inner bore stay concentric.
        pitch = math.tau / facets
        facet = math.cos(pitch / 2) / math.cos(angle % pitch - pitch / 2)
        radial *= 1 + armour * (facet - 1)
        height = radial * radius * math.cos(angle)
        return (axial, y + height, z + .88 * radial * radius * math.sin(angle) - .23 * armour * height)

    profile = [(.64, -.16, 0), (.69, -.24, 0), (.87, -.33, 1), (.99, -.25, 1), (1.06, -.15, 1),
               (1.06, .15, 1), (.99, .25, 1), (.87, .33, 1), (.69, .24, 0), (.64, .16, 0)]
    bands = ("gunmetal", "carbon", "hull_dark", "hull", "hull_dark", "hull", "hull_dark", "carbon", "gunmetal", "carbon")
    count = 48
    rows = [b._verts([point(math.tau * i / count, radial, axial, armour) for i in range(count)])
            for radial, axial, armour in profile]
    for j, row in enumerate(rows):
        other = rows[(j + 1) % len(rows)]
        for i, first in enumerate(row):
            nxt = (i + 1) % count
            finish = bands[j]
            if j in (3, 5) and 34 <= i <= 37:
                finish = "primer"
            b._face([first, row[nxt], other[nxt], other[i]], C(finish))

    for side in (-1, 1):
        for angle in (-2.55, -1.64, -.82, .60):
            pos = point(angle, .92, side * .267, 1)
            b.lathe(pos, (side, 0, 0), [(0, .042), (.020, .042), (.027, .03)], C("bare"), segments=6)
        # Marker inserts at the upper trailing corner are recessed visually by a graphite housing.
        x, light_y, light_z = point(-.34, .91, side * .277, 1)
        b.block((x, light_y, light_z), (.10, .10, .24), C("carbon"), taper=.68)
        b.box((x + side * .054, light_y, light_z), (.017, .025, .099), C("sodium"))

    # Fixed fan mesh across the open bore. The game-fit Rotor socket is exclusively on the roof.
    for i in range(3):
        angle = math.tau * i / 3 + .25
        b.cylinder(point(angle, .13, -.11), point(angle + .14, .705, -.12),
                   .049, C("carbon"), segments=6, end_radius=.066)
    for i in range(8):
        angle = math.tau * i / 8
        blade = [point(angle + a, r, h) for r, a, h in
                 ((.11, -.40, .055), (.36, -.11, .032), (.61, .06, -.048),
                  (.615, .20, -.036), (.43, .28, .039), (.13, .38, .070))]
        b.raw_loft([blade, [(x - .041, py, pz) for x, py, pz in blade]], C("gunmetal"), cap_front=C("steel"))
    b.lathe((-.235, y, z), (1, 0, 0), [(0, .078), (.039, .167), (.101, .213), (.369, .213),
                                         (.431, .167), (.47, .078)], C("steel"), segments=16)


def _intake(b, body, side, reach=None, y=None, length=None, z=None, size=1.0):
    """A hollow, swept inlet with a deep throat and replaceable vanes on the shoulder."""
    default_reach, default_y, default_length, default_z = SHOULDERS[body]
    reach = default_reach if reach is None else reach
    y = default_y if y is None else y
    length = default_length if length is None else length
    z = default_z if z is None else z
    w = reach * .49
    h = {"turnstile_mk2": .35, "thirdrail_mk2": .39, "lockgate_mk2": .52, "nightfreight_mk2": .48}[body] * size
    x = side * reach * .70
    lip = z + length * .33
    cy = y + (.68 if body == "lockgate_mk2" else .47)
    # Return the skin into the opening. The back wall sits behind the vanes.
    rows = []
    for dz, width, height, lift in ((-.58 * length, .58, .40, -.31), (-.23 * length, 1.10, 1.26, -.03),
                                    (.00, 1, 1, 0), (.018, .82, .75, .005), (-.20, .79, .70, -.01)):
        ring = chamfer_ring(lip + dz, w * width, h * height, .31, x=x, y=cy + lift, top_scale=.87)
        rows.append(b._verts([(px, py, pz + .27 * (py - cy)) for px, py, pz in ring]))
    for a, c, finish in zip(rows, rows[1:], ("hull_dark", "hull", "bare", "gunmetal")):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            b._face([a[i], a[j], c[j], c[i]], C(finish))
    b._face(rows[-1], C("carbon"))
    b._face(list(reversed(rows[0])), C("hull_dark"))
    for level in (-.17, .08):
        b.block((x, cy + h * level, lip - .08), (w * .81, .028, .12), C("gunmetal"))
    # Inspection loops on the top surface give the casting a readable scale.
    for dz in (-.34, -.56):
        station = lip + dz
        base = b.hull_y(x, station, everything=True)
        if base is not None:
            b.tube([(x - .09, base - .05, station), (x - .09, base + .065, station),
                    (x + .09, base + .065, station), (x + .09, base - .05, station)], .021, C("bare"), segments=6)


def _shoulder_armour(b, body):
    """Low sponsons with armour overlays and flush pylon rails."""
    reach, y, length, z = SHOULDERS[body]
    front = STATIONS[body][0][0]
    tall = 1.10 if body == "lockgate_mk2" else .82
    lifter = body == "nightfreight_mk2"
    pod_reach = reach * (1.02 if lifter else 1.0)
    pod_y = y
    pod_length = length * (1.12 if lifter else 1.0)
    pod_z = z - (.58 if lifter else 0.0)
    pod_tall = .94 if lifter else tall
    for side in (-1, 1):
        # The inboard edges overlap the shell. The rail and outboard chamber stay clear of the doors.
        profile = (((.28, .40, .42, -.12, .61, .74), (.10, .62, .88, .02, .72, .70),
                    (-.18, .78, 1.16, .08, .73, .82), (-.49, .76, 1.14, .05, .71, .82),
                    (-.76, .64, .91, -.08, .66, .76), (-.92, .38, .56, -.16, .61, .76))
                   if lifter else
                   ((.72, .36, .35, -.16, .58, .76), (.48, .58, .82, .01, .69, .71),
                    (.13, .70, 1.07, .065, .69, .82), (-.28, .68, 1.04, .01, .68, .82),
                    (-.48, .60, .81, -.10, .64, .76), (-.65, .36, .50, -.17, .60, .76)))
        sections = [chamfer_ring(pod_z + pod_length * along, pod_reach * width, height * pod_tall, chamfer=.22,
                                 y=pod_y + rise + height * (pod_tall - 1) / 2,
                                 x=side * pod_reach * centre, top_scale=top)
                    for along, width, height, rise, centre, top in profile]
        b.raw_loft(sections, C("hull"), cap_front=C("gunmetal"), cap_back=C("carbon"),
                   swatches=[C("hull_dark"), C("hull"), C("hull"), C("hull"), C("hull_dark")])

        # A sloping face plate keys into the front of the sponson.
        plate_profile = (((.21, .42, .52, -.06, .70), (.09, .61, .91, .03, .73),
                          (-.07, .70, .98, .12, .76), (-.18, .68, .96, .10, .75))
                         if lifter else
                         ((.61, .41, .47, -.07, .68), (.47, .58, .89, .02, .71),
                          (.30, .66, .93, .12, .74), (.18, .65, .91, .103, .73)))
        plate = [chamfer_ring(pod_z + pod_length * along, pod_reach * width, height * pod_tall, chamfer=.18,
                              y=pod_y + rise + height * (pod_tall - 1) / 2,
                              x=side * pod_reach * centre, top_scale=.80)
                 for along, width, height, rise, centre in plate_profile]
        b.raw_loft(plate, C("hull_dark"), cap_front=C("gunmetal"),
                   cap_back=C("carbon"))
        for station, depth in ((.48, .14), (.31, .17)):
            outer = [chamfer_ring(pod_z + pod_length * (station + dz), pod_reach * width, height * pod_tall, .25,
                                  x=side * pod_reach * centre,
                                  y=pod_y + rise + height * (pod_tall - 1) / 2, top_scale=.78)
                     for dz, width, height, centre, rise in
                     ((depth * .58, .50, .68, .72, .03), (.00, .60, .92, .75, .085),
                      (-depth * .52, .62, .96, .76, .11))]
            b.raw_loft(outer, C("hull"), cap_back=C("gunmetal"))
        _intake(b, body, side, pod_reach, pod_y, pod_length, pod_z, 1.18 if lifter else 1.0)
        # Overlapping service shutters and a hard stop keep the undercut visible above the rail.
        for t in (-.35, -.25, -.15, -.05):
            b.lay((side * pod_reach * 2, pod_y - .06, pod_z + pod_length * t), (-side, 0, 0),
                  (.063, .235, .087), C("gunmetal"), embed=.017, everything=True)
        if lifter:
            root = [chamfer_ring(pod_z + dz, width, height, .14, y=level,
                                 x=side * pod_reach * .46, top_scale=.72)
                    for dz, width, height, level in
                    ((-.26, .38, .18, 1.00), (-.52, .52, .27, .96),
                     (-1.42, .46, .24, .94), (-2.34, .28, .15, .88))]
            b.raw_loft(root, C("hull_dark"), cap_front=C("gunmetal"), cap_back=C("carbon"))
            # The enlarged outboard pods terminate in deep exhaust bells, so they read as lift engines.
            exhaust = (side * pod_reach * .72, pod_y + .04, pod_z - pod_length * .91)
            b.lathe(exhaust, (0, 0, -1),
                    [(0, .21, C("carbon")), (.07, .25, C("steel")), (.12, .28, C("gunmetal")),
                     (.24, .31, C("hull_dark")), (.28, .27, C("steel")), (.34, .23, C("carbon"))],
                    C("gunmetal"), segments=12, cap_end=C("soot"))
            for dz in (-.55, -.72):
                b.lathe((side * pod_reach * .72, pod_y + .04, pod_z + pod_length * dz), (0, 0, -1),
                        [(0, .32), (.045, .35, C("bare")), (.065, .31)], C("gunmetal"), segments=12)
        rail_x = side * pod_reach * .93
        mount_y = pod_y - .78
        b.block((rail_x * .977, pod_y - .57, pod_z), (.43, .34, pod_length * .60), C("hull_dark"), taper=.92)
        b.block((rail_x, mount_y + .065, pod_z), (.32, .13, pod_length * .52), C("steel"), taper=.87)
        for end in (-1, 1):
            b.block((rail_x, mount_y + .09, pod_z + pod_length * .235 * end),
                    (.34, .15, .17), C("hull_dark"))
        # Split chin armour leaves the visor and the original marker lights in their frame.
        chin_y = (.10 if body == "nightfreight_mk2" else -.30)
        jaw_x = STATIONS[body][1][1] * .64
        jaw = [chamfer_ring(front - along, jaw_x * width, height, chamfer=.18, y=chin_y + rise,
                            x=jaw_x * side, top_scale=.76)
               for along, width, height, rise in ((.10, .63, .21, -.05), (.29, .99, .40, -.05), (.80, 1.0, .39, 0))]
        b.raw_loft(jaw, C("hull_dark"), cap_front=C("gunmetal"))
        if body == "thirdrail_mk2":
            # Thin swept winglets mark the faster chassis and continue the tapered shoulder line.
            b.fin([(z - .98, y + .25), (z - 2.17, y + .49), (z - 2.03, y + .02), (z - 1.11, y + .03)],
                  side * reach * .69, .12, C("hull_dark"), cant=side * .46)
    # A pair of heavy bus ducts run from the rear of the sponsons to the service deck.
    for side in (-1, 1):
        heel = (side * pod_reach * .61, pod_y - .14, pod_z - pod_length * .57)
        shoulder = (side * pod_reach * .56, pod_y - .16, pod_z - pod_length * .74)
        inner = (side * pod_reach * .29, pod_y - .06, pod_z - pod_length * .82)
        b.tube([heel, shoulder, inner], .067, C("gunmetal"), segments=7)
        b.cylinder(heel, shoulder, .088, C("carbon"), segments=8, end_radius=.078)
    if body == "lockgate_mk2":
        # A compact faceplate and recessed cooling slots give the assault hull a heavier jaw.
        b.raw_loft([chamfer_ring(front + dz, width, height, .20, y=level, top_scale=.84)
                    for dz, width, height, level in
                    ((.14, .61, .37, -.36), (.02, .86, .52, -.34), (-.33, .99, .52, -.34), (-.59, 1.07, .42, -.35))],
                   C("gunmetal"), cap_front=C("hull_dark"))
        for slot_y in (-.42, -.33, -.24):
            b.block((0, slot_y, front + .146), (.44, .039, .039), C("carbon"))
    return [(side * pod_reach * .93, pod_y - .78, pod_z) for side in (1, -1)]


def _rotor_mast(b, body):
    y, _, radius = TAILS[body]
    # Keep even the largest compatible rotor clear of the tail tip and fitted engine.
    height = y + radius * 1.06 + .15
    z = .80 if body == "nightfreight_mk2" else -.21
    deck = b.hull_y(0, z)
    # The raised roof is the saddle. This collar is the replaceable bearing and begins inside the hull skin.
    shaft_start = deck - .28
    shaft_length = height - shaft_start
    b.lathe((0, shaft_start, z), (0, 1, 0),
            [(0, .38, C("hull_dark")), (.10, .42, C("steel")), (.17, .34, C("gunmetal")),
             (.24, .30, C("carbon")), (.30, .27, C("gunmetal")),
             (shaft_length - .40, .25, C("gunmetal")), (shaft_length - .31, .29, C("gunmetal")),
             (shaft_length - .24, .26, C("carbon")), (shaft_length - .16, .23, C("steel")),
             (shaft_length - .11, .18, C("carbon"))],
            C("gunmetal"), segments=14)
    for angle in (0, math.pi * .5, math.pi, math.pi * 1.5):
        lug_x = math.cos(angle) * .235
        lug_z = z + math.sin(angle) * .235
        b.cylinder((lug_x, deck + .015, lug_z), (lug_x, deck + .060, lug_z),
                   .052, C("bare"), segments=8)
    for side in (-1, 1):
        for dz in (-.54, .54):
            anchor, _normal = b.hit((0, deck - .20, z + dz), (side, 0, 0), everything=True, distance=2.5)
            foot_x = abs(anchor.x) - .03 if anchor is not None else .62
            foot_y = anchor.y if anchor is not None else deck - .08
            b.tube([(side * foot_x, foot_y, z + dz), (side * .45, deck + .24, z + dz * .62),
                    (side * .30, height - .34, z)], .060, C("steel"), segments=7)
    scale = {"turnstile_mk2": .68, "thirdrail_mk2": .78, "lockgate_mk2": .86, "nightfreight_mk2": 1.0}[body]
    return ((0, height, z), scale)


def _lifter_rear_pack(b):
    """A broad cargo spine and tail transition give the lifter a heavier rear silhouette."""
    b.raw_loft([chamfer_ring(z, width, height, .16, y=level, top_scale=top)
                for z, width, height, level, top in
                ((-2.20, .44, .32, .72, .72), (-2.50, .62, .58, .56, .70),
                 (-3.28, .70, .70, .48, .72), (-3.64, .55, .54, .52, .76))],
               C("hull_dark"), cap_front=C("gunmetal"), cap_back=C("carbon"),
               swatches=[C("hull_dark"), C("hull"), C("hull_dark")])
    for side in (-1, 1):
        # Deep rear hips connect the freight cassette to the broad tail casing.
        b.block((side * .87, .30, -3.27), (.34, .82, 1.18), C("hull_dark"), taper=.86)
        b.block((side * .90, .34, -2.83), (.18, .46, .72), C("hull"), taper=.78)
        for z in (-2.66, -3.02, -3.37):
            b.box((side * 1.035, .31, z), (.045, .36, .10), C("bare"))
    b.box((0, .29, -3.84), (1.42, .58, .22), C("gunmetal"))
    for side in (-1, 1):
        b.box((side * .51, .29, -3.96), (.20, .34, .08), C("hazard_faded"))


def _pod(b):
    # A removable freight cassette with its own skin, corner locks, and recessed vertical ribs.
    sections = [chamfer_ring(z, w, h, .24, y=-.53) for z, w, h in
                [(1.37, 1.55, 1.22), (1.20, 1.90, 1.50), (-3.22, 1.98, 1.54),
                 (-3.68, 1.84, 1.38), (-3.88, 1.52, 1.16)]]
    b.raw_loft(sections, C("hull"), cap_front=C("carbon"), cap_back=C("gunmetal"))
    for side in (-1, 1):
        for z in (-3.55, -3.06, -2.27, -1.96, -.44, -.14, .45, 1.04):
            b.block((side * .973, -.54, z), (.046, 1.01, .075), C("bare"), taper=.82)
        for z in (-3.55, 1.00):
            b.box((side * .95, -.04, z), (.15, .31, .24), C("hazard_faded"))
        for y in (-1.11, .02):
            b.block((side * .953, y, -1.14), (.17, .13, 4.82), C("hull_dark"), taper=.81)
    for z in (-2.84, .86):
        b.box((0, .17, z), (1.62, .23, .34), C("gunmetal"))
        for side in (-1, 1):
            b.block((side * .88, .16, z), (.25, .38, .44), C("hull_dark"), taper=.68)
            b.cylinder((side * .99, -.02, z), (side * .78, .45, z + .10), .066, C("bare"), segments=8)


def chassis(spec, style):
    body = spec["body"]
    look = styles.with_maker(style, "switchyard")
    parts.use_style(look)
    try:
        b, legs = Builder(), []
        _shell(b, body)
        if body == "nightfreight_mk2":
            _pod(b)
            _lifter_rear_pack(b)
        _tail_duct(b, body)
        pylon_points = _shoulder_armour(b, body)
        if spec["slots"].count("Pylon") == 1 and spec.get("pylon_side") == "left":
            pylon_points.reverse()
        rotors = [_rotor_mast(b, body)]
        # Mountings reference the actual hull skin. The cassette carries the lifter's central winch.
        front = STATIONS[body][0][0]

        def belly(x, z):
            return (x, b.hull_y(x, z, top=False, default=-.61), z)

        gear_z = {"turnstile_mk2": (1.28, -.55), "thirdrail_mk2": (2.14, -1.68), "lockgate_mk2": (1.56, -1.38),
                  "nightfreight_mk2": (2.87, -3.03)}[body]
        ground = {"nightfreight_mk2": -1.98, "lockgate_mk2": -1.79}.get(body, -1.66)
        wheel_radius = {"turnstile_mk2": .215, "thirdrail_mk2": .235, "lockgate_mk2": .285, "nightfreight_mk2": .30}[body]
        for z in gear_z:
            for sign in (-1, 1):
                x = sign * (.57 if body == "turnstile_mk2" else .72)
                hinge = belly(x, z)
                axle = (x + sign * .37, ground + wheel_radius, z - .24)
                with parts._Leg(b, legs, hinge, lift=.63):
                    parts._strut(b, hinge, axle, .085)
                    hx, hy, hz = hinge
                    knee = tuple(a * .28 + c * .72 for a, c in zip(hinge, axle))
                    b.cylinder(hinge, knee, .151, C("hull_dark"), segments=6, end_radius=.101)
                    b.cylinder((hx - .159, hy - .02, hz), (hx + .159, hy - .02, hz), .119, C("gunmetal"), segments=8)
                    ax, ay, az = axle
                    if body == "nightfreight_mk2":
                        b.cylinder((ax - .21, ay, az), (ax + .21, ay, az), .071, C("gunmetal"), segments=8)
                        for offset in (-.134, .134):
                            parts._wheel(b, (ax + offset, ay, az), wheel_radius, .19)
                    else:
                        parts._wheel(b, axle, wheel_radius, .20)
        eng_z = -.96 if body == "turnstile_mk2" else -1.72
        engine = (0, b.hull_y(0, eng_z), eng_z)
        positions = dict(Nose=[belly(0, front - .69)], Pylon=pylon_points,
                         Turret=[belly(0, .77)], Utility=[belly(s * .52, -.72) for s in (1, -1)],
                         Winch=[(0, -1.25, -.54)], Engine=[engine], Rotor=[r[0] for r in rotors], Armour=[(0, 0, 0)])
        sockets = parts._seat_sockets(b, sleek._make_sockets(spec, positions, rotors))
        part = parts.Part(f"Chassis_{spec['name']}", "chassis", b, sockets=sockets, seed=spec["seed"], ground=ground,
                          gear_faces=[i for leg in legs for i in leg.faces], gear_legs=legs)
        part.detail, part.form, part.planned_lines = {}, look["form"], True
        return part
    finally:
        parts.use_style(style)


def fleet_markings(atlas, names, body, seed):
    """Fleet codes on the armour and pressed vents on the shoulder service panels."""
    import numpy as np
    from .surface import _text_mask

    p, n, swatch = atlas["position"], atlas["normal"], atlas["swatch"]
    x, y, z = p.T
    paint = np.isin(swatch, [names.index(k) for k in ("hull", "hull_light", "hull_dark", "primer")])
    side = paint & (abs(n[:, 0]) > .74)
    reach, shoulder_y, length, shoulder_z = SHOULDERS[body]
    outer = side & (abs(x) > reach * .92)
    # A bolted access panel follows the broad plane in front of the transmission shutters.
    roof = (n[:, 1] > .72) & (swatch == names.index("hull"))
    across, along = abs(x) - reach * .71, z - shoulder_z + .24 * length
    half_w, half_l = reach * .119, length * .157
    contour = np.maximum.reduce([abs(across) - half_w, abs(along) - half_l,
                                 (abs(across) + abs(along) - half_w - half_l + .064) * .707])
    panel = roof & (abs(contour) < .012)
    swatch[panel] = names.index("gunmetal")
    atlas["cavity"][panel] = np.minimum(atlas["cavity"][panel], .68)
    bolts = roof & (np.hypot(abs(across) - half_w * .71, abs(along) - half_l * .81) < .023)
    swatch[bolts] = names.index("bare")
    test_strip = roof & (abs(across + half_w * .65) < .018) & (abs(along + half_l * .47) < .055)
    swatch[test_strip] = names.index("hazard_faded")
    # Project onto the visible plate in model coordinates, independently of the UV islands.
    site, height = shoulder_z - length * .19, .131
    vertical = reach * .77 - abs(x)
    label_faces = (n[:, 1] > .78) & (abs(x) > reach * .60) & (swatch == names.index("hull"))
    ink = "hull_light"
    if body == "nightfreight_mk2":
        site, height = -1.20, .35
        vertical = y + .60
        label_faces = side & (abs(x) < .95) & (abs(x) > .85) & (swatch == names.index("hull"))
        ink = "hull_light"
    along = (z - site) * np.sign(x)
    number = "S-" + str(seed % 100).zfill(2)
    text = _text_mask(along + 1.62 * height, vertical, number, height)
    swatch[label_faces & text] = names.index(ink)
    rail = label_faces & (abs(z - site) < 1.94 * height) & (abs(vertical + .045) < .014)
    swatch[rail] = names.index(ink)
    v = y - shoulder_y - .33
    u = z - shoulder_z + length * .21 - .30 * v
    grille = outer & (abs(v) < .07) & (abs(u) < .38) & (abs(u) + abs(v) < .42)
    swatch[grille] = names.index("carbon")
    swatch[grille & (np.mod(u + .35 * v, .102) < .028)] = names.index("gunmetal")
    lamp = outer & (abs(u + .18) < .063) & (abs(v - .126) < .016) & (x < 0)
    swatch[lamp] = names.index("neon_green")
