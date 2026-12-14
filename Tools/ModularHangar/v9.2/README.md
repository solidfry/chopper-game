# Modular Hangar V9.2

[Gunship](index.html?class=gunship#gunship) / [Third Rail](index.html?class=gunship#third-rail) / [Harrow](index.html?class=gunship#harrow) / [Lance](index.html?class=gunship#lance) / [Wireframe](index.html?class=gunship&view=wire#harrow)

## Gunship profiles and manufacturer details

Compare [perspective views](Detail.jpg) and [side views](Side.jpg) against V9.1. The [cockpit comparison](Cabins.jpg) and [wireframes](Wireframe.jpg) keep the core, paint and equipment fixed across each row. The cockpit changes by column. The [lineup](Lineup.jpg) and [silhouettes](Silhouettes.jpg) cover all four classes.

| Factory assembly | New features | V9.1 triangles | V9.2 triangles |
| --- | --- | ---: | ---: |
| Corvid Gunship | Framed glazing, vented cheek plates, exposed ribs and grab irons | 24,174 | 27,020 |
| Switchyard Third Rail | Reinforced visor, segmented shoulder covers and keel runner transition | 34,014 | 36,182 |
| Vanta Harrow | Wider central body, swept cooling channels and low-profile illuminated strips | 33,370 | 33,762 |
| Arcus Lance | Tandem window reveals, door inlays and faired wing roots | 41,892 | 42,676 |

The factory counts include all mirrored instances and exclude optional trim. The extra Swift and Hauler presets retain their separate wing choices. All six wings have fitted details. The existing drive, landing gear and tail designs carry over.

## Joint and Unity handoff

Deploy all four M2 cores and all four cockpits together. Earlier M2 meshes have a different cross-section. The cockpit mount remains 0.54 m forward of the core origin. Part IDs, stats, transforms, loadout schema and trim choices are unchanged. The viewer has its own V9.2 save key. No Unity assets or production generators are required to run the viewer.

gunship_detail.py defines a shared half-width, lower edge and roof. Each part blends back to the source profile at its own longitudinal stations. The Switchyard runner fades into the belly at the joint. The projections in fittings.py attach each fitting to its own mesh. Blender rejects disconnected details before shipping them to the viewer.

sections.py measures all 16 cockpit and core pairings over 390 mm on each side of the socket. The maximum inward dips along the side, underside and roof fell from 89, 75 and 21 mm to 4, 16 and 12 mm respectively. A separate test compares the eight mating faces in 15-degree increments. The largest difference is 1.69 mm at the runner, down from 149.74 mm.

The Blender audit checks contacts, landing gear seating and rotor clearance. It checks static ground clearance across 331,776 equipment combinations. These are geometric checks. Runtime performance and motion still need Unity testing.

Per-part lines live in kits/gunship/wire. Each binary contains local XYZ endpoint pairs as little-endian float32 in glTF metres. Transform to Unity with (-Z,Y,-X), apply mountUnity and mirror paired instances on local Unity X. See the [wireframe handoff](../v8.5/README.md).

## Rebuild

Run from this directory with Blender 5.2, Python, the parent Node packages and Edge. Gunship uses V8 source meshes and shared helpers. Lifter and Scout also use V8.3. V9.1 supplies comparison images through its viewer. The Blender scene contains regenerated parts and the manifest includes the full library.

~~~powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
& $blender --background --factory-startup -t 4 --python-exit-code 1 -P generate.py -- gunship
if ($LASTEXITCODE) { throw 'Gunship generation failed' }
node build.mjs gunship
python -B sections.py ../v9.1 .
node verify.mjs
node review.mjs
node compare.mjs detail
node compare.mjs side
node compare.mjs mix
node compare.mjs wire
~~~
