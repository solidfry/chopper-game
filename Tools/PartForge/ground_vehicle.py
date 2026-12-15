"""
Renders the ground vehicles (hull + the pad turret's head and guns) to previews/<kit>/ground_*.jpg, and can put one new
part into the game's kit without a new bake of the kit.
    blender --background --python-exit-code 1 --python ground_vehicle.py -- [--style dystopia] [--samples 32] [--export 1]
--export 1: writes Prop_AA_Hull with the palette material (texture set "Palette") and its manifest entry; nothing else of the
kit changes. A full kit export later bakes it into the module texture set like the other props.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from partforge import build, modules, styles, texture  # noqa: E402
from partforge.geo import to_blender  # noqa: E402

NEW_PARTS = ("Prop_AA_Hull",)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    options = dict(zip(argv[::2], argv[1::2]))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    state = build.generate(styles.get(options.get("--style", "dystopia")))
    for name in NEW_PARTS:
        print("triangles", name, build._triangles(state.built[name][1]))
    if options.get("--export", "0") not in ("0", ""):
        export(state, os.path.join(HERE, "..", "..", "Assets", "Chopper", "Art", "Kits", state.kit))
    render(state, int(options.get("--samples", 32)))
    print("done")


def export(state, folder):
    path = os.path.join(folder, f"{state.kit}.manifest.json")
    with open(path) as handle:
        manifest = json.load(handle)
    collection = bpy.data.collections[build.EXPORT_COLLECTION]
    collection.hide_viewport = False
    for name in NEW_PARTS:
        part, obj = state.built[name]
        build._export_fbx(obj, os.path.abspath(os.path.join(folder, "Models", f"{name}.fbx")))
        entry = {"name": name, "file": f"Models/{name}.fbx", "kind": part.kind, "slot": part.slot,
                 "moduleIds": part.module_ids, "triangles": build._triangles(obj), "textureSet": texture.PALETTE_SET,
                 "sockets": [], "gear": []}
        manifest["parts"] = [p for p in manifest["parts"] if p["name"] != name] + [entry]
    collection.hide_viewport = True
    with open(path, "w") as handle:
        json.dump(manifest, handle, indent=2)


def render(state, samples):
    scene = bpy.context.scene
    scene.cycles.samples = samples
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    out_dir = os.path.join(HERE, "previews", state.kit)
    os.makedirs(out_dir, exist_ok=True)

    export_collection = bpy.data.collections[build.EXPORT_COLLECTION]
    export_collection.hide_render = False
    export_collection.hide_viewport = False
    for _part, obj in state.built.values():
        obj.hide_render = True
        for child in obj.children:
            child.hide_render = True
    for name in (build.CHOPPERS_COLLECTION, build.MODULES_COLLECTION):
        for obj in bpy.data.collections[name].objects:
            obj.hide_render = True

    # The truck as the game puts it together: head on the ring, guns on the head, aimed up and to the side.
    yaw = Matrix.Rotation(math.radians(-35), 4, "Z")
    pitch = Matrix.Rotation(math.radians(-28), 4, "X")
    ring = Matrix.Translation(to_blender((0, modules.AA_YAW_HEIGHT, modules.AA_YAW_Z)))
    cradle = Matrix.Translation(to_blender((0, modules.TURRET_PITCH_HEIGHT, 0)))
    poses = {"Prop_AA_Hull": Matrix(), "Prop_Turret_Head": ring @ yaw, "Prop_Turret_Guns": ring @ yaw @ cradle @ pitch}
    for name, pose in poses.items():
        obj = state.built[name][1]
        obj.hide_render = False
        obj.matrix_world = pose

    camera = bpy.data.objects["PF Camera"]
    for constraint in list(camera.constraints):
        camera.constraints.remove(constraint)
    scene.camera = camera
    camera.data.lens = 45
    target = Vector((0, 0, 1.4))
    # Blender -Y is the nose (+z in Unity).
    for label, eye in (("front", (-6.5, -9.5, 3.4)), ("side", (12.5, 0.4, 2.0)), ("rear", (7.0, 9.5, 5.0)), ("above", (-9, -10, 14))):
        camera.location = Vector(eye)
        camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
        build._render(scene, os.path.join(out_dir, f"ground_aa_{label}.jpg"))


main()
