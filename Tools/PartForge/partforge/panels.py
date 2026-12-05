"""Chassis trim details evaluated in metres and written into the existing game atlases."""
import numpy as np

from . import skins, surface

DEFAULTS = dict(profile="maker", scale=1.0, fittings=0.62, relief=1.0, light="maker", glow=0.65)
PROFILES = [
    ("maker", "By manufacturer", "Flush Arcus service panels and heavier industrial hardware on original hulls"),
    ("streamline", "Streamline", "Long flush panels, compact access doors and recessed louvres"),
    ("industrial", "Industrial", "Short armour courses, slotted access plates and exposed fasteners"),
    ("circuit", "Night Circuit", "Stepped trace channels, luminous indicators and finned heat sinks"),
    ("legacy", "Legacy", "Original seam and rivet behaviour"),
]


def fields(u, v, seed, profile, fittings, illumination):
    """Height in metres plus paint masks. A cell is a panel course, with a single equipment bay per occupied cell."""
    streamlined = profile == "streamline"
    width, height = (1.48, 0.53) if streamlined else (1.08, 0.49)
    row = np.floor(v / height).astype(np.int32)
    y = v / height - row
    # Stagger courses. The dogleg bends the seam and the two neighbouring plates share its edge.
    dogleg = np.clip((y - 0.47) * 3.6, 0, 1) * (0.085 if streamlined else 0.14)
    station = u / width + row * 0.43 + dogleg + (seed % 19) / 19
    col = np.floor(station).astype(np.int32)
    x = station - col
    pick = skins._hash(col, row, np.zeros_like(row), seed)
    border = np.minimum(np.minimum(x, 1 - x) * width, np.minimum(y, 1 - y) * height)
    seam = np.clip(1 - border / 0.016, 0, 1)
    # Broad chamfers and clipped corners give the removable cassettes a visible highlight at game resolution.
    a = (x - 0.48) * width
    b = (y - 0.52) * height
    cut = np.maximum.reduce([abs(a) - width * 0.28, abs(b) - height * 0.26,
                             (abs(a) + abs(b) - width * 0.28 - height * 0.26 + 0.055) * 0.707])
    active = pick < fittings
    pocket = active * np.clip(-cut / 0.021, 0, 1)
    lip = active * np.clip(1 - abs(cut) / 0.016, 0, 1)
    vent = pick < fittings * (0.52 if not streamlined else 0.30)
    ribs = np.clip(1 - abs(((a + b * 0.42) / 0.096 + 0.5) % 1 - 0.5) * 3.8, 0, 1)
    # Industrial cassettes alternate louvres and a round impeller behind a machined ring.
    if profile == "industrial":
        radius = np.hypot(a, b)
        phase = np.arctan2(b, a) + 3.5 * radius
        rotor = np.clip(0.5 + 1.5 * np.cos(phase * 8), 0, 1) * (radius < 0.098)
        ring = np.clip(1 - abs(radius - 0.109) / 0.012, 0, 1)
        ribs = np.where(pick < fittings * 0.22, np.maximum.reduce([rotor, ring, (radius < 0.028) * 1.0]), ribs)
    fins = pocket * vent * ribs
    # Paired captive fasteners and the latch of the solid access door.
    fastener = np.hypot(abs(a) - width * 0.34, b - height * 0.18)
    head = active * np.clip(1 - fastener / 0.024, 0, 1)
    latch = active & ~vent & (abs(a - width * 0.16) < 0.048) & (abs(b + height * 0.14) < 0.016)
    # Broken light bars alongside a bay. Only a subset of panels carries an indicator.
    trace = (abs(b - height * 0.35) < 0.013) & (abs(a + 0.08) < width * 0.18) & (np.mod(a + 2, 0.15) < 0.115)
    if profile == "circuit":
        # A stepped bus ending in a circular contact, etched into the edge of a service bay.
        route = b + height * 0.35 - np.clip(a + 0.14, 0, 0.069)
        contact = np.hypot(a - 0.12, route)
        trace |= ((abs(route) < 0.012) & (a > -0.20) & (a < 0.12)) | (contact < 0.029)
    glow = active & trace & (pick < fittings * illumination * (1.0 if profile == "circuit" else 0.26))
    relief = -0.009 * seam - 0.013 * pocket + 0.005 * lip + 0.014 * fins + 0.006 * head - 0.007 * latch
    return relief, seam, pocket, vent, fins, head, latch, glow, pick


