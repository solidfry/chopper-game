# Modular Hangar V9.2.1

[Corvid Assault](index.html?class=assault#assault) / [Corvid Gunship](index.html?class=gunship#gunship) / [Wireframe](index.html?class=gunship&view=wire#gunship)

## Corvid design review

The [side and perspective comparison](Detail.jpg) uses the V9.2 viewer on the left. The [swap sheet](Cabins.jpg) and [wireframe sheet](Wireframe.jpg) each have one pair of rows per class. The first row fits Corvid's cockpit to each core. The second fits every cockpit to Corvid's core. The other slots keep their Corvid factory parts.

The Kit02 reference has a flat-sided utility body, a low front seat, a raised rear seat and separate windscreen planes. The Assault carries a taller step, heavy brow, deep side housings, a clipped grille and red marker lights. The Gunship uses a longer windscreen, thinner uprights, smaller cheek plates and a narrow optical fairing. Colour and wear remain editable. The default Corvid finish for these two classes uses muted olive and charcoal with amber accents.

## Blender source and handoff

corvid_airframe.py builds both cockpits. SEAMS defines the fixed aft rings. Each class has its own longitudinal stations for the keel, deck, sill, roof and glass widths. RAKE shifts the tops of the windows aft. Window frames use those same corner positions. Keep each seam and all of the nearby profile checks intact when adding variants. The hardware stays on the cockpit during swaps.

The generator imports unchanged class meshes from V9.2 for clearance checks. The two Blender scenes contain only the newly authored cockpit assemblies. The full assemblies are available through the HTML viewer and kits/<class>/manifest.json. Only assaultcab.glb and gunshipcab.glb change shape. Keep the existing pivots, part identifiers, stats and slots. The two corresponding wire buffers are regenerated from the mesh edges. No production assets or Unity scenes are edited.

## Rebuild

Keep V8 for shared Blender and viewer dependencies and V9.2 for baseline kits. Run in this directory with the parent Node dependencies, Edge, Python and Blender 5.2 installed.

~~~powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
foreach ($family in 'assault','gunship') {
    & $blender --background --factory-startup -t 4 --python-exit-code 1 -P generate.py -- $family
    if ($LASTEXITCODE) { throw "Generation failed for $family" }
}
node build.mjs gunship assault
python -B sections.py ../v9.2 .
node verify.mjs
node compare.mjs
node compare.mjs mix
node compare.mjs wire
node review.mjs
~~~

Use node verify.mjs --geometry-only for a quick check of exported meshes, wire buffers, bounds, part counts and stats without launching Edge. Blender checks mounting and static clearances. The [lineup](Lineup.jpg) and [silhouettes](Silhouettes.jpg) give additional context at fleet scale.
