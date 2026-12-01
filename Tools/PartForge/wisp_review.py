"""Render the Wisp chassis comparison in Cycles. Pass -- baseline, v2, rugged, lance, aegis, or halo."""
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from partforge import build, review_finish, styles, ui


def render(version):
    names = {"baseline": "Wisp", "v2": "Wisp", "rugged": "Scout", "lance": "Lance", "aegis": "Aegis", "halo": "Halo"}
    name = names[version]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    concept = version in ("lance", "aegis", "halo")
    style_name = "arcus_concept" if concept else "wisp_v2" if version == "v2" else "dystopia"
    style = styles.get(style_name)
    if version == "v2":
        ui.register()
        settings = bpy.context.scene.partforge
        ui.load_style(settings, style, "wisp_v2")
        state = ui.rebuild(settings)
    else:
        style["chassis"] = [next(spec for spec in build.chassis_specs(style) if spec["name"] == name)]
        if version == "baseline":
            style["arcus_arch"] = False
            style["baked_panels"] = {"profile": "legacy"}
        state = build.generate(style)
    chassis_key = f"Chassis_{name}"
    build.bake_chassis_preview(state, name)
    if version == "v2" or concept:
        template = review_finish.load_template()
        source = state.built[chassis_key][1].active_material
        review_finish.apply(source, f"{state.kit}_{name}", template, wear=.24)
        bpy.data.materials.remove(template)
    scene = bpy.context.scene
    holder = state.shown[0]
    holder.rotation_euler.z = 0
    holder.location.z = -state.built[chassis_key][0].ground
    for child in holder.children:
        if "_Rotor" in child.name:
            child.rotation_euler.z = math.radians(26)
        child.hide_render = not ("_Rotor" in child.name or "_GEAR" in child.name)
    bpy.data.collections[build.MODULES_COLLECTION].hide_render = True
    # Long softboxes give a legible reflection across the windscreen and shoulder radius.
    for name, location, size, power in (("Canopy strip", (2, -4, 6), 6, 750),
                                        ("Shoulder strip", (-3, 2, 4), 4, 500)):
        lamp = bpy.data.lights.new(name, "AREA")
        lamp.energy = power
        lamp.shape = "RECTANGLE"
        lamp.size, lamp.size_y = size, 1.4
        obj = bpy.data.objects.new(name, lamp)
        scene.collection.objects.link(obj)
        obj.location = location
        obj.rotation_euler = (Vector((0, 0, 1)) - obj.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.resolution_x, scene.render.resolution_y = 1400, 875
    floor = bpy.data.materials.new("Wisp review slate")
    floor.use_nodes = True
    floor.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.052, 0.063, 0.078, 1)
    bpy.data.objects["PF Ground"].data.materials[0] = floor
    scene.view_settings.exposure = -0.25
    scene.cycles.samples = 32
    scene.render.image_settings.quality = 95
    camera = scene.camera
    camera.data.type = "ORTHO"
    out = HERE / "previews" / "WispV2"
    out.mkdir(exist_ok=True, parents=True)
    for name, aim, direction, scale in (
        ("hero", (0, 1.0, 1.75), (1, -0.78, 0.40), 11.9),
        ("profile", (0, 1.5, 1.62), (1, 0.02, 0.14), 12.4),
        ("cockpit", (0, -0.7, 1.5), (1, -0.72, 0.32), 5.8),
    ):
        if version == "halo" and name == "cockpit":
            name, aim, direction, scale = "cargo", (0, -0.30, holder.location.z + 0.25), (1, -0.24, 0.12), 5.9
        elif concept and name != "hero":
            continue
        if concept and name == "hero":
            scale *= 1.30
        bpy.data.objects["PF Aim"].location = aim
        camera.location = Vector(aim) + Vector(direction).normalized() * 24
        camera.data.ortho_scale = scale
        if version == "v2" and name == "hero":
            for child in holder.children:
                child.hide_viewport = child.hide_render
            bpy.data.collections[build.MODULES_COLLECTION].hide_viewport = True
            for screen in bpy.data.screens:
                for area in screen.areas:
                    if area.type == "VIEW_3D":
                        area.spaces.active.region_3d.view_perspective = "CAMERA"
                        area.spaces.active.overlay.show_overlays = False
                        area.spaces.active.shading.type = "MATERIAL"
            scene.render.filepath = "//../previews/WispV2/v2_hero.jpg"
            for node in state.built[chassis_key][1].data.materials[0].node_tree.nodes:
                if node.type == "TEX_IMAGE" and not node.image.packed_file:
                    node.image.pack()
            build.save_blend(str(HERE / "blend" / "WispV2.blend"))
        build._render(scene, str(out / f"{version}_{name}.jpg"))
    part, obj = state.built[chassis_key]
    print("Chassis triangles", build._triangles(obj), "sockets", len(part.sockets), flush=True)


if __name__ == "__main__":
    render(sys.argv[sys.argv.index("--") + 1])