def _halo_grille(u, v, pitch):
    """A clipped service grille centred between the nacelle's existing cowl joints."""
    edge = np.maximum.reduce([abs(u) - 0.39, abs(v) - 0.095, (abs(u) + abs(v) - 0.435) * 0.707])
    recess = np.clip(-edge / 0.019, 0, 1)
    slat = np.clip(0.5 + 1.2 * np.cos((u + 0.38 * v) * (2 * np.pi / pitch)), 0, 1)
    return recess * (-0.012 + 0.009 * slat), recess, slat


def _halo_trim(p, n, colour, names, options, seed):
    """Place the cargo placard, boarding tread, engine covers and fin stripes in Halo model space."""
    x, z, y = abs(p[:, 0]), -p[:, 1], p[:, 2]
    flank = (abs(n[:, 0]) > 0.55) & (x > 0.65)
    accent, graphite = names.index("hazard"), names.index("hull_dark")
    # The band follows the lower sliding-door panel. Both ends stay inside its jambs.
    door = flank & (z > -0.22) & (z < 1.32) & (y > -0.49) & (y < -0.20)
    diagonal = z - 0.65 * (y + 0.49)
    colour[door & (diagonal < 1.10)] = graphite
    colour[door & (diagonal > 1.12) & (diagonal < 1.22)] = accent
    lettering = (0.45 - z) * np.sign(p[:, 0]) + 0.37
    code = "L-" + str(seed % 100).zfill(2)
    colour[door & surface._text_mask(lettering, y + 0.437, code, 0.168)] = names.index("hull_light")
    # A narrow non-slip strip directly outside the sliding door.
    ramp = (n[:, 2] > 0.80) & (y < -0.52) & (x > 1.31) & (x < 1.50) & (abs(z - 0.5) < 0.66)
    colour[ramp & (np.mod(z + 0.43 * x, 0.135) < 0.064)] = graphite
    # Match the blade-tip livery across the canted fins; the aft shroud sits inboard of them.
    fin = (z < -5.5) & (x > 1.27) & flank
    band = y + 0.23 * (z + 6.0)
    colour[fin & (band > 1.14) & (band < 1.41)] = accent
    colour[fin & (band > 1.05) & (band < 1.10)] = graphite

    u, v = z + 0.80, y - 1.29
    nacelle = flank & (x > 0.91)
    gradient = np.zeros_like(p)
    if options["fittings"] > 0:
        pitch = 0.092 * np.clip(options["scale"], 0.6, 1.6)
        if options["profile"] == "industrial":
            pitch *= 1.25
        _, recess, slat = _halo_grille(u, v, pitch)
        inside = nacelle & (recess > 0.45)
        colour[inside] = names.index("carbon")
        colour[inside & (slat > 0.54)] = names.index("gunmetal")
        e = 0.005
        du = (_halo_grille(u + e, v, pitch)[0] - _halo_grille(u - e, v, pitch)[0]) / (2 * e)
        dv = (_halo_grille(u, v + e, pitch)[0] - _halo_grille(u, v - e, pitch)[0]) / (2 * e)
        gradient[:, 1] = -du
        gradient[:, 2] = dv
        gradient *= (nacelle * options["relief"])[:, None]
        lamp = nacelle & (abs(v + 0.14) < 0.014) & (abs(u - 0.24) < 0.11 * options["glow"])
        light = options["light"] if options["light"] != "maker" else "neon_cyan"
        colour[lamp] = names.index(light)
    return gradient


def _bend_normals(tangent, idx, uv_tan, n, gradient):
    t = uv_tan[idx, :3] * 2 - 1
    t -= n * np.sum(t * n, axis=1, keepdims=True)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-6)
    base = tangent[idx, :3] * 2 - 1
    base[:, 0] -= np.sum(gradient * t, axis=1)
    base[:, 1] -= np.sum(gradient * np.cross(n, t), axis=1)
    base /= np.maximum(np.linalg.norm(base, axis=1, keepdims=True), 1e-6)
    tangent[idx, :3] = base * 0.5 + 0.5


