# Modular Hangar V11 handoff · 17 December 2026

[Open viewer](index.html) · [V10.4 baseline](../v10.4/README.md) · [MaterialWorks plan](../../../Docs/MaterialWorksPlan.md) · [Original feedback images](references/)

The priority is close-up model quality, texturing and consistency across manufacturers. Continue the cycle of editing, generating, checking geometry and inspecting renders. Route local Qwen UI work through the `herdr-subagents` mod. Use `hc --skill` for the current workflow, `hc run --bg` with `pi --provider local-llm --model local/qwen-worker` and `hc wait --children all` for the report. Keep model work inside `Tools/ModularHangar`. The Unity game, PartForge sources and production bake are separate from this review.

## Manufacturer finishes

See [V13 surface review](../v12/README.md#v131-and-v132-surface-review) for the matching close-ups, and the [V13.3 cockpit bake review](../v12/README.md#v133-cockpit-bakes) for all four manufacturers. The LAN entry point remains /v12/.

## Lifter hardware

See [Lifter hardware and Corvid material checks](../v12/README.md#lifter-hardware-and-corvid-material-checks). Use `lifter_hardware.py` for the pod and compressor. The separate [Switchyard inlet pass](../v12/README.md#switchyard-inlets) covers Nightfreight, Lockgate and Turnstile in `coachwork.py`. The pod shell no longer uses the old Corvid motifs. All 20 cockpits now have review bakes, including both Harrow fits. Production integration and other modules remain open.

## Glazing and GPU review

The [V12 glass review](../v12/README.md#cockpit-glass-and-gpu-rendering) includes all 16 glass options, fitted interior inserts, four comparison sheets and the GPU proof workflow. Regenerate the inserts after cockpit changes. Keep the four enclosed Corvid presets intact. Continue with in-game material matching and export evaluation after visual review.

## Crew systems and wing access

The [V12 close-ups](../v12/README.md#crew-systems-and-wing-access) cover the recessed wing panels, Vanta optics, Arcus lights and the new Switchyard and Corvid guards. Use `service.py` and `fairings.py` for geometry. Check both wings for lettering orientation. The new tests measure lens depth on the exported meshes and check that each wing's release and seal share the airfoil topology.

## Arcus and Switchyard

See the [eight factory comparisons](../v12/README.md#arcus-and-switchyard). Edit the recessed vents, armour and cabin fittings in `coachwork.py`. Rebuild the affected classes with `refit.py`, regenerate rims and bundles, then rebake V12 coverage. The old Nightfreight projecting latch and the accessory lids on the replaced housings have been retired.

## Corvid, Vanta and Cargo

**[Compare the six latest changes](corvid-review.html#armour)** · [Corvid factory and glass options](corvid.jpg)

| Model | Change | Design reference or check |
|---|---|---|
| [Scout](scout-deck.jpg) | A raised, chamfered hood replaces the remaining ports. Repaired the aft trim seam in both variants. | [Kit02 Scout](../../PartForge/previews/Kit02/scout_closeup.jpg) |
| [Gunship](gunship-deck.jpg) and [Assault](assault-deck.jpg) | Each tandem cockpit has one stepped armoured cover with a turned lower lip and recessed mounts. All four Corvid factory cockpits now have zero glass. | [Kit02 Gunship](../../PartForge/previews/Kit02/gunship_closeup.jpg) · [Kit02 Assault](../../PartForge/previews/Kit02/assault_closeup.jpg) |
| [Lockgate](lockgate-deck.jpg) | Removed crossing bars and overlapping hardware. A continuous centre post separates two smooth panes. The side door and pull sit in the skin. | [Open Lockgate](index.html?class=assault#lockgate) |
| [Citadel](citadel-deck.jpg) | Removed the small framed window inside the canopy on Citadel and Harrow. | [Citadel](index.html?class=assault#citadel) · [Harrow](index.html?class=gunship#harrow) |
| [Cargo](cargo-deck.jpg) | Curved the front of the rotor support into the roof and carrier. Only the rotor module changed. The cab, core, booster and tail still match the approved V11 files byte for byte. | [Check the support from both sides](index.html?class=lifter#cargo) |

Edit the three smaller Corvid covers in `armour.py` and the Cargo support in `fairing.py`. Keep the shared sockets fixed. The earlier seal sheet below shows Scout before the full armour pass.

## Surface details

**[Cockpit seals before and after](rim-review.jpg)** · **[Bodywork before and after](fit-review.jpg)** · [Lance in Blender](lance-blender.jpg) · [Scout in Blender](scout-blender.jpg)

The 16 glazed options now share a texture-based seal treatment. `rims.py` follows the perimeter of each pane and bakes the raised lip, inner groove and glass mask into a tangent-space normal texture. The effect changes with the lighting. It adds no triangles. Actual pane openings, posts and silhouette changes stay in the mesh. The viewer loads only the active class's maps. Blender packs the same maps with a second UV layer. Keep the original UV0 and regenerate the maps after a cockpit edit. See [the material contract](EXPORT.md) for the projection and channel conventions.

| Feedback | Latest changes | Check |
|---|---|---|
| Arcus glass and overlapping cheek panels | Smoothed glazing normals, terminated Lance’s door seam below the pane and cleared stacked panels on Lance and Aegis. Removed the low protruding slats on Wisp. | [Lance](lance-surface.jpg) · [Wisp](wisp-surface.jpg) · [Aegis](aegis-surface.jpg) |
| Tail mismatch and uneven keel | Extended the secondary paint onto the Lance, Aegis and Halo tails. Softened the underside of the Lance and Aegis cockpit joins while retaining the common sockets. | [Lance](lance-join.jpg) · [Halo](halo-join.jpg) · [Full profiles](fleet.jpg) |
| Step behind the wing | Reshaped both Aegis flanks and feathered the wing lip into the tail transition. The side profile now narrows throughout the sampled strip. | [Aegis shoulder](aegis-join.jpg) |
| Overlapping Switchyard details | Removed the straps and handles crossing the Nightfreight lower covers. A flush receiver replaces the two stacked Turnstile wing brackets. | [Nightfreight](nightfreight-surface.jpg) · [Turnstile](turnstile-surface.jpg) |

Use `bodywork.py` for the Arcus section corrections, tail paint and Switchyard fittings. `glazing.py` shapes the remaining glazing. Preserve the earlier comparison captures when updating the latest renders.

## Lifter

**[Compare the Lifter before and after](corvid-review.html#lifter)** · [Enclosed](lifter-freightnose.jpg) · [Glass](lifter-freightglass.jpg) · [Cabin windows](lifter-freightside.jpg) · [Roof](lifter-freightrail.jpg)

The default Lifter cockpit is fully sealed. The optional glass cockpit and the five passenger windows on each side of the core remain. The front rotor housing, shaft, hub and blades moved 110 mm aft as one assembly. The rear tower and shared socket stay fixed. The two swept discs retain 56 mm of clearance. Check [all 20 chassis and cockpit pairings](lifter-mounts.jpg), especially the overhang above the two tapered noses.

A single seven-rung ladder follows the fuselage. The roof rails turn into their mounts. Paired landing lights sit low on the nose, the service cover has a recessed latch and the intake uses the smaller Corvids’ perforated screen. Check both sides on the [assembled Lifter](index.html?class=lifter#lifter).

`freight.py` builds the visor, cabin fittings and rails and repairs the twisted faces at the cabin join. `corvid.py` handles the intake. The booster shell and dark panels now use the same texture scale as the body. `stencils.mjs` draws the viewer's Corvid masks for Blender and the interchange kit. Regenerate the masks when changing the artwork.

The [Gunship](gunship-blender.jpg) and [Lifter](lifter-blender.jpg) close-ups are Cycles renders from the reopened, packed Blender files. Inspect the hatch edges, wingtip emblem, intake holes and rescue marking. Glass reflections and weathering still differ under the viewer's lighting. For the next comparison use matching lighting and cameras before adjusting the material recipes.

## Corvid wing review

**[Compare the Corvid wings before and after](corvid-review.html)** · [Original follow-up](references/corvid-wing-return.png) · [Gunship](gunship-root.jpg) · [Assault](assault-root.jpg) · [Scout](scout-root.jpg)

The first pass missed the frame around the Gunship wing because it was part of the core. The owner likes the silhouettes and wants purposeful detail at close range.

For the three smaller Corvids, `corvid.py` reads the original wing sections, preserves the sweep and tapers the shoulder into the wing. The core carries the flush seat and a separate hinged hatch. The wing carries the access cover, edge strip, lamp and fasteners. M2 and M3 keep the raised tip and reuse the maker's emblem. The engines have a recessed intake with a perforated screen. The M2 cockpit now eases into the lower fuselage at the mating ring. Check the [Gunship underside](gunship-rootbelow.jpg) and [top](gunship-rootplan.jpg) as well as the side.

Use [NASA's compound helicopter three-view, figure 1](https://ntrs.nasa.gov/api/citations/20070017929/downloads/20070017929.pdf#page=9) to compare wing and fuselage silhouettes across views. The [Airbus H160 drawings](https://www.airbus.com/sites/g/files/jlcbta136/files/2025-01/h160_ground_rescue_booklet_original-issue-february-2021.pdf#page=3) are a second reference for proportions and body openings. The Corvid panels and markings are original design choices.

Open the [Corvid Scout](index.html?class=scout#scout), choose Side and zoom in. Rotate to the opposite side and look slightly down from the front. Compare the enclosed cockpit with its glass option. Repeat at maximum zoom in a bright paint scheme and with wear off. The latest feedback concerns details that disappear at fleet scale.

| Original report | Changes in the viewer | Evidence and follow-up |
|---|---|---|
| [Window rims and panes](references/window-rims.png) | Stripped overlapping outer rails, hinge blocks and floating trim. Kept the pane divisions in the skin. Inlaid Lifter side windows and repaired T-junctions on the new pane borders. | Compare all factory profiles and three-quarter views on [Scout](scout-windows.jpg), [Gunship](gunship-windows.jpg), [Assault](assault-windows.jpg) and [Lifter](lifter-windows.jpg). Check the [glass alternatives](corvid.jpg) in motion. |
| [Corvid Scout wing root](references/scout-root.png) | Replaced the stacked side plate, braces, rails and bolts with a single recessed outline in the core. | Checked [four wing options on Scout](roots.jpg) and [Scout wings on all four M1 cores](scout-hosts.jpg). |
| [Repeated grilles and awkward details](references/window-rims.png) | Reduced cab slats, removed the extra grille and pads on the Scout intake, and set the Scout service hatch into the shell. Retained intake lips and clamps. | Inspect the Scout from the [front](scout-front.jpg), [rear](scout-rear.jpg), [side](scout-side.jpg) and [top](scout-top.jpg). |
| [Flickering detail](references/z-fighting.png) | Matched the cropped rectangular cover to the Lifter wing pattern. Corrected similar coplanar layers on 17 parts. Inserts sit 6 mm above the frame and straps sit 13 mm above it. Checked offsets after GLB export. | Compare [Lifter](lifter-panels.jpg), [Lockgate](lockgate-panels.jpg), [Gunship](gunship-panels.jpg) and [Assault](assault-panels.jpg). Check grazing angles in motion before signing off. |

For the next edit, start with `refit.py` for component selection, `cleanup.py` for fittings and inlays, `glazing.py` for window shapes, `cargo.py` for the new shell, `seams.py` for split edges and `lids.py` for cover spacing. Check silhouettes without materials using [Cargo clay](cargo-clay.jpg), [Cargo mesh](cargo-mesh.jpg), [Scout clay](enclosed-clay.jpg) and [Scout mesh](enclosed-mesh.jpg).

## Earlier requests and current implementation

The following changes are in V11. They remain subject to visual review. The linked PNGs preserve the original reports.

| Area | What changed | Recheck |
|---|---|---|
| [Gunship wings](references/gunship-wing.png) | Replaced the original stacked lid and wing-root assembly in the follow-up above. | [Before and after](corvid-review.html). Inspect the join with alternative cores. |
| [Vanta side motifs](references/vanta-motifs.png) and [Needle chassis](references/needle.png) | Removed the dark motifs and stacked, projecting side hardware from Vanta assemblies. | Check the side of Needle, Harrow and Citadel with wing and booster swaps. |
| [Vanta rotor mount](references/rotor-mount.png) | Lowered Harrow by 179 mm and Assault Citadel by 277 mm. Updated disc heights. Removed detached blade strips. | Inspect clearance above all compatible cockpits. |
| [Citadel cockpit dip](references/citadel-roof.png) | Replaced the double arch with a continuous sweep. | [Side comparison](roof.jpg) against the red line. |
| [Lifter cockpit marks](references/lifter-marks.png) | Replaced distorted atlas mapping on the Corvid Lifter cab, body and tail. Corrected the bright side pane. | Inspect both sides and the lower front after paint and wear changes. |
| [Vanta Cargo texture](references/cargo-texture.png) | Replaced stretched atlas surfaces on the cab and body. The tail and shell share a metric finish. | Check scale, colour and panel continuity from nose to tail. |
| Nightfreight and Cargo front glass | Added twin front panes with a central post to Nightfreight. Cargo now has wraparound glazing. | [Head-on and three-quarter views](windscreens.jpg). |
| Cargo shape and metal beams | Rebuilt the cab with a continuous taper to the belly line, smooth normals and a flush seal. Removed the old metal bars. Swept the top of the glass around the tandem rotor support. | [Four angles](cargo-nose.jpg). Check roof reflections, nose height and front gear with mixed builds. |
| Other Corvids should be enclosed like Lifter | Enclosed cockpits are the factory defaults on Scout, Gunship, Assault and Lifter. Glass remains selectable with equal stats. The original M1–M3 glass IDs remain valid. | [Cockpit options](corvid.jpg). Switching cockpit should preserve other parts and paint. |

## Phase checklist

1. **Geometry and validation** — 140 structural parts, 32 trims, four classes and eight slots per build. Blender checks required contacts, unexpected overlaps, gear, rotor envelopes and ground clearance. Node checks exported geometry, stat ranges, wires and catalogue consistency. These checks cover 660,480 combinations for stats and ground clearance. They do not prove the visual quality of every combination.
2. **MaterialWorks** — Five Kit02 Eevee material recipes supply dents, scratches, edge wear and surface settings. `materials.py` reads the existing PartForge file. `showroom.py` builds editable Blender scenes. The browser uses `src/materialworks.js`, `src/panels.js` and `src/settings.mjs`. Compare Clean, As set and Worn in the livery panel. Check the protected glass, rubber, lights and joints. Exact Blender, browser and Unity parity is still unverified.
3. **Export readiness** — `node build.mjs` stages GLBs, catalogues, manifests and part-local wires in `kits/`. `bindings.json` records per-primitive materials and asset hashes. Retain Unity chassis IDs, sockets, unit scale, original part IDs, mirrored pairs, UVs, normals, `COLOR_0` and `_EDGE`. The GLBs alone omit projected marks and browser weathering. Production baking, Unity import and runtime performance remain open.
4. **Viewer and QA** — Refresh the open V11 viewer after bundling. Use [factory](fleet.jpg), [detail](detail.jpg) and [mixed](mixed.jpg) sheets for broad review. Regenerate the sheets after any change. Keep the source feedback PNGs unchanged.

## Verification and remaining risks

- **Viewer and package.** The Edge test passed for switching classes, mixing parts, changing liveries, restoring wear settings and exporting saved builds. All 22 comparison pairs loaded and the divider controls worked in Edge. The archive passed checksum verification for all 393 payload files. The 908 material assignments use five recipes. The kit includes four stencil and screen masks and 16 cockpit normal maps. Generic GLB viewers omit these effects.
- **Blender modelling review.** Used the project's `blender-3d-modeling` workflow and PartForge's 15 mm component check. Extended the Scout and Gunship tail hubs, seated the Nightfreight lamps and removed loose bolts on Third Rail, Aegis and Citadel. All 16 factory builds and four Corvid glass builds returned zero disconnected groups in [the audit](fit.json). This test checks attachment, not watertightness.
- **Geometry.** The manifests record 604 required contacts, 11 fairing contacts and 24 rotor envelopes. Blender checked 132 Aegis shoulder samples, 118 Lifter glass samples, 28 points on the sealed cockpit and 36 front samples on Cargo and Nightfreight. The 660,480 combinations above were checked numerically. The images sample a subset.
- **V10.4 regressions.** Against the Git baseline, 80 GLBs match exactly, including geometry and materials. No changed or new GLB increased its source's count of open edges or edges shared by more than two faces. The 92 comparisons include the four new cab variants. All original sockets and stats survived. For the seven revised engine casings, four Switchyard wing assemblies, nine wings with inset hatches, six Vanta cameras, 19 Corvid assets and the Cargo rotor spine, `baseline.py` also checks closed edges, winding, normals, triangle area and positive volume per connected component.
- **Lifter mesh repair.** The core previously had 40 open edges and each cockpit had 50. The core, both cockpits and the booster now have exactly two triangles per edge when welded by position. This result applies to individual meshes. Modules can still intersect where they attach.
- **MaterialWorks parity.** All four editable files reopened with packed material images. The checks cover dents, scratches and edge wear, 16 Corvid stencil placements, four screens and two wingtip badges. Compare identical camera angles and lighting with the [Kit02 reference](../../PartForge/previews/Kit02/materialworks/materialworks_before_after.jpg). Check the skin mask, markings and controlled wear after any bake. Only selected M4 booster, rotor and wing batches retain the Corvid atlas. Runtime shader equivalence is still open.
- **Export.** The [interchange contract](EXPORT.md) describes the [local ZIP](ModularHangar-v11.zip), including the 172 GLBs, wires, manifests, textures, material bindings, shader references and checksums. Recreate this ignored archive with `pack.py` after building. Keep the viewer and editable Blender files in the workspace. Unity import, production baking and runtime timing remain separate work.

## LAN viewer

Run `python -B serve.py 192.168.1.74` from V11 with the current private Wi-Fi IPv4 address. Open `http://192.168.1.74:8765/v11/` over HTTP. The server exposes the viewer, its dependencies and comparison images. Directory listings, Blender files and the interchange ZIP are excluded. The Windows firewall allowance for the MacBook is scoped to the current pair of Wi-Fi addresses and Python on TCP 8765. It expires on reboot. Recheck the addresses before restarting. Use `node compare.mjs http://192.168.1.74:8765/v11/` to test the comparison and all six viewer links over HTTP.

## Rebuild and verify

Run from `Tools/ModularHangar/v11` with the parent Node dependencies, Edge and Blender 5.2. The offline viewer also reads V8 styles and V10.4 payloads. Keep those folders alongside V11.

~~~powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
& $blender --background --factory-startup -t 6 --python-exit-code 1 -P materials.py
& $blender --background --factory-startup -t 6 --python-exit-code 1 -P refit.py -- scout gunship assault lifter
& $blender --background --factory-startup -t 6 --python-exit-code 1 -P rims.py
node stencils.mjs
node build.mjs
python -B baseline.py
node ../v10.4/verify.mjs --v11
& $blender --background --factory-startup -t 6 --python-exit-code 1 -P showroom.py
& $blender --background --factory-startup -t 6 --python-exit-code 1 -P check_scenes.py
& $blender --background --factory-startup -t 6 --python-exit-code 1 -P proof.py
& $blender --background --factory-startup -t 6 --python-exit-code 1 -P audit_fleet.py
node review.mjs --cargo
node review.mjs --cockpits
node review.mjs --windows
node review.mjs
node inspect.mjs
node orthographic.mjs
node orthographic.mjs --roots
node orthographic.mjs --freight
node orthographic.mjs --mounts
node orthographic.mjs --surfaces
node review.mjs --surfaces
node orthographic.mjs --decks
node compare.mjs
python -B pack.py
~~~

`baseline.py` also runs `fleet_checks.py` over every built V11 part and the V12 joined Harrow meshes (`v12/joined`, listed as `v12 harrow` and `v12 harrowcab`). It finds coplanar overlaps (z-fighting) and fittings without a mirror twin on bodies and cockpits. Known findings are in `known_defects.json`. Only a new finding fails. Fix a listed one and the check reports it as fixed. After a deliberate change, run `python -B fleet_checks.py --update`. For a targeted iteration, pass just the class ID to `refit.py` after `--`. Use `node ../v10.4/verify.mjs --v11 --geometry-only` for a quick geometry pass. The `before-*.jpg` files are the previous V11 captures. Preserve those when updating the comparison. Rerun the full checks before handoff. Record any failing view and build by class, core, cockpit, angle, finish and wear setting.
