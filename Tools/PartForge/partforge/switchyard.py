"""Switchyard Flight Works. Armoured city aircraft with ducted tails and modular roof rotors."""
import math

from . import parts, skin, sleek, styles
from .geo import Builder, chamfer_ring

C = parts.C
# z, half width, floor, roof. The full cab surrounds a standard PartForge interior.
STATIONS = {
    "turnstile": [(3.07, 0.493, -.39, -.16), (2.72, 0.730, -.58, .11), (2.18, 0.818, -.71, .37),
                  (1.41, 0.871, -.81, .85), (.32, 0.862, -.80, .91), (-.69, 0.722, -.59, .65),
                  (-1.44, 0.475, -.36, .33), (-1.89, 0.317, -.23, .23)],
    "thirdrail": [(4.50, 0.249, -.35, -.12), (4.02, 0.439, -.51, .03), (3.03, 0.636, -.67, .26),
                  (2.35, 0.731, -.79, .49), (1.38, 0.826, -.89, .92), (.01, 0.920, -.78, .93),
                  (-1.69, 0.851, -.57, .67), (-3.34, 0.378, -.25, .42), (-4.24, 0.241, -.15, .30)],
    "lockgate": [(3.28, 0.801, -.46, .13), (3.00, 1.047, -.72, .53), (2.40, 1.179, -.84, .86),
                 (1.48, 1.285, -.98, 1.05), (.11, 1.311, -1.0, 1.13), (-1.55, 1.170, -.83, 1.01),
                 (-2.35, 0.730, -.53, .65), (-2.71, 0.414, -.32, .46)],
    "nightfreight": [(4.38, 0.745, -.39, .25), (4.03, 0.975, -.62, .90), (3.25, 1.113, -.67, 1.40),
                     (2.11, 1.113, -.60, 1.45), (1.18, 0.948, -.18, 1.16), (.1, 0.846, .12, 1.03),
                     (-2.9, 0.856, .12, .98), (-3.75, 0.819, .02, .81), (-4.31, 0.598, .08, .59)],
}
# Centre height, centre z, radius of the transverse tail duct in Unity model space.
TAILS = {"turnstile": (.53, -3.10, .83), "thirdrail": (.66, -5.38, .97),
         "lockgate": (.72, -4.20, 1.08), "nightfreight": (.90, -5.73, 1.18)}
# Width at the pylon, shoulder height, shoulder length, pylon z.
SHOULDERS = {"turnstile": (1.29, .27, 2.34, .44), "thirdrail": (1.59, .35, 3.62, -.39),
             "lockgate": (1.85, .49, 3.24, .36), "nightfreight": (1.76, .59, 2.66, .90)}
EYES = {"turnstile": ((0, .21, .87), "scout"), "thirdrail": ((0, .15, 1.05), "military"),
        "lockgate": ((0, .16, .92), "military"), "nightfreight": ((0, .54, 2.55), "cabin")}
BODIES = tuple(STATIONS)


def fleet_kit(body):
    """The Switchyard module (Mk I, Mk II or Mk III) that builds this body, or None. Use its tables and its
    fleet_markings: the Mk I tables alone left the Mk II and Mk III without fleet markings (found 2 Dec 2026)."""
    import sys
    from . import switchyard_mk2, switchyard_mk3
    for kit in (sys.modules[__name__], switchyard_mk2, switchyard_mk3):
        if body in kit.BODIES:
            return kit
    return None