def apply(maps, tangent, names, options, seed, position_span):
    """Bake height gradients in the actual UV tangent frame. Write swatch edits to the ID bake on the same pixel grid."""
    normal = maps["normal"].reshape(-1, 4)
    pos = maps["position"].reshape(-1, 4)
    uv_tan = maps["uvtan"].reshape(-1, 4)
    ids = maps["id"].reshape(-1, 4)
    swatches = np.rint(ids[:, 0] * 32).astype(np.int32)
    occupied = (pos[:, :3].sum(axis=1) > 1e-6)
    painted = np.flatnonzero(occupied & (ids[:, 2] < 0.5) & np.isin(swatches, [names.index(k) for k in ("hull", "hull_light", "hull_dark")]))
    scale = max(0.35, float(options["scale"]))
    for start in range(0, len(painted), 65536):
        idx = painted[start:start + 65536]
        # Blender axes: nose -Y, up Z. Side and dorsal projections meet across a quiet strip on the chine.
        p = (pos[idx, :3] - 0.5) * position_span
        n = normal[idx, :3] * 2 - 1
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
        if options.get("layout") == "halo":
            colour = swatches[idx].copy()
            gradient = _halo_trim(p, n, colour, names, options, seed)
            _bend_normals(tangent, idx, uv_tan, n, gradient)
            ids[idx, 0] = colour / 32.0
            continue
        side = abs(n[:, 0]) >= abs(n[:, 2])
        weight = np.clip((np.maximum(abs(n[:, 0]), abs(n[:, 2])) - 0.55) / 0.25, 0, 1)
        weight *= np.clip(abs(abs(n[:, 0]) - abs(n[:, 2])) / 0.22, 0, 1)
        if options.get("fleet_body"):
            from .switchyard import fleet_kit
            body = options["fleet_body"]
            kit = fleet_kit(body)
            SHOULDERS, TAILS = kit.SHOULDERS, kit.TAILS
            reach, _, length, station = SHOULDERS[body]
            shoulder = (abs(p[:, 0]) > .88 * reach) & (abs(-p[:, 1] - station) < length * .50)
            deck = (n[:, 2] > .65) & (-p[:, 1] < -.72) & (-p[:, 1] > TAILS[body][1] + 1.2)
            weight *= shoulder | deck
        u = -p[:, 1] / scale
        v = np.where(side, p[:, 2], abs(p[:, 0])) / scale
        params = (seed, options["profile"], options["fittings"], options["glow"])
        _, seam, pocket, vent, fins, head, latch, glow, pick = fields(u, v, *params)
        # Central differences across the relief profile, expressed as slopes per metre.
        eps = 0.006
        du = (fields(u + eps, v, *params)[0] - fields(u - eps, v, *params)[0]) / (2 * eps)
        dv = (fields(u, v + eps, *params)[0] - fields(u, v - eps, *params)[0]) / (2 * eps)
        gradient = np.stack([np.where(side, 0, dv * np.sign(p[:, 0])), -du, np.where(side, dv, 0)], axis=1)
        gradient *= (weight * options["relief"])[:, None]
        _bend_normals(tangent, idx, uv_tan, n, gradient)
        ink = weight > 0.6
        # Leave quiet areas on the primary paint. Colour belongs to swatches so it survives every runtime skin.
        colour = swatches[idx].copy()
        colour[(pick > 0.88) & ink & (colour == names.index("hull"))] = names.index("hull_light")
        colour[ink & (seam > 0.55)] = names.index("gunmetal")
        colour[ink & (pocket > 0.60) & ~vent] = names.index("hull_dark")
        colour[ink & (pocket > 0.60) & vent] = names.index("rubber")
        colour[ink & ((fins > 0.38) | latch)] = names.index("gunmetal")
        colour[ink & (head > 0.36)] = names.index("steel")
        light = options["light"]
        if light == "maker":
            light = "sodium" if options["profile"] == "industrial" else "neon_cyan"
        colour[ink & glow] = names.index(light)
        ids[idx, 0] = colour / 32.0
