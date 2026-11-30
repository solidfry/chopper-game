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
from uuid import uuid4
from pathlib import Path

import addon_utils
import bpy
import numpy as np
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[2]
TEXTURES = ROOT / "Assets" / "Chopper" / "Art" / "Kits" / "Kit02" / "Textures"
LIBRARY_ROOT = ROOT / "Tools" / "PartForge" / "cache" / "MaterialWorks"
LIBRARY = LIBRARY_ROOT / "2K"
CACHED_MASKS = LIBRARY_ROOT / "masks"
PREVIEWS = ROOT / "Tools" / "PartForge" / "previews" / "Kit02" / "materialworks"
BLEND_OUT = ROOT / "Tools" / "PartForge" / "blend" / "Kit02_MaterialWorks.blend"


def _write_grey(source: Path, target: Path, channel: int, invert: bool = False) -> None:
    """Split one channel from the Unity MetalSmooth map into a MaterialWorks greyscale map."""
    image = bpy.data.images.load(str(source), check_existing=False)
    image.alpha_mode = "CHANNEL_PACKED"
    image.colorspace_settings.name = "Non-Color"
    values = np.empty(image.size[0] * image.size[1] * 4, dtype=np.float32)
    image.pixels.foreach_get(values)
    values = values.reshape(-1, 4)[:, channel]
    if invert:
        values = 1.0 - values
    pixels = np.stack((values, values, values, np.ones_like(values)), axis=1).ravel()
    output = bpy.data.images.new(target.name, image.size[0], image.size[1], alpha=False)
    output.colorspace_settings.name = "Non-Color"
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

    if addon_utils.enable("MaterialWorks") is None:
        raise RuntimeError("Blender could not load the MaterialWorks add-on. Check its installation in Blender 5.2.")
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
        "DENTS": dict(scale=1.65, blend=0.28, normal=0.55, mask=0.34),
        "SCRATCHES": dict(scale=1.35, blend=0.34, normal=0.72, mask=0.58),
        "EDGEWEAR": dict(scale=1.0, blend=0.22, normal=0.32, mask=0.5),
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


def _cache_wear_masks(material):
    """Copy MaterialWorks' authored masks to a small, packed review set."""
    CACHED_MASKS.mkdir(parents=True, exist_ok=True)
    paths = {}
    for layer in material.materialworks.layer[0].wear:
        image = layer.mask.image
        if not image:
            raise RuntimeError(f"MaterialWorks wear layer {layer.name} has no mask image")
        copy = image.copy()
        copy.scale(1024, 1024)
        target = CACHED_MASKS / f"{layer.material.lower()}_mask.png"
        copy.filepath_raw = str(target)
        copy.file_format = "PNG"
        copy.save()
        paths[layer.material] = target
        bpy.data.images.remove(copy)
    return paths


def _texture(nodes, links, path, label, vector=None, non_color=False, box_projection=False):
    image = bpy.data.images.load(str(path), check_existing=True)
    if non_color:
        image.colorspace_settings.name = "Non-Color"
    node = nodes.new("ShaderNodeTexImage")
    node.label = label
    node.image = image
    node.interpolation = "Linear"
    node.extension = "REPEAT"
    if box_projection:
        node.projection = "BOX"
        node.projection_blend = 0.25
    if vector is not None:
        links.new(vector, node.inputs["Vector"])
    return node


def _math(nodes, links, operation, a, b=None, value=None, label=""):
    node = nodes.new("ShaderNodeMath")
    node.operation = operation
    node.label = label
    if isinstance(a, bpy.types.NodeSocket):
        links.new(a, node.inputs[0])
    elif hasattr(a, "outputs"):
        links.new(a.outputs[0], node.inputs[0])
    else:
        node.inputs[0].default_value = a
    if b is not None:
        if isinstance(b, bpy.types.NodeSocket):
            links.new(b, node.inputs[1])
        elif hasattr(b, "outputs"):
            links.new(b.outputs[0], node.inputs[1])
        else:
            node.inputs[1].default_value = b
    elif value is not None:
        node.inputs[1].default_value = value
    return node


