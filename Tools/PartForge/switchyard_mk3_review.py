"""Generate, bake and photograph all four Switchyard Mk III chassis; save an editable showroom scene."""
from pathlib import Path
import sys
from tempfile import gettempdir

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from partforge import build, styles, ui

OUT = HERE / "previews" / "SwitchyardMkIII"
FRONT = (-.95, -1, .40)
REAR = (1, .52, .44)


def displayed(obj, rotor):
    if obj.parent is None:
        return True
    fitting = obj.name.removeprefix(obj.parent.name + "_")
    armed = obj.parent.name in ("Show_Gunship", "Show_Assault") and fitting.startswith(("Nose", "Turret"))
    return armed or fitting.startswith(("GEAR", "Pylon")) or (rotor and fitting.startswith("Rotor"))


def frame(scene, holder, direction, rotor):
    offset = Vector(direction).normalized()
    right = Vector((0, 0, 1)).cross(offset).normalized()
    up = offset.cross(right)
    bpy.context.view_layer.update()
    points = [obj.matrix_world @ v.co for obj in [holder, *holder.children]
              if obj.type == "MESH" and displayed(obj, rotor) for v in obj.data.vertices]
    edges = [(min(p.dot(axis) for p in points), max(p.dot(axis) for p in points)) for axis in (right, up)]
    aim = holder.location.copy()
    for axis, (lo, hi) in zip((right, up), edges):
        aim += axis * ((lo + hi) / 2 - aim.dot(axis))
    aspect = scene.render.resolution_x / scene.render.resolution_y
    bpy.data.objects["PF Aim"].location = aim
    camera = scene.camera
    camera.location = aim + offset * 20
    camera.data.type = "ORTHO"
    camera.data.sensor_fit = "HORIZONTAL"
    camera.data.ortho_scale = max(edges[0][1] - edges[0][0], (edges[1][1] - edges[1][0]) * aspect) * 1.19


def photograph(scene, holder, path, direction, rotor):
    for obj in bpy.data.collections[build.CHOPPERS_COLLECTION].objects:
        if obj.parent is None:
            obj.hide_render = obj != holder
        else:
            obj.hide_render = obj.parent != holder or not displayed(obj, rotor)
    frame(scene, holder, direction, rotor)
    build._render(scene, str(path))


def main():
    draft = "--draft" in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else False
    folder = Path(gettempdir()) / "switchyard-mk3-draft" if draft else OUT
    folder.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ui.register()
    settings = bpy.context.scene.partforge
    ui.load_style(settings, styles.get("switchyard_mk3"), "switchyard_mk3")
    state = ui.rebuild(settings)
    scene = bpy.context.scene
    bpy.data.collections[build.MODULES_COLLECTION].hide_render = True
    bpy.data.collections[build.MODULES_COLLECTION].hide_viewport = True
    floor = bpy.data.materials.new("Switchyard Mk III showroom floor")
    floor.use_nodes = True
    bsdf = floor.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (.026, .030, .035, 1)
    bsdf.inputs["Roughness"].default_value = .41
    bpy.data.objects["PF Ground"].data.materials[0] = floor
    key, fill, rim, top = [bpy.data.lights[name] for name in ("PF Key", "PF Fill", "PF Rim", "PF Top")]
    key.energy, key.color = 2.8, (1.0, .83, .65)
    fill.energy, fill.color = .68, (.57, .77, 1.0)
    rim.energy, rim.color = 2.1, (.53, .83, 1.0)
    top.energy = .39
    scene.world.node_tree.nodes.get("Background").inputs["Strength"].default_value = .67
    scene.render.resolution_x, scene.render.resolution_y = (720, 480) if draft else (1440, 960)
    # A long reflection reveals the glazing break across the windshield of each aircraft.
    for holder in state.shown:
        source = bpy.data.lights.new("Switchyard Mk III stripbox", "AREA")
        source.shape = "RECTANGLE"
        source.size, source.size_y, source.energy = 5.4, 1.20, 810
        lamp = bpy.data.objects.new(source.name, source)
        scene.collection.objects.link(lamp)
        lamp.location = holder.location + Vector((-2.8, -3.6, 5.2))
        lamp.rotation_euler = (holder.location - lamp.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.image_settings.quality = 95
    scene.cycles.samples = 8 if draft else 24
    for spec, holder in zip(state.specs, state.shown):
        name, body = spec["name"], spec["body"]
        part, obj = state.built["Chassis_"+name]
        interior = state.built["Cockpit_"+name][1]
        tree = BVHTree.FromPolygons([v.co for v in obj.data.vertices], [p.vertices[:] for p in obj.data.polygons])
        # Test rays against the finished geometry from each cockpit vertex in local Blender space.
        misses = sum(any(tree.ray_cast(v.co, direction)[0] is None for direction in
                         ((0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0), (0, 1, 0))) for v in interior.data.vertices)
        print(body, "cockpit vertices outside (ray test)", misses, "hull tris", build._triangles(obj), flush=True)
        if not draft:
            build.bake_chassis_preview(state, name)
            for node in obj.data.materials[0].node_tree.nodes:
                if node.type == "TEX_IMAGE" and not node.image.packed_file:
                    node.image.pack()
        holder.location.z = -part.ground
        holder.rotation_euler.z = 0
        photograph(scene, holder, folder / f"{body}.jpg", FRONT, rotor=False)
        photograph(scene, holder, folder / f"{body}_rotor.jpg", REAR, rotor=True)
        if body == "lockgate_mk3":
            photograph(scene, holder, folder / "lockgate_fitted.jpg", (-.83, -1, .30), rotor=True)
    if draft:
        return
    # Open on the Lockgate's loaded rear view. All four aircraft are available in the showroom.
    for obj in bpy.data.collections[build.CHOPPERS_COLLECTION].objects:
        obj.hide_render = obj.parent is not None and not displayed(obj, rotor=True)
        obj.hide_viewport = obj.hide_render
    frame(scene, state.shown[2], REAR, rotor=True)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.overlay.show_overlays = False
                area.spaces.active.shading.type = "MATERIAL"
    build.save_blend(str(HERE / "blend" / "SwitchyardMkIII.blend"))


if __name__ == "__main__":
    main()
