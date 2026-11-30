"""Build the Blackline chassis, audit it, and render side and three-quarter review views.

Run from the repository root with:
blender -b --python-exit-code 1 -P Tools/PartForge/blackline_materialworks.py
"""
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROLES = (("Scout", "Needle"), ("Gunship", "Harrow"), ("Assault", "Citadel"), ("Lifter", "Cargo"))
VARIANTS = {
    "wheels": ("blackline", "Blackline", HERE / "previews" / "Blackline" / "materialworks",
               "Blackline_MaterialWorks.blend"),
    "skids": ("blackline_skids", "BlacklineSkids", HERE / "previews" / "BlacklineSkids" / "materialworks",
              "BlacklineSkids_MaterialWorks.blend"),
}
sys.path.insert(0, str(HERE))

from partforge import audit, build, parts, review_finish, styles


def _visible_for(role, *, rotors):
    holder_name = f"Show_{role}"
    for obj in bpy.data.collections[build.CHOPPERS_COLLECTION].objects:
        if obj.name == holder_name:
            visible = True
        elif obj.name.startswith(holder_name + "_"):
            fitting = obj.name[len(holder_name) + 1:]
            visible = fitting.startswith(("GEAR_", "Pylon")) or (rotors and fitting.startswith("Rotor"))
        else:
            visible = False
        obj.hide_render = obj.hide_viewport = not visible
    bpy.data.collections[build.MODULES_COLLECTION].hide_render = True
    bpy.data.collections[build.MODULES_COLLECTION].hide_viewport = True
    bpy.context.view_layer.update()


def _photograph(role, name, output, *, rotors, direction, resolution=(1200, 800)):
    scene = bpy.context.scene
    holder = bpy.data.objects[f"Show_{role}"]
    _visible_for(role, rotors=rotors)
    meshes = [obj for obj in bpy.data.collections[build.CHOPPERS_COLLECTION].objects
              if not obj.hide_render and obj.type == "MESH"]
    points = [obj.matrix_world @ vertex.co for obj in meshes for vertex in obj.data.vertices]

    direction = Vector(direction).normalized()
    right = Vector((0, 0, 1)).cross(direction).normalized()
    up = direction.cross(right).normalized()
    aim = holder.location.copy()
    spans = []
    for axis in (right, up):
        projected = [point.dot(axis) for point in points]
        low, high = min(projected), max(projected)
        aim += axis * ((low + high) * .5 - aim.dot(axis))
        spans.append(high - low)

    scene.render.resolution_x, scene.render.resolution_y = resolution
    scene.render.resolution_percentage = 100
    bpy.data.objects["PF Aim"].location = aim
    scene.camera.location = aim + direction * 26
    scene.camera.data.type = "ORTHO"
    scene.camera.data.ortho_scale = max(
        spans[0], spans[1] * resolution[0] / resolution[1]) * 1.10
    scene.render.filepath = str(output / f"{name}.jpg")
    bpy.ops.render.render(write_still=True)


def _clearance_report(style, label):
    specs = build.chassis_specs(style)
    parts.use_style(style)
    items = [parts.chassis(spec, style) for spec in specs]
    items += [module for module in parts.all_modules() if module.kind == "module" and module.slot != "Prop"]
    problems = audit.run(items)
    print(f"{label} CLEARANCE AUDIT: {problems} problems across {len(items)} chassis/module parts", flush=True)
    if problems:
        raise RuntimeError("Blackline chassis/module clearance audit failed")


def _review_variant(variant):
    style_name, kit, output, blend_name = VARIANTS[variant]
    output.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    style = styles.get(style_name)
    _clearance_report(style, style_name.upper())
    state = build.generate(style, kit=kit)

    template = review_finish.load_template()
    try:
        for role, _name in ROLES:
            key = f"Chassis_{role}"
            build.bake_chassis_preview(state, role)
            review_finish.apply(state.built[key][1].active_material, f"{kit}_{role}", template,
                                .58 if role == "Lifter" else .42)
    finally:
        bpy.data.materials.remove(template)

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 94
    scene.view_settings.exposure = .28
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 24
    for role, _name in ROLES:
        holder = bpy.data.objects[f"Show_{role}"]
        holder.rotation_euler.z = 0.0
        holder.location.z = -state.built[f"Chassis_{role}"][0].ground

    for role, name in ROLES:
        _photograph(role, f"{name}_side", output, rotors=False, direction=(1, .015, .075))
        _photograph(role, f"{name}_three_quarter", output, rotors=True, direction=(1, -1.08, .50))

    # Leave the saved scene framed on Cargo with its landing gear and wing-mounted pylons visible.
    _photograph("Lifter", "Cargo_review", output, rotors=True, direction=(1, -1.08, .50))
    blend = HERE / "blend" / blend_name
    build.save_blend(str(blend))
    print(f"Blackline {variant} review saved: {blend}", flush=True)
    print(f"Blackline {variant} renders: {output}", flush=True)


def main():
    requested = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variants = requested or ["wheels", "skids"]
    unknown = [variant for variant in variants if variant not in VARIANTS]
    if unknown:
        raise SystemExit(f"Unknown Blackline variant(s): {', '.join(unknown)}. Use wheels, skids, or both.")
    for variant in variants:
        _review_variant(variant)


if __name__ == "__main__":
    main()
