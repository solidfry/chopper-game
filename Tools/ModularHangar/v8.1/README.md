# Modular Hangar V8.1 | Lifter review

[Open Nightfreight](http://127.0.0.1:8765/v8.1/?class=lifter#nightfreight) or double-click [index.html](index.html). Select the complete aircraft under **Load preset**. Picking a core alone preserves the rest of the installed parts and paint.

[Forge references and both generations](Forge.jpg) / [Orbit comparison](Orbit.jpg) / [Side comparison](Side.jpg)

The comparison views use independent framing. The original render cameras and lighting differ from the prototype. V8.1 stays alongside V8, which supplies the shared styles, original parts, geometry helpers and other three class bundles. Browser saves use their own V8.1 namespace. The UI, kit generator and review outputs here can change independently of production.

## Shape review

- [Nightfreight](index.html?class=lifter#nightfreight) keeps the Switchyard Mk III visor, braced mast, underslung container and transverse fan. Most of the new bulk is in the stepped cheek armour, shielded shoulders and engine housings. A narrow neck joins the original duct. The three rail marks belong to the shoulder parts.
- [Cargo](index.html?class=lifter#cargo) uses Blackline's paired roof crosswings, compact triple service fans, short stern and small swept fins. The front and rear crosswings sit at different heights to clear interchangeable engines. The tops of the assembled rotor meshes are 2.366 m above the origin, down from 2.682 m in V8.
- [Corvid Lifter](index.html?class=lifter#lifter) takes its tandem towers, squared rear ramp, cabin panels and lower sponsons from Kit02. The rear ramp is a distinct tail part. Both tyres on the central nose fork share one seat. The rear pair of legs also use twin wheels.
- [Halo](index.html?class=lifter#halo) retains the Arcus cockpit, body, landing gear and propulsion. Its boom narrows behind the joint, keeping the existing twin fins and pusher.

## Build and test

Use the parent Node dependencies and retain the sibling V8 folder. The class kit is assembled from regenerated pieces and unmodified V8 GLBs. The Blender file contains the regenerated pieces only. The complete assemblies are in the viewer. The Forge preview files are only needed for compare.mjs.

~~~powershell
& 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe' --background --factory-startup --python-exit-code 1 -P generate.py -- lifter
node build.mjs
node verify.mjs
node compare.mjs
~~~

[Lifter geometry](lifters.py) keep the V8 part IDs and socket transforms. Cargo and Corvid rotor bodies now contact both the core and the cab. Their part-level parents field records both surfaces. The rotor block remains a single removable assembly. Each new rotor head has its own swept disc in metres in Unity coordinates. Tails retain their own Sport and Utility fittings.

Blender checks 136 required pairwise contacts, unwanted intersections across slots, eight trim hosts and eight rotor envelopes. It checks ground clearance across 65,536 structural combinations. Runtime tests cover representative assemblies and exported loadouts. Static tests do not simulate flight or validate every decorative seam. Unity integration, gameplay balance and the separate V10 tail review remain future work.
