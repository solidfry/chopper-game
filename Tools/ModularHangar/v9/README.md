# Modular Hangar V9

[Citadel](index.html?class=assault#citadel) / [Wireframe](index.html?class=assault&view=wire#citadel) / [Aegis](index.html?class=assault#aegis) / [Lockgate](index.html?class=assault#lockgate) / [Corvid Assault](index.html?class=assault#assault)

## Assault cockpit fit and first detail pass

Compare the [Citadel joint](Citadel.jpg), [manufacturer detailing](Detail.jpg) and [all 16 Assault cab and core pairings](Cabins.jpg). The columns on the fit sheet show cockpit suppliers. The rows show factory chassis with the same paint and equipment kept across the row. The camera fits each assembly independently.

The V8.5 socket pinched the Citadel roof, keel and sloping shoulder. bulkhead.py reshapes the shared interface before surface detailing. Each profile gives its blend length and stations in metres from the seam. The stations define half width, keel and roof. A separate upper contour controls the sloped shoulder. The axial mount remains 0.69 m forward of the core origin.

The new joint is shared by all four Assault cabs and cores. Deploy those eight meshes together. Mixing V8.5 and V9 geometry at this socket can expose a step. Part IDs, stats, loadout schema and mount transforms stay unchanged. V9 has its own browser save key.

assault_detail.py fits independent rail halves, frames, access covers and cooling fins. The rail ends share a section. The covers support projected fittings. The pieces follow the individual part's pivot during swaps and explosion. Arcus uses faired panels, Vanta has a swept illuminated sill, Switchyard has a bolted service hatch and Corvid uses external ribs. The other three classes carry forward V8.5 geometry.

## Inspection and exports

[Lineup](Lineup.jpg) / [Silhouettes](Silhouettes.jpg) / [Wireframe sample](Wireframe.jpg)

The viewer loads the selected class locally. Wireframe mode loads the matching lines on demand. Each kits/<class>/wire/index.json lists the lines for parts and their trims. Each binary contains pairs of XYZ endpoints in local glTF metres as little-endian float32 values. Convert each point once to Unity (-Z,Y,-X), use the manifest mountUnity, and mirror paired meshes on local Unity X. Keep the same transform as the visible host. See the [wireframe handoff](../v8.5/README.md) for the V8.5 format and shading notes. No Unity importer or in-match effects are included.

## Rebuild

The Blender generator reads the same V8 and V8.3 source packs used by V8.5. It writes into V9. Keep V8 for shared helpers and stylesheets, and V8.5 for baseline images and tests. Blender scenes contain regenerated pieces. The assembled library includes unchanged GLBs as well. Use the parent Node dependencies and run from this folder with Edge installed.

~~~powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
foreach ($classId in 'scout','gunship','assault','lifter') {
    & $blender --background --factory-startup -t 4 --python-exit-code 1 -P generate.py -- $classId
    if ($LASTEXITCODE) { throw "Failed to generate $classId" }
}
node build.mjs
python sections.py ../v8.5 .
node verify.mjs
node review.mjs
node compare.mjs joint
node compare.mjs detail
node compare.mjs mix
node compare.mjs wire
~~~

For an Assault-only revision, run only the assault Blender command and rebuild the bundles. sections.py samples the mesh triangles at the cab seam. The Citadel check uses 72 sections per side over 0.711 m, with projections at 0, 35, 45, 55, 90 and -90 degrees. A dip is the depth below the smaller of two surrounding peaks. Raised panel edges and canopy trim contribute to these measurements. The class-wide check samples each cab and core pairing around the joint. Blender checks contacts, gear, trim and rotor envelopes. Node checks the geometry, line data, stat combinations and representative viewer workflows. All checks are static.

