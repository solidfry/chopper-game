"""Compact Blackline landing gear, in PartForge's Unity-space axes."""
import math

from .parts import C


# The raised stance uses shorter legs. The tyre radius is included in each value, so the tread always meets the floor.
GROUND = {"needle": -1.17, "harrow": -1.24, "citadel": -1.80, "cargo": -1.38}

# side, skid front z, skid rear z, and the two body attachment stations.
SKID_LAYOUTS = {
    "needle": (.52, 2.15, -1.10, (1.30, -.15)),
    "harrow": (.66, 2.30, -1.20, (1.45, -.35)),
    "citadel": (.80, 2.30, -1.45, (1.40, -.45)),
    "cargo": (.82, 2.85, -1.65, (1.85, -.70)),
}


def build_leg(b, hinge, ground, side, body):
    """Build one light wheeled leg directly below its belly mount."""
    x, y, z = hinge
    scale = {"needle": .125, "harrow": .138, "citadel": .153, "cargo": .166}[body]
    axle_y = ground + scale
    axle_z = z
    axle_x = x + side * .012
    half = scale * .22

    # A shallow forged saddle blends into the belly and carries the upper pivot. Its top deliberately enters the hull.
    b.box((x, y + .035, z), (.22, .14, .32), C("hull_dark"))
    b.box((x, y - .035, z), (.15, .05, .25), C("gunmetal"))

    # A short oleo leg, with a compact trailing brace rather than a broad external boot.
    strut_top = y - .045
    strut_bottom = axle_y + scale * .72
    b.cylinder((x, strut_top, z), (axle_x, strut_bottom, axle_z),
               scale * .19, C("steel"), segments=10)
    b.cylinder((x, strut_top + .01, z), (x, strut_top - scale * .62, z),
               scale * .27, C("gunmetal"), segments=10)
    b.cylinder((x - side * scale * .19, axle_y + scale * 1.12, z - scale * .12),
               (axle_x, axle_y + scale * .18, axle_z),
               scale * .09, C("gunmetal"), segments=8)

    # Light, round-shouldered rubber tyre with a recessed hub.
    profile = [(-half, .54), (-half, .82), (-half * .72, .96), (-half * .42, 1),
               (half * .42, 1), (half * .72, .96), (half, .82), (half, .54)]
    b.lathe((axle_x, axle_y, axle_z), (1, 0, 0),
            [(d, scale * r) for d, r in profile], C("rubber"), segments=20)

    # A narrow fork and hub cap sit inside the wheel envelope instead of forming a second housing around it.
    fork = [(z - scale * .30, axle_y + scale * .58), (z - scale * .11, axle_y + scale * .43),
            (axle_z - scale * .30, axle_y + scale * .18), (axle_z - scale * .18, axle_y - scale * .08),
            (axle_z + scale * .12, axle_y - scale * .12)]
    for cheek in (-1, 1):
        b.fin(fork, axle_x + cheek * (half + .009), .018, C("gunmetal"))
    hub = half + .028
    b.cylinder((axle_x - hub, axle_y, axle_z), (axle_x + hub, axle_y, axle_z),
               scale * .13, C("carbon"), segments=10)
    b.cylinder((axle_x + side * (half + .01), axle_y, axle_z),
               (axle_x + side * (half + .034), axle_y, axle_z),
               scale * .075, C("steel"), segments=10)


def build_skids(b, body, ground, tracks):
    """Build two rounded longitudinal skids with faired, tapered body struts."""
    x_abs, front, rear, supports = SKID_LAYOUTS[body]

    def rail_ring(x, y, z, half_width, half_height, count=12):
        """A low, rounded rectangular section for a forged skid runner."""
        points = []
        for index in range(count):
            angle = 2 * math.pi * index / count
            cosine, sine = math.cos(angle), math.sin(angle)
            dx = math.copysign(abs(cosine) ** .58, cosine) * half_width
            dy = math.copysign(abs(sine) ** .58, sine) * half_height
            points.append((x + dx, y + dy, z))
        return points

    for side in (1, -1):
        x = side * x_abs
        # One continuous forged runner with rounded ends and an upswept approach at each tip.
        runner = [
            rail_ring(x, ground + .185, front + .27, .045, .025),
            rail_ring(x, ground + .115, front + .12, .072, .043),
            rail_ring(x, ground + .070, front, .095, .052),
            rail_ring(x, ground + .066, rear, .095, .052),
            rail_ring(x, ground + .115, rear - .12, .072, .043),
            rail_ring(x, ground + .185, rear - .26, .045, .025),
        ]
        b.raw_loft(runner, C("hull_dark"), cap_front=C("gunmetal"), cap_back=C("gunmetal"),
                   swatches=[C("hull_dark"), C("carbon"), C("hull_dark"), C("hull_dark"), C("carbon")])
        # A shallow, continuous wear sole overlaps the runner underside and gives it a replaceable contact face.
        sole = [
            rail_ring(x, ground + .026, front - .10, .038, .017),
            rail_ring(x, ground + .026, front - .18, .065, .024),
            rail_ring(x, ground + .026, rear + .18, .065, .024),
            rail_ring(x, ground + .026, rear + .10, .038, .017),
        ]
        b.raw_loft(sole, C("rubber"), cap_front=C("steel"), cap_back=C("steel"),
                   swatches=[C("rubber")] * 3)

        for z in supports:
            hinge_y = b.hull_y(x, z, top=False, default=tracks[1](z))
            anchor = (x, hinge_y + .045, z)
            b.box((x, hinge_y + .025, z), (.18, .13, .28), C("hull_dark"))
            for foot_z in (z - .22, z + .22):
                b.cylinder(anchor, (x, ground + .080, foot_z), .048, C("gunmetal"), segments=10,
                           end_radius=.030, cap_start=C("steel"), cap_end=C("steel"))
                # A transverse lug fairing covers the strut-to-runner junction without a hard welded seam.
                b.lathe((x, ground + .090, foot_z), (1, 0, 0),
                        [(-.105, .025), (-.088, .058), (-.045, .074), (.045, .074),
                         (.088, .058), (.105, .025)],
                        C("steel"), segments=12)
            # The upper damper collar is a smooth continuous bell rather than a square stack.
            b.cylinder((x, hinge_y - .015, z), (x, hinge_y - .19, z), .060, C("steel"), segments=12,
                       end_radius=.043, cap_start=C("carbon"), cap_end=C("gunmetal"))
