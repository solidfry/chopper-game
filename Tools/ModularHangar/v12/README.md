# Modular Hangar V12

[Open Harrow](index.html?class=gunship#harrow) · [Gunship reference comparison](review.html) · [Factory fleet](fleet.jpg) · [Wear comparison](detail.jpg) · [Mixed builds](mixed.jpg) · [V11 handoff](../v11/HANDOFF.md)

## V13.5 geometry audit (in progress)

- **Z-fighting:** `lift()` in `../v11/fleet_checks.py` moves each smaller fitting 1.5 mm proud of the larger face below it. `refit.py` applies it to every rebuilt part. `FLUSH` in `refit.py` sends 25 V10.4 gear, tail and intake parts through the rebuild for this step only. Only the faces in the shared plane move, so outlines stay the same. The largest move is 3.3 mm (stacked fittings on the Wisp and Turnstile tails).
- **Check:** the coplanar check now measures the real gap between two faces. Faces at a small angle count only the band that lies within 0.5 mm. Overlaps went from 171 to 9.
- **Mirror check:** twins are matched by outline only (a twin can be a copy, not a mirror image), and the centreline test uses the outline, not the vertex centroid. `symmetrize()` in `fleet_checks.py` moves twins that are up to 6 mm out of line halfway each, and snaps fittings that cross the centreline by up to 4 mm to 0.3 mm short of it. Mirror errors went from 117 to 66. The 66 left are the Lifter body and cockpit (V10.4: the fittings on one side stand 10 to 40 mm further out), the Gunship nose lenses (two sizes, by design) and one Cargo panel.
- **Normals:** a new check finds faces whose shading normal is more than 60 degrees off the face. 44 parts had them. `corner_normals()` in `refit.py` gives such corners the normal of the neighbouring faces in the same plane. This removed the light, streaked band at the rear of the Lifter belly (the V10.4 strip faced down but shaded as if it faced aft). Four small cases remain (three rotors, Reeds gear).
- **Weld before moving:** the exporter rounds to 0.01 mm, so `settle()` welds points within 0.012 mm before it groups fittings. Without this, moved fittings opened seams on the Turnstile and Assault cockpits.
- **Joints:** `../v11/joints.py` audits every core end against every tail root of its class. The tail socket is the sealed 72-point end ring of the Cargo core (`baseline.check_cargo`). The Lifter rear joint zones (core x 2.79 to 3.23, tail root 0 to 0.54) are built again by `joints.rebuild_zone()`: new rings run from the kept frame section to the socket, with a monotone radius and a monotone half breadth, so the outline from below narrows steadily into the tail with no swell. The tail's recessed side door (x 0.08 to 0.37) was in the zone and is gone. At the cockpit joint (x −1.57), `joints.even_joint()` moves the shared joint ring points to the midway outline of the rings 20 cm either side, on the cab and the core alike. A straight dark seam strip 8 cm in front of that joint cut in and out of the skin and is removed (`cleanup.redundant`). The owner's screenshots are in `../v11/references/lifter-*.png`.
- **Switchyard (V13.5):** `../v11/switchyard.py` builds the Cleat wing as one hull: the authored root to the -1.34 station, then the same section bends down through a 90 degree knuckle into the end plate (no separate plate, no tan block). The root chord is shortened to sit inside the Third Rail mount. The Third Rail mount loses its two octagon panels and becomes a narrow root flange with its bolt row below the wing. The Twin Stack loses its side cover: a second box inside it came out through the face, with slats, a tag and bolts on top (`REMOVE` in `refit.py`). `switchyard.guard()` puts a new folded armour plate over the outer engine, with one recessed vent; no other piece crosses its skin. [Current](twinstack-after.jpg). Captures take `core+part+part` for mixed builds: `--shot=name:gunship,thirdrail+cleat+twin,...`.
- **Third Rail cockpit (V13.5):** `switchyard.hard_edges()` gives the Mk III Visor and the Third Rail core flat plate shading with a hard edge at each turn over 12 degrees. `switchyard.shoulder()` builds the last 0.63 m of the cab again as flat plates with one side chine down to the joint. Both end rings keep their points. [Current](thirdrail-cockpit-after.jpg).
- **Rebuild order:** run `studio.py` before `pilot.py`. `pilot.py` bakes from the packed `.blend` scenes that `studio.py` writes, and `export_review.py` fails if they are old.
- **Captures:** `node ../v11/orthographic.mjs --v12 --shot=name:class,core,x,h,z,width,azimuth,elevation[,view]` writes any one-off view.
- **Left for a fix by hand:** 9 overlaps. Two are folded faces inside one mesh (Lifter cockpit 555 mm², Assault cockpit 24 mm²). One is a pair of mirror twins at the Wisp cockpit centreline; `lift()` does not move twins, because that breaks the symmetry. The others are paint and trim inlays on the Lifter. The 117 mirror errors are next.

## V13.4 glass and Vanta review

[Compare the Vanta changes](vanta.jpg) · [Lifter glass](lifter-glass-orbit.jpg) · [Glass sheets](glass-lifter.jpg)

- **Vanta pods** (Needle, Harrow, Citadel, Cargo): the top slats were coplanar with their plate and z-fought. They are removed and the plate stays flush. The loose rods, struts and low bars round the side vent are removed. The five side louvres stay.
- **Vanta side box:** the slatted box below each pod is removed. On Needle, Harrow and Citadel the left slats sat 2 to 4 mm aft of the right ones. `REMOVE` in `../v11/refit.py` now takes an optional third value, the hit count, for such unmirrored fittings.
- **Vanta roof:** the skewed louvres beside the Needle rotor pylon and the stepped slats on the aft face of the Needle, Harrow and Citadel pylons are removed.
- **Panel seams:** the relief projection now uses the absolute span (`project.mjs`, `studio.py`, [contract](V12.md)). Both halves of a one-piece body show the same seams. Before, the left half sampled a different part of the tile.
- **Edge chips:** `surfaces.json` has a `chip` band width per maker (`bake.py`). Vanta uses 6 mm, the others keep 17 mm. The 17 mm band covered the narrow Vanta roof chamfers, which then looked like frayed seams.
- **Nightfreight:** the side panes have smooth reflections (`../v11/glazing.py`). Its cockpit bake is regenerated.
- **Lifter crew glass:** the original hull ran on inside the visor and hid the seats. `hollow()` in `../v11/freight.py` removes the 74 hull triangles inside the closed visor. `baseline.py` allows that opening only where the visor encloses every edge of it. The sealed Lifter is unchanged.

Capture with `node ../v11/orthographic.mjs --v12 --vanta` (duct, roof, side and a top-down `deck` of the core alone). Add `--tags=deck` for some views only, and `--before` for the reference set. Keep the `before-*-vanta-*.jpg` files.

## V13.3 cockpit bakes

Compare MaterialWorks with the reloaded 2K normal under the same lighting in [Scout](bakes-scout.jpg), [Gunship](bakes-gunship.jpg), [Assault](bakes-assault.jpg) and [Lifter](bakes-lifter.jpg). There are 20 cockpit parts and 21 sets of maps. Harrow uses distinct UVs on the standard socket and the fitted factory collar.

Blender runs `pilot.py` on all four classes by default. Pass `-- gunship` to regenerate a class, or `-- harrowcab harrowcab-joined` for both Harrow fits. Rebuild bindings and packed scenes first if the geometry, material settings or rescue marking changes. Run `python -B export_review.py` to verify UVs and hashes and build the catalogue, then `node ../v11/review.mjs --v12 --cockpits` to check the paired captures. The image check compares mean absolute RGB differences over foreground pixels. Each pair uses a fixed camera, and both sides keep live glass, interior geometry and decals.

The runtime test exercises the skin mask and wear map at three wear settings. The browser still uses live materials. The [interchange contract](V12.md#optional-cockpit-bakes) describes how to choose a bake. Other modules, production Unity import and device performance remain open.

## V13.1 and V13.2 surface review

[Compare the four finishes](finishes.jpg) at the same factory wear setting for each pair. These changes run in the existing V12 viewer and use its interchange format. Gunship, Cargo, Aegis and Nightfreight are the close-up references. The coating defaults apply across the fleet.

Corvid uses countersunk fasteners and staggered seams. Vanta uses a satin composite finish with swept, rebated seams. Arcus has smoother paint and lighter weathering. Switchyard uses larger cast panels with recessed quarter-turn locks. The Switchyard wing and booster models carry their own ports and seals, so they skip the extra panel texture. The enclosed Gunship and Assault models also carry hull paint across the old windscreen sill.

Run `node ../v11/orthographic.mjs --v12 --finishes` and `node ../v11/review.mjs --v12 --finishes` after the regular build. Preserve the earlier `before-*-finish.jpg` and `before-*-paint.jpg` references. The browser and Blender read coating values from `surfaces.json`. Regenerate via `bake.py` after changes to the coating table. The V13.3 cockpit pass uses these coatings for all four manufacturers.

## Lifter hardware and Corvid material checks

[Compare the Lifter pod and compressor](lifter-hardware.jpg). Both doors share their roof perimeter with the housing. Their covers sit 9 mm below the roof and the release pockets reach 31 mm. The shell now uses the Corvid MaterialWorks finish without the old fan prints. Lamps, cargo packs and selected fittings retain the authored atlas. The rolled inlet has a 258 mm throat radius and a static 15-blade compressor. The backing closes the duct behind the rotor. The model does not simulate airflow.

Rebuild the M4 class from `../v11/lifter_hardware.py` via `refit.py -- lifter` in Blender. The V11 baseline checks hatch depth, blade clearance and mesh quality. Preserve the previous close-ups with the `before-` prefix. [Compare the normal bakes](corvid-bakes.jpg) for all four enclosed Corvid cabs. Use `pilot.py -- liftercab` in Blender for just the sealed M4.

## Switchyard inlets

[Compare the three Switchyard inlets](lifter-hardware.jpg) in the last four rows. Nightfreight has six guide vanes. Lockgate and Turnstile each have four. Their front openings follow the original casing perimeter, with a bevelled lip and a recessed back wall. The side ports and mounting sockets retain their original positions.

Blender's `../v11/refit.py -- lifter assault scout` rebuilds all three classes using `inlet()` in `../v11/coachwork.py`. Run the V11 build and refresh V12 as usual, then run `node ../v11/orthographic.mjs --v12 --ducts` before `node ../v11/review.mjs --v12 --freight-fit`. Keep the `before-duct-` images for comparison. The baseline checks inlet depth, vane setback and clearance to the mounting bracket.

## Cargo and Gunship proofs

[Cargo aft fuselage](cargo-join.jpg) shows the corrected shoulder and closed tail socket. Edit the loft and forward keel in `../v11/cargo.py`. Rebuild the Lifter class using `refit.py -- lifter` in Blender, run the V11 build there, then regenerate the V12 panel maps and viewer. The V11 baseline checks the exported core for winding, degenerate triangles, closed edges, shoulder taper and fit with each M4 tail.

[Cargo rear wall](cargo-wall.jpg) compares three angles. The revised lining leaves the mating cap intact on the exterior. A separate pressure wall sits 52 to 84 mm inside the cockpit. The Blender check tests 247 sight lines. Capture the current geometry with `node ../v11/orthographic.mjs --v12 --bulkhead`. Keep the original before images for the comparison.

[Gunship normal bake](normal-proof.jpg) compares the live MaterialWorks graph with a reloaded tangent normal from the enclosed M2 cockpit. The [pilot contract](V12.md#optional-cockpit-bakes) explains the UV stream and three skin-independent maps. The reference skin test uses solid paint with wear set to 0, 0.65 and 1. It checks that metal exposure rises and that the protected samples retain their input values. The mapping from wear to dirt and chips is provisional. No production textures or Unity assets were changed.

## Cockpit glass and GPU rendering

Compare [Scout](glass-scout.jpg), [Gunship](glass-gunship.jpg), [Assault](glass-assault.jpg) and [Lifter](glass-lifter.jpg). Each sheet shows the old finish and the new finish in the same light. The Corvid row uses the optional glazed cab. Factory Corvids retain their solid covers.

The 16 glazed cabs now have fitted seat and console silhouettes behind tinted dielectric glass. The existing gasket mask keeps the seal opaque. The viewer uses a single transparent pass with view-dependent highlights and a dark reverse surface. Blender keeps the glass editable in the MaterialWorks graph. Its lighting and reflections differ from the hangar. Both use a thin pane approximation without refraction. The flight decks are visual inserts. The structural audit still checks the exterior kit separately. Check the inserts against the cab surfaces with `interiors.py` and against the packed scenes with `check_scenes.py`. In Blender toggle the flight deck child with its parent when switching to a hidden glass alternative.

The active viewer, Edge capture and test scripts request the high-performance GPU. The browser runner prints its WebGL adapter and retries with software if WebGL2 is unavailable. The Blender proof and benchmark scripts prefer OptiX, then another supported GPU backend, with CPU fallback. The GPU settings are local to the render process. Mesh generation, NumPy texture preparation, collision checks and archive verification still use the CPU. The Windows test machine reported an RTX 5090 for both Edge D3D11 and Blender OptiX.

## Crew systems and wing access

Review the [wing hatches](wing-service.jpg), [crew sensors](crew-systems.jpg) and [armour](crew-armour.jpg). Each sheet pairs the previous geometry on the left with the latest build on the right.

Nine wing variants have a swept opening, a stepped seal and a recessed release modelled into the airfoil. Read the warning from the wingtip. In Blender, keep the mirrored wing object's pass index at 1 for the stencil orientation. The M4 freight pod uses the separate hatch layout above.

Wisp uses a recessed position light. Needle, Harrow and Citadel have a fixed optical unit on each side. The camera design takes inspiration from [multispectral helicopter vision systems](https://www.elbitsystems.com/air-space/aircraft-systems/enhanced-vision-systems/brightnite). These are visual models. The exported retaining rings clear the outer skin by 7.2 mm on Needle and Harrow and 10.08 mm on Citadel. Switchyard uses a single bevelled housing with a protected lamp. The two tandem Corvids carry a pair of armoured covers on each side, including on the glass options.

Edit [service.py](../v11/service.py) for wing geometry and [fairings.py](../v11/fairings.py) for cockpit fittings. Run the V11 rebuild before regenerating V12. Keep the original `before-` views. The comparison command reads those files without replacing them.

## Arcus and Switchyard

Compare the eight factory builds below. Each pair uses the same orthographic camera and lighting. The shared authoring source is [coachwork.py](../v11/coachwork.py).

| Aircraft | Side | Three-quarter |
|---|---|---|
| Wisp | [Before](before-wisp-flank.jpg) / [Current](wisp-flank.jpg) | [Before](before-wisp-quarter.jpg) / [Current](wisp-quarter.jpg) |
| Lance | [Before](before-lance-flank.jpg) / [Current](lance-flank.jpg) | [Before](before-lance-quarter.jpg) / [Current](lance-quarter.jpg) |
| Aegis | [Before](before-aegis-flank.jpg) / [Current](aegis-flank.jpg) | [Before](before-aegis-quarter.jpg) / [Current](aegis-quarter.jpg) |
| Halo | [Before](before-halo-flank.jpg) / [Current](halo-flank.jpg) | [Before](before-halo-quarter.jpg) / [Current](halo-quarter.jpg) |
| Turnstile | [Before](before-turnstile-flank.jpg) / [Current](turnstile-flank.jpg) | [Before](before-turnstile-quarter.jpg) / [Current](turnstile-quarter.jpg) |
| Third Rail | [Before](before-thirdrail-flank.jpg) / [Current](thirdrail-flank.jpg) | [Before](before-thirdrail-quarter.jpg) / [Current](thirdrail-quarter.jpg) |
| Lockgate | [Before](before-lockgate-flank.jpg) / [Current](lockgate-flank.jpg) | [Before](before-lockgate-quarter.jpg) / [Current](lockgate-quarter.jpg) |
| Nightfreight | [Before](before-nightfreight-flank.jpg) / [Current](nightfreight-flank.jpg) | [Before](before-nightfreight-quarter.jpg) / [Current](nightfreight-quarter.jpg) |

Arcus has four cooling slots cut directly into each engine casing. The floors sit 14–24 mm below the outer lip. Halo has an uninterrupted canopy, a single door pull and a continuous passenger window band. Aegis retains one service door.

Switchyard uses swept, bevelled side armour and broad recessed ducts on Turnstile, Lockgate and Nightfreight. Third Rail keeps its twin nose guards. Nightfreight has a single shoulder casting with a wrapped paint band, marker lamp, a protected release and a separate lower guard. The spar ends sit inside the casting.

The four armour parts and seven revised engine casings passed closed-surface, winding, normal and signed volume tests. All 20 assembled scenes passed the 15 mm disconnected-component check. The separate checks on older core and cockpit geometry still flag tiny triangles or split normals on several bodies. Halo retains one edge shared by more than two triangles. The V10.4 comparison found no increase in open or multiply shared edges.

## Review

The buttons at the top of the stage load a complete preset, including its paint. They keep the current camera angle and zoom. The dashed buttons on M2 load Swift and Hauler. A mixed assembly clears the selected button unless its parts match another preset. All 18 presets remain addressable by class and hash.

For the Gunship comparison, use Armour and Wing mount. The six captures use the original Kit02 MaterialWorks file, V11 and V12 with the same orthographic framing, lights, exposure and Cycles settings. The original kit has different geometry and weapons. Use V11 and V12 to isolate surface changes. Inspect the [closed armour](gunship-deck.jpg), [wing receiver](gunship-root.jpg), [Lockgate](lockgate-deck.jpg) and [Citadel](citadel-deck.jpg) close up.

Harrow had a pronounced waist at the shared M2 interface. The paired variant carries the width of the upper shoulders across that join. Compare [before](before-harrow-forward.jpg) and [after](harrow-forward.jpg) and check the [rear angle](harrow-rear.jpg). The viewer restores the original geometry on mixed builds. The shared socket can still have a narrower shoulder on those assemblies.

### Verification

All 52 points on the two matching end caps coincide after applying the slot transform. Both fitted meshes have zero open or multiply shared edges. The panel maps preserve the source triangle order on the painted primitives. The reshaped collar passed the local face-normal check. A stricter check across the entire pair still finds nine inherited triangles with a negative dot product between their face normal and summed vertex normals, down from thirteen. Five are on the core and four on the cab. Inspect the shell by the aft shoulder and the small slivers in the glass, trim and underside before production. The base kit combination test covers stats and ground clearance. It does not inspect every combination for visible intersections.

## Materials

Four manufacturer tiles add pressed seams with different spacing and depth. Corvid and Switchyard have fasteners. Arcus uses wider spacing and shallow lines. Vanta uses swept lines. Three shaped reinforcement maps follow the solid Corvid cockpit covers. A separate scratch and dent normal tile derives from the existing Kit02 masks. The browser keeps live wear and the five base material recipes. Blender keeps the editable MaterialWorks bump graph with the new panel maps. Exact Unity parity, production baking and device performance remain open.

The new panel coverage contains 78 parts and 123 material assignments. The projection adds 113 render vertices across the 123 base assignments. It preserves the triangle count and all original corner attributes. The M4 Corvid wing keeps atlas UVs on selected fittings. The [interchange overlay](V12.md) extends the [base kit instructions](../v11/EXPORT.md). The [review ZIP](ModularHangar-v12.zip) is generated locally.

## Rebuild

Run from `Tools/ModularHangar/v12` with the V11 build and original PartForge libraries present. For a geometry change rebuild the V11 inputs first. Keep the previous reference captures intact.

~~~powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
& $blender --background --factory-startup -t 6 --python-exit-code 1 -P bake.py
& $blender --background --factory-startup -t 6 --python-exit-code 1 -P harrow.py
& $blender --background --factory-startup --python-exit-code 1 -P interiors.py
node build.mjs
& $blender --background --factory-startup -t 6 --python-exit-code 1 -P studio.py
& $blender --background --factory-startup -t 6 --python-exit-code 1 -P ../v11/check_scenes.py -- --v12
& $blender --background --factory-startup -t 6 --python-exit-code 1 -P benchmark.py
& $blender --background --factory-startup -t 6 --python-exit-code 1 -P ../v11/audit_fleet.py -- --v12
python -B ../v11/baseline.py
& $blender --background --factory-startup --python-exit-code 1 -P ../v11/proof.py -- --glass
node ../v11/orthographic.mjs --v12 --glass --before
node ../v11/orthographic.mjs --v12 --glass
node ../v11/review.mjs --v12 --glass
node ../v11/orthographic.mjs --v12 --stern
node ../v11/review.mjs --v12 --stern
node ../v11/orthographic.mjs --v12 --bulkhead
& $blender --background --factory-startup --python-exit-code 1 -P pilot.py
node ../v11/review.mjs --v12 --proofs
node ../v11/orthographic.mjs --v12 --freight-fit
node ../v11/review.mjs --v12 --freight-fit
node ../v11/orthographic.mjs --v12 --coachwork
node ../v11/orthographic.mjs --v12 --skin-review
node ../v11/review.mjs --v12 --skin-review
node check_geometry.mjs
node ../v10.4/verify.mjs --v12
node ../v11/orthographic.mjs --v12 --harrow
node ../v11/orthographic.mjs --v12 --decks
node ../v11/orthographic.mjs --v12 --roots
node ../v11/orthographic.mjs --v12 --surfaces
node ../v11/orthographic.mjs --v12 --vanta
node ../v11/review.mjs --v12
node ../v11/review.mjs --cockpits --v12
node test_presets.mjs
node check_review.mjs
python -B export_review.py
~~~

Serve both versions with `python -B ../v11/serve.py 192.168.1.74` on the current Wi-Fi adapter. Visit `http://192.168.1.74:8765/v12/` and `http://192.168.1.74:8765/v12/review.html`. Supply the viewer URL as the first argument to either UI test to check HTTP. The existing MacBook firewall rule expires at reboot.
