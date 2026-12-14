# Modular Hangar V9.4

[Open Corvid Assault](index.html?class=assault#assault) / [Before and after](Detail.jpg) / [Compare with Gunship](Scale.jpg) / [Part swaps](Swaps.jpg) / [Wireframe swaps](Wireframe.jpg)

## Corvid Assault

The original [Kit02 close-up](../../PartForge/previews/Kit02/assault_closeup.jpg) informed the dark brow over each seat, metal guards on the nose, paired recessed markers and long cheek panels. The wider, swept wings and taller intake covers give the M3 more width in front view. The Gunship retains its slim cabin and lower roof. The viewer fits each model independently, so use the sheets to compare proportions and silhouettes. They do not represent a fixed camera distance in Unity.

| Part | Blender source | Principal changes |
| --- | --- | --- |
| Bulkhead cockpit | corvid_airframe.py | Longer front glass, two tapered visors, continuous sill, cheek plates and grille |
| Assault core | corvid_structure.py | Layered rear shoulder and inset corner guard |
| Intake XL | corvid_structure.py | Larger side housings and raised cooling covers, common exhaust sockets |
| Spar caps | corvid_structure.py | Wider swept planform, end fences and player-coloured tip bands |

The new factory finish uses darker olive, graphite, amber and tinted glass. Player paint and individual overrides remain available. The Corvid cockpit now exports the same _EDGE attribute used by the other three modified parts. Retain it for the [wear shader](../v9.2.2/README.md) and preserve the separate local wire data for each part. The geometry totals 25,172 triangles for the factory build, up from 24,260 including paired instances and excluding optional trim.

## Fleet review

[All 16 factory builds and four mixed builds](Lineup.jpg) / [Silhouettes](Silhouettes.jpg) / [Tail profiles](Tails.jpg)

The following are art review notes for the next iteration. V9.4 changes only the four Corvid Assault parts above.

| Class | Keep | Next check |
| --- | --- | --- |
| Scout | Wisp's open glass and compact fan, Turnstile's straight boom, the Scout's short cabin and skids, Needle's low nose | Quill gets very thin before its fin. Try carrying the shoulder farther along the boom. Check the lower edge of Turnstile's duct against its narrow spar. |
| Gunship | Lance's long straight back, Third Rail's exposed structure, Gunship's lean tandem profile and Harrow's uninterrupted glazing | Harrow's Spine looks close to Quill from the side. Give the root more depth and a longer upper plane. Check Third Rail's long rear leg separately from the duct. |
| Assault | Aegis's swept glass, Lockgate's square shoulders, Assault's stepped brow and Citadel's broad wedge | Start with High fin. Its straight spar and small fin repeat Gunship's Rudder. Sketch a wider fin base with a forward sweep into the spine. Compare the Aegis twin fins from above and behind. Check Lockgate's lower line with the rear leg hidden. |
| Lifter | Halo's square root, Nightfreight's blocky roof, Lifter's exposed cargo bay and load ramp, Cargo's level deck | Keep the mass close to the cabin on Nightfreight. Check the transition into the duct. Make sure Cargo's paired fins and Halo's fork separate in rear three-quarter view. Preserve the flat cargo floor. |

Review the unpainted silhouette first. Check the factory profile and a contrasting core at the same viewing angle. Revisit markings and wear once the large forms work. The swap sheets vary one slot at a time on the Corvid preset. Each column keeps the same paint to isolate the part shape.

## Rebuild and verify

Run in this folder with the parent Node dependencies, Blender 5.2 and Edge installed. The Blender generator reads the V9.3 Assault kit and shared V8 helpers. The generated Blender scene contains the four rebuilt assets. The manifest and local browser bundles include all retained parts. The V9.4 viewer uses its own save key.

~~~powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
& $blender --background --factory-startup -t 4 --python-exit-code 1 -P generate.py -- assault
python -B sections.py ../v9.3 .
node build.mjs assault
node verify.mjs --compare-v93
node review.mjs
foreach ($mode in 'detail','scale','mix','wire','tails') {
    node compare.mjs $mode
}
~~~

The comparison checks catalogues, sockets, stats and unchanged GLBs against V9.3. Section checks cover all 16 cockpit pairings per class. The largest Assault dips across the joint remain 39 mm at the side, 3 mm at the keel and 5 mm at the roof, rounded to the nearest millimetre. These are profile measurements across adjacent surfaces, not open gaps. The contact and configuration checks do not replace a visual check for intersections on individual builds.
