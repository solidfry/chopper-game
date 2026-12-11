"""
Capture the Nuke bases: builds only the bases (cityforge/bases.py) and writes them next to their city kit. Reads the
exported terrain of that kit; the city itself is not built again and does not change.

    blender -b --factory-startup --python Tools/CityForge/make_bases.py -- [--kit City04] [--out DIR]

Writes Assets/Chopper/Art/City/<kit>/Models/Base_*.fbx and <kit>.bases.json. Then Unity: Chopper > Setup step 4.
"""
import argparse
import json
import os
import site as python_site
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
user = python_site.getusersitepackages()      # shapely is in the user packages; factory startup skips them
for path in (user, os.path.join(os.environ.get("APPDATA", ""), "Python", f"Python{sys.version_info[0]}{sys.version_info[1]}",
                                "site-packages")):
    if os.path.isdir(path) and path not in sys.path:
        sys.path.append(path)

import bmesh  # noqa: E402
import bpy  # noqa: E402

from cityforge import audit, bases, build, kit, styles, wear  # noqa: E402
from cityforge.pf import geo, palette  # noqa: E402


def ground_up(obj):
    """The terrace is an open sheet (no underside), so the builder's outward-normal pass can turn it either way: every
    face of an open island points up. Runs before the wear bake, which reads the normals."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    seen, flip = set(), []
    for start in bm.faces:
        if start in seen:
            continue
        island, stack, is_open = [], [start], False
        seen.add(start)
        while stack:
            face = stack.pop()
            island.append(face)
            for edge in face.edges:
                is_open |= len(edge.link_faces) == 1
                for other in edge.link_faces:
                    if other not in seen:
                        seen.add(other)
                        stack.append(other)
        if is_open:
            flip += [face for face in island if face.normal.z < 0.0]
    if flip:
        bmesh.ops.reverse_faces(bm, faces=flip)
    bm.to_mesh(obj.data)
    bm.free()


bake_wear = wear.bake


def bake_ground_up(obj):
    ground_up(obj)
    return bake_wear(obj)


def main():
    wear.bake = bake_ground_up
    parser = argparse.ArgumentParser()
    parser.add_argument("--kit", default=None)
    parser.add_argument("--out", default=None, help="Output root (default: Assets/Chopper/Art/City).")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    city_root = os.path.join(REPO, "Assets", "Chopper", "Art", "City")
    by_kit = {styles.get(name)["kit"]: styles.get(name) for name in styles.names()}
    for kit_name, sites in bases.SITES.items():
        if args.kit and kit_name != args.kit:
            continue
        style = by_kit[kit_name]
        kit_dir = os.path.join(city_root, kit_name)
        out = os.path.join(args.out, kit_name) if args.out else kit_dir
        os.makedirs(os.path.join(out, "Models"), exist_ok=True)
        records = []
        for site in sites:
            build.clear()
            geo.configure({"form": dict(kit.CITY_FORM, edge_radius=0.0)})
            collection = build._collection(bpy.context.scene, build.EXPORT_COLLECTION)
            images = palette.make_images(kit_name, style.get("palette"))
            kit.mark_windows(images[2])
            material = palette.make_material(kit_name, images)
            glow = bpy.data.materials.get(bases.GLOW_MATERIAL) or bpy.data.materials.new(bases.GLOW_MATERIAL)
            b, ground, plan = bases.build(site, style, kit_dir, kit_name)
            triangles = [audit.triangles(level.bm) for level in b.lods]
            entry = build._building_objects(b, collection, material, style)
            u, v = palette.uv_of(kit.sw(bases.GLOW))
            for obj in entry["objects"]:
                mark_glow(obj, glow, u, v)
            solid_triangles = audit.triangles(b.solid.lods[0].bm)
            solid = b.solid.lods[0].to_object(f"{site['name']}_Solid", collection, bevel_width=0.0)
            ground_up(solid)
            solid.data.materials.clear()
            solid.data.materials.append(material)
            build._strip_builder_layers(solid)
            bpy.context.view_layer.update()
            build._export_fbx(entry["objects"] + [solid], os.path.join(out, "Models", f"{site['name']}.fbx"), colours="LINEAR")
            record = bases.manifest(site, b, ground, kit_name)
            record["triangles"] = triangles
            records.append(record)
            area = plan["terrace"].area
            print(f"BASE {site['name']}: top {ground.top} m, terrace {area:.0f} m2, triangles {triangles}, "
                  f"solid {solid_triangles}, {len(b.lights)} lights")
        with open(os.path.join(out, f"{kit_name}.bases.json"), "w") as handle:
            json.dump(dict(kit=kit_name, bases=records), handle, indent=1)


def mark_glow(obj, glow, u, v):
    """Faces of the team swatch go to the second material slot."""
    mesh = obj.data
    mesh.materials.append(glow)
    layer = mesh.uv_layers[0].data
    for polygon in mesh.polygons:
        at = layer[polygon.loop_start].uv
        if abs(at[0] - u) < 0.01 and abs(at[1] - v) < 0.01:
            polygon.material_index = 1


main()
