# Modular Hangar V10.4

[Switchyard Nightfreight](index.html?class=lifter#nightfreight) / [Corvid Lifter](index.html?class=lifter#lifter) / [Vanta Cargo](index.html?class=lifter#cargo) / [Arcus Halo](index.html?class=lifter#halo)

[All cockpit fits](joins.jpg) / [Detail](detail.jpg) / [Clay](clay.jpg) / [Wireframe](wire.jpg) / [Silhouette](silhouette.jpg) / [Wear](wear.jpg) / [Mixed builds](mixed.jpg)

## M4 Lifter

The cockpit sheet uses one chassis per row and one cockpit per column. Each row holds the paint and other components constant so the canopy, sill and belly lines can be compared. The mixed sheet swaps cockpits and wings on the left and cores and engine housings on the right. Wear compares both ends of the slider. The other sheets compare V10.3 on the left with V10.4 on the right.

* Switchyard uses a segmented brow, blind pillar, steel lower rail and corner wear pads on the cab, a lower loading rail under the wing pods, three-strap engine clamps and end frames on the freight cassettes.
* Corvid routes offset tubing behind the windshield around the Forge nose cap and ladder, ties an exposed lower runner to the five cabin window posts, adds a rear cooling pack with retaining bands on the drive and guards the top of the side pods with an external rail and inspection lids.
* Vanta keeps the flush roof and broad windscreen clear with a short angled divider, adds flush sliding cargo doors with upper tracks and lock blocks, fits a side heat shroud clear of the quad rotor carrier and breaks the wing panels above the cargo lights.
* Arcus adds a fine lower canopy seal, inset catches and straight sill strip on the cab, keeps the passenger window line continuous, rings the ceramic engine housing with machined bands and fits swept hinge hardware clear of the wingtip navigation lamp.

### Geometry cost

| Factory build | V10.3 triangles | V10.4 triangles |
| --- | ---: | ---: |
| Nightfreight | 76,334 | 85,898 |
| Lifter | 48,316 | 55,980 |
| Cargo | 66,230 | 75,290 |
| Halo | 56,752 | 63,016 |

Totals include both instances of paired parts and exclude optional trim. Unity performance remains untested.

### Authoring and handoff

The generator reads the V10.3 Lifter kit and shared V8 form helpers. Its outputs stay in this folder. The Blender file in kits/lifter contains the 16 revised parts. The viewer includes the full fleet and uses separate local storage.

Edit the manufacturer and part recipes in surfaces.py. Dimensions are metres, with +Z forward and +Y up in the assembled frame. Paired parts are authored on one side and mirrored in the loader. New fittings must touch the host directly or through another fitting. The generator checks each fitting vertex against the host surface with a 120 mm limit including grab rails.

The comparison verifies the catalogue, sockets, stats, original surface positions to five decimal places, and all unchanged GLBs byte for byte. The largest bounding box change was 49.5 mm on the Nightfreight wing pod. The join profiles measured by sections.py match V10.3. Configuration and stat checks cover 65,536 Lifter builds. Mount checks cover 136 contacts, 21 grounded tyres across four wheel assemblies, eight rotor envelopes and eight trims.

For Unity preserve the sockets, mirrored parts, metre-scale UVs, COLOR_0 shading, _EDGE distances and part-local wire segments. Port the materials and projected markings from src/finish.js and src/surface.js. M4 heavy builds blend the freight grime beneath local edge wear, and M4 wing decals use upward-facing local normals. The GLBs alone do not include these viewer effects.

### Rebuild

Use Blender 5.2, Edge and the parent Node dependencies. The other three class kits are copied from V10.3. Run the following from this directory.

~~~powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
& $blender --background --factory-startup -t 4 --python-exit-code 1 -P generate.py -- lifter
node build.mjs lifter
python -B sections.py ../v10.3 .
node verify.mjs --compare-v103
foreach ($mode in 'detail','joins','clay','wire','silhouette','mixed','wear') {
    node compare.mjs $mode
}
~~~
