# Modular Hangar V10.2

[Corvid Gunship](index.html?class=gunship#gunship) / [Vanta Harrow](index.html?class=gunship#harrow) / [Arcus Lance](index.html?class=gunship#lance) / [Switchyard Third Rail](index.html?class=gunship#third-rail)

[Swift](index.html?class=gunship#swift) / [Hauler](index.html?class=gunship#hauler) / [Wireframe viewer](index.html?class=gunship&view=wire#gunship)

[Detail](detail.jpg) / [Clay](clay.jpg) / [Wireframe](wire.jpg) / [Silhouette](silhouette.jpg) / [Wear](wear.jpg) / [Mixed builds](mixed.jpg)

## M2 detail pass

The comparison sheets show V10.1 on the left and V10.2 on the right. The wear sheet compares the two ends of the slider. The mixed sheet swaps cockpits and wings in one column and cores and engine housings in the other.

All four Gunship manufacturers have new hardware on the cockpit, chassis, engine housing and wings. The 20 updated parts include the alternate wings and housings on Swift and Hauler. The rotor, tail, exhaust and landing gear meshes retain their V10.1 assets. The viewer projects the fleet numbers onto a narrower area on the Pusher and Duct tails.

* Corvid uses separate sill rails, door steps and panel fasteners around the tandem canopy.
* Vanta uses a swept canopy post and diagonal cooling blades over graphite panels.
* Arcus uses light canopy framing and recessed inspection panels on a satin finish.
* Switchyard uses heavier metal grips, deck grilles and reinforced lower seams.

| Build | V10.1 triangles | V10.2 triangles |
| --- | ---: | ---: |
| Gunship | 19,728 | 24,680 |
| Harrow | 34,170 | 39,930 |
| Lance | 44,384 | 48,904 |
| Third Rail | 36,186 | 41,230 |
| Swift | 37,006 | 41,014 |
| Hauler | 33,098 | 37,366 |

Counts include mirrored instances and exclude optional cosmetic kits. No game performance measurements have been made.

## Authoring and integration

The generator reads the V10.1 Gunship kit and the shared V8 form helpers. It writes to kits/gunship in this folder. The Blender file contains the 20 revised parts. The viewer includes the complete fleet and uses its own browser storage key.

Recipes in surfaces.py are keyed by manufacturer and part ID. Dimensions are in metres with +Z forward and +Y up in the assembled frame. Paired assets are authored on one side and mirrored in the loader. Project new fittings against the selected host. The generator checks attachment, limits the nearest surface distance at each new fitting vertex to 100 mm and checks the allowed contacts for the wraparound Armour panels.

The release comparison checks all original skin positions to five decimal places, limits changes in bounds to 60 mm, and compares the remaining GLBs byte for byte. The largest change in bounds is 40 mm on a Corvid cockpit step. The mount audit checks the 176 required contacts, 10 fairing contacts, six landing gear options and seven rotor envelopes. Configuration and stat checks cover 331,776 M2 builds.

For Unity, preserve mounts, mirroring, metre-scale UVs, COLOR_0 contact shading, _EDGE distances and the part-local wire segments. The projected service markings and wear response are implemented in src/surface.js and src/finish.js. M2 wing stencils use local upward-facing normals so the downswept tips can sit below the chassis centreline. Port the viewer effects alongside the mesh import. See the [previous handoff](../v10.1/README.md).

## Rebuild and review

Run from this folder with Blender 5.2, Edge and the parent Node dependencies. The remaining three class kits are copied from V10.1.

~~~powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
& $blender --background --factory-startup -t 4 --python-exit-code 1 -P generate.py -- gunship
node build.mjs gunship
python -B sections.py ../v10.1 .
node verify.mjs --compare-v101
foreach ($mode in 'detail','clay','wire','silhouette','mixed','wear') {
    node compare.mjs $mode
}
~~~
