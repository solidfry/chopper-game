# Modular Hangar V9.4.1

[Arcus comparison](Arcus.jpg) / [Lance and Assault repairs](Repairs.jpg) / [Lance wireframe](index.html?class=gunship&view=wire#lance) / [Corvid Assault](index.html?class=assault#assault)

This pass removes the pointed side appliques from Wisp and Lance and from five Arcus engine housings across four classes. Lance gets a small slatted vent. Wisp leaves the space behind the wing clear for the factory stripe. Each housing keeps its own cooling slots and gets a short player-coloured line.

The Lance wing root used to project beyond the taper as the raised shoulder ended. The replacement in lance.py uses the V5 Arcus profile with fixed heights along the wing root and fades the added width into the sidewall. It also retriangulates thin fragments from paint cuts within a single material. The existing wireframe settings and shader remain unchanged. The browser check includes a regression test for the long transverse lines on either side of the wing root.

The Corvid Assault core now has one fitted plate with three fasteners behind each wing. It replaces the nested panels and floating bars. The cover stays on the core when swapping wings.

## Rebuild

Use the parent Node dependencies and Edge. The Blender entry point reads the V9.4 catalogues and unchanged assets, V8 helpers and original V8 or V8.3 skin meshes. Only regenerated parts appear in the new Blender scenes. Each exported browser kit is complete. Drafts and presets use the V9.4.1 storage key.

~~~powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
foreach ($id in 'scout','gunship','assault','lifter') {
    & $blender --background --factory-startup -t 4 --python-exit-code 1 -P generate.py -- $id
}
node build.mjs
python -B sections.py ../v9.4 .
node verify.mjs --compare-v94
node compare.mjs
node compare.mjs repair
~~~

The release comparison checks all part and trim files against V9.4. Only wisp, wispboost, lance, cowling, ribbon, aegisboost, haloboost and assault should differ. No part IDs, catalogue stats or sockets change. The tail review remains in [V9.4](../v9.4/README.md).