def _shell(b, body):
    tail_y, tail_z, radius = TAILS[body]
    stations = STATIONS[body] + [(tail_z + radius * .79, .21, tail_y - radius * .47, tail_y + radius * .22)]
    tracks = [skin.Track(*[(row[0], row[i]) for row in stations]) for i in (1, 2, 3)]

    def section(z):
        w, floor, roof = (track(z) for track in tracks)
        mid = floor + (roof - floor) * .59
        outline = skin.chined(roof, w * .68, mid, w, floor, w * .77, .032, .026, .041)
        return skin.Section(skin.poly(outline), centre=(0, (roof + floor) * .5))
    front, rear = stations[0][0], stations[-1][0]
    shell = skin.Skin(C("hull")).build(section, front, rear, half_count=18, step=.09,
                                        tolerance=.009, max_gap=.62)
    eye = EYES[body][0]
    # The panes follow the pilot's sightline inside a shallow armoured opening.
    back = eye[2] - .41
    sill, brow = eye[1] - .05, eye[1] + (.34 if body == "nightfreight" else .24)
    visor = [(front + .10, sill - .12), (back + .15, sill), (back, brow - .04),
             (back + .19, brow), (front + .10, brow)]
    shell.paint("side", skin.offset(visor, .036), C("carbon"))
    shell.paint("side", visor, C("glass"))
    shell.band("front", [(0, sill - .09), (0, brow + .03)], .068, C("carbon"), facing=.22,
               depth=(eye[2] + .35, front + .1), ends=False)
    shell.band("side", [(eye[2] + .57, sill - .04), (eye[2] + .31, brow + .035)], .044, C("hull_dark"))
    lower = [(z, lo + (hi - lo) * .28) for z, w, lo, hi in stations]
    shell.paint("side", lower + [(rear, -3), (front, -3)], C("hull_dark"))
    # Two removable roof lids meet at a raised insulated busbar. Leave the glass and door code clear.
    deck = {"turnstile": (-.85, .48), "thirdrail": (-2.65, .40),
            "lockgate": (-1.63, .58), "nightfreight": (-3.36, 1.76)}[body]
    aft, fore = deck
    spine = [(0.07, aft), (.28, aft + .22), (.36, fore - .22), (.19, fore), (.07, fore)]
    shell.paint("top", spine, C("hull_dark"), facing=.67)
    shell.groove("side", [(back + .12, sill - .10), (back - .04, sill - .21),
                          (back - .04, sill - .41), (back + .30, sill - .47)],
                 width=.018, swatch=C("gunmetal"), facing=.50)
    shell.into(b)
    b.snapshot_surface()
    crown = {"turnstile": 1.68, "thirdrail": 2.38, "lockgate": 2.46, "nightfreight": 3.42}[body]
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
    """An octagonal armour casing around a round, open transverse fan throat."""
    y, z, radius = TAILS[body]

    def point(angle, radial, axial, armour=0):
        # The outer octagon rakes back at the top. The fan and inner bore stay concentric.
        pitch = math.tau / 8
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