def _make_eevee_material(name, stem, masks, *, color, color_strength, wear,
                         bare_roughness=0.62, mask_scale=2.2, metal_wear=0.35, colour_wear=0.25):
    """Eevee PBR bridge using MaterialWorks' authored wear masks as the wear source."""
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    material.use_fake_user = True
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    nodes.clear()

    output = nodes.new("ShaderNodeOutputMaterial")
    output.location = (900, 80)
    principled = nodes.new("ShaderNodeBsdfPrincipled")
    principled.location = (620, 80)
    links.new(principled.outputs[0], output.inputs["Surface"])

    coordinates = nodes.new("ShaderNodeTexCoord")
    coordinates.location = (-1050, 240)
    atlas = nodes.new("ShaderNodeUVMap")
    atlas.uv_map = "UVMap"
    atlas.location = (-1050, 500)
    base_colour = _texture(nodes, links, TEXTURES / f"{stem}_factory_Colour.png",
                           "Factory Colour", atlas.outputs["UV"])
    base_colour.location = (-800, 420)
    base_normal = _texture(nodes, links, TEXTURES / f"{stem}_Normal.png",
                           "Factory Normal", atlas.outputs["UV"], non_color=True)
    base_normal.location = (-800, 180)
    metal_smooth = _texture(nodes, links, TEXTURES / f"{stem}_factory_MetalSmooth.png",
                            "Factory Metal Smooth", atlas.outputs["UV"], non_color=True)
    metal_smooth.location = (-800, -40)
    occlusion = _texture(nodes, links, TEXTURES / f"{stem}_Occlusion.png",
                         "Factory Occlusion", atlas.outputs["UV"], non_color=True)
    occlusion.location = (-800, -170)
    skin_mask = _texture(nodes, links, TEXTURES / f"{stem}_SkinMask.png",
                         "PartForge Skin Mask", atlas.outputs["UV"], non_color=True)
    skin_mask.location = (-800, -300)

    for texture in (metal_smooth, skin_mask):
        texture.image.alpha_mode = "CHANNEL_PACKED"
    emission = _texture(nodes, links, TEXTURES / f"{stem}_Emission.png",
                        "Factory Emission", atlas.outputs["UV"])
    emission.location = (-800, 670)
    links.new(emission.outputs["Color"], principled.inputs["Emission Color"])
    principled.inputs["Emission Strength"].default_value = 4.0

    skin_channels = nodes.new("ShaderNodeSeparateColor")
    skin_channels.location = (-540, -300)
    links.new(skin_mask.outputs["Color"], skin_channels.inputs["Color"])
    paint_rg = _math(nodes, links, "MAXIMUM", skin_channels.outputs["Red"],
                     skin_channels.outputs["Green"], label="Armour and Panels")
    paint_rg.location = (-300, -280)
    paint_mask = _math(nodes, links, "MAXIMUM", paint_rg, skin_channels.outputs["Blue"],
                       label="Painted Armour Mask")
    paint_mask.location = (-80, -280)

    ao_range = nodes.new("ShaderNodeMapRange")
    ao_range.label = "Runtime AO Remap"
    ao_range.location = (-520, -110)
    ao_range.inputs["From Min"].default_value = 0.35
    ao_range.inputs["From Max"].default_value = 1.0
    ao_range.inputs["To Min"].default_value = 0.72
    ao_range.inputs["To Max"].default_value = 1.0
    ao_range.clamp = True
    links.new(occlusion.outputs["Color"], ao_range.inputs["Value"])

    ao_colour = nodes.new("ShaderNodeMixRGB")
    ao_colour.blend_type = "MULTIPLY"
    ao_colour.label = "Factory AO"
    ao_colour.location = (-620, 300)
    ao_colour.inputs[0].default_value = 1.0
    links.new(base_colour.outputs["Color"], ao_colour.inputs[1])
    links.new(ao_range.outputs["Result"], ao_colour.inputs[2])

    tint = nodes.new("ShaderNodeMixRGB")
    tint.blend_type = "MIX"
    tint.label = "Cosmetic Tint"
    tint.location = (45, 420)
    # Carry the factory panel lighting and markings into the replacement paint.
    luminance = nodes.new("ShaderNodeRGBToBW")
    luminance.location = (-360, 700)
    links.new(ao_colour.outputs["Color"], luminance.inputs["Color"])
    tone = _math(nodes, links, "SQRT", luminance, label="Panel Tone")
    tone.location = (-160, 700)
    pigment = nodes.new("ShaderNodeVectorMath")
    pigment.operation = "SCALE"
    pigment.label = "Shaded Paint"
    pigment.location = (40, 700)
    pigment.inputs[0].default_value = color
    links.new(tone.outputs[0], pigment.inputs["Scale"])
    links.new(pigment.outputs["Vector"], tint.inputs[2])
    links.new(ao_colour.outputs["Color"], tint.inputs[1])
    tint_factor = _math(nodes, links, "MULTIPLY", paint_mask, color_strength, label="Tint Painted Armour")
    tint_factor.location = (120, -360)
    links.new(tint_factor.outputs[0], tint.inputs[0])

    channels = nodes.new("ShaderNodeSeparateColor")
    channels.location = (-540, -20)
    links.new(metal_smooth.outputs["Color"], channels.inputs["Color"])
    roughness = _math(nodes, links, "SUBTRACT", 1.0, metal_smooth.outputs["Alpha"], label="Smoothness to Roughness")
    roughness.location = (-300, -70)
    metal_wear_mask = _math(nodes, links, "MULTIPLY", channels.outputs["Red"], metal_wear,
                            label="Metal Surface Mask")
    metal_wear_mask.location = (-300, -150)
    wearable_mask = _math(nodes, links, "MAXIMUM", paint_mask, metal_wear_mask,
                          label="Paint and Metal Wear Mask")
    wearable_mask.location = (120, -420)

    mapping = nodes.new("ShaderNodeMapping")
    mapping.location = (-1040, -300)
    mapping.inputs["Scale"].default_value = (mask_scale, mask_scale, mask_scale)
    links.new(coordinates.outputs["Object"], mapping.inputs["Vector"])

    weights = {"DENTS": 0.28, "SCRATCHES": 1.25, "EDGEWEAR": 0.35}
    weighted = []
    for index, (wear_name, weight) in enumerate(weights.items()):
        texture = _texture(nodes, links, masks[wear_name], f"MaterialWorks {wear_name}",
                           mapping.outputs["Vector"], non_color=True, box_projection=True)
        texture.location = (-800, -180 - index * 210)
        weighted.append(_math(nodes, links, "MULTIPLY", texture.outputs["Color"], weight,
                              label=f"{wear_name.title()} Weight"))
        weighted[-1].location = (-520, -180 - index * 210)

    wear_a = _math(nodes, links, "ADD", weighted[0], weighted[1], label="Dents and Scratches")
    wear_a.location = (-280, -220)
    skin_wear = _texture(nodes, links, TEXTURES / f"{stem}_SkinWear.png",
                         "PartForge Chip Threshold", atlas.outputs["UV"], non_color=True)
    skin_wear.image.alpha_mode = "CHANNEL_PACKED"
    skin_wear.location = (-800, -960)
    edges = _math(nodes, links, "SUBTRACT", 1.0, skin_wear.outputs["Alpha"], label="Chip Prone Edges")
    edges.location = (-520, -960)
    edge_wear = _math(nodes, links, "MULTIPLY", weighted[2], edges, label="Edge Wear Placement")
    edge_wear.location = (-280, -800)
    wear_b = _math(nodes, links, "ADD", wear_a, edge_wear, label="MaterialWorks Wear")
    wear_b.location = (-80, -220)
    wear_factor = _math(nodes, links, "MULTIPLY", wear_b, wear, label="Wear Amount")
    wear_factor.location = (120, -220)
    wear_clamped = _math(nodes, links, "MINIMUM", wear_factor, 0.76, label="Clamp Wear")
    wear_clamped.location = (300, -220)
    wear_masked = _math(nodes, links, "MULTIPLY", wear_clamped, wearable_mask,
                        label="Wear Paint and Metal Only")
    wear_masked.location = (480, -260)
    wear_colour = _math(nodes, links, "MULTIPLY", wear_masked, colour_wear,
                        label="Exposed Metal Colour")
    wear_colour.location = (660, -300)

    bare_colour = nodes.new("ShaderNodeMixRGB")
    bare_colour.blend_type = "MIX"
    bare_colour.label = "Exposed Metal"
    bare_colour.location = (250, 420)
    bare_colour.inputs[2].default_value = (0.2, 0.19, 0.16, 1.0)
    links.new(wear_colour.outputs[0], bare_colour.inputs[0])
    links.new(tint.outputs["Color"], bare_colour.inputs[1])
    links.new(bare_colour.outputs["Color"], principled.inputs["Base Color"])

    metal_mix = nodes.new("ShaderNodeMixRGB")
    metal_mix.blend_type = "MIX"
    metal_mix.location = (250, -40)
    metal_mix.inputs[2].default_value = (0.88, 0.88, 0.88, 1.0)
    links.new(wear_masked.outputs[0], metal_mix.inputs[0])
    links.new(channels.outputs["Red"], metal_mix.inputs[1])
    links.new(metal_mix.outputs["Color"], principled.inputs["Metallic"])

    rough_mix = nodes.new("ShaderNodeMixRGB")
    rough_mix.blend_type = "MIX"
    rough_mix.location = (250, -120)
    rough_mix.inputs[2].default_value = (bare_roughness,) * 3 + (1.0,)
    links.new(wear_masked.outputs[0], rough_mix.inputs[0])
    links.new(roughness.outputs[0], rough_mix.inputs[1])
    links.new(rough_mix.outputs["Color"], principled.inputs["Roughness"])

    base_normal_map = nodes.new("ShaderNodeNormalMap")
    base_normal_map.uv_map = "UVMap"
    base_normal_map.location = (-260, 180)
    links.new(base_normal.outputs["Color"], base_normal_map.inputs["Color"])
    wear_bump = nodes.new("ShaderNodeBump")
    wear_bump.invert = True
    wear_bump.location = (300, 180)
    wear_bump.inputs["Strength"].default_value = 0.14
    wear_bump.inputs["Distance"].default_value = 0.025
    links.new(wear_masked.outputs[0], wear_bump.inputs["Height"])
    links.new(base_normal_map.outputs["Normal"], wear_bump.inputs["Normal"])
    links.new(wear_bump.outputs["Normal"], principled.inputs["Normal"])
    return material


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
    camera.data.lens = 54 if close else 36
    camera.data.shift_x = 0.0 if close else -0.07
    camera.data.shift_y = 0.0 if close else -0.05


