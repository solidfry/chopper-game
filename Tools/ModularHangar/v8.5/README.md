# Modular Hangar V8.5

Open [High Fin in Wireframe](index.html?class=assault&view=wire#assault), [Needle](index.html?class=scout#needle), [Harrow](index.html?class=gunship#harrow), [Lockgate](index.html?class=assault#lockgate) or [Cargo](index.html?class=lifter#cargo). You can also open index.html offline with the sibling V8 stylesheets present. Saves use their own V8.5 key. The loadout format, stats and slot IDs are unchanged.

## Profile review

- [V8.4 and V8.5 side by side](Profiles.jpg) and [from above](ProfilesTop.jpg)
- [Remaining Scout, Gunship and Assault profiles](Fleet.jpg)
- [High Fin on the four Assault cores](HighFin.jpg) and [Factory, Sport and Utility](Trims.jpg)
- [All factory builds and four mixes](Lineup.jpg), [silhouettes](Silhouettes.jpg) and [wireframes](Wireframe.jpg)

The viewer frames each assembly separately. The size on the sheet varies when the length or span changes.

## Geometry

The V8.5 generator builds on the same source packs as V8.4. It reads V8.3 for Scout and Lifter, V8 for Gunship and Assault, plus shared V8 geometry helpers. It writes only the local kits folder. A class .blend contains regenerated geometry. The viewer assembles it with the copied parts.

- refit.py samples 59 sections along the rear of each Scout, Gunship and Assault chassis. It shapes the shoulders, underside and roof into the existing tail socket, updating normals while retaining the skin UVs.
- tails.py uses class-specific socket outlines and individual boom sections. Each row gives the longitudinal position, half width, bottom and top in metres. Vanta has a recessed illuminated sill and swept fins. Cargo keeps the top level under the twin fins. Switchyard uses enclosed transverse fans. Arcus retains its original fan and stabiliser designs from the modular snapshots in legacy.py.
- corvid.py follows the Kit02 box boom, paired collars, access panels and striped endplate. The height, taper, fins and rotor vary by class. The original Assault reference is in [Kit02](../../PartForge/previews/Kit02/assault_views.jpg).
- All rebuilt tails regenerate Sport and Utility at their own pivots. The earlier Lifter deck, Halo, Nightfreight and Corvid ramp are retained. For textured GLBs the viewer binds Vanta.png and Corvid.png to materials with the forge flag.
- sections.py compares the exported triangle sections against V8.4. It samples 0.703 m either side of the tail joints on all 48 combinations across M1 to M3. A reversal is the largest local increase in half width or height, or a descent of the lower edge moving aft. This includes raised fittings. It also guards the cockpit joins on Scout and Lifter, the flat Cargo underside, the roof ahead of its fins and three earlier boom profiles.

## Wireframe data and Unity handoff

Select **Wireframe** under **View**. The selected component is amber. Select another slot, swap parts, change tail trim or explode the assembly. Wire data loads once per class on demand. The viewer fills depth first with a shaded surface, then draws visible edges. The faint rim lighting is a preview aid on smooth areas. It stays separate from the line data.

The build bakes 136 structural parts and 32 tail trims. wire.mjs follows the game's WireframeMesh.Build approach. It joins split vertices by position on a 0.1 mm grid across the material primitives, records boundaries and creases above 35 degrees and pushes the lines outward by 10 mm. verify.mjs checks those settings against the game's HangarSettings asset. No Unity files are written.

- Each kits/<class>/wire/index.json maps part and trim IDs to a .bin file, segment count, slot and optional trim host. The wire.js bundle provides the same data to the browser for offline use.
- Each segment is six little-endian Float32 values, two successive XYZ endpoints in metres in the part's local glTF coordinates. There is no header. Each file has 24 bytes per segment. Use sequential indices and line topology. The offset is already included.
- For a Unity consumer convert each endpoint (x,y,z) to (-z,y,-x) once, apply the manifest slot's mountUnity once, and mirror paired pieces on local Unity X. Parent each trim alongside its host. The two sides can share a single wire mesh. If an importer already converts axes, use its equivalent transform only once.
- These files are suitable inputs for per-part effects. Use the same local transforms as the rendered parts, cache by class and part ID, and draw only the selected trim. The browser prototype demonstrates slot selection and explosion. Unity runtime import, animated subassemblies, in-match effects and profiling are still separate work.

## Rebuild from this directory

Use the parent Node dependencies, Blender 5.2, Python and Edge. V8.4 is needed for the comparison sheets.

~~~powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
foreach ($classId in 'scout','gunship','assault','lifter') {
    & $blender --background --factory-startup -t 4 --python-exit-code 1 -P generate.py -- $classId
    if ($LASTEXITCODE) { throw "Failed to generate $classId" }
}
node build.mjs
python sections.py ../v8.4 .
node verify.mjs
node review.mjs
node compare.mjs focus
node compare.mjs focus top
node compare.mjs
node compare.mjs highfin
node compare.mjs wire
~~~

The Blender audit checks part contacts, gear seating, ground clearance, trim attachment and rotor envelopes. Node validates geometry, wire bounds, IDs and statistics for 528,384 structural combinations. Edge exercises representative swaps, trim and shading changes, class switching, paint, saves and JSON export. These are static assembly and viewer tests. Flight and dynamic clearances are outside this prototype.

