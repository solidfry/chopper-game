# Modular Hangar V10.1

[Arcus Aegis](index.html?class=assault#aegis) / [Vanta Citadel](index.html?class=assault#citadel) / [Citadel wireframe](index.html?class=assault&view=wire#citadel)

[Factory comparison](detail.jpg) / [Clay](clay.jpg) / [Wireframe](wire.jpg) / [Silhouette](silhouette.jpg) / [Wear range](wear.jpg) / [Mixed builds](mixed.jpg)

## M3 detail pass

The left column of the comparison sheets shows V10. The right column shows V10.1. The wear sheet shows the extremes of the wear slider. The mixed sheet swaps cockpits and wings in one column and cores and housings in the other.

* Aegis has a divided canopy sill, metal hinge sleeves, covered access points, a banded intake and a satin finish.
* Citadel has a swept canopy post, raked cooling blades, wing tie plates, a graphite finish and contrasting service marks.

| Factory build | V10 triangles | V10.1 triangles |
| --- | ---: | ---: |
| Arcus Aegis | 47,986 | 51,930 |
| Vanta Citadel | 43,010 | 48,522 |

Counts include paired parts and exclude optional cosmetic kits. All eight revised parts retain their original skin positions to five decimal places. The largest bounding box change is 19.31 mm at the Citadel engine housing. The other models retain their V10 GLBs. The local draft key is separate from V10.

## Authoring

The generator uses the V10 Assault models as its base and reads the shared V8 form helpers. V10.1 writes its outputs inside this directory. The Blender file contains the eight revised parts. The viewer contains the entire fleet.

Edit the slot recipes in surfaces.py. Dimensions are in metres, with +Z forward and +Y up in the assembled frame. Paired parts are built on one side. Fittings project onto the selected host. The generator checks that each detail intersects its host directly or through other fittings.

For Unity, preserve the slot mounts, mirrored mates, metre-scale UVs, COLOR_0 contact shading and _EDGE crease distances. Keep the part-local wire data separate for effects. Port the projected markings in src/surface.js and the finish and wear controls in src/finish.js. These viewer effects are separate from the mesh assets. See the [V10 handoff](../v10/README.md) for the previous manufacturers.

## Rebuild and review

Run from this folder with Blender 5.2, Edge and the parent Node dependencies installed. The other three class kits were copied from V10.

~~~powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
& $blender --background --factory-startup -t 4 --python-exit-code 1 -P generate.py -- assault
node build.mjs assault
python -B sections.py ../v10 .
node verify.mjs --compare-v10
foreach ($mode in 'detail','clay','wire','silhouette','mixed','wear') {
    node compare.mjs $mode
}
~~~
