# Modular Hangar V7 | Chassis classes

Open [index.html](index.html) offline or use [the local hangar](http://127.0.0.1:8765/v7/). Use the Scout, Gunship, Assault and Lifter tabs at the top. When a tab has focus, the left and right arrow keys cycle through classes. Switching keeps the camera angle, shading and selected component category. **Load preset** changes the entire aircraft and paint. To change the core alone, select **Chassis** under Components. Each class has its own saves and a tab-local draft on class change. Save the build to keep it beyond the session.

[Lineup](Lineup.jpg) and [side silhouettes](Silhouettes.jpg) show the two factory builds and a mixed assembly for each class. The mixed column uses the Switchyard core, rotor, engines and exhausts with Arcus cab, tail, wings and gear. Each view is framed independently. Use the manifests for dimensions.

| Class | Arcus / Unity ID | Switchyard / Unity ID | Structural combinations |
|---|---|---|---:|
| [Scout](index.html?class=scout) | Wisp / 31 | Turnstile / 11 | 256 |
| [Gunship](index.html?class=gunship) | Lance / 32 | Third Rail / 12 | 4,096 |
| [Assault](index.html?class=assault) | Aegis / 33 | Lockgate / 13 | 256 |
| [Lifter](index.html?class=lifter) | Halo / 34 | Nightfreight / 14 | 256 |

All eight slots are independent within class. Each new class has two options per slot. Gunship keeps all V5 options. The four classes together offer 4,864 structural builds. Factory, Sport and Utility tail trim, finishes and livery remain independent. The wider bodywork expansion in [the V6 plan](../v6/PLAN.md) remains future work.

## Shape rules

- **Scout** pairs a teardrop canopy and low runners with the alternative industrial visor, short duct and three wheels.
- **Gunship** uses the existing M2 assets. Swift and Hauler remain available as additional presets.
- **Assault** has a wider cross-section, a deep belly and broad wings or armoured side housings. Aegis carries a twin-fin pusher, Lockgate a large transverse duct.
- **Lifter** pairs Halo's enclosed windowed cargo body with Nightfreight's open freight bridge. The wings slot accepts a delta or a pair of box pods. Halo has a nose wheel and two faired mains. Nightfreight uses four twin-wheel bogies.

[Airframes](forms/airframes.py) adapts the Wisp V2, Aegis and Halo skins and tail sections from a local snapshot of PartForge sleek.py at bf9498b6. [Switchyard](forms/switchyard.py) uses the Mk III stations already isolated for V5. [Hardware](forms/hardware.py) creates separate parts. [Seams](forms/seams.py) blends each maker into the class's two common bulkheads, then [generate.py](generate.py) splits and caps them. The authoring scripts do not import the production Forges.

### Heavy-class landing gear

[Compare the eight gear swaps](Gear.jpg). Each row holds the rest of the aircraft fixed. [Front and side views](Stance.jpg) show wheel spacing and position against the lower hull. Both [Assault](index.html?class=assault) and [Lifter](index.html?class=lifter) retain their original gear part IDs. Their stance, wheel spacing and fairings are authored in [landing.py](forms/landing.py). The cockpit and main body can be swapped independently of the legs.

- Aegis and Halo each use a single centre-line nose fork, faired mains and separate wheel spats. The Halo assembly includes load-bearing shoes under the cargo spine.
- Lockgate has two forward legs and one short fork on a swept rear support. The support belongs to the gear, so changing to the Aegis tail keeps the third wheel. Use the part-level cab and tail contact list for this assembly.
- Nightfreight stands on eight tyres sharing four axles. Rear mounting plates span the different depths of the two cargo bodies.

The export check counts each tyre touching the same ground plane and tests the left, right or centre attachments on every compatible host. The prototype shows the extended position only.

## Rebuild and review

Use PowerShell in this folder with the parent package dependencies installed. Run a single Blender command with the final class argument to rebuild one family. The three new scenes live in kits/<class>/<class>.blend. The original Gunship source remains in V5.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
foreach ($family in 'scout','assault','lifter') {
    & $blender --background --factory-startup --python-exit-code 1 -P generate.py -- $family
    if ($LASTEXITCODE -ne 0) { throw "Generation failed for $family" }
}
python families.py
node build.mjs
node verify.mjs
node review.mjs
node gear-review.mjs
node stance.mjs
```

[families.py](families.py) defines the class geometry, prototype part choices and a snapshot of the Unity chassis metadata. Running it directly stages the V5 Gunship GLBs in V7. [build.mjs](build.mjs) embeds each kit in its own offline bundle. The shared viewer loads each class on first use and keeps its models and thumbnails in memory for quick switching. [theme.mjs](theme.mjs) reads the game's font and colour files. All outputs stay inside V7.

## Unity handoff and limits

- Use classId and interface together. M1 to M4 are internal prototype labels in this iteration. The stable game identifier is unityChassisId on each core and in the exported JSON. Keep these IDs separate from the descriptive slot and part IDs. V7 stores builds separately from earlier versions.
- As in V5, mounts are absolute metres relative to the core. Convert raw glTF positions to Unity as (-Z,Y,-X) once. Mirror paired parts on Unity X. A part's parents are its required physical contacts. Select trim by host and style, using the tail's own mount.
- Base HP and weight budget come from ChassisDefinition assets. The four bars are illustrative and do not simulate Unity gameplay. There is no Unity importer, payload system, flight model or balance pass in this preview.
- Blender checks mesh contacts, unexpected intersections across slots, ground support, sampled rotor clearance and trim hosts. Node checks all GLBs, mirrored bounds and stat combinations. Edge exercises representative mixed builds, class switching, draft restoration, save and JSON export. Static checks cannot prove animated clearance or the attachment of every decorative detail.

