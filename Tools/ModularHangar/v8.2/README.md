# Modular Hangar V8.2

Open [Corvid Lifter](index.html?class=lifter#lifter), [Vanta Cargo](index.html?class=lifter#cargo), [Nightfreight](index.html?class=lifter#nightfreight) or [Scout](index.html?class=scout#scout). Use Clay for unpainted surfaces and Top to compare the cab with the shoulders. V8.2 keeps a separate browser save key.

## Review sheets

- [Forge references, V8.1 and V8.2](Forge.jpg)
- Lifter [side](Side.jpg), [orbit](Orbit.jpg) and [mixed-brand clay builds](lifter-mix.jpg)
- Scout [overhead](ScoutTop.jpg), [side](ScoutSide.jpg), [orbit](ScoutOrbit.jpg) and [mixed-brand clay builds](scout-mix.jpg)

## Source and compatibility

All output stays under V8.2. The renderer reads V8 styles, Gunship and Assault. Generation uses V8 form helpers and existing part libraries. Keep the sibling V8 folder in place. V8.1 and the Forge preview images are needed only for comparison.

- In forge_parts.py, Blender reads Chassis_Lifter from Kit02.blend and Blackline_MaterialWorks.blend via the library API. Only the selected geometry is copied into the new kit. The Corvid cabin, visor, sponsons, engine pods, tower casings and rails retain their Forge UVs. Vanta uses the Blackline hull, lengthened from the rear shoulder, with a modular swept fin assembly. The component indices are specific to these mesh revisions. Recheck the selection after any Forge rebuild, even when the topology counts match.
- The Lifter joints keep their V8 locations and use larger cross sections. Build all V8.2 Lifter parts together. Mixing individual mesh files with older versions can expose a step. Nightfreight remains the armoured modular variant of Mk III. Halo retains its long boom.
- The Scout script deforms the packed V8 cab and core surfaces in Blender and transforms their normals. It preserves the original faces, UVs, material roles and attachments. The common cab width is about 1.68 m. The shoulder widens behind the joint and tapers back to the original engine outlet before the tail.
- Part IDs, stats and socket transforms are unchanged. The GLBs retain per-material forge flags in extras. The Three.js loader binds Corvid.png and Vanta.png once per kit, with a white multiplier for factory paint and relative tinting for overrides. A Unity importer would need the same atlas bindings. Factory markings remain baked into these two colour maps. Blender's lifter.blend contains rebuilt geometry and role materials. Review the final textures and complete assemblies in the web viewer.

## Rebuild

Run from this folder with the parent Node dependencies installed. The Blender scripts read the existing PartForge blend files and factory textures in this checkout.

~~~powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
& $blender --background --factory-startup -t 4 --python-exit-code 1 -P generate.py -- lifter
& $blender --background --factory-startup -t 4 --python-exit-code 1 -P scouts.py -- scout
node build.mjs
node verify.mjs
node compare.mjs
node compare.mjs scout
node mix.mjs
~~~

The Blender audit checks pairwise attachments, unexpected contacts, landing gear and swept rotor envelopes. It enumerates ground clearance for 65,536 builds per revised class. The Lifter generator also checks both sides of each bulkhead against the shared width, roof and floor. The Scout tests compare all 16 core and cab widths. Browser tests and image sheets cover representative builds. These static checks do not certify every surface transition or simulate flight.

