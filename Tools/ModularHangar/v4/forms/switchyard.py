# Standalone adaptation of the PartForge geometry at 20214f32. Unity-space metres.
import math
from mathutils import Vector, Matrix
from .geo import Builder, FORM, rot_x, rot_y, chamfer_ring
from . import skin
from .materials import C
# z, half width, floor, roof. The full cab surrounds a standard PartForge interior.
STATIONS = {
    "turnstile_mk3": [(3.55, .38, -.34, -.24), (3.28, .60, -.54, -.02), (2.72, .78, -.70, .28),
                  (1.82, .86, -.78, .74), (.35, .84, -.76, .80), (-1.05, .70, -.57, .61),
                  (-2.15, .48, -.36, .34), (-2.75, .30, -.21, .20)],
    "thirdrail_mk3": [(4.95, .22, -.33, -.16), (4.55, .36, -.49, -.04), (3.50, .55, -.63, .20),
                  (2.75, .66, -.72, .42), (1.55, .77, -.80, .82), (.01, .785, -.70, .84),
                  (-2.10, .70, -.50, .60), (-3.90, .34, -.23, .36), (-4.95, .21, -.14, .25)],
    "lockgate_mk3": [(3.75, .76, -.46, .05), (3.45, 1.02, -.69, .49), (2.70, 1.20, -.84, .77),
                 (1.55, 1.31, -.95, .94), (.10, 1.32, -.95, .98), (-1.80, 1.18, -.80, .88),
                 (-2.70, .72, -.51, .58), (-3.20, .39, -.31, .40)],
    "nightfreight_mk3": [(4.95, .72, -.38, .20), (4.55, .95, -.60, .78), (3.65, 1.12, -.67, 1.28),
                     (2.25, 1.13, -.60, 1.33), (1.20, .96, -.18, 1.08), (.05, .84, .10, .94),
                     (-3.10, .99, -.02, 1.04), (-4.05, .94, -.04, .90), (-4.75, .72, .02, .64)],
}
# Centre height, centre z, radius of the transverse tail duct in Unity model space.
TAILS = {"turnstile_mk3": (.70, -3.72, .68), "thirdrail_mk3": (.76, -5.82, .82),
         "lockgate_mk3": (.82, -4.78, .95), "nightfreight_mk3": (1.02, -6.18, 1.08)}
# The larger classes get a broader casing. Eight facets keep every body in the same family.
TAIL_FACETS = {"turnstile_mk3": 12, "thirdrail_mk3": 16, "lockgate_mk3": 16,
               "nightfreight_mk3": 20}
# Width at the pylon, shoulder height, shoulder length, pylon z.
SHOULDERS = {"turnstile_mk3": (1.34, .22, 2.80, .35), "thirdrail_mk3": (1.48, .27, 4.10, -.48),
             "lockgate_mk3": (1.98, .40, 3.95, .20), "nightfreight_mk3": (2.04, .50, 3.45, .76)}
# The crew sit in the head of the hull. Their glazing is a visor band round the face of the head, as on the Mk II
# (owner, 1 Dec 2026: the Mk III had lost its cockpit glass; a raised canopy was rejected; glass as on the Mk II).
EYES = {"turnstile_mk3": ((0, .28, 1.85), "scout"), "thirdrail_mk3": ((0, .20, 2.25), "military"),
        "lockgate_mk3": ((0, .50, 2.25), "military"), "nightfreight_mk3": ((0, .50, 2.72), "cabin")}
# Visor band in the side view (z, y): z behind the crew, sill and brow there, sill and brow at the nose. The band is
# glass only where the hull passes through it, so it wraps the face and stops above the armoured chin.
GLAZING = {"turnstile_mk3": (1.70, .22, .54, -.02, .42),
           "thirdrail_mk3": (2.20, .16, .50, -.12, .30),
           "lockgate_mk3": (2.30, .45, .85, -.14, .52)}
BODIES = tuple(STATIONS)


