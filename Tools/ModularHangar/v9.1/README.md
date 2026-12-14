# Modular Hangar V9.1

[Corvid Lifter](index.html?class=lifter#lifter) / [Nightfreight](index.html?class=lifter#nightfreight) / [Cargo](index.html?class=lifter#cargo) / [Halo](index.html?class=lifter#halo) / [Wireframe](index.html?class=lifter&view=wire#lifter)

## Lifter detail pass

Compare [V9 and V9.1 in perspective](Detail.jpg) and [in profile](Side.jpg). The [mixed builds](Cabins.jpg) and [wireframe sheet](Wireframe.jpg) use the same four cockpit columns. Each row keeps its factory core, paint and equipment. The wireframe highlights the cockpit in amber.

The new geometry lives in lifter_detail.py. Each manufacturer's function fits the hardware to the surface of its own cockpit, core and wings. Corvid and Switchyard also have engine fittings. The sockets, loadout schema, stats, landing gear, rotor and tail designs carry forward. Scout, Assault and Gunship use the V9 kits. Browser saves use a separate V9.1 key.

| Factory assembly | Added features | V9 triangles | V9.1 triangles |
| --- | --- | ---: | ---: |
| Corvid Lifter | Exposed ribs, grab irons, ladder, pontoon hatches | 26,172 | 37,348 |
| Switchyard Nightfreight | Bridge brow, corner guards, freight bay plates, tie-downs | 56,638 | 61,522 |
| Vanta Cargo | Sliding door panels, inset latches, illuminated guides | 58,386 | 61,074 |
| Arcus Halo | Cheek fairings, flush door hardware, boarding step, wing vents | 47,348 | 48,780 |

Counts include mirrored instances and exclude optional trim. This is a visual prototype. The fittings are static, and the counts are for full detail before any runtime LOD work.

## Extending the parts

Work in assembled metres with +Z forward and +Y up. Model the positive X side for paired parts. refit.py projects against the source geometry in Blender. Use plate for a clipped panel, trace for a path on the skin, and cover to project onto an earlier layer. These fittings have their own bevels. generate.py skips the general bevel modifier for them.

check_mounts rejects disconnected details by following intersecting geometry back to the original host mesh. export_kit.py tests inter-part contact, gear and rotor clearance. sections.py checks the actual exported profiles. The maximum lateral dip across the 16 Lifter joins is 38 mm, compared with 35 mm in V9 and a 40 mm limit.

The [lineup](Lineup.jpg) and [silhouettes](Silhouettes.jpg) cover all classes. Each kits/<class>/wire/index.json lists per-part line buffers. The little-endian float32 values are pairs of local XYZ endpoints in glTF metres. Convert to Unity with (-Z,Y,-X), use mountUnity from the manifest and mirror paired instances on local Unity X. See the [wireframe handoff](../v8.5/README.md). Unity integration remains separate.

## Rebuild

Run from this directory with Blender 5.2, Python, the parent Node dependencies and Edge installed. V8 supplies shared helpers and styles. The source packs are V8 and V8.3. V9 supplies the comparison baseline. The Blender scene contains the regenerated parts. The manifest includes the retained GLBs as well.

~~~powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
& $blender --background --factory-startup -t 4 --python-exit-code 1 -P generate.py -- lifter
if ($LASTEXITCODE) { throw 'Lifter build failed' }
node build.mjs lifter
python sections.py ../v9 .
node verify.mjs
node review.mjs
node compare.mjs detail
node compare.mjs side
node compare.mjs mix
node compare.mjs wire
~~~

To regenerate every class, run generate.py once per class using scout, gunship, assault and lifter. Run node build.mjs without arguments to bundle all four.