def _intake(b, body, side):
    """A hollow, swept inlet with a deep throat and replaceable vanes on the shoulder."""
    reach, y, length, z = SHOULDERS[body]
    w = reach * .49
    h = {"turnstile": .35, "thirdrail": .39, "lockgate": .52, "nightfreight": .48}[body]
    x = side * reach * .70
    lip = z + length * .33
    cy = y + (.68 if body == "lockgate" else .47)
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
    tall = 1.10 if body == "lockgate" else .82
    for side in (-1, 1):
        # The inboard edges overlap the shell. The rail and outboard chamber stay clear of the doors.
        sections = [chamfer_ring(z + length * along, reach * width, height * tall, chamfer=.22,
                                 y=y + rise + height * (tall - 1) / 2, x=side * reach * centre, top_scale=top)
                    for along, width, height, rise, centre, top in
                    ((.72, .36, .35, -.16, .58, .76), (.48, .58, .82, .01, .69, .71),
                     (.13, .70, 1.07, .065, .69, .82), (-.28, .68, 1.04, .01, .68, .82),
                     (-.48, .60, .81, -.10, .64, .76), (-.65, .36, .50, -.17, .60, .76))]
        b.raw_loft(sections, C("hull"), cap_front=C("gunmetal"), cap_back=C("carbon"),
                   swatches=[C("hull_dark"), C("hull"), C("hull"), C("hull"), C("hull_dark")])

        # A sloping face plate keys into the front of the sponson.
        plate = [chamfer_ring(z + length * along, reach * width, height * tall, chamfer=.18,
                              y=y + rise + height * (tall - 1) / 2, x=side * reach * centre, top_scale=.80)
                 for along, width, height, rise, centre in
                 ((.61, .41, .47, -.07, .68), (.47, .58, .89, .02, .71),
                  (.30, .66, .93, .12, .74), (.18, .65, .91, .103, .73))]
        b.raw_loft(plate, C("hull_dark"), cap_front=C("gunmetal"),
                   cap_back=C("carbon"))
        for station, depth in ((.48, .14), (.31, .17)):
            outer = [chamfer_ring(z + length * (station + dz), reach * width, height * tall, .25,
                                  x=side * reach * centre, y=y + rise + height * (tall - 1) / 2, top_scale=.78)
                     for dz, width, height, centre, rise in
                     ((depth * .58, .50, .68, .72, .03), (.00, .60, .92, .75, .085),
                      (-depth * .52, .62, .96, .76, .11))]
            b.raw_loft(outer, C("hull"), cap_back=C("gunmetal"))
        _intake(b, body, side)
        # Overlapping service shutters and a hard stop keep the undercut visible above the rail.
        for t in (-.35, -.25, -.15, -.05):
            b.lay((side * reach * 2, y - .06, z + length * t), (-side, 0, 0),
                  (.063, .235, .087), C("gunmetal"), embed=.017, everything=True)
        rail_x = side * reach * .93
        mount_y = y - .78
        b.block((rail_x * .977, y - .57, z), (.43, .34, length * .60), C("hull_dark"), taper=.92)
        b.block((rail_x, mount_y + .065, z), (.32, .13, length * .52), C("steel"), taper=.87)
        for end in (-1, 1):
            b.block((rail_x, mount_y + .09, z + length * .235 * end), (.34, .15, .17), C("hull_dark"))
        # Split chin armour leaves the visor and the original marker lights in their frame.
        chin_y = (.10 if body == "nightfreight" else -.30)
        jaw_x = STATIONS[body][1][1] * .64
        jaw = [chamfer_ring(front - along, jaw_x * width, height, chamfer=.18, y=chin_y + rise,
                            x=jaw_x * side, top_scale=.76)
               for along, width, height, rise in ((.10, .63, .21, -.05), (.29, .99, .40, -.05), (.80, 1.0, .39, 0))]
        b.raw_loft(jaw, C("hull_dark"), cap_front=C("gunmetal"))
        if body == "thirdrail":
            # Thin swept winglets mark the faster chassis and continue the tapered shoulder line.
            b.fin([(z - .98, y + .25), (z - 2.17, y + .49), (z - 2.03, y + .02), (z - 1.11, y + .03)],
                  side * reach * .69, .12, C("hull_dark"), cant=side * .46)
    # A pair of heavy bus ducts run from the rear of the sponsons to the service deck.
    for side in (-1, 1):
        heel = (side * reach * .61, y - .14, z - length * .57)
        shoulder = (side * reach * .56, y - .16, z - length * .74)
        inner = (side * reach * .29, y - .06, z - length * .82)
        b.tube([heel, shoulder, inner], .067, C("gunmetal"), segments=7)
        b.cylinder(heel, shoulder, .088, C("carbon"), segments=8, end_radius=.078)
    if body == "lockgate":
        # A compact faceplate and recessed cooling slots give the assault hull a heavier jaw.
        b.raw_loft([chamfer_ring(front + dz, width, height, .20, y=level, top_scale=.84)
                    for dz, width, height, level in
                    ((.14, .61, .37, -.36), (.02, .86, .52, -.34), (-.33, .99, .52, -.34), (-.59, 1.07, .42, -.35))],
                   C("gunmetal"), cap_front=C("hull_dark"))
        for slot_y in (-.42, -.33, -.24):
            b.block((0, slot_y, front + .146), (.44, .039, .039), C("carbon"))
    return [(side * reach * .93, y - .78, z) for side in (1, -1)]


