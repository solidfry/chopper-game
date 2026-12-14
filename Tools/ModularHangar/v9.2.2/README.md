# Modular Hangar V9.2.2

[Corvid Assault](index.html?class=assault#assault) / [Corvid Gunship](index.html?class=gunship#gunship) / [Wireframe](index.html?class=gunship&view=wire#gunship)

## Corvid core, engine housing and wing pass

The [side and perspective comparison](Detail.jpg) and [top views](Plan.jpg) show V9.2.1 on the left. Review the [wear range](Wear.jpg), [mixed builds](Swaps.jpg) and [wireframes](Wireframe.jpg). The swap sheets change one slot per row while keeping the other seven Corvid parts and the factory paint.

Assault has a broader slab-sided body, a raised intake, braced short wings and low tip plates. Gunship keeps the narrow waist, a low cooling bank and a longer swept wing with an upturned end. Both use removable service covers, exposed ribs, recessed latches and amber identifiers.

The Blender code in corvid_structure.py builds exactly three parts per class. SEAMS from corvid_airframe.py and AFT describe the fixed cockpit and tail interfaces. BODY controls the centre sections. WINGS controls span, sweep and thickness. The paired housings and wings are built once on the positive X side in assembled metres. Fittings are projected against their own host, checked for contact and exported in the same GLB. The scenes in kits/<class> contain the three regenerated parts. V9.2.1 supplies retained meshes, including the stepped cockpits. The manifest and viewer use the complete assemblies.

| Factory assembly | V9.2.1 triangles | V9.2.2 triangles |
| --- | ---: | ---: |
| Assault | 29,248 | 24,260 |
| Gunship | 23,852 | 19,728 |

Counts include the paired instances and exclude optional cosmetic trim. IDs, loadout schemas, stat data, paint controls and sockets are unchanged. Browser saves have a separate V9.2.2 key.

## Wear and Unity handoff

The six new meshes store a custom glTF _EDGE float3 attribute for painted primitives. Each component interpolates distance in metres to a triangle edge. Edges below 31 degrees and triangulation diagonals are masked by a constant 1. The Three.js material uses the smallest distance with the existing scuff texture and Wear control. At zero wear the shader preserves the clean finish.

The attribute requires extra vertex splits. The combined six GLBs grew from 966,800 to 1,083,188 bytes. For a Unity port, preserve _EDGE as a spare three-component UV channel and reproduce the wear mix in the game shader. Check that the importer retains custom attributes. The geometry can be used without this effect. The separate wireframe files keep the existing feature-edge format. No Unity importer or game assets changed in this pass.

## Rebuild

Run from this folder with Blender 5.2, Python, Edge and the parent Node dependencies. Retain V8 for shared helpers and viewer styles and V9.2.1 for source GLBs. The generator reads those directories and writes into V9.2.2.

~~~powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
foreach ($family in 'assault','gunship') {
    & $blender --background --factory-startup -t 4 --python-exit-code 1 -P generate.py -- $family
    if ($LASTEXITCODE) { throw "Generation failed for $family" }
}
node build.mjs gunship assault
python -B sections.py ../v9.2.1 .
node verify.mjs
foreach ($mode in 'detail','plan','wear','mix','wire') {
    node compare.mjs $mode
}
node review.mjs
~~~

Blender checks the class contact matrix, static ground clearance and rotor envelopes. Profile tests use the exported meshes. The Edge tests cover class changes, swaps, paint, local saves and loadout export. Runtime performance and moving assemblies still need game testing.
