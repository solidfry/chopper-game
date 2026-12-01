"""
Art direction: one style = one look for the whole kit. Builders read only these values, so a new look is a new entry
here, or a JSON file in Tools/PartForge/styles/ (the Blender panel's "Save style" writes one; it may also carry its own
chassis shapes). See ART_DIRECTION.md for what each value does. Same style + same chassis seed = same model.
"""
import json
import os

from . import kits

STYLE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "styles")

STYLES = {
    # Kit01: the first look. Clean military shapes, neon strips, bubble canopy.
    "neon": dict(
        kit="Kit01",
        facet=1.0,            # chamfer multiplier on every section (higher = more cut corners)
        top_taper=1.0,        # top width multiplier (lower = trapezoid, stealthy sides)
        nose="round",         # round | chisel
        canopy="bubble",      # bubble | visor
        boom="tube",          # tube | slab
        cage=0.0,             # slat armour round engines and boom (0..1)
        conduits=0.0,         # external pipes and cables along the body (0..1)
        asymmetry=0.0,        # one-sided retrofits: searchlight, reel, ammo box (0..1)
        wear=0.0,             # primer / rust replacement panels, soot behind exhausts (0..1)
        armour_layers=1,      # 2 = plates stacked in two layers
        antennas=(1, 3),      # min, max on the boom
        neon_strips=True,     # long glowing strips on the sides
        lights={"nose": "neon_cyan", "right": "neon_green", "left": "neon_pink", "sensor": "neon_cyan"},
        hazard="hazard",
        accents={},           # swatch swaps for module glow parts
        palette={},           # swatch overrides: name: (colour, emission or None[, metallic, smoothness])
        # Surface detail (Geometry Nodes, chassis only; see detail.py): inset panels, hex nuts, greebles.
        detail=dict(panels=0.20, min_area=0.25, inset=0.90, depth=0.014, recolour=0.25, bolt_size=0,
                    greebles=0.05, greeble_size=0.10),
        # Form: rounded section corners, curved silhouettes, filleted edges (see geo.DEFAULT_FORM).
        form=dict(corner_segments=4, loft_smooth=1, curve_detail=1.5, edge_radius=0.05, edge_segments=1,
                  edge_profile=0.5, box_rounding=0.35, box_min=0.1),
        # Skins (skins.py) painted on export: the clean neon look gets the bright ones.
        skins=["factory", "neon_hex", "synthwave", "interceptor"],
    ),
    # Kit02: gritty dystopia / near future. Brutal, angular, retrofitted, worn; light is a tool, not decoration.
    "dystopia": dict(
        kit="Kit02",
        facet=1.6,
        top_taper=0.72,
        nose="chisel",
        canopy="visor",
        boom="slab",
        cage=1.0,
        conduits=1.0,
        asymmetry=1.0,
        wear=1.0,
        armour_layers=2,
        antennas=(3, 5),
        neon_strips=False,
        lights={"nose": "sodium", "right": "warning", "left": "sodium", "sensor": "warning"},
        hazard="hazard_faded",
        accents={"neon_green": "sodium", "neon_pink": "warning"},
        palette={
            # Matte painted armour (low metal, low smoothness): faceted sides read as flat slabs, not mirrors.
            "hull": ("#585c55", None, 0.12, 0.28),        # concrete olive grey, desaturated
            "hull_dark": ("#2d2f2c", None, 0.15, 0.25),
            "hull_light": ("#77786f", None, 0.1, 0.3),
            "glass": ("#1a2422", None),
            "carbon": ("#1c1c1b", None),
            "missile": ("#a7a89f", None),
        },
        detail=dict(panels=0.32, min_area=0.22, inset=0.88, depth=0.022, recolour=0.32, bolt_size=0,
                    greebles=0.12, greeble_size=0.12),
        form=dict(corner_segments=3, loft_smooth=1, curve_detail=1.4, edge_radius=0.045, edge_segments=1,
                  edge_profile=0.55, box_rounding=0.3, box_min=0.1, sharp_angle=35.0),
    ),
}