def _shell(b, body):
    tail_y, tail_z, radius = TAILS[body]
    stations = STATIONS[body] + [(tail_z + radius * .79, .21, tail_y - radius * .47, tail_y + radius * .22)]
    tracks = [skin.Track(*[(row[0], row[i]) for row in stations]) for i in (1, 2, 3)]

    def section(z):
        w, floor, roof = (track(z) for track in tracks)
        # The mast armour is generated as a local rise in the hull skin. This keeps the housing welded to the
        # roof before any detail or normal transfer, instead of stacking two opaque shells over each other.
        mast_z = .80 if body == "nightfreight_mk3" else -.21
        blend = max(0.0, 1.0 - abs(z - mast_z) / (1.10 if body == "nightfreight_mk3" else .92))
        blend = blend * blend * (3.0 - 2.0 * blend)
        roof += blend * (.28 if body in ("lockgate_mk3", "nightfreight_mk3") else .21)
        mid = floor + (roof - floor) * .59
        outline = skin.chined(roof, w * .68, mid, w, floor, w * .77, .032, .026, .041)
        return skin.Section(skin.poly(outline), centre=(0, (roof + floor) * .5))
    front, rear = stations[0][0], stations[-1][0]
    shell = skin.Skin(C("hull")).build(section, front, rear, half_count=18, step=.09,
                                        tolerance=.009, max_gap=.62)
    eye = EYES[body][0]
    if body in GLAZING:
        # Mk II visor: a band between sill and brow round the face of the head, framed in carbon, split by a
        # diagonal side mullion and a centre post. The roof above the brow and the chin below the sill stay armour.
        back, sill_back, brow_back, sill_front, brow_front = GLAZING[body]
        tip = front + .10
        visor = [(tip, sill_front), (back + .15, sill_back), (back, brow_back - .04),
                 (back + .19, brow_back), (tip, brow_front)]
        shell.paint("side", skin.offset(visor, .036), C("carbon"))
        shell.paint("side", visor, C("glass"))
        mid = back + .55
        shell.band("side", [(mid + .24, sill_back - .02), (mid - .03, brow_back - .02)],
                   .024, C("carbon"), facing=.28, ends=False)
        shell.band("front", [(0, sill_front - .09), (0, brow_back + .03)], .060, C("carbon"), facing=.22,
                   depth=(back + .40, tip), ends=False)
        shell.band("side", [(tip - .04, sill_front - .04), (back + .16, brow_back + .035)], .032, C("hull_dark"),
                   facing=.35)
        sill = sill_back
    else:
        # The lifter's cab glazing sits in its tall nose, ahead of the shoulder pods.
        back = eye[2] - .27
        glass_front = eye[2] + .95
        sill, brow = eye[1] - .08, eye[1] + .26
        visor = [(glass_front, sill - .06), (back + .14, sill), (back, brow - .03),
                 (back + .12, brow), (glass_front, brow)]
        shell.paint("side", skin.offset(visor, .036), C("carbon"))
        shell.paint("side", visor, C("glass"))
        # A diagonal mullion breaks the glazing into a roof pane and a lower lookout pane.
        shell.band("side", [(back + .24, sill + .01), (back - .03, brow - .055)],
                   .022, C("carbon"), facing=.28, depth=(back - .05, glass_front + .05), ends=False)
        shell.band("front", [(0, sill - .09), (0, brow + .03)], .068, C("carbon"), facing=.22,
                   depth=(eye[2] + .12, glass_front + .08), ends=False)
        cockpit_width = STATIONS[body][3][1]
        front_pane = [(-cockpit_width * .58, sill - .02), (cockpit_width * .58, sill - .02),
                      (cockpit_width * .45, brow), (-cockpit_width * .45, brow)]
        shell.paint("front", front_pane, C("glass"), facing=.22, depth=(eye[2] + .10, glass_front + .12))
        shell.band("side", [(glass_front - .04, sill - .04), (back + .16, brow + .035)],
                   .032, C("hull_dark"))
    lower = [(z, lo + (hi - lo) * .28) for z, w, lo, hi in stations]
    shell.paint("side", lower + [(rear, -3), (front, -3)], C("hull_dark"))
    # Two removable roof lids meet at a raised insulated busbar. Leave the glass and door code clear.
    deck = {"turnstile_mk3": (-.85, .48), "thirdrail_mk3": (-2.65, .40),
            "lockgate_mk3": (-1.63, .58), "nightfreight_mk3": (-3.36, 1.76)}[body]
    aft, fore = deck
    spine = [(0.07, aft), (.28, aft + .22), (.36, fore - .22), (.19, fore), (.07, fore)]
    shell.paint("top", spine, C("hull_dark"), facing=.67)
    shell.groove("side", [(back + .12, sill - .10), (back - .04, sill - .21),
                          (back - .04, sill - .41), (back + .30, sill - .47)],
                 width=.018, swatch=C("gunmetal"), facing=.50)
    from .detail import panel_lines
    panel_lines(shell, False)
    shell.into(b)
    b.snapshot_surface()
    crown = {"turnstile_mk3": 1.52, "thirdrail_mk3": 2.22, "lockgate_mk3": 1.95, "nightfreight_mk3": 3.18}[body]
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


