"""Build a MaterialWorks review pass for the Kit02 Gunship and render it in Eevee.

Run from the repository root with Blender 5.2 and MaterialWorks enabled:

    blender -b Tools/PartForge/blend/Kit02.blend --python-exit-code 1 \
      -P Tools/PartForge/materialworks_review.py

The script uses the project's own factory PBR maps as MaterialWorks source materials, adds a
dents / scratches / edge-wear stack, renders factory, desert and night-city variants, and saves a
packed review scene to Tools/PartForge/blend/Kit02_MaterialWorks.blend.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import addon_utils
import bpy
import numpy as np
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[2]
TEXTURES = ROOT / "Assets" / "Chopper" / "Art" / "Kits" / "Kit02" / "Textures"
LIBRARY_ROOT = ROOT / "Tools" / "PartForge" / "cache" / "MaterialWorks"
LIBRARY = LIBRARY_ROOT / "2K"
PREVIEWS = ROOT / "Tools" / "PartForge" / "previews" / "Kit02" / "materialworks"
BLEND_OUT = ROOT / "Tools" / "PartForge" / "blend" / "Kit02_MaterialWorks.blend"


def _write_grey(source: Path, target: Path, channel: int, invert: bool = False) -> None:
    """Split one channel from the Unity MetalSmooth map into a MaterialWorks greyscale map."""
    image = bpy.data.images.load(str(source), check_existing=False)
    values = np.empty(image.size[0] * image.size[1] * 4, dtype=np.float32)
    image.pixels.foreach_get(values)
    values = values.reshape(-1, 4)[:, channel]
    if invert:
        values = 1.0 - values
    pixels = np.stack((values, values, values, np.ones_like(values)), axis=1).ravel()
    output = bpy.data.images.new(target.name, image.size[0], image.size[1], alpha=False)
    output.pixels.foreach_set(pixels)
    output.filepath_raw = str(target)
    output.file_format = "PNG"
    output.save()
    bpy.data.images.remove(image)
    bpy.data.images.remove(output)


def _prepare_source(name: str, stem: str) -> None:
    folder = LIBRARY / name
    folder.mkdir(parents=True, exist_ok=True)
    for kind, filename in {
        "base_color": f"{stem}_factory_Colour.png",
        "normal": f"{stem}_Normal.png",
        "ambient_occlusion": f"{stem}_Occlusion.png",
        "emission": f"{stem}_Emission.png",
    }.items():
        shutil.copyfile(TEXTURES / filename, folder / f"{name}_{kind}.png")
    metal_smooth = TEXTURES / f"{stem}_factory_MetalSmooth.png"
    _write_grey(metal_smooth, folder / f"{name}_metallic.png", 0)
    _write_grey(metal_smooth, folder / f"{name}_roughness.png", 3, invert=True)


def _prepare_library():
    LIBRARY.mkdir(parents=True, exist_ok=True)
    _prepare_source("GunshipFactory", "Kit02_Gunship")
    _prepare_source("ModulesFactory", "Kit02_Modules")

    addon_utils.enable("MaterialWorks", default_set=True)
    from MaterialWorks.addon.prop import pref, wma
    from MaterialWorks.addon import ot

    preferences = pref()
    preferences.resolution = "2K"
    library_path = str(LIBRARY_ROOT)
    if not any(item.path == library_path for item in preferences.paths):
        item = preferences.paths.add()
        item.name = library_path
        item.path = library_path
        item.library = LIBRARY_ROOT.name
        item.type = "LIBRARY"

    window = bpy.context.window_manager.materialworks
    window.__class__.maps = {}
    bpy.ops.materialworks.refresh()
    maps = wma.categorized_maps(bpy.context)
    if not maps:
        maps = wma.categorized_maps(bpy.context)
    window.__class__.maps = maps
    scene_props = bpy.context.scene.materialworks

    # MaterialWorks' add-material operator assumes it was invoked from the N-panel and leaves
    # original_mode unset in background mode. Supply that one value and use the normal operator.
    original_execute = ot.MATERIALWORKS_OT_add_material.execute

    def execute_background(self, context):
        if not hasattr(self, "original_mode"):
            self.original_mode = context.active_object.mode
        return original_execute(self, context)

    ot.MATERIALWORKS_OT_add_material.execute = execute_background
    return window, scene_props


def _select_source(window, scene_props, source: str) -> None:
    scene_props.setting_prop = True
    scene_props.material = source
    scene_props.setting_prop = False


def _add_material(window, scene_props, obj, source: str, name: str):
    _select_source(window, scene_props, source)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    result = bpy.ops.materialworks.add_material("EXEC_DEFAULT")
    if "FINISHED" not in result:
        raise RuntimeError(f"MaterialWorks could not create {name}: {result}")
    material = obj.active_material
    material.name = name
    material.use_fake_user = True
    return material


def _add_wear_stack(material, *, wear: float, edge_radius: float = 0.032):
    base = material.materialworks.layer[0]
    base.mapping = "UV"
    base.base_color.strength = 1.0
    base.roughness.strength = 1.0
    while len(base.wear) < 3:
        result = bpy.ops.materialworks.add_layer("EXEC_DEFAULT", type="WEAR")
        if "FINISHED" not in result:
            raise RuntimeError(f"MaterialWorks could not add a wear layer: {result}")

    settings = {
        "DENTS": dict(scale=1.65, blend=0.28, normal=0.24, mask=0.12),
        "SCRATCHES": dict(scale=1.35, blend=0.34, normal=0.32, mask=0.22),
        "EDGEWEAR": dict(scale=1.0, blend=0.22, normal=0.18, mask=0.24),
    }
    for layer, wear_name in zip(base.wear, settings):
        layer.material = wear_name
        values = settings[wear_name]
        layer.scale = values["scale"]
        layer.blend = values["blend"]
        layer.normal.strength = values["normal"]
        layer.mask.strength = values["mask"] * wear
        if wear_name == "EDGEWEAR":
            layer.use_edge = True
            layer.edge_radius = edge_radius
            layer.edge_samples = 8
    # MaterialWorks rebuilds its owned group when the stack changes. Re-apply the source
    # projection afterwards so the existing PartForge UV atlas stays aligned in Eevee.
    base.mapping = "UV"
    return base


def _set_finish(material, color=None, color_strength: float = 0.0, roughness: float = 1.0):
    base = material.materialworks.layer[0]
    if color is not None:
        base.base_color.color = color
    base.base_color.color_strength = color_strength
    base.roughness.strength = roughness


def _assign_material(obj, material) -> None:
    if not obj.material_slots:
        obj.data.materials.append(material)
        return
    for slot in obj.material_slots:
        slot.link = "OBJECT"
        slot.material = material


def _gunship_objects():
    return [obj for obj in bpy.data.objects if obj.name.startswith("Show_Gunship") and obj.type == "MESH"]


def _hull_objects():
    return [obj for obj in _gunship_objects() if obj.name == "Show_Gunship" or "_GEAR_" in obj.name]


def _module_objects():
    return [obj for obj in _gunship_objects() if obj not in _hull_objects()]


def _apply_skin(material) -> None:
    for obj in _hull_objects():
        _assign_material(obj, material)


def _visible_gunship() -> None:
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        obj.hide_render = not (obj.name.startswith("Show_Gunship") or obj.name == "PF Ground")


def _aim_camera(close=False) -> None:
    scene = bpy.context.scene
    camera = bpy.data.objects["PF Camera"]
    aim = bpy.data.objects["PF Aim"]
    scene.camera = camera
    camera.data.type = "PERSP"
    holder = bpy.data.objects["Show_Gunship"]
    size = 0.9
    aim.location = holder.location + Vector((0, 0, 0.6 * size))
    offset = Vector((-6.6, -4.3, 1.0)) if close else Vector((-11, -7, 1.8))
    camera.location = holder.location + offset * size
    camera.data.lens = 54 if close else 42


def _render(name: str, *, close=False) -> None:
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1440
    scene.render.resolution_y = 810
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 92
    scene.render.film_transparent = False
    if hasattr(scene, "eevee"):
        if hasattr(scene.eevee, "taa_render_samples"):
            scene.eevee.taa_render_samples = 32
        elif hasattr(scene.eevee, "taa_samples"):
            scene.eevee.taa_samples = 32
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.38
    _visible_gunship()
    _aim_camera(close)
    PREVIEWS.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(PREVIEWS / f"{name}.jpg")
    bpy.ops.render.render(write_still=True)


def _pack_materialworks_images() -> None:
    cache_root = str(LIBRARY_ROOT).lower()
    for image in bpy.data.images:
        if image.source != "FILE" or not image.filepath:
            continue
        path = bpy.path.abspath(image.filepath)
        if path.lower().startswith(cache_root) and not image.packed_file:
            image.pack()


def main() -> None:
    window, scene_props = _prepare_library()
    gunship = bpy.data.objects["Show_Gunship"]

    modules = _add_material(window, scene_props, gunship, "MODULESFACTORY", "MW_Kit02_Modules")
    _add_wear_stack(modules, wear=0.72, edge_radius=0.022)
    _set_finish(modules, color=(0.075, 0.085, 0.095), color_strength=0.58, roughness=0.72)
    for obj in _module_objects():
        _assign_material(obj, modules)

    factory = _add_material(window, scene_props, gunship, "GUNSHIPFACTORY", "MW_Kit02_Gunship_Factory")
    _add_wear_stack(factory, wear=1.0)
    _set_finish(factory, color=(0.105, 0.135, 0.085), color_strength=0.72, roughness=0.88)
    _apply_skin(factory)

    desert = _add_material(window, scene_props, gunship, "GUNSHIPFACTORY", "MW_Kit02_Gunship_Desert")
    _add_wear_stack(desert, wear=1.22, edge_radius=0.038)
    _set_finish(desert, color=(0.53, 0.39, 0.23), color_strength=0.38, roughness=0.92)
    _apply_skin(desert)

    night = _add_material(window, scene_props, gunship, "GUNSHIPFACTORY", "MW_Kit02_Gunship_NightCity")
    _add_wear_stack(night, wear=0.78, edge_radius=0.026)
    _set_finish(night, color=(0.035, 0.05, 0.075), color_strength=0.5, roughness=0.62)
    _apply_skin(night)

    _apply_skin(factory)
    _render("gunship_factory_eevee")
    _apply_skin(desert)
    _render("gunship_desert_eevee")
    _apply_skin(night)
    _render("gunship_night_city_eevee")
    _apply_skin(factory)
    _render("gunship_material_detail_eevee", close=True)

    _pack_materialworks_images()
    BLEND_OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT), compress=True)
    print(f"MaterialWorks review saved: {BLEND_OUT}")
    print(f"Eevee renders: {PREVIEWS}")


if __name__ == "__main__":
    main()