# A separate output kit keeps the Mk II selectable alongside the production chassis.
STYLES["wisp_v2"] = dict(
    STYLES["dystopia"], kit="WispV2", wear=0.15,
    textures=dict(density=175),
    baked_panels=dict(profile="circuit", scale=1.12, fittings=0.46, relief=1.0),
    chassis=[dict(next(spec for spec in kits.CHASSIS if spec.get("body") == "wisp"), body="wisp_v2")],
    palette=dict(STYLES["dystopia"]["palette"],
                 hull=("#acbaca", None, 0.14, 0.54), hull_dark=("#202238", None, 0.14, 0.54),
                 hull_light=("#e3e6df", None, 0.14, 0.54), glass=("#241f40", None, 0.42, 0.91),
                 hazard=("#6453c5", None, 0.38, 0.65), sodium=("#9cf3ff", "#90eaff", 0.0, 0.60)),
)
STYLES["arcus_concept"] = dict(
    STYLES["wisp_v2"], kit="ArcusConcept",
    chassis=[dict(spec, body="wisp_v2") if spec["body"] == "wisp" else spec
             for spec in kits.CHASSIS if spec.get("maker") == "arcus"],
)
# The body keys are the manufacturer's model names. Keep the Unity class names for kit interchange.
STYLES["switchyard"] = dict(
    STYLES["neon"], kit="Switchyard", wear=0.52, hazard="hazard_faded",
    textures=dict(density=138), baked_panels=dict(profile="industrial", scale=.89, fittings=.36, relief=.85, glow=.08),
    chassis=[dict(next(spec for spec in kits.CHASSIS if spec["name"] == role),
                  maker="switchyard", body=body, seed=seed)
             for role, body, seed in (("Scout", "turnstile", 204), ("Gunship", "thirdrail", 317),
                                      ("Assault", "lockgate", 426), ("Lifter", "nightfreight", 538))],
    palette=dict(hull=("#3d4742", None, .19, .25), hull_dark=("#252a2c", None, .25, .28),
                 hull_light=("#73736a", None, .17, .25), hazard=("#bf8b3d", None, .14, .29),
                 hazard_faded=("#947344", None, .12, .28), primer=("#55392e", None, .23, .25),
                 bare=("#686d6b", None, .72, .36), steel=("#666a6c", None, .77, .46),
                 glass=("#16272b", None, .33, .69), missile=("#727777", None, .24, .34),
                 warhead=("#844535", None, .18, .26), sodium=("#e6a969", "#e6a969", 0, .52),
                 neon_green=("#5dd4c0", "#328f82", 0, .52)),
)
STYLES["switchyard_mk2"] = dict(
    STYLES["switchyard"], kit="SwitchyardMkII", wear=.47,
    textures=dict(density=146),
    baked_panels=dict(profile="industrial", scale=.95, fittings=.32, relief=.92, glow=.10),
    chassis=[dict(next(spec for spec in kits.CHASSIS if spec["name"] == role),
                  maker="switchyard", body=f"{body}_mk2", seed=seed)
             for role, body, seed in (("Scout", "turnstile", 214), ("Gunship", "thirdrail", 327),
                                      ("Assault", "lockgate", 436), ("Lifter", "nightfreight", 548))],
    palette=dict(STYLES["switchyard"]["palette"],
                 hull=("#46534c", None, .20, .28), hull_dark=("#22282a", None, .27, .30),
                 hull_light=("#89867d", None, .17, .28), primer=("#5e4034", None, .23, .28),
                 bare=("#747a77", None, .74, .39), steel=("#727779", None, .79, .48),
                 glass=("#10252b", None, .38, .74), sodium=("#f0b36f", "#f0b36f", 0, .55)),
)
STYLES["switchyard_mk3"] = dict(
    STYLES["switchyard_mk2"], kit="SwitchyardMkIII", wear=.34,
    textures=dict(density=152),
    baked_panels=dict(profile="industrial", scale=1.08, fittings=.20, relief=.58, glow=.035),
    chassis=[dict(next(spec for spec in kits.CHASSIS if spec["name"] == role),
                  maker="switchyard", body=f"{body}_mk3", seed=seed)
             for role, body, seed in (("Scout", "turnstile", 224), ("Gunship", "thirdrail", 337),
                                      ("Assault", "lockgate", 446), ("Lifter", "nightfreight", 558))],
    palette=dict(STYLES["switchyard_mk2"]["palette"],
                 hull=("#414b46", None, .22, .31), hull_dark=("#252b2c", None, .30, .34),
                 hull_light=("#626963", None, .18, .30), hazard=("#a87b42", None, .15, .32),
                 hazard_faded=("#766348", None, .13, .31), primer=("#4e3b31", None, .24, .31),
                 bare=("#6a706d", None, .76, .40), steel=("#697073", None, .81, .49),
                 glass=("#101e22", None, .40, .78), sodium=("#e7aa6e", "#e7aa6e", 0, .55)),
)
STYLES["blackline"] = dict(
    STYLES["dystopia"], kit="Blackline", wear=.46, hazard="hazard_faded",
    textures=dict(density=154), baked_panels=dict(profile="industrial", scale=1.06, fittings=.24, relief=.66, glow=.055),
    chassis=[dict(next(spec for spec in kits.CHASSIS if spec["name"] == role),
                  maker="blackline", body=body, seed=seed)
             for role, body, seed in (("Scout", "needle", 610), ("Gunship", "harrow", 620),
                                      ("Assault", "citadel", 630), ("Lifter", "cargo", 640))],
    palette=dict(STYLES["dystopia"]["palette"],
                 hull=("#242a2e", None, .24, .34), hull_dark=("#111619", None, .29, .31),
                 hull_light=("#596166", None, .22, .38), primer=("#473b35", None, .21, .30),
                 bare=("#72787a", None, .76, .43), steel=("#686f73", None, .81, .48),
                 glass=("#101d20", None, .44, .82), sodium=("#e8a45f", "#e8a45f", 0, .55),
                 neon_green=("#65d8b4", "#338f7c", 0, .50)),
)
STYLES["blackline_skids"] = dict(
    STYLES["blackline"], kit="BlacklineSkids", landing_gear="skids",
    chassis=[dict(spec, seed=spec["seed"] + 7) for spec in STYLES["blackline"]["chassis"]],
)
BUILT_IN = tuple(STYLES)