def _belly_armour(b, body):
    """A deep central keel and outer rub rails add the armoured utility volume of a military transport."""
    rows = STATIONS[body]
    front, rear = rows[0][0], rows[-1][0]
    widest = max(row[1] for row in rows)
    sections = []
    for t in (.06, .24, .48, .72, .91):
        z = front - .55 + (rear - front + 1.05) * t
        y = b.hull_y(0, z, top=False, default=-.62)
        width = widest * (.30 + .08 * (1.0 - abs(t - .55) * 1.25))
        sections.append(chamfer_ring(z, width, .13, .14, y=y - .035, top_scale=.68))
    b.raw_loft(sections, C("hull_dark"), cap_front=C("gunmetal"), cap_back=C("carbon"),
               swatches=[C("hull_dark"), C("hull_dark"), C("hull_dark"), C("carbon")])
    for side in (-1, 1):
        for t in (.22, .50, .78):
            z = front - .55 + (rear - front + 1.05) * t
            x = min(widest * .66,b.hull_x(side,.10,z,default=.3)*.55)
            y = b.hull_y(side*x,z,top=False)
            if y is not None:
                b.box((side*x,y+.025,z),(.13,.09,.42),C("gunmetal"))


def _intake(b, body, side, reach=None, y=None, length=None, z=None, size=1.0):
    """A hollow, swept inlet with a deep throat and replaceable vanes on the shoulder."""
    default_reach, default_y, default_length, default_z = SHOULDERS[body]
    reach = default_reach if reach is None else reach
    y = default_y if y is None else y
    length = default_length if length is None else length
    z = default_z if z is None else z
    w = reach * .49
    h = {"turnstile_mk3": .35, "thirdrail_mk3": .39, "lockgate_mk3": .52, "nightfreight_mk3": .48}[body] * size
    x = side * reach * .70
    lip = z + length * .33
    cy = y + (.68 if body == "lockgate_mk3" else .47)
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
    tall = 1.10 if body == "lockgate_mk3" else .82
    lifter = body == "nightfreight_mk3"
    pod_reach = reach * (1.02 if lifter else 1.0)
    pod_y = y
    pod_length = length * (1.12 if lifter else 1.0)
    pod_z = z - (.58 if lifter else 0.0)
    pod_tall = .94 if lifter else tall
    for side in (1,):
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
        if body == "thirdrail_mk3":
            # Thin swept winglets mark the faster chassis and continue the tapered shoulder line.
            b.fin([(z - .98, y + .25), (z - 2.17, y + .49), (z - 2.03, y + .02), (z - 1.11, y + .03)],
                  side * reach * .69, .12, C("hull_dark"), cant=side * .46)


def _rotor_mast(b, body):
    y, _, radius = TAILS[body]
    # Keep even the largest compatible rotor clear of the tail tip and fitted engine.
    height = 1.78
    z = .80 if body == "nightfreight_mk3" else -.21
    deck = 1.03
    # The saddle is already part of the roof skin. This collar is the replaceable bearing assembly and starts
    # inside the raised hull, eliminating the unsupported rear shelf of a separate fairing.
    shaft_start = deck - .15
    shaft_length = height - shaft_start
    b.lathe((0, shaft_start, z), (0, 1, 0),
            [(0, .29, C("hull_dark")), (.10, .32, C("steel")), (.17, .32, C("gunmetal")),
             (.24, .30, C("carbon")), (.30, .27, C("gunmetal")),
             (shaft_length - .40, .25, C("gunmetal")), (shaft_length - .31, .29, C("gunmetal")),
             (shaft_length - .24, .26, C("carbon")), (shaft_length - .16, .23, C("steel")),
             (shaft_length - .11, .18, C("carbon"))],
            C("gunmetal"), segments=14)
    # Flush fasteners replace the tall bolts that made the housing look attached as a separate object.
    for angle in (0, math.pi * .5, math.pi, math.pi * 1.5):
        lug_x = math.cos(angle) * .235
        lug_z = z + math.sin(angle) * .235
        b.cylinder((lug_x, deck + .015, lug_z), (lug_x, deck + .060, lug_z),
                   .052, C("bare"), segments=8)
    for side in (-1, 1):
        # The Lifter's paired load bars now support every chassis. Their feet enter the hull before they rise to
        # the collar, keeping the mount visibly continuous through the roof.
        for dz in (-.54, .54):
            foot_x, foot_y = .157, .791
            b.tube([(side * foot_x, foot_y, z + dz), (side * .366, deck + .24, z + dz * .62),
                    (side * .30, height - .34, z)], .060, C("steel"), segments=7)
    scale = {"turnstile_mk3": .68, "thirdrail_mk3": .78, "lockgate_mk3": .86, "nightfreight_mk3": 1.0}[body]
    return ((0, height, z), scale)


