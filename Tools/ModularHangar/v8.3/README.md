# Modular Hangar V8.3

This standalone prototype revises the Scout and Lifter hulls. It reads V8 styles, Gunship and Assault, the original Forge source meshes and existing part libraries. Generation writes only to this directory. V8.3 has its own browser save key.

## Inspect

- [Scout](index.html?class=scout#scout), [Turnstile](index.html?class=scout#turnstile), [Needle](index.html?class=scout#needle) and [Wisp](index.html?class=scout#wisp)
- [Corvid Lifter](index.html?class=lifter#lifter), [Vanta Cargo](index.html?class=lifter#cargo), [Nightfreight](index.html?class=lifter#nightfreight) and [Halo](index.html?class=lifter#halo)
- [Lifter comparison with the Forge](Forge.jpg), [side](Side.jpg), [orbit](Orbit.jpg) and [mixed-brand clay builds](lifter-mix.jpg)
- Scout [overhead](ScoutTop.jpg), [side](ScoutSide.jpg), [orbit](ScoutOrbit.jpg) and [mixed-brand clay builds](scout-mix.jpg)

Use the Clay or Silhouette view to isolate the transitions around the cockpit joint. Use Top to compare cabin width with the shoulders.

## Construction

The Blender entry point is generate.py for both classes. It uses the shared V8 skin and hardware helpers. It splits each cab and core at a common section and caps each side separately. The new cross sections retain the old part IDs and mount coordinates. Always rebuild a complete class together. Mixing V8.2 and V8.3 mesh files can expose steps.

- scouts.py lofts custom sections for every maker. A shared forward shoulder and matching longitudinal panel edges replace the previous deformation of packed meshes. The rear section still fits the V8 tails. The four cockpit profiles have separate roof, windshield, pillar, lighting and armour geometry.
- lifters.py and forge_parts.py preserve the Corvid Kit02 components and the Blackline Cargo shell, change how they meet the core and extend the Switchyard freight frame under the cab. The indexed component selections are specific to these source mesh revisions. Recheck after a production Forge rebuild.
- panels.py places bevelled plates and channels along the surface of the original shell. The detail geometry belongs to the part on its side of the seam.
- The browser binds Corvid.png and Vanta.png to GLB materials marked with the forge flag. Unity would need equivalent bindings. Some factory markings are baked into these two colour maps. Each blend contains its regenerated pieces and role materials. The viewer assembles the full kit and displays the textures.

## Rebuild and check

Use the parent Node dependencies, the sibling V8 folder and the existing Forge assets. V8.2 is required for the comparison sheets.

~~~powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
& $blender --background --factory-startup -t 4 --python-exit-code 1 -P generate.py -- lifter
& $blender --background --factory-startup -t 4 --python-exit-code 1 -P generate.py -- scout
python sections.py ../v8.2 .
node build.mjs
node verify.mjs
node compare.mjs
node compare.mjs scout
node mix.mjs
~~~

sections.py samples the actual GLB triangle edges at 21 stations on each side of each cab joint. It checks all 16 cab and core combinations in each class. The measurement spans 0.68 m each way on Lifters and 0.39 m each way on Scouts. A dip is the distance inward from the lower of the two neighbouring silhouette peaks. The outer envelope includes raised fittings. Limits guard against regression on the current kit. This test measures shape continuity, not flight performance.

The Blender audit checks pairwise attachments, unexpected contact, gear and rotor envelopes. Ground clearance is enumerated over 65,536 builds per revised class. The browser tests cover representative builds, part swaps, styles and loadout export.