def _render(directory: Path, name: str, *, close=False) -> None:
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
    scene.render.filepath = str(directory / f"{name}.jpg")
    bpy.ops.render.render(write_still=True)


def _comparison_sheet(directory, name, tiles, width):
    """Assemble the rendered JPEGs in display space, without a second AgX pass."""
    sheet = bpy.data.scenes.new(name)
    try:
        height = width * 9 // 16
        header = 60
        sheet.render.resolution_x = width * len(tiles)
        sheet.render.resolution_y = height + header
        sheet.render.resolution_percentage = 100
        sheet.view_settings.view_transform = "Standard"
        sheet.sequencer_colorspace_settings.name = "sRGB"
        sheet.render.image_settings.file_format = "JPEG"
        sheet.render.image_settings.quality = 92
        sheet.render.filepath = str(directory / f"{name}.jpg")
        strips = sheet.sequence_editor_create().strips
        for index, (frame, label) in enumerate(tiles):
            image = strips.new_image(frame, str(directory / f"gunship_{frame}_eevee.jpg"),
                                     channel=index + 1, frame_start=1, fit_method="ORIGINAL")
            image.transform.scale_x = image.transform.scale_y = width / 1440
            image.transform.offset_x = (index + 0.5 - len(tiles) / 2) * width
            image.transform.offset_y = -header / 2
            caption = strips.new_effect(label, "TEXT", channel=len(tiles) + index + 1,
                                        frame_start=1, length=1)
            caption.text = label
            caption.font_size = 30
            caption.location = ((index + 0.5) / len(tiles), (height + header / 2) / (height + header))
        bpy.ops.render.render(scene=sheet.name, write_still=True)
    finally:
        bpy.data.scenes.remove(sheet)


