# Rotorlab II | M1 Gunship

Open **index.html** directly in a WebGL 2 browser. The included bundle contains the viewer and all 16 GLBs. The offline file and a localhost preview have separate browser storage.

## Review a mixed build

1. Open **Livery** and choose the Switchyard factory build. This replaces all eight parts and the finish. The individual parts list lets you swap a single part.
2. Fit the Vista cockpit and Halo tail. Compare both cores. Only the core should change. Open **Exploded view** to inspect the joint faces.
3. Set the finish, fleet number and any individual primary colors. The slot overrides follow the slot through swaps. Choosing a paint scheme clears the individual overrides.
4. Save and open **My builds**. Load a saved aircraft or use **JSON** to download a portable description of its parts and paint. The viewer stores v2 saves separately from v1. It does not import external saves.

## Standalone generation

Only the copy in this directory was developed for this experiment. Generation reads local Python files and catalog.json, starts an empty Blender scene and writes inside this directory. It does not import, invoke or update PartForge, ConceptForge, Unity, game IDs or game assets. Use a background Blender process. Rebuilding replaces the local Gunship.blend review scene, manifest.json and generated parts. Keep any hand-edited scenes separate.

The Node scripts use the existing ModularHangar package dependencies. From this directory, with Node, Blender 5.2 and the parent package installed, run

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background --factory-startup --python-exit-code 1 -P generate.py
node build.mjs
node verify.mjs
```

If dependencies are missing on a fresh checkout, run `npm ci --prefix ..` once. For an optional preview, run `python -m http.server 8766 --bind 127.0.0.1` here. Browser checks use headless Edge by default. Set BROWSER_CHANNEL to chrome for Chrome. Verification screenshots are written to the OS temp directory under gunship-v2-*.jpg.

## Authoring

- **catalog.json** owns stable IDs, mount coordinates, class, stat order and balance. Keep the v1 slot and part IDs. Changes to positions or part IDs require reviewing compatibility with saved builds.
- **generate.py** builds the two assembled factories in Blender. Each assembly has a root, eight named mount empties, and individual module roots. Edit geometry through the registered part builders. **fittings.py** adds service details. Model paired sets on the positive Blender Y side only.
- **export_kit.py** evaluates bevels and weighted normals and exports independent, indexed glTF 2.0 files in parts/. Each carries the part and slot ID, material roles, normals, repeating projected UV0 and a grayscale contact occlusion bake in COLOR_0. No external textures are needed. UV0 is unsuitable for a unique lightmap or paint atlas.
- **src/finish.js** applies the studio environment, procedural surface relief, wear, tint and runtime number plates. **src/livery.js** edits paint. **src/app.js** owns assembly, selection, thumbnails, stats and saves. Rebuild hangar.js with node build.mjs after editing JS or part assets.
- **verify.mjs** loads the exported GLBs in Three.js, checks mesh indices, attributes, IDs, bounds and paired symmetry, enumerates 256 stat combinations, then exercises a selection of assemblies, paint, export and persistence in Edge. Blender verifies component island counts, 28 attachment combinations, unrelated triangle contacts, static rotor envelope samples and a 0.15 m non-gear ground clearance for every build. These checks cannot prove continuous clearance under animation or deformation.

## Future Unity adapter

Use manifest.json as the interchange contract. The current schema is version 2. The compatibility key is classId + interface + slot id. Manufacturer identifies provenance. It imposes no fit restriction. Read `parts[].asset` relative to the manifest. Match inventory IDs through an explicit mapping before introducing a game catalog. The prototype's ID namespace is local.

All distances are metres. The Blender source is X aft, Y aircraft right, Z up. A part's GLB positions are X aft, Y up, Z aircraft left. For raw GLB coordinates, the Unity vector is (-z, y, -x). This includes a handedness change. Correct winding and normals when converting raw data. Check what an importer already converts to avoid applying the handedness change twice. Test the resulting assembled bounds against parts[].boundsUnity.

All mount vectors are absolute in the core's frame. Use mountUnity directly for Unity positions. The parent field identifies the mating part. For the exhaust, subtract the booster mount from the vent mount if parenting relatively. Paired records contain one side. Mirror across GLB Z or converted Unity X to get two instances with outward normals. The GLB origin for a pair lies on the aircraft centerline. Explode offsets only belong to the preview.

A downloaded loadout contains schemaVersion, classId, interface, name, build (slot ID to part ID) and paint (primary, secondary, accent, wear, number, decal, overrides). Use the catalog to recompute stats. Treat names as display strings and numbers as strings to preserve leading zeros.

The current visuals are a prototype. The GLBs have static meshes, with no animation hierarchy or LODs. The game importer, production skin shader, authored wear maps, cockpit interiors, animation, class balancing and ability logic are outside this pass. Material names identify the roles for a future shader adapter. The browser's markings and finish are procedural and need equivalent handling in Unity.
