# Modular Hangar V10

[Corvid Assault](index.html?class=assault#assault) / [Switchyard Lockgate](index.html?class=assault#lockgate) / [Wireframe viewer](index.html?class=assault&view=wire#lockgate)

[Factory comparison](detail.jpg) / [Clay](clay.jpg) / [Wireframe](wire.jpg) / [Silhouette](silhouette.jpg) / [Wear range](wear.jpg) / [Mixed builds](mixed.jpg)

## First high-fidelity builds

V10 revises the M3 cockpit, core, engine housings and wings for Corvid and Switchyard. The first four images compare V9.6 with V10. The wear sheet shows the two ends of the existing wear slider. The mixed sheet swaps two slots at a time between manufacturers.

| Factory build | V9.6 triangles | V10 triangles | Difference |
| --- | ---: | ---: | ---: |
| Corvid Assault | 25,622 | 30,070 | +4,448 |
| Switchyard Lockgate | 38,934 | 43,432 | +4,498 |

Counts include mirrored parts and exclude optional tail trim. Together the 40 Assault GLBs grew from 10.50 to 12.38 MB. These figures describe prototype assets. Unity frame time and LOD budgets remain unmeasured.

- Corvid carries narrow canopy frames, hinge pins and latches, a slotted lower cheek, intake guards, engine rails and a wing access hatch.
- Switchyard uses a divided windscreen, parked wipers, corner bars, roof hatches, grille guards, reinforced pod ends and short industrial handrails.
- The original surface coordinates and class sockets remain in place. Lockgate has a local triangulation correction at narrow paint cuts. Retained assets include the four V9.6 Switchyard tails. The prototype has its own V10 storage key.

## Source and Unity handoff

The Blender generator reads the V9.6 M3 kit and the shared V8 form helpers. It imports each selected surface with its original UVs and split normals. The scene contains the eight rebuilt parts. The viewer includes the complete fleet.

1. Add hardware in surfaces.py using the manufacturer and slot recipes. Projection and contact tests refer only to that part. Dimensions are metres in the assembled frame with +Z forward and +Y up. Paired assets are authored on one side and mirrored by the loader.
2. export_kit.py restores adjacency across material and UV seams when calculating wear. Preserve the metre-scale UVs, COLOR_0 contact shading and the three distances in _EDGE on shell, trim, dark and paint meshes. The distances are measured in metres. A value of 1 masks out a smooth edge. The baked wire segments are separate part-local data.
3. src/finish.js implements the interactive shader. src/surface.js projects the maker and service markings in assembled coordinates using the mount and part ID. Select None in the decal control to hide them. Port the projection, wear and material response when moving to Unity. Importing the GLBs alone does not reproduce those effects.
4. The release comparison checks unchanged GLBs, catalogue data, sockets and statistics. It checks every V9.6 position on each revised part at five decimal places and caps changes to overall bounds at 60 mm. The largest measured change was approximately 55 mm.

## Rebuild

Run from this folder with Blender 5.2, Edge and the parent Node dependencies installed. This generator targets Assault only. The other three kits are retained from V9.6.

~~~powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
& $blender --background --factory-startup -t 4 --python-exit-code 1 -P generate.py -- assault
node build.mjs assault
python -B sections.py ../v9.6 .
node verify.mjs --compare-v96
foreach ($mode in 'detail','clay','wire','silhouette','mixed','wear') {
    node compare.mjs $mode
}
~~~
