# V6 | Manufacturer styling

**First playtest.** Load Swift, fit Sport across the aircraft, change just the landing gear to Utility, then replace the Arcus wings with Switchyard Cleats. The wings should still look sporty, this time with Switchyard's clipped shapes and visible seams. The skids, paint and remaining parts should stay exactly as the player left them.

## Scope and status

The terminal preview in this folder uses V5's 24 structural parts and existing tail trim. The cosmetic expansion below is planned. Keep all future writes under V6. Leave V5, Unity scenes, production Forges and their assets unchanged.

Offer Factory, Sport and Utility independently on four slots. Factory removes the extra mesh. Two tails, four wing sets, four booster sets and four gear sets need 28 fitted trim assets in total, including the four existing tail kits. That gives **81 trim combinations per structural build** before paint. Trim never affects stats, abilities, attachment points or ground height.

| Slot | Arcus Sport / Utility | Switchyard Sport / Utility |
| --- | --- | --- |
| Tail | Swept rising fins / curved grab rails | Clipped fins / square brackets and rails |
| Side wings | Tapered tip caps / inset service strips | Angled fences / ribbed edge guards |
| Boosters | Smooth intake lips / flush service covers | Faceted intake brows / exposed vent frames |
| Landing gear | Streamlined cuffs / slim steps | Split fairings / reinforced steps |

Preserve the Forge's original silhouettes. Use its rounded lofts, fine pinstripes and recessed fittings for Arcus. Use stepped planes, clipped corners and contrasting fasteners for Switchyard. Follow the manufacturer of each fitted component, even on a mixed build. Leave glass, tail numbers, vents and the visible running surfaces clear.

## Delivery order

1. **Prove the look on wings.** Bring the isolated V5 Blender sources and catalog into V6. In `forms/detail.py` and a new `forms/trim.py`, adapt the two tail builders and author Sport and Utility for Kite and Cleat. Use the host profile and material roles. Compare both on the same Lance core with the same paint in orbit, top and clay views. Check that each style reads at normal gameplay zoom and that the two brands remain recognisable with paint disabled. Review these images before producing the rest.
2. **Make the choice persistent.** Update `catalog.json`, `generate.py` and `export_kit.py`. Write a local V6 manifest and switch the preview's asset paths to it. Index trim by host part ID and style. Each GLB uses its host's local pivot and mirror rule. In `src/finish.js`, attach once per side, mirror with the host, inherit its finish and move together in exploded view. Exclude trim geometry from projected fleet numbers. Factory renders no extra mesh.
3. **Let players mix styles.** In `src/details.js`, `src/livery.js` and `src/app.js`, add a Style row for each supported slot, a whole-build shortcut and a Mixed indicator. Show the equipped part and thumbnail. Keep pattern, finish, paint and trim resets independent. Only an explicit whole-build action changes all four styles. Use the preview terminal controls and game palette. Check keyboard focus, desktop and narrow layouts.
4. **Complete coverage.** Fit Glider and Shoulders, then all four booster sets and all four gear sets. Prioritise clearance around the shoulder and engine seam. Fit wheel cosmetics to the struts and skid cosmetics above the soles. Add a side-by-side Factory / Sport / Utility sheet for both brands and a mixed build in `review.mjs`.
5. **Save and hand off.** Store stable style IDs under `paint.trims` keyed by `tail`, `wings`, `boost` and `gear` in schema 6. Missing keys mean Factory. Read V5's scalar `paint.trim` into the tail only when copying old saves to the new key. Preserve the original browser data, overrides, markings and structural IDs. Use the same conversion for JSON loadouts. Keep UI palette preferences outside loadout JSON. Document host-local transforms, pairing, material roles and the M2 axis mapping for Unity.

## Checks before release

- In Blender check all 28 trims against their own hosts, every compatible neighbouring part and other simultaneously visible trims, including mirrored copies. Check the ground plane and sampled rotor envelope. Flag unintended overlaps with both IDs. Keep the existing 4,096 structural checks.
- In `verify.mjs` resolve all 81 style combinations for every structural build without rendering each one. Assert equal stats and exactly one style per supported slot. Render representative swaps, mixed builds, all presets, exploded view, migration, reset and save/reload/export. Check 320, 390, 901 and 1440 px widths.
- Compare bundle size, initial load, active triangles and draw calls with the preview on the same machine. After 100 repeated switches, verify stable geometry and texture counts and no duplicate meshes. Review side, front and top captures against V5 and the existing Forge references.
- From V6 run the following once the local generator and review script are present.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background --factory-startup --python-exit-code 1 -P generate.py
node build.mjs
node verify.mjs
node review.mjs
```

**Later iterations.** Add cockpit and rotor housing styles once the four-slot workflow feels good. Test Industrial on one manufacturer before expanding to Luxury, Prototype and Stripped. Keep the Unity importer, flight simulation and stat balancing separate.

## Chassis backlog

The active classes are Scout, Gunship, Assault and Lifter.

- **Interceptor** is an unscheduled idea for a high-speed pursuit chassis. Revisit whether it needs a separate class or fits the existing Scout role, as Blackline's Needle already does.

