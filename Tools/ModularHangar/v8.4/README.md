# Modular Hangar V8.4

Open [Arcus Halo](index.html?class=lifter#halo), [Nightfreight](index.html?class=lifter#nightfreight), [Turnstile](index.html?class=scout#turnstile) or [Cargo](index.html?class=lifter#cargo). Use Side to check proportions and Orbit to inspect the fin, fork and roof mounts. Each chassis class has its own part library. V8.4 keeps the existing part IDs, class IDs, mount coordinates and loadout format. Browser saves use a separate V8.4 key.

## Review images

- [Four profiles before and after](Profiles.jpg) and [Lifters beside the production Forge](Forge.jpg)
- [All factory builds and four mixes](Lineup.jpg) and [silhouettes](Silhouettes.jpg)
- Lifter [side](Side.jpg), [orbit](Orbit.jpg) and [mixed-brand clay builds](lifter-mix.jpg)
- Scout [top](ScoutTop.jpg), [side](ScoutSide.jpg), [orbit](ScoutOrbit.jpg) and [mixed-brand clay builds](scout-mix.jpg)

Each view frames the complete aircraft. The scale can change between images when a tail or rotor grows.

## Where to make changes

- generate.py builds one class in Blender. The source assets for Scout and Lifter come from V8.3. Gunship and Assault use V8. The generator reads the V8 geometry helpers and writes the local kits folder. The viewer loads all four kits here and shares V8 stylesheets.
- tails.py defines the three replacement tails and their cross sections. Each starts at its class socket. The Halo boom carries a forked stabiliser and rear fan. Turnstile and Nightfreight use different swept fins around transverse fans. The builder regenerates Sport and Utility trim for all three. legacy.py supplies the fan and stabiliser details.
- refit.py restores existing surfaces from the exported GLBs, retaining UVs and split normals. It reshapes Cargo below the belt line and joins the two halves of its freight deck at the cab socket. It also adjusts blade spans, rotor housings, intakes and lower side panels. The Corvid tandem and Cargo quad rotor layouts retain their original spans.
- panels.py projects detail onto the skin. export_kit.py bakes ambient occlusion, writes the GLBs and checks the assembly. The Blender files contain the regenerated components. Unchanged parts are copied into each kit and assembled in the viewer.
- For Unity integration, use the manifest's Unity coordinates and swept discs. The browser binds Corvid.png and Vanta.png to Lifter materials carrying the forge flag. An importer will need equivalent bindings. No Unity assets are generated here.

## Rebuild from this folder

Keep the sibling V8 and V8.3 folders, parent Node dependencies, Blender 5.2, Python and Edge available. The Forge comparison reads existing reference previews from Tools/PartForge.

~~~powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
foreach ($classId in 'scout','gunship','assault','lifter') {
    & $blender --background --factory-startup -t 4 --python-exit-code 1 -P generate.py -- $classId
    if ($LASTEXITCODE) { throw "Failed to generate $classId" }
}
node build.mjs
python sections.py ../v8.3 .
node verify.mjs
node review.mjs
node mix.mjs
node compare.mjs
node compare.mjs scout
node compare.mjs focus
~~~

The Blender audit checks fit, contacts, ground clearance, swept discs and trim attachments. sections.py samples the exported triangles across 16 cab and core pairings each for Scout and Lifter. It also checks the Cargo deck at 98 points and monitors boom depth and the rising lower edge of each revised tail. These are shape checks only.

verify.mjs checks the meshes and statistics for 528,384 combinations across four classes. The Edge tests exercise representative swaps, class navigation, paint, trims, saves and loadout export. The screenshots sample factory builds and selected mixes.