def _pack_materialworks_images() -> None:
    cache_root = str(LIBRARY_ROOT).lower()
    for image in bpy.data.images:
        if image.source != "FILE" or not image.filepath:
            continue
        path = bpy.path.abspath(image.filepath)
        if path.lower().startswith(cache_root) and not image.packed_file:
            image.pack()


def _build(directory: Path) -> None:
    window, scene_props = _prepare_library()
    _render(directory, "gunship_before_eevee")
    gunship = bpy.data.objects["Show_Gunship"]

    modules = _add_material(window, scene_props, gunship, "MODULESFACTORY", "MW_Kit02_Modules")
    _add_wear_stack(modules, wear=0.72, edge_radius=0.022)
    _set_finish(modules, color=(0.075, 0.085, 0.095), color_strength=0.0, roughness=0.72)
    masks = _cache_wear_masks(modules)
    modules_bridge = _make_eevee_material(
        "MW_Eevee_Modules", "Kit02_Modules", masks, color=(0.075, 0.085, 0.095),
        color_strength=0.0, wear=0.55, bare_roughness=0.5, mask_scale=2.4,
        metal_wear=0.55, colour_wear=0.35)
    weapon_bridge = _make_eevee_material(
        "MW_Eevee_WeaponSteel", "Kit02_Modules", masks, color=(0.075, 0.085, 0.095),
        color_strength=0.0, wear=0.58, bare_roughness=0.38, mask_scale=3.2,
        metal_wear=0.9, colour_wear=0.5)
    ordnance_bridge = _make_eevee_material(
        "MW_Eevee_OrdnanceMetal", "Kit02_Modules", masks, color=(0.075, 0.085, 0.095),
        color_strength=0.0, wear=0.5, bare_roughness=0.48, mask_scale=2.8,
        metal_wear=0.7, colour_wear=0.45)
    engine_bridge = _make_eevee_material(
        "MW_Eevee_EngineMetal", "Kit02_Modules", masks, color=(0.075, 0.085, 0.095),
        color_strength=0.0, wear=0.7, bare_roughness=0.45, mask_scale=2.8,
        metal_wear=0.75, colour_wear=0.45)
    rotor_bridge = _make_eevee_material(
        "MW_Eevee_RotorMetal", "Kit02_Modules", masks, color=(0.075, 0.085, 0.095),
        color_strength=0.0, wear=0.45, bare_roughness=0.42, mask_scale=3.0,
        metal_wear=0.55, colour_wear=0.4)
    utility_bridge = _make_eevee_material(
        "MW_Eevee_UtilityMetal", "Kit02_Modules", masks, color=(0.075, 0.085, 0.095),
        color_strength=0.0, wear=0.5, bare_roughness=0.46, mask_scale=2.6,
        metal_wear=0.55, colour_wear=0.35)
    for obj in _module_objects():
        if "_Nose" in obj.name:
            material = weapon_bridge
        elif "_Pylon" in obj.name:
            material = ordnance_bridge
        elif "_Engine" in obj.name:
            material = engine_bridge
        elif "_Rotor" in obj.name:
            material = rotor_bridge
        elif "_Utility" in obj.name:
            material = utility_bridge
        else:
            material = modules_bridge
        _assign_material(obj, material)

    factory = _add_material(window, scene_props, gunship, "GUNSHIPFACTORY", "MW_Kit02_Gunship_Factory")
    _add_wear_stack(factory, wear=0.85)
    _set_finish(factory, color=(0.105, 0.135, 0.085), color_strength=0.0, roughness=0.88)
    factory_bridge = _make_eevee_material(
        "MW_Eevee_Gunship_Factory", "Kit02_Gunship", masks, color=(0.105, 0.135, 0.085),
        color_strength=0.0, wear=0.85, bare_roughness=0.62, mask_scale=3.2,
        metal_wear=0.35, colour_wear=0.18)

    desert = _add_material(window, scene_props, gunship, "GUNSHIPFACTORY", "MW_Kit02_Gunship_Desert")
    _add_wear_stack(desert, wear=1.1, edge_radius=0.038)
    _set_finish(desert, color=(0.78, 0.53, 0.29), color_strength=0.55, roughness=0.92)
    desert_bridge = _make_eevee_material(
        "MW_Eevee_Gunship_Desert", "Kit02_Gunship", masks, color=(0.78, 0.53, 0.29),
        color_strength=0.55, wear=1.1, bare_roughness=0.68, mask_scale=3.4,
        metal_wear=0.3, colour_wear=0.2)

    night = _add_material(window, scene_props, gunship, "GUNSHIPFACTORY", "MW_Kit02_Gunship_NightCity")
    _add_wear_stack(night, wear=0.75, edge_radius=0.026)
    _set_finish(night, color=(0.072, 0.11, 0.19), color_strength=0.7, roughness=0.62)
    night_bridge = _make_eevee_material(
        "MW_Eevee_Gunship_NightCity", "Kit02_Gunship", masks, color=(0.072, 0.11, 0.19),
        color_strength=0.7, wear=0.75, bare_roughness=0.52, mask_scale=3.0,
        metal_wear=0.32, colour_wear=0.18)

    _apply_skin(factory_bridge)
    _render(directory, "gunship_factory_eevee")
    _apply_skin(desert_bridge)
    _render(directory, "gunship_desert_eevee")
    _apply_skin(night_bridge)
    _render(directory, "gunship_night_city_eevee")
    _apply_skin(factory_bridge)
    _render(directory, "gunship_material_detail_eevee", close=True)

    _comparison_sheet(directory, "materialworks_before_after",
                      [("before", "PartForge factory"), ("factory", "MaterialWorks factory")], 1440)
    _comparison_sheet(directory, "skin_variants_check",
                      [("factory", "Factory"), ("desert", "Desert"), ("night_city", "Night City")], 960)
    _aim_camera()
    for obj in bpy.context.view_layer.objects:
        if obj.type == "MESH":
            obj.hide_set(obj.hide_render)
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            view = area.spaces.active
            view.region_3d.view_perspective = "CAMERA"
            view.overlay.show_overlays = False
            view.shading.type = "RENDERED"
    bpy.context.scene.render.filepath = "//../previews/Kit02/materialworks/gunship_factory_eevee.jpg"
    _pack_materialworks_images()
    BLEND_OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT), compress=True)
    print(f"MaterialWorks review saved: {BLEND_OUT}")


def main() -> None:
    PREVIEWS.mkdir(parents=True, exist_ok=True)
    directory = PREVIEWS / f".review-{uuid4().hex}"
    directory.mkdir()
    try:
        _build(directory)
        for preview in directory.glob("*.jpg"):
            preview.replace(PREVIEWS / preview.name)
    finally:
        shutil.rmtree(directory)
    print(f"Eevee renders: {PREVIEWS}")


if __name__ == "__main__":
    main()
