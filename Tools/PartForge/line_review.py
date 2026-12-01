"""Quick Eevee review of one style: three-quarter, side and cockpit close-up of every chassis (palette material, no
bake), plus a size/triangle report. Fast (about a minute per style on a desktop GPU).

    blender -b --python-exit-code 1 -P Tools/PartForge/line_review.py -- switchyard_mk3 [blackline_skids ...]

Images go to Tools/PartForge/previews/Review/<style>_<chassis>_<view>.jpg, the report to <style>.json.
"""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from partforge import build, sleek, styles  # noqa: E402

OUT = HERE / "previews" / "Review"
# Chopper frame in Blender: forward -Y, left +X, up +Z.
VIEWS = {"q": (.8, -1.0, .35), "side": (-1.0, 0, .06), "rear": (-.6, 1.0, .25), "front": (.12, -1.0, .12)}
COCKPIT_VIEW = (.75, -1.0, .45)


def tris(obj):
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


def shoot(scene, holder, centre, distance, direction, path, lens=50):
    camera, aim = scene.camera, bpy.data.objects["PF Aim"]
    offset = holder.matrix_world.to_3x3() @ Vector(direction).normalized()
    aim.location = centre
    camera.location = centre + offset * distance
    camera.data.type = "PERSP"
    camera.data.lens = lens
    build._render(scene, str(path))


def eye_of(spec):
    """The pilot's eye (Unity space) for maker bodies, as parts.cockpit finds it; None for the rugged bodies."""
    from partforge import blackline, switchyard, switchyard_mk2, switchyard_mk3
    body = spec.get("body")
    for module in (blackline, switchyard_mk3, switchyard_mk2, switchyard):
        if body in module.BODIES:
            return Vector(module.EYES[body][0])
    if body in sleek.BODIES:
        return Vector(sleek.cockpit_eye(spec)[0])
    return None


def review(style_name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    state = build.generate(styles.get(style_name))
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 32
    scene.render.resolution_x, scene.render.resolution_y = 1280, 800
    scene.render.image_settings.file_format = "JPEG"
    scene.camera = bpy.data.objects["PF Camera"]
    bpy.data.collections[build.MODULES_COLLECTION].hide_render = True
    report = []
    for index, spec in enumerate(state.specs):
        name = spec["name"]
        part, obj = state.built[f"Chassis_{name}"]
        holder = state.shown[index]
        for other in state.shown:
            build._set_render_visible([other], other is holder)
        bpy.context.view_layer.update()
        corners = build._world_corners(holder)
        centre = sum(corners, Vector()) / len(corners)
        radius = max((c - centre).length for c in corners)
        stem = f"{style_name}_{name.lower()}"
        for tag, direction in VIEWS.items():
            shoot(scene, holder, centre, radius * 2.3, direction, OUT / f"{stem}_{tag}.jpg")
        eye = eye_of(spec)
        cockpit = state.built.get(f"Cockpit_{name}")
        target = holder.matrix_world @ build.to_blender(tuple(eye)) if eye is not None else \
            centre + holder.matrix_world.to_3x3() @ Vector((0, -radius * .35, radius * .1))
        shoot(scene, holder, target, radius * .95, COCKPIT_VIEW, OUT / f"{stem}_cockpit.jpg", lens=55)
        legs = [c for c in obj.children if c.type == "MESH"]
        size = Vector(holder.dimensions)
        report.append(dict(name=name, body=spec.get("body"), maker=spec.get("maker", ""), hull_tris=tris(obj),
                           gear_tris=sum(tris(c) for c in legs),
                           cockpit_tris=tris(cockpit[1]) if cockpit else 0, sockets=len(part.sockets),
                           size_m=[round(v, 2) for v in (size.x, size.y, size.z)]))
    (OUT / f"{style_name}.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["switchyard_mk3"]
    for name in names:
        review(name)


main()