def _rotor_mast(b, body):
    y, _, radius = TAILS[body]
    # Keep even the largest compatible rotor clear of the tail tip and fitted engine.
    height = y + radius * 1.06 + .15
    z = .80 if body == "nightfreight" else -.21
    deck = b.hull_y(0, z)
    b.raw_loft([chamfer_ring(z + dz, width, thickness, chamfer=.21, y=deck + offset, top_scale=.74)
                for dz, width, thickness, offset in
                ((.83, .38, .22, .04), (.40, .85, .41, .14), (-.43, .78, .38, .12), (-.71, .38, .21, .04))],
               C("hull_dark"), cap_front=C("gunmetal"))
    b.lathe((0, deck + .22, z), (0, 1, 0),
            [(0, .29), (.095, .30, C("bare")), (.13, .25),
             (height - deck - .27, .22, C("steel")), (height - deck - .22, .20)],
            C("gunmetal"), segments=14)
    scale = {"turnstile": .68, "thirdrail": .78, "lockgate": .86, "nightfreight": 1.0}[body]
    return ((0, height, z), scale)


def _pod(b):
    # A removable freight cassette with its own skin, corner locks, and recessed vertical ribs.
    sections = [chamfer_ring(z, w, h, .24, y=-.53) for z, w, h in
                [(1.37, 1.55, 1.22), (1.20, 1.84, 1.46), (-3.20, 1.84, 1.46), (-3.47, 1.57, 1.22)]]
    b.raw_loft(sections, C("hull"), cap_front=C("carbon"), cap_back=C("gunmetal"))
    for side in (-1, 1):
        for z in (-2.95, -2.27, -1.96, -.44, -.14, .45, 1.04):
            b.block((side * .914, -.54, z), (.046, .97, .075), C("bare"), taper=.82)
        for z in (-2.97, 1.00):
            b.box((side * .89, -.04, z), (.15, .31, .24), C("hazard_faded"))
        for y in (-1.11, .02):
            b.block((side * .902, y, -1.03), (.17, .13, 4.38), C("hull_dark"), taper=.81)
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
        if body == "nightfreight":
            _pod(b)
        _tail_duct(b, body)
        pylon_points = _shoulder_armour(b, body)
        if spec["slots"].count("Pylon") == 1 and spec.get("pylon_side") == "left":
            pylon_points.reverse()
        rotors = [_rotor_mast(b, body)]
        # Mountings reference the actual hull skin. The cassette carries the lifter's central winch.
        front = STATIONS[body][0][0]

        def belly(x, z):
            return (x, b.hull_y(x, z, top=False, default=-.61), z)

        gear_z = {"turnstile": (1.28, -.55), "thirdrail": (2.14, -1.68), "lockgate": (1.56, -1.38),
                  "nightfreight": (2.87, -3.03)}[body]
        ground = {"nightfreight": -1.98, "lockgate": -1.79}.get(body, -1.66)
        wheel_radius = {"turnstile": .215, "thirdrail": .235, "lockgate": .285, "nightfreight": .30}[body]
        for z in gear_z:
            for sign in (-1, 1):
                x = sign * (.57 if body == "turnstile" else .72)
                hinge = belly(x, z)
                axle = (x + sign * .37, ground + wheel_radius, z - .24)
                with parts._Leg(b, legs, hinge, lift=.63):
                    parts._strut(b, hinge, axle, .085)
                    hx, hy, hz = hinge
                    knee = tuple(a * .28 + c * .72 for a, c in zip(hinge, axle))
                    b.cylinder(hinge, knee, .151, C("hull_dark"), segments=6, end_radius=.101)
                    b.cylinder((hx - .159, hy - .02, hz), (hx + .159, hy - .02, hz), .119, C("gunmetal"), segments=8)
                    ax, ay, az = axle
                    if body == "nightfreight":
                        b.cylinder((ax - .21, ay, az), (ax + .21, ay, az), .071, C("gunmetal"), segments=8)
                        for offset in (-.134, .134):
                            parts._wheel(b, (ax + offset, ay, az), wheel_radius, .19)
                    else:
                        parts._wheel(b, axle, wheel_radius, .20)
        eng_z = -.96 if body == "turnstile" else -1.72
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
    if body == "nightfreight":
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
