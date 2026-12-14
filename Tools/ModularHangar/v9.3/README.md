# Modular Hangar V9.3

[Corvid Scout](index.html?class=scout#scout) / [Switchyard Turnstile](index.html?class=scout#turnstile) / [Vanta Needle](index.html?class=scout#needle) / [Arcus Wisp](index.html?class=scout#wisp)

Compare V9.2.2 and V9.3 in [perspective](Detail.jpg), [profile](Side.jpg) and [plan](Top.jpg). Each row of the [cockpit sheet](Cabins.jpg) retains one core and its factory equipment. The highlighted cockpit changes in the [wireframe sheet](Wireframe.jpg). The [lineup](Lineup.jpg) and [silhouettes](Silhouettes.jpg) cover all classes.

## M1 Scout pass

| Factory build | Changes | Triangles before | Triangles after |
| --- | --- | ---: | ---: |
| Corvid Scout | Framed observation cabin, maintenance hatch, braced utility wings | 18,190 | 20,362 |
| Switchyard Turnstile | Split roof guard, cooling panels and deep outrigger pods | 20,494 | 22,722 |
| Vanta Needle | Gold canopy return, recessed light strips and swept winglets | 22,176 | 21,860 |
| Arcus Wisp | Panoramic door surround, footwell lights and upturned painted tips | 24,470 | 24,790 |

Counts include both instances of paired parts and omit optional trim. The smallest external core width is 1.097 times the largest cockpit width. This measurement includes fittings. The original hull geometry and sockets remain in place. All 16 cockpit and 16 tail pairings retain the V9.2.2 profile results. Only the four cores, cockpits, engine housings and wing pairs have new GLBs. The Scout GLBs including trim total 7.20 MB, previously 5.78 MB.

## Source and rebuild

The Scout path reads the V9.2.2 parts and uses the V8 shared helpers. refit.py restores the cockpit, body and engine surfaces without reapplying the old hull transformations. scout_detail.py projects fittings against each individual host. Its PLAN tables define new wing sections in metres. New painted surfaces use the V9.2.2 _EDGE wear attribute. Preserve it in the Unity handoff as described in the [wear notes](../v9.2.2/README.md). Wireframe data remains in separate per-part files.

The Blender scene contains regenerated parts. The manifest and viewer include retained parts. The prototype has its own V9.3 save key. Part IDs, stats, loadout schema and mounts are unchanged. Run these commands from this directory with the parent Node dependencies and Edge available.

~~~powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
& $blender --background --factory-startup -t 4 --python-exit-code 1 -P generate.py -- scout
if ($LASTEXITCODE) { throw 'Scout generation failed' }
node build.mjs scout
python -B sections.py ../v9.2.2 .
node verify.mjs
foreach ($mode in 'detail','side','top','mix','wire') {
    node compare.mjs $mode
}
node review.mjs
~~~

## Next art review

Corvid Assault still needs a stronger identity. Start the fleet review there. Compare the silhouette at game scale with Kit02 and the revised Gunship. Try a wider armoured brow, stronger shoulder line and a more distinctive transition from the engine boxes into the rear fuselage. Compare in silhouette before deciding which details to keep. Preserve the stepped seating, straight belly, independent mounts and player paint controls. These are follow-up ideas. V9.3 leaves Assault unchanged.
