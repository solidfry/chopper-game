"""Read PartForge's review graph and pack its linear channels for the hangar."""
import hashlib
import json
from pathlib import Path
import struct
import zlib

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
KITS = HERE.parent / 'v10.4/kits'
FORGE = HERE.parents[1] / 'PartForge/blend'
OUTPUT = HERE / 'textures'
LAYERS = ('DENTS', 'SCRATCHES', 'EDGEWEAR')
MAPS = ('factory_Colour', 'factory_MetalSmooth', 'Normal', 'Occlusion', 'Emission', 'SkinMask', 'SkinWear')


def templates():
    sources = {'body': 'Gunship_Factory', 'rotor': 'RotorMetal', 'engine': 'EngineMetal',
               'gear': 'UtilityMetal', 'wing': 'Modules'}
    with bpy.data.libraries.load(str(FORGE / 'Kit02_MaterialWorks.blend')) as (_, data):
        data.materials = ['MW_Eevee_' + name for name in sources.values()]
    return dict(zip(sources, data.materials, strict=True))


def atlas(brand):
    """V10.4 retains named atlas UVs only on the original M4 batches."""
    if brand == 'Corvid':
        directory = HERE.parents[2] / 'Assets/Chopper/Art/Kits/Kit02/Textures'
        images = {key: bpy.data.images.load(str(directory / f'Kit02_Lifter_{key}.png')) for key in MAPS}
    else:
        with bpy.data.libraries.load(str(FORGE / 'Blackline_MaterialWorks.blend')) as (_, data):
            data.images = [f'Blackline_Lifter_{key}.png' for key in MAPS]
        images = dict(zip(MAPS, data.images, strict=True))
    colour = images['factory_Colour']
    original = colour.packed_file.data if colour.packed_file else Path(colour.filepath).read_bytes()
    if original != (KITS / 'lifter' / (brand + '.png')).read_bytes():
        raise ValueError(f'{brand} atlas has changed. Recheck the Forge UVs before rebuilding.')
    for key, image in images.items():
        if key not in ('factory_Colour', 'Emission'):
            image.colorspace_settings.name = 'Non-Color'
            image.alpha_mode = 'CHANNEL_PACKED'
        if tuple(image.size) != (2048, 2048):
            raise ValueError(image.name)
    return images


def pixels(image):
    w, h = image.size
    rgba = np.empty((h, w, 4), np.float32)
    image.pixels.foreach_get(rgba.ravel())
    return rgba[::-1]


def rgb(name, values):
    # Write raw linear bytes without a view transform, alpha premultiplication or colour profile.
    def chunk(tag, payload):
        return struct.pack('>I', len(payload)) + tag + payload + struct.pack('>I', zlib.crc32(tag + payload))
    h, w, c = values.shape
    assert c == 3 and np.isfinite(values).all()
    data = np.rint(values.clip(0, 1) * 255).astype(np.uint8)
    rows = b''.join(b'\0' + row.tobytes() for row in data)
    path = OUTPUT / (name + '.png')
    path.write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
                     + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b''))
    print(name, w, h, data.mean(axis=(0, 1)), flush=True)


def parameters(material):
    nodes = material.node_tree.nodes
    by_label = {n.label: n for n in nodes if n.label}
    def value(name):
        return round(by_label[name].inputs[1].default_value, 6)
    masks = [by_label['MaterialWorks ' + key].image for key in LAYERS]
    assert all(m.packed_file and m.colorspace_settings.name == 'Non-Color' for m in masks)
    bsdf = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
    def exposed(socket):
        return round(bsdf.inputs[socket].links[0].from_node.inputs[2].default_value[0], 6)
    return masks, dict(weights=[value(k.title() + ' Weight') for k in LAYERS],
                   scale=round(nodes['Mapping'].inputs['Scale'].default_value[0], 6),
                   cap=value('Clamp Wear'), metalWear=value('Metal Surface Mask'),
                   colourWear=value('Exposed Metal Colour'), metallic=exposed('Metallic'),
                   roughness=exposed('Roughness'),
                   bare=[round(v, 6) for v in by_label['Exposed Metal'].inputs[2].default_value[:3]],
                   bump=round(nodes['Bump'].inputs['Strength'].default_value *
                              nodes['Bump'].inputs['Distance'].default_value, 6))


def extract():
    OUTPUT.mkdir(exist_ok=True)
    profile = dict(slots=dict(core='body', cab='body', tail='body', wings='wing', boost='engine',
                              vent='engine', rotor='rotor', gear='gear'), materials={},
                   factoryWear=dict(Arcus=.16, Switchyard=.54, Corvid=.65, Vanta=.42),
                   lifterWear=dict(Arcus=.16, Switchyard=.62, Corvid=.48, Vanta=.58),
                   painted=['shell', 'paint', 'dark', 'primer'], metals=['trim', 'metal'],
                   protected=['rubber', 'glass', 'joint', 'black', 'green', 'red', 'hot'])
    sources = templates()
    reference, _ = parameters(sources['body'])
    for key, source in sources.items():
        masks, profile['materials'][key] = parameters(source)
        assert masks == reference, f'{key} uses different masks'
    rgb('wear', np.stack([pixels(m)[:, :, 0] for m in reference], axis=2))
    # Only the unmodified Corvid fittings still use the original atlas.
    for brand in ('Corvid',):
        maps = atlas(brand)
        metal = pixels(maps['factory_MetalSmooth'])
        rgb(brand + 'Surface', np.stack([metal[:, :, 0], 1-metal[:, :, 3],
                                        pixels(maps['Occlusion'])[:, :, 0]], axis=2))
        rgb(brand + 'Normal', pixels(maps['Normal'])[:, :, :3])
        skin = pixels(maps['SkinMask'])[:, :, :3].max(axis=2)
        edge = 1 - pixels(maps['SkinWear'])[:, :, 3]
        rgb(brand + 'Skin', np.stack([skin, edge, np.zeros_like(edge)], axis=2))
        emission = maps['Emission']
        (OUTPUT / (brand + 'Emission.png')).write_bytes(
            emission.packed_file.data if emission.packed_file else Path(emission.filepath).read_bytes())
    profile['sha256'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in sorted(OUTPUT.glob('*.png')) if p.name=='wear.png' or p.name.startswith('Corvid')}
    (HERE / 'profile.json').write_text(json.dumps(profile, indent=2) + '\n')


if __name__ == '__main__':
    extract()
