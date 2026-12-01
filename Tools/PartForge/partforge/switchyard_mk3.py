"""Switchyard Mk III. A grounded realism pass over the original Switchyard family.

The cockpit mass is lower, the gear has a wider track and the common tail is a circular fenestron with
pitched blades. Kept as a separate family so the original and Mk II concepts remain unchanged.
"""
import math

from . import parts, skin, sleek, styles
from .geo import Builder, chamfer_ring

C = parts.C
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
# The crew sit in a faceted glasshouse that rises out of the hull skin above the shoulder pods (owner, 1 Dec 2026:
# the Mk III had lost its cockpit glass; the earlier panes sat under the pods). The eye is inside that canopy.
EYES = {"turnstile_mk3": ((0, .95, 1.02), "scout"), "thirdrail_mk3": ((0, .97, 1.10), "military"),
        "lockgate_mk3": ((0, 1.24, 1.00), "military"), "nightfreight_mk3": ((0, .50, 2.72), "cabin")}
# z back, z where the roof reaches full height, z where the windscreen starts, z where it meets the nose; roof lift;
# glass sill height (just above the shoulder pods). The lifter keeps its cabin glazing in the nose.
CANOPY = {"turnstile_mk3": (-.35, .25, 1.35, 2.60, .60, .80),
          "thirdrail_mk3": (-.50, .10, 1.55, 2.95, .58, .82),
          "lockgate_mk3": (-.45, .10, 1.50, 2.70, .68, 1.10)}


def _canopy_lift(body, z):
    """Roof rise (0..1) of the glasshouse at z: smooth ramps behind and in front of a flat crown."""
    if body not in CANOPY:
        return 0.0
    back, full, screen, nose, _lift, _sill = CANOPY[body]
    if z <= back or z >= nose:
        return 0.0
    t = 1.0 if full <= z <= screen else ((z - back) / (full - back) if z < full else (nose - z) / (nose - screen))
    return t * t * (3.0 - 2.0 * t)
BODIES = tuple(STATIONS)


