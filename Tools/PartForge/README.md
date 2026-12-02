# PartForge — procedural chopper parts (Blender)

Generates the base chassis and module models for the modular chopper (plan section 5, "Part kits and authoring
pipeline"). Hard-surface, faceted, gritty military look with neon accents from the style guide. Everything is
code + numbers, so a change is a re-run, not a re-model.

## Tweak in Blender (panel)

Blender 5.x (the files are saved with 5.2; the script itself needs 4.2 or newer).

1. Open `Tools/PartForge/blend/Kit02.blend` (dystopia) or `Kit01.blend` (neon).
2. Blender asks to allow the file's scripts: **Allow Execution** (or Scripting tab → run `partforge_panel.py` once).
3. 3D view → **N** → **PartForge** tab. Press **Z → Material Preview** to see paint and glow.

Or start from the command line with the panel open: `blender --python Tools/PartForge/generate.py [-- --style neon]`.

| Panel | What it does |
|---|---|
| Style + **Load** | Puts a style's values (built-in or saved) into the sliders and rebuilds. |
| **Rebuild** / **Auto rebuild** | Builds every part again in this file (under a second). Auto: after each slider change. |
| Shape, Add-ons, Wear and lights, Paint | Every style value (see `ART_DIRECTION.md`). |
| Chassis | Pick a chassis: body type, size, nose and boom length, wings, engines, armour, seed (**New seed** = new chance details). |
| **Export kit to Unity** | Bakes the texture sets, paints every skin with the runtime shader's maths, then FBX, textures and manifest to `Assets/Chopper/Art/Kits/<kit>` (a few minutes). Then Unity: Chopper → Setup → 5. After it the file shows the textures. |
| Skin + **Show skin** | After an export: puts that skin on every part (viewport in Material Preview or Rendered). |
| **Render previews** | Line-up, close-ups, four-view sheets, module sheet, and (after an export) the skin sheet, to `previews/<kit>`. |
| **Save style** | Writes `styles/<name>.json` (all values + chassis shapes). It shows in the Style menu and works on the command line: `--style <name>`. |

Your own objects in the file are safe: a rebuild replaces only the `PartForge:` collections. Hand edits to generated
parts are lost on the next rebuild; change the numbers instead (or copy a part out of the collection first).

## Chassis concept builds and baked panels

Open `blend/WispV2.blend` for the Arcus Wisp Mk II with its baked materials and review camera. The **wisp_v2**
style builds this scout alone. **arcus_concept** builds the Wisp Mk II, Lance, Aegis and Halo together in an
indigo and pearl finish. The paired swept fairings run from each Arcus hull to its boom.

In **PartForge > Surface detail**, choose **By manufacturer**, **Streamline**, **Industrial**, **Night Circuit**
or **Legacy**. Adjust panel scale, equipment bay coverage, normal depth, circuit colour and lit bay coverage.
**By manufacturer** gives Arcus longer flush panels and original chassis shorter industrial panels with inset fans
and louvres. The chassis seed controls placement. Choose a chassis in the Chassis list and press **Bake selected
chassis preview** to inspect its factory finish in Material Preview. **Export kit to Unity** bakes the same design
into the kit. A normal rebuild gives the quick palette view.

The panel bake writes relief, fasteners, paint and illuminated traces into the existing normal, colour, material
and emission atlases. Moving gear and canopy glass are excluded. Normal detail uses the full normal atlas when the
style requests lower-resolution colour maps. The separate geometry controls still determine the cost of silhouette
features, armour and raised fittings.

To reproduce the review on Blender 5.2, run `blender -b --python-exit-code 1 -P Tools/PartForge/wisp_review.py -- v2`.
Use `baseline` for the prior Wisp, `rugged` for the original Scout, or `lance`, `aegis` and `halo` for the other
concept chassis. The four Arcus review renders layer light MaterialWorks wear over each hull's own
factory atlas using the packed masks in `blend/Kit02_MaterialWorks.blend`. Images go to
`previews/WispV2`. The `v2` run also saves the packed Wisp scene.

## Switchyard Flight Works

Load **switchyard** in the PartForge Style menu to build four armoured aircraft with narrow visors, low
wheeled gear and matte olive-grey paint. Turnstile is the compact scout, Third Rail is the long-nosed
gunship, Lockgate has taller shoulders and a blunt assault faceplate, and Night Freight carries a
suspended freight cassette. Their body definitions live in `partforge/switchyard.py`. Each body tapers
into an upright tail duct with an integral fan mesh. The roof mast accepts the game's Standard, Agile and
Heavy-Lift rotor modules.

All four bodies include rails under both shoulders. Gunship and Assault each have two pylon slots.
Scout and Lifter have one slot, and **PartForge > Chassis > Pylon side** selects its mounting rail.
The factory bake adds access covers, inspection markings and status lights to the shoulder panels.
The seed supplies the fleet number on the shoulder or freight pod.

Open `blend/Switchyard.blend` for the textured lineup. To rebuild the scene and individual Cycles portraits,
run `blender -b --python-exit-code 1 -P Tools/PartForge/switchyard_review.py` from the repository root.
The [front views](previews/Switchyard/lineup.jpg) show the bare roof mast, and the
[rear views](previews/Switchyard/rotors.jpg) show a fitted rotor. The individual renders are written to
`previews/Switchyard`. The standard PartForge export uses the separate Switchyard kit folder.

### Switchyard Mk II review variant

The Mk II variant keeps Astra's original Switchyard bodies and previews untouched. It adds the
**switchyard_mk2** style, a separate `SwitchyardMkII` kit, and four new body keys in
`partforge/switchyard_mk2.py`. Use it to compare the revised chassis without replacing the first pass.

The variant gives each roof rotor a wider armour saddle, a bolted collar and visible cooling ports.
It adds a diagonal mullion to the glazing, widens the gunship and assault shoulders, reduces the
scout tail, and reinforces the freight-lifter rotor with external tie bars. Larger classes also use
more facets in the tail casing. The hull paint has more value separation, so the nose, shoulder and
tail silhouettes remain readable under the game's cool lighting.

The later silhouette pass narrows the gunship through the hull, shoulders and tail. It gives the
lifter deeper rear hips, a wider freight cassette and a heavy tail transition. Its side booster
housings move about `0.58 m` rearward, become slightly wider and taller, and gain swept roof saddles
and larger rear exhaust bells.

Run `blender -b --python-exit-code 1 -P Tools/PartForge/switchyard_mk2_review.py` from the
repository root. The editable scene is written to `blend/SwitchyardMkII.blend`; front, rear and fitted
rotor views are written to `previews/SwitchyardMkII`. Validate the variant with
`generate.py -- --audit --style switchyard_mk2`. After the renders, make the labelled comparison sheets
with `powershell.exe -NoProfile -ExecutionPolicy Bypass -File Tools/PartForge/switchyard_mk2_sheets.ps1`.

### Switchyard Mk III realism pass

The Mk III variant is a separate `switchyard_mk3` style and `SwitchyardMkIII` kit. It turns the
family into heavy industrial military aircraft. Each class has a longer, lower hull, a compact
armoured cockpit and a wider, heavier wheeled stance. An armoured belly keel and exterior cockpit
cage add functional mass without returning to the oversized cartoon face.

The roof section itself rises into the rotor saddle, so no separate rear shelf remains. A circular
bearing collar starts inside that hull surface and paired load bars attach directly to it. The same
mount construction is carried back to Mk II. The common tail is a shallow circular fenestron with
four stators, a cylindrical hub and six swept blades with visible pitch. This removes the elliptical,
paddle-like rotor that made the earlier designs read as toys.

The Lifter keeps the rearward side boosters with roof saddles, but the Mk II geometry and previews
remain unchanged. Build the realism pass with
`blender -b --python-exit-code 1 -P Tools/PartForge/switchyard_mk3_review.py`. The scene is saved as
`blend/SwitchyardMkIII.blend` and the images go to `previews/SwitchyardMkIII`. Make labelled
comparison sheets with `powershell.exe -NoProfile -ExecutionPolicy Bypass -File Tools/PartForge/switchyard_mk3_sheets.ps1`.

## Vanta Dynamics Blackline

The Blackline family uses the `blackline` style and builds Needle, Harrow, Citadel and Cargo as the
Scout, Gunship, Assault and Lifter classes. Its wheeled variant has compact inboard legs. Cargo pylons
come from the front wing, while Gunship and Assault use the main rotor crosswings and Scout has small
shoulder wings. The separate `blackline_skids` style replaces the wheels with low skid runners.

Run `blender -b --python-exit-code 1 -P Tools/PartForge/blackline_materialworks.py -- wheels` for the
wheeled review or replace `wheels` with `skids`. The scenes are saved as `blend/Blackline_MaterialWorks.blend`
and `blend/BlacklineSkids_MaterialWorks.blend`. Side and three-quarter renders go to
`previews/Blackline/materialworks` and `previews/BlacklineSkids/materialworks`. Both review runs include
the Blackline chassis and compatible-module clearance audit.

## Run

Either Blender as a Python module (no Blender install needed):

    python -m venv .venv && .venv/bin/pip install bpy==5.2.3     # Python 3.13
    .venv/bin/python Tools/PartForge/generate.py                      # style "dystopia" -> Kit02
    .venv/bin/python Tools/PartForge/generate.py --style neon         # Kit01

or a normal Blender install:

    blender --background --python Tools/PartForge/generate.py -- [options]

Alignment check only (under a second): `generate.py --audit [--style NAME]` lists floating parts, sockets off the
hull and parts below the gear (ground clearance; see `ART_DIRECTION.md`, "Alignment check").

Options: `--style dystopia|neon` (art direction, see `ART_DIRECTION.md`), `--kit NAME` (default: the style's kit),
`--out DIR` (default `Assets/Chopper/Art/Kits/<kit>`), `--previews DIR` (default `Tools/PartForge/previews/<kit>`),
`--no-render`, `--samples 32`. Export (bake + 10 skins) about 2.5 min, previews about 12 min more.

Texture files: about 60 MB per kit (full-size skin maps, a 2048 module atlas, a set per cockpit), whatever the
number of skins (skins are data: a row in the skin table).

A command-line run also saves `blend/<kit>.blend` (`--no-blend` to skip).
Then in Unity: **Chopper → Setup → 5. Import part kits** (or Do all): texture settings, the skin-shader materials, skin table, material remap. **Open skin preview scene** shows every chassis with its modules.

## Output

| File | What |
|---|---|
| `Models/Chassis_<Family>.fbx` | Scout, Lifter (utility body); Gunship, Assault (attack body); the Arcus Aerodyne line Wisp, Lance, Aegis, Halo (one per class, `sleek.py`). Origin = centre of mass. Child empties `SOCKET_<Slot>_<Index>` = attach points (same slot order and indices as the game's chassis definitions; Pylon 0 on the right). |
| `Models/<Module>.fbx` | Guns, pods, racks, utilities, turret, winch, rotors, engines. Origin = attach point, points +Z. |
| `Textures/<kit>_<Set>_Normal.png`, `_Occlusion.png`, `_Emission.png` | Per texture set (each chassis, and `Modules` for all modules): normal map, occlusion, lights. |
| `Textures/<kit>_<Set>_<skin>_Colour.png`, `_MetalSmooth.png` | The first skin only (the skin shader's base): paint, metallic (R) / smoothness (A). Style `"baked_skins": true` writes every skin (and glow `_Emission.png`). |
| `Textures/<kit>_<Set>_SkinMask.png`, `_SkinWear.png` | Per set, for the runtime skin shader (`Assets/Chopper/Art/Shaders`): paint areas and tone; dirt, soot, blotches, wear threshold. |
| `<kit>.manifest.json` | Parts (file, slot, module ids, triangles, texture set, sockets in Unity space), texture sets, skins (id, name, maps per set). |

## Conventions

- Built in Unity space (x right, y up, z forward, metres); `geo.to_blender` maps to Blender, the FBX export maps back.
- Socket rotation is identity: modules point +Z. (The old PolygonMilitary placeholder art needed yaw on the sockets; kit
  chassis do not.)
- Look: `partforge/styles.py` (art direction, see `ART_DIRECTION.md`). Shapes: `partforge/kits.py` (chassis numbers +
  seed), `partforge/parts.py` (chassis and cockpit builders), `partforge/modules.py` (weapons, pods, rotors,
  engines), `partforge/palette.py` (swatches). Surface: `partforge/texture.py` (unwrap, bake), `partforge/surface.py`
  (panel lines, rivets, markings), `partforge/skins.py` (paint, wear, grime).
- Armour modules have no model (stats only, plates are on the chassis).
- Face build order: every face has an `order` number (`geo.Builder`, set when the face is made). bmesh puts a new face
  in the slot of a deleted one, and a bevel deletes faces in an order that changes from run to run, so the face
  sequence is not build order. Face ranges (gear legs, gear faces) are `Builder.mark()` numbers, never
  `len(bm.faces)`; `split_off` and `to_object` sort the faces by build order first. Do not use a Python `set` of
  BMesh elements where order matters (it iterates by memory address): use `dict.fromkeys(...)`. Since 2 Dec 2026 the
  same code gives the same faces in the same order, run after run.
- Arcus Aerodyne chassis (`partforge/sleek.py`, a second maker: sleek next to the rugged line; look values in
  `styles.MAKERS`, laid over the kit style for these parts only). Each hull is one filleted skin (`partforge/skin.py`):
  2D cross-sections joined by a smooth union (engine humps, pylon, wing gloves and sponsons blend into the hull with
  real fillets), traced into clean quad rows, then cut with planes for crisp design lines: two-tone split, flush glass
  in a frame, panel lines, hatches, vents, light lines. No random surface panels on these (the lines are planned).
  The hulls are drawn to their own shape: the spec's width, height, nose and boom do not reshape them. Concept
  references: `concepts/README.md` (git-ignored images).

## Previews

`previews/<kit>/chassis_lineup.jpg`, `<chassis>_closeup.jpg`, `<chassis>_views.jpg` (front left, rear right, side,
top), `modules_sheet.jpg`, `skins_sheet.jpg` (every skin on the Gunship, with the runtime skin shader's maths; its maps
go to `Tools/PartForge/cache`, not in git; `skins_baked_sheet.jpg` too with `baked_skins`). Cycles, in a grey review studio (soft key,
fill, rim, a floor with a 1 m grid that fades into the horizon); preview loadouts in `kits.py`.
