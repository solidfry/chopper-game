"""Apply the packed MaterialWorks factory graph to a matching PartForge showroom atlas."""
from pathlib import Path

import bpy


def load_template():
    path = Path(__file__).resolve().parents[1] / "blend" / "Kit02_MaterialWorks.blend"
    with bpy.data.libraries.load(str(path)) as (_, data):
        data.materials = ["MW_Eevee_Gunship_Factory"]
    return data.materials[0]


def apply(source, stem, template, wear):
    images = {node.image.name: node.image for node in source.node_tree.nodes if node.type == "TEX_IMAGE"}
    colour = images[f"{stem}_factory_Colour.png"]
    bake = Path(bpy.path.abspath(colour.filepath))
    # Delivered FBX atlases have a different unwrap. Keep both masks with the exact showroom bake.
    if colour.packed_file and bake.read_bytes() != colour.packed_file.data:
        raise ValueError(f"Preview atlas differs from the packed {stem} colour map")
    mat = template.copy()
    mat.name = f"MW_{stem}"
    for node in mat.node_tree.nodes:
        if node.type == "TEX_IMAGE" and node.image.name.startswith("Kit02_Gunship_"):
            filename = node.image.name.replace("Kit02_Gunship", stem, 1)
            node.image = images.get(filename) or bpy.data.images.load(str(bake.with_name(filename)), check_existing=True)
            if filename.endswith(("SkinMask.png", "SkinWear.png", "MetalSmooth.png")):
                node.image.colorspace_settings.name = "Non-Color"
                node.image.alpha_mode = "CHANNEL_PACKED"
            if not node.image.packed_file:
                node.image.pack()
    controls = {node.label: node for node in mat.node_tree.nodes if node.label}
    controls["Wear Amount"].inputs[1].default_value = wear
    controls["Metal Surface Mask"].inputs[1].default_value = .12
    controls["Exposed Metal Colour"].inputs[1].default_value = .15
    source.user_remap(mat)
