# Modular Hangar V4

[Open the offline hangar](index.html) or visit [V4 locally](http://127.0.0.1:8765/v4/) while the parent server is running. [Comparison sheet](Comparison.jpg)

The two factory buttons replace all eight parts and the livery. Choosing an individual component keeps the other seven parts and the player's paint. Try Third Rail with the Lance tandem cockpit, rotor, tail and exhausts. Use Clay to check surface transitions and Side with Silhouette to judge the outline. Livery restores the painted view. Save a build before changing presets to keep it in My builds.

## V4 surface design

Under Livery, choose a pattern and tail trim. Component selects the slot for the Finish control. The slot remembers its finish when changing manufacturer. Paint overrides are further down. Reset livery follows the selected chassis. Switching the whole factory build resets the customisation.

- [Surface details](forms/detail.py) adds fine seams at the standard bulkheads, inspection panels, vents, fasteners and engine lids. Lance uses rounded latches and a fine accent line. Third Rail uses angular hatch cuts and contrasting bands.
- Sport adds swept fins and Utility adds short rails. Both are separate Blender meshes. Each trim follows its own tail profile, so swapping tails selects the matching mesh. Factory leaves both hidden. They have no stat effects.
- [Patterns](src/pattern.js) use the assembled position of each shell vertex. Apply the mount offset before evaluating the pattern and leave exploded-view displacement out of it. The designs share the accent and secondary colours. Glass, markings and exposed mechanical materials keep their own shading.
- The three optional component finishes set coating roughness before the wear texture is applied. Matte uses 0.98, satin uses 0.56 and gloss uses 0.21. Factory restores the authored value.

## Preserving the Forge look

The generator uses an isolated adaptation of selected PartForge routines from revision 20214f32. No production Forge modules are imported. Changes upstream need deliberate review here.

- [Lance reference](../../PartForge/previews/WispV2/lance_hero.jpg) shows the stepped glass, smooth hull, twin rotor stack and pusher tail. See [arcus.py](forms/arcus.py).
- [Third Rail reference](../../PartForge/previews/SwitchyardMkIII/thirdrail_mk3.jpg) shows the flush visor, angular shoulders and ducted tail. See [switchyard.py](forms/switchyard.py). The M2 factory build includes a main rotor and omits external payloads.
- [skin.py](forms/skin.py), [geo.py](forms/geo.py) and [mechanical.py](forms/mechanical.py) carry the construction rules. [materials.py](forms/materials.py) sets rounding, bevels, surface roles and manufacturer colours.
- [seams.py](forms/seams.py) defines common bulkhead profiles at +0.54 m and -2.64 m along the forward axis. The loft blends into each profile over 0.53 m. [generate.py](generate.py) cuts and caps the continuous skin. Keep these profiles fixed for M2 compatibility.
- [modules.py](forms/modules.py) adapts the outer hardware, engine beds, rotors and wheel sets for independent swaps. The shoulders intentionally wrap the cockpit and sit under the engine beds. [export_kit.py](export_kit.py) limits those additional contacts to defined regions.

To refine a part, edit its local form or hardware rules and rebuild both factory and mixed views. Compare the nose rake, glass line, shoulder width, tail taper and rotor height before adding smaller details. The comparison uses individually framed views. Three.js lighting, procedural wear and projected markings approximate the original studio appearance.

## Rebuild

Run from this folder in PowerShell. Dependencies come from the parent hangar package. For a fresh checkout install them with `npm ci --prefix ..`.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background --factory-startup --python-exit-code 1 -P generate.py
node build.mjs
node verify.mjs
node review.mjs
```

Blender writes M2_Gunship.blend, parts/*.glb and manifest.json. It checks mesh contacts, ground clearance and sampled rotor clearance. The build bundles assets into hangar.js. Verification loads the GLBs, checks bounds, mirrors and all 256 stat combinations, then exercises representative UI flows in Edge. The optional review script reads two existing PartForge JPEGs and writes Comparison.jpg here. Static checks do not simulate motion or guarantee every trim detail is attached.

## Unity handoff

- [catalog.json](catalog.json) defines slots, choices and placeholder stats. The generated [manifest](manifest.json) contains geometry metadata and mount transforms. Save by part ID with class gunship, interface M2 and schema version 4. M2 slot IDs and mounts match V3. V4 keeps its saves separate. To adapt a V3 loadout, set schemaVersion to 4 and add paint.pattern = "plain", paint.trim = "factory" and paint.finishes = {}. There is no automatic migration.
- Use manifest.trims to match host to build.tail and style to paint.trim. Instance one matching mesh at the same transform as the tail. Factory requires no extra mesh. Each trim is tested against its host and other slot options at export.
- Use metres and absolute core-local mount positions. The parents lists define required physical contacts. Do not nest transforms through those lists.
- For raw glTF positions, Unity XYZ equals (-Z, Y, -X). Handle handedness and winding once, accounting for any conversion already performed by the importer. Use mountUnity for converted meshes. Paired assets contain one side. Reflect the copy across local glTF Z or converted Unity X.
- Recreate the material roles and projected markings in Unity. The prototype has no Unity importer, physics, ability implementation or balance pass.

