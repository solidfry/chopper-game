# Modular Hangar V9.6

[Switchyard profiles](Tails.jpg) / [Rear and overhead views](Plan.jpg) / [Landing gear comparison](Gear.jpg) / [Sport and Utility](Trim.jpg) / [Wireframe](Wire.jpg) / [Mixed assemblies](Swaps.jpg)

All four Switchyard tails share a faceted rim, a recessed fan, steel rails and a painted cap. Each class has its own fin outline, beam sections and stabiliser plan. The change is isolated to this release. Part IDs, sockets, statistics, gear and all other manufacturers' meshes are retained from V9.5.

| Factory build | Changes | Triangles before / after |
| --- | --- | --- |
| [Turnstile](index.html?class=scout#turnstile) | Straight upper rail, deeper spar, smaller duct and short swept stabilisers | 3,900 / 3,952 |
| [Third Rail](index.html?class=gunship#third-rail) | Long swept fin and narrow root leading into a raised horizontal plane | 4,076 / 4,080 |
| [Lockgate](index.html?class=assault#lockgate) | Level lower housing, clipped corners, flush markings and wider stabilisers | 4,100 / 4,376 |
| [Nightfreight](index.html?class=lifter#nightfreight) | Deep box beam, exposed braces, broad squared crown and cooling grille | 4,012 / 4,536 |

Counts exclude optional trim. The Gear comparison keeps the Switchyard build and changes only the landing gear. On Third Rail and Lockgate the long rear leg belongs to the wheel assembly. The right column shows the same tail on Corvid gear. The mixed sheet fits each revised tail to each of the four factory builds in its class.

## Authoring

The Blender entry point reads V9.5 and shared V8 geometry helpers. In tails.py, STATIONS uses signed forward coordinates and half-widths for the beam. PROFILES uses positive distances aft and absolute heights to define the perimeter around each HUBS centre. PLAN controls the stabilisers. Keep the perimeter in order around the hub. Every sampled ray must clear the fan opening. The rim and rotating fan geometry are in switchyard_duct.py. The Blender scenes contain the revised part and its two trim options. The offline viewer bundles the entire kit and uses its own V9.6 save key.

## Rebuild and review

Run in this folder with Blender 5.2, the parent Node dependencies and Edge installed.

~~~powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
foreach ($id in 'scout','gunship','assault','lifter') {
    & $blender --background --factory-startup -t 4 --python-exit-code 1 -P generate.py -- $id
}
node build.mjs
python -B sections.py ../v9.5 .
node verify.mjs --compare-v95
foreach ($mode in 'detail','gear','trim','plan','wire','mixed') {
    node compare.mjs $mode
}
~~~

Blender checks connected components, host contact, rotor clearance and trim seating. The section test samples the underside at 97 stations on each rebuilt boom. On Lockgate it includes the housing up to the rear bevel. The deepest local dip measured there is 0.77 mm. This checks the geometry without landing gear. The browser tests cover all four classes and compare unchanged GLBs against V9.5. No Unity assets or settings are written.
