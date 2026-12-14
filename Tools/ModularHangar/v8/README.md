# Modular Hangar V8 | Four manufacturers

[Open the hangar](http://127.0.0.1:8765/v8/) or double-click index.html offline.
Use **Load preset** to see a factory aircraft. In **Components**, swapping the chassis keeps the seven other assemblies and the current paint. **Livery** offers factory paint reset and complete builds by manufacturer. Each of the four class tabs keeps a separate draft. V8 writes its own browser saves and leaves V7 saves alone.

| Class | Arcus Aerodyne | Switchyard Flight Works | Corvid Heavy Industries | Vanta Dynamics | Builds |
|---|---|---|---|---|---:|
| Scout | [Wisp](index.html?class=scout#wisp) | [Turnstile](index.html?class=scout#turnstile) | [Scout](index.html?class=scout#scout) | [Needle](index.html?class=scout#needle) | 65,536 |
| Gunship | [Lance](index.html?class=gunship#lance) | [Third Rail](index.html?class=gunship#third-rail) | [Gunship](index.html?class=gunship#gunship) | [Harrow](index.html?class=gunship#harrow) | 331,776 |
| Assault | [Aegis](index.html?class=assault#aegis) | [Lockgate](index.html?class=assault#lockgate) | [Assault](index.html?class=assault#assault) | [Citadel](index.html?class=assault#citadel) | 65,536 |
| Lifter | [Halo](index.html?class=lifter#halo) | [Nightfreight](index.html?class=lifter#nightfreight) | [Lifter](index.html?class=lifter#lifter) | [Cargo](index.html?class=lifter#cargo) | 65,536 |

[Lineup](Lineup.jpg) and [profiles](Silhouettes.jpg) compare factory airframes with a mixed assembly. The mixed column uses Corvid's core, Arcus cockpit and wings, Switchyard tail and gear, and Vanta's rotor deck, boosters, exhausts and paint. Cameras fit each assembly separately. Gunship retains Swift and Hauler, giving six choices in four slots. The total of 528,384 structural builds excludes paint and tail trims.

## Art and integration

- [families.py](families.py) defines the four interfaces, class mounting dimensions, new part IDs and preview stats. M1 through M4 are local prototype codes. Use classId, interface and unityChassisId for integration. The Unity chassis IDs, base health and budgets are checked against ChassisDefinition assets. The four bars are illustrative. Flight, abilities, unlocks and balancing are outside this prototype.
- [bodies.py](forms/bodies.py) blends the new skins into the shared bulkheads. Corvid uses chisel noses, framed glass, exposed leg braces and a tandem Lifter. Vanta adapts a [snapshot](forms/blackline.py) of the Forge Blackline hull stations and rotor centres to the shared deck, leg and outlet clearances. Factory colours, canopy cuts and fittings are prototype interpretations.
- [hardware.py](forms/hardware.py) keeps all lift rotors and their supporting bridges in one slot. Side wings, boosters, outlets and landing gear can still be swapped separately. All four manufacturers have Factory, Sport and Utility tail choices. Wider trim coverage is future work.
- The four Blender scenes contain the two newly generated aircraft per class. [export_kit.py](export_kit.py) copies existing V7 GLBs byte for byte and reads their geometry back into the fit audit. The assembled V8 catalogue includes all four makers. No production Forge imports. Rebuilding needs the V7 kit files. The built V8 viewer is self-contained.
- Socket positions in the manifest are absolute core-local metres. Apply the transform from glTF to Unity (-Z, Y, -X) once and mirror paired meshes on Unity X. The per-part parents list takes precedence over the slot default. JSON retains V7's schema and part ID conventions.

## V10 tail review

Start with the [Corvid Assault High Fin](index.html?class=assault#assault) (`assaulttail`). Review it on all four Assault cores from the side and rear three-quarter view at gameplay zoom. Compare the boom taper, fin proportions and blend into the hull with the Corvid Forge reference. Check the silhouette with Factory trim first, then Sport and Utility.

Review the remaining tails across all four classes for the same issues. Use the V8 lineup and profiles above as the baseline. Keep the existing part IDs and mounts, and rerun the fit and clearance checks after any changes.

## Rebuild from this folder

Use the parent ModularHangar Node dependencies. The Blender step accepts one class at a time.

~~~powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
foreach ($family in 'scout','gunship','assault','lifter') {
    & $blender --background --factory-startup --python-exit-code 1 -P generate.py -- $family
    if ($LASTEXITCODE -ne 0) { throw "Generation failed for $family" }
}
node build.mjs
node verify.mjs
node review.mjs
~~~

Blender checks cross-slot triangle contacts, the original M2 shoulder fairing regions, tail trim hosts, ground clearances and sampled rotor envelopes. Each new rotor head supplies a separate disc. Node checks the exported meshes, paired bounds, Unity metadata and all stat combinations. Edge tests representative builds, tabs, paint, saves and JSON export. Static tests do not establish moving-part clearance or flight behaviour.