def _shell(b, body):
    tail_y, tail_z, radius = TAILS[body]
    stations = STATIONS[body] + [(tail_z + radius * .79, .21, tail_y - radius * .47, tail_y + radius * .22)]
    tracks = [skin.Track(*[(row[0], row[i]) for row in stations]) for i in (1, 2, 3)]

    def heights(z):
        """Half width, floor, roof, chine height and top half width of the hull at z."""
        w, floor, roof = (track(z) for track in tracks)
        # The mast armour is generated as a local rise in the hull skin. This keeps the housing welded to the
        # roof before any detail or normal transfer, instead of stacking two opaque shells over each other.
        mast_z = .80 if body == "nightfreight_mk3" else -.21
        blend = max(0.0, 1.0 - abs(z - mast_z) / (1.10 if body == "nightfreight_mk3" else .92))
        blend = blend * blend * (3.0 - 2.0 * blend)
        saddle = blend * (.28 if body in ("lockgate_mk3", "nightfreight_mk3") else .21)
        mid = floor + (roof + saddle - floor) * .59
        # The glasshouse: the roof rises and its top narrows, so the side panes slope in like an armoured canopy.
        # Where it meets the rotor saddle the higher of the two wins, so the two read as one dorsal form. The chine
        # (mid) does not move with the canopy, so the shoulder pods still meet the same hull.
        canopy = _canopy_lift(body, z)
        roof += max(saddle, canopy * CANOPY[body][4] if canopy else 0.0)
        top = w * (.68 - .16 * canopy)
        return w, floor, roof, mid, top

    def section(z):
        w, floor, roof, mid, top = heights(z)
        outline = skin.chined(roof, top, mid, w, floor, w * .77, .032, .026, .041)
        return skin.Section(skin.poly(outline), centre=(0, (roof + floor) * .5))
    front, rear = stations[0][0], stations[-1][0]
    shell = skin.Skin(C("hull")).build(section, front, rear, half_count=18, step=.09,
                                        tolerance=.009, max_gap=.62)
    eye = EYES[body][0]
    if body in CANOPY:
        # Armoured glasshouse: a raked windscreen on the canopy's front slope and side windows above the shoulder
        # pods, each in a carbon frame, split by a pillar. The canopy roof stays armour (plates laid on below), so
        # the glass never reads as one big face.
        rear_z, full_z, screen_z, nose_z, _lift, sill = CANOPY[body]
        back = rear_z + (full_z - rear_z) * .55
        zs = [back + (screen_z + .35 - back) * i / 14 for i in range(15)]
        brow = [(z, heights(z)[2] - .075) for z in zs if heights(z)[2] - .075 > sill + .10]
        window = [(brow[-1][0] + .06, sill), (back + .12, sill), (back, sill + .08)] + brow
        shell.paint("side", skin.offset(window, .04), C("carbon"), facing=.30)
        shell.paint("side", window, C("glass"), facing=.30)
        pillar = back + (screen_z - back) * .52
        shell.band("side", [(pillar, sill - .02), (pillar - .10, heights(pillar)[2] + .02)], .05, C("carbon"),
                   facing=.30, ends=False)
        shell.band("side", [(screen_z + .40, sill - .05), (back - .05, sill - .05)], .035, C("hull_dark"),
                   facing=.30, ends=False)
        # Windscreen: forward-facing faces of the canopy slope above the sill, in a frame, with a centre post.
        screen = [(0, sill + .03), (1.4, sill + .03), (1.4, 3.0), (0, 3.0)]
        frame = [(0, sill - .04), (1.4, sill - .04), (1.4, 3.0), (0, 3.0)]
        shell.paint("front", frame, C("carbon"), facing=.25, depth=(screen_z - .04, nose_z - .10))
        shell.paint("front", screen, C("glass"), facing=.25, depth=(screen_z + .09, nose_z - .10))
        shell.band("front", [(0, sill - .06), (0, 3.0)], .05, C("carbon"), facing=.25,
                   depth=(screen_z - .04, nose_z - .10), ends=False)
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
    shell.into(b)
    b.snapshot_surface()
    # Armour plates on the canopy roof (over the crew), the cab roof on the lifter.
    crown = (CANOPY[body][1] + CANOPY[body][2]) / 2 + .25 if body in CANOPY else 3.18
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
            y = b.hull_y(side * widest * .70, z, top=False, default=-.55)
            b.box((side * widest * .76, y + .025, z), (.13, .09, .42), C("gunmetal"))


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
        chin_y = (.10 if body == "nightfreight_mk3" else -.30)
        jaw_x = STATIONS[body][1][1] * .64
        jaw = [chamfer_ring(front - along, jaw_x * width, height, chamfer=.18, y=chin_y + rise,
                            x=jaw_x * side, top_scale=.76)
               for along, width, height, rise in ((.10, .63, .21, -.05), (.29, .99, .40, -.05), (.80, 1.0, .39, 0))]
        b.raw_loft(jaw, C("hull_dark"), cap_front=C("gunmetal"))
        if body == "thirdrail_mk3":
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
    if body == "lockgate_mk3":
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
    z = .80 if body == "nightfreight_mk3" else -.21
    deck = b.hull_y(0, z)
    # The saddle is already part of the roof skin. This collar is the replaceable bearing assembly and starts
    # inside the raised hull, eliminating the unsupported rear shelf of a separate fairing.
    shaft_start = deck - .28
    shaft_length = height - shaft_start
    b.lathe((0, shaft_start, z), (0, 1, 0),
            [(0, .38, C("hull_dark")), (.10, .42, C("steel")), (.17, .34, C("gunmetal")),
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
            anchor, _normal = b.hit((0, deck - .20, z + dz), (side, 0, 0), everything=True, distance=2.5)
            foot_x = abs(anchor.x) - .03 if anchor is not None else .62
            foot_y = anchor.y if anchor is not None else deck - .08
            b.tube([(side * foot_x, foot_y, z + dz), (side * .45, deck + .24, z + dz * .62),
                    (side * .30, height - .34, z)], .060, C("steel"), segments=7)
    scale = {"turnstile_mk3": .68, "thirdrail_mk3": .78, "lockgate_mk3": .86, "nightfreight_mk3": 1.0}[body]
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
        _belly_armour(b, body)
        if body == "nightfreight_mk3":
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

        gear_z = {"turnstile_mk3": (1.75, -1.25), "thirdrail_mk3": (2.65, -2.35), "lockgate_mk3": (2.00, -1.95),
                  "nightfreight_mk3": (3.35, -3.60)}[body]
        ground = {"nightfreight_mk3": -1.98, "lockgate_mk3": -1.79}.get(body, -1.66)
        wheel_radius = {"turnstile_mk3": .24, "thirdrail_mk3": .27, "lockgate_mk3": .31, "nightfreight_mk3": .34}[body]
        hinge_x = {"turnstile_mk3": .60, "thirdrail_mk3": .62, "lockgate_mk3": .77, "nightfreight_mk3": .85}[body]
        for z in gear_z:
            for sign in (-1, 1):
                x = sign * hinge_x
                hinge = belly(x, z)
                axle = (x + sign * (.48 if body == "thirdrail_mk3" else .43),
                        ground + wheel_radius, z - .24)
                with parts._Leg(b, legs, hinge, lift=.63):
                    parts._strut(b, hinge, axle, .10)
                    hx, hy, hz = hinge
                    knee = tuple(a * .28 + c * .72 for a, c in zip(hinge, axle))
                    b.cylinder(hinge, knee, .17, C("hull_dark"), segments=8, end_radius=.115)
                    b.cylinder((hx - .17, hy - .02, hz), (hx + .17, hy - .02, hz), .135, C("gunmetal"), segments=8)
                    ax, ay, az = axle
                    b.cylinder((hx - sign * .08, hy - .02, hz + .10), (ax - sign * .08, ay + .20, az - .12),
                               .052, C("carbon"), segments=6, end_radius=.042)
                    if body == "nightfreight_mk3":
                        b.cylinder((ax - .24, ay, az), (ax + .24, ay, az), .082, C("gunmetal"), segments=8)
                        for offset in (-.15, .15):
                            parts._wheel(b, (ax + offset, ay, az), wheel_radius, .21)
                    else:
                        parts._wheel(b, axle, wheel_radius, .23)
        eng_z = -.96 if body == "turnstile_mk3" else -1.72
        engine = (0, b.hull_y(0, eng_z), eng_z)
        positions = dict(Nose=[belly(0, front - .69)], Pylon=pylon_points,
                         Turret=[(belly(0, .77)[0], belly(0, .77)[1] + .08, .77)],
                         Utility=[belly(s * .52, -.72) for s in (1, -1)],
                         Winch=[(0, -1.25, -.54)], Engine=[engine], Rotor=[r[0] for r in rotors], Armour=[(0, 0, 0)])
        sockets = parts._seat_sockets(b, sleek._make_sockets(spec, positions, rotors))
        if body == "lockgate_mk3":
            sockets = [(slot, index, (x, y + .04 if slot == "Turret" else y, z), scale)
                       for slot, index, (x, y, z), scale in sockets]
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
    if body == "nightfreight_mk3":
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
