# Modular Hangar V10.3

[Corvid Scout](index.html?class=scout#scout) / [Vanta Needle](index.html?class=scout#needle) / [Arcus Wisp](index.html?class=scout#wisp) / [Switchyard Turnstile](index.html?class=scout#turnstile)

[All cockpit fits](joins.jpg) / [Detail](detail.jpg) / [Clay](clay.jpg) / [Wireframe](wire.jpg) / [Silhouette](silhouette.jpg) / [Wear](wear.jpg) / [Mixed builds](mixed.jpg)

## M1 Scout

The cockpit sheet uses one chassis per row and one cockpit per column. Each row holds the paint and other components constant so the canopy, sill and belly lines can be compared. The mixed sheet swaps cockpits and wings on the left and cores and engine housings on the right. Wear compares both ends of the slider. The other sheets compare V10.2 on the left with V10.3 on the right.

* Corvid keeps the blunt nose and separate window panes. Hinges sit below the glass, with bolted wing tips and a runner above the engine vents.
* Vanta keeps Needle's long canopy and narrow tips. Fine roof rails and raked cooling slots follow the sweep of its existing panels.
* Arcus keeps Wisp's white canopy spine clear. Small service fittings sit on the lower wrap, with a rectangular cover on the engine.
* Switchyard uses a folded door pull, visor clamps and vertical bands on the box-shaped wings.

### Geometry cost

| Factory build | V10.2 triangles | V10.3 triangles |
| --- | ---: | ---: |
| Scout | 20,362 | 23,202 |
| Needle | 21,532 | 24,920 |
| Wisp | 23,938 | 26,818 |
| Turnstile | 22,774 | 26,542 |

Totals include both instances of paired parts and exclude optional trim. Unity performance remains untested.

### Authoring and handoff

The generator reads the V10.2 Scout kit and shared V8 form helpers. Its outputs stay in this folder. The Blender file in kits/scout contains the 16 revised parts. The viewer includes the full fleet and uses separate local storage.

Edit the manufacturer and part recipes in surfaces.py. Dimensions are metres, with +Z forward and +Y up in the assembled frame. Paired parts are authored on one side and mirrored in the loader. New fittings must touch the host directly or through another fitting. The generator checks each fitting vertex against the host surface with an 80 mm limit.

The comparison verifies the catalogue, sockets, stats, original surface positions to five decimal places, and all unchanged GLBs byte for byte. The largest bounding box change was 35 mm on a Turnstile wing. The join profiles measured by sections.py match V10.2. Configuration and stat checks cover 65,536 Scout builds. Mount checks cover 128 contacts, two skid and two wheel assemblies, four rotor envelopes and eight trims.

For Unity preserve the sockets, mirrored parts, metre-scale UVs, COLOR_0 shading, _EDGE distances and part-local wire segments. Port the materials and projected markings from src/finish.js and src/surface.js. M1 wing decals use upward-facing local normals. Fleet number depth is fitted to the thinner tail root. The GLBs alone do not include these viewer effects.

### Rebuild

Use Blender 5.2, Edge and the parent Node dependencies. The other three class kits are copied from V10.2. Run the following from this directory.

~~~powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
& $blender --background --factory-startup -t 4 --python-exit-code 1 -P generate.py -- scout
node build.mjs scout
python -B sections.py ../v10.2 .
node verify.mjs --compare-v102
foreach ($mode in 'detail','joins','clay','wire','silhouette','mixed','wear') {
    node compare.mjs $mode
}
~~~