# Makers: a second company's chassis in the same kit (spec "maker", bodies in sleek.py). Its values are laid over the
# kit style for its chassis only; palette, skins, modules and textures stay the kit's.
MAKERS = {
    "switchyard": dict(company="Switchyard Flight Works", detail={}, hazard="hazard_faded",
                      form=dict(corner_segments=1, loft_smooth=1, curve_detail=1.15, edge_radius=.014,
                                edge_segments=1, edge_profile=.5, box_rounding=.12, box_min=.09, sharp_angle=32)),

    # Arcus Aerodyne (owner, 28 Nov 2026): sleek and high-tech next to the rugged line. Smooth shells, no wear, no
    # cages or pipes, clean panels, thin cyan light lines.
    "arcus": dict(
        company="Arcus Aerodyne",
        facet=1.0,
        top_taper=1.0,
        nose="round",
        canopy="bubble",
        boom="tube",
        cage=0.0,
        conduits=0.0,
        asymmetry=0.0,
        wear=0.0,
        armour_layers=1,
        antennas=(0, 1),
        neon_strips=False,
        lights={"nose": "neon_cyan", "right": "neon_green", "left": "warning", "sensor": "neon_cyan"},
        hazard="hazard",
        accents={},
        # No random surface panels: every Arcus hull carries its own planned panel lines (skin.py, sleek.py).
        detail={},
        # Triangle budget (1 Dec 2026): the hulls were 34-52k triangles. Fewer skin points and rows, normal curve
        # detail and one bevel segment bring them to about 19-33k; the silhouette is checked in the review renders.
        form=dict(corner_segments=5, loft_smooth=3, curve_detail=1.0, edge_radius=0.025, edge_segments=1,
                  edge_profile=0.5, box_rounding=0.4, box_min=0.05, sharp_angle=40.0, skin_half=0.7,
                  skin_tolerance=2.0),
    ),

    # Vanta Dynamics (owner, 30 Nov 2026): sealed graphite shells, compact machinery and exposed modular decks.
    "blackline": dict(
        company="Vanta Dynamics",
        facet=1.1, top_taper=.86, nose="chisel", canopy="visor", boom="slab", cage=0.0, conduits=0.0,
        asymmetry=.16, wear=.46, armour_layers=1, antennas=(1, 2), neon_strips=False,
        lights={"nose": "neon_green", "right": "neon_green", "left": "warning", "sensor": "sodium"},
        hazard="hazard_faded", accents={"neon_pink": "warning"}, detail={},
        form=dict(corner_segments=4, loft_smooth=2, curve_detail=1.5, edge_radius=.026, edge_segments=1,
                  edge_profile=.5, box_rounding=.28, box_min=.08, sharp_angle=36.0),
    ),
}


def with_maker(style, maker):
    """The kit style with a maker's look laid over it (a copy)."""
    merged = json.loads(json.dumps(style))
    merged.update(json.loads(json.dumps(MAKERS[maker])))
    return merged


def _user_styles():
    styles = {}
    if os.path.isdir(STYLE_DIR):
        for file_name in sorted(os.listdir(STYLE_DIR)):
            if file_name.endswith(".json"):
                with open(os.path.join(STYLE_DIR, file_name)) as handle:
                    styles[file_name[:-5]] = json.load(handle)
    return styles


def names():
    return list(BUILT_IN) + [name for name in _user_styles() if name not in BUILT_IN]


def get(name):
    """A copy of the style (built-in or saved JSON). A saved style may hold "chassis": its own chassis specs."""
    every = dict(STYLES, **_user_styles())
    if name not in every:
        raise SystemExit(f"Unknown style '{name}'. Styles: {', '.join(every)}")
    return json.loads(json.dumps(dict(every[name], name=name)))


def save(name, style, chassis=None):
    """Writes Tools/PartForge/styles/<name>.json. Returns the path."""
    os.makedirs(STYLE_DIR, exist_ok=True)
    data = {key: value for key, value in style.items() if key != "name"}
    if chassis is not None:
        data["chassis"] = chassis
    path = os.path.join(STYLE_DIR, f"{name}.json")
    with open(path, "w") as handle:
        json.dump(data, handle, indent=2)
    return path
