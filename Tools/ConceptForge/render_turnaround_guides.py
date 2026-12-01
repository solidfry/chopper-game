"""Render exact orthographic Blender guides for the ComfyUI turnaround workflow.

Run with the PartForge Kit02 file:
blender --background Tools/PartForge/blend/Kit02.blend \
  --python Tools/ConceptForge/render_turnaround_guides.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector


CLAY_GUIDE = "--clay" in sys.argv
OUTPUT_DIR = Path(__file__).resolve().parent / "output" / ("turnaround_guides_clay" if CLAY_GUIDE else "turnaround_guides")
PREFIX = "Show_Gunship"
VIEWS = {
    "front": ((0.0, -1.0, 0.0), (1024, 1024)),
    "rear": ((0.0, 1.0, 0.0), (1024, 1024)),
    "side": ((1.0, 0.0, 0.0), (1536, 768)),
    "top": ((0.0, 0.0, 1.0), (1024, 1024)),
}


def bounds(objects: list[bpy.types.Object]) -> tuple[Vector, Vector]:
    points = [obj.matrix_world @ Vector(corner) for obj in objects for corner in obj.bound_box]
    return (
        Vector((min(p.x for p in points), min(p.y for p in points), min(p.z for p in points))),
        Vector((max(p.x for p in points), max(p.y for p in points), max(p.z for p in points))),
    )


def point_at(obj: bpy.types.Object, target: Vector) -> None:
    direction = target - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def make_light(name: str, location: tuple[float, float, float], energy: float, size: float) -> None:
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.shape = "DISK"
    data.size = size
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    point_at(obj, center)


scene = bpy.context.scene
vehicle = [obj for obj in scene.objects if obj.name == PREFIX or obj.name.startswith(PREFIX + "_")]
if not vehicle:
    raise RuntimeError(f"No objects named {PREFIX}* were found in the Blender file.")

# The authored Show_* display copy is turned 35 degrees for a three-quarter
# beauty shot. Undo that presentation yaw around the rotor hub so the cameras
# are true world-axis orthographic elevations rather than accidental 3/4 views.
vehicle_body = bpy.data.objects[PREFIX]
rotor = bpy.data.objects[PREFIX + "_Rotor0"]
rotor_points = [rotor.matrix_world @ Vector(corner) for corner in rotor.bound_box]
rotor_center = sum(rotor_points, Vector()) / len(rotor_points)
display_yaw = vehicle_body.matrix_world.to_euler().z
align = (
    Matrix.Translation(rotor_center)
    @ Matrix.Rotation(-display_yaw, 4, "Z")
    @ Matrix.Translation(-rotor_center)
)
for obj in vehicle:
    obj.matrix_world = align @ obj.matrix_world

lower, upper = bounds(vehicle)
center = (lower + upper) * 0.5
dimensions = upper - lower

for obj in scene.objects:
    obj.hide_render = not (obj.name == PREFIX or obj.name.startswith(PREFIX + "_"))

world = bpy.data.worlds.new("Concept Forge World") if scene.world is None else scene.world
scene.world = world
world.use_nodes = True
background = world.node_tree.nodes.get("Background")
background.inputs["Color"].default_value = (0.055, 0.06, 0.07, 1.0)
background.inputs["Strength"].default_value = 0.45

make_light("Concept Key", (10.0, -12.0, 16.0), 1800.0, 8.0)
make_light("Concept Fill", (-12.0, -4.0, 8.0), 900.0, 7.0)
make_light("Concept Rim", (2.0, 12.0, 12.0), 1500.0, 6.0)

camera_data = bpy.data.cameras.new("Concept Turnaround Camera")
camera = bpy.data.objects.new("Concept Turnaround Camera", camera_data)
scene.collection.objects.link(camera)
scene.camera = camera
camera.data.type = "ORTHO"
camera.data.lens = 50
camera.data.dof.use_dof = False

scene.render.engine = "BLENDER_WORKBENCH" if CLAY_GUIDE else "BLENDER_EEVEE"
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
scene.render.resolution_percentage = 100
scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.look = "AgX - Medium High Contrast"
if CLAY_GUIDE:
    shading = scene.display.shading
    shading.light = "STUDIO"
    shading.color_type = "SINGLE"
    shading.single_color = (0.58, 0.61, 0.66)
    shading.show_shadows = True
    shading.show_cavity = True
    shading.cavity_type = "BOTH"
    shading.curvature_ridge_factor = 1.6
    shading.curvature_valley_factor = 1.2
    shading.background_type = "VIEWPORT"
    shading.background_color = (0.08, 0.09, 0.11)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
for view, (direction_tuple, (width, height)) in VIEWS.items():
    direction = Vector(direction_tuple)
    scene.render.resolution_x = width
    scene.render.resolution_y = height

    # The diagonal of the projected bounds keeps every blade and landing gear
    # inside frame regardless of each view's aspect ratio.
    projected_width = max(dimensions.x, 1.0)
    projected_height = max(dimensions.z, dimensions.y, 1.0)
    if view in {"front", "rear"}:
        span = max(projected_width, dimensions.z) * 1.16
    elif view == "side":
        span = max(dimensions.y, dimensions.z) * 1.10
    else:
        span = max(dimensions.x, dimensions.y) * 1.10
    camera.data.ortho_scale = span
    camera.location = center + direction * (max(dimensions.length, 25.0) * 2.8)
    point_at(camera, center)
    if view == "top":
        # Keep the nose toward the top edge of the plan view.
        camera.rotation_euler.rotate_axis("Z", math.pi)

    scene.render.filepath = str(OUTPUT_DIR / f"turnaround_{view}.png")
    bpy.ops.render.render(write_still=True)
    print(f"Rendered {scene.render.filepath}")
