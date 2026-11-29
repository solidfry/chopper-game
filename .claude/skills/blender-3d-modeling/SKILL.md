---
name: blender-3d-modeling
description: >-
  Procedural modelling for this project's chopper parts in Blender (PartForge, Tools/PartForge). Use when making or
  changing a chassis, cockpit, module or prop with the generator, when a hull must look designed and blended (fillets,
  merged engines, flush glass, planned panel lines), when art-directing baked chassis panels and liveries, or when
  rendering and checking PartForge models. Adapted from the
  terminal-skills "blender-3d-modeling" skill (Apache-2.0) for PartForge.
---

# Blender modelling for PartForge

PartForge (`Tools/PartForge/partforge`) builds every chopper part in Python with bmesh, in **Unity space** (x right,
y up, z forward, metres; origin = centre of mass), and maps to Blender only at the end (`geo.to_blender`). Read
`Tools/PartForge/README.md` and `ART_DIRECTION.md` first. For the Arcus line, look at the concepts first:
`Tools/PartForge/concepts/README.md` (the owner judges against them).

Run Blender headless (Git Bash):

```
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python <script> -- <args>
```

- Write scripts with the Write tool, not a Bash heredoc (big heredocs with quotes fail).
- Delete the default objects and call `bpy.context.view_layer.update()` before framing a camera.
- `new_from_object` needs `view_layer.update()` first. Registered RNA props are not in `scene.keys()`: register
  `partforge.ui` and read `scene.partforge`.

## Never break the existing parts

- The rugged chassis, cockpits, modules and props must not change unless the owner asks. Before any export, compare an
  **order-independent** fingerprint (sorted rounded vertices, sorted faces with swatch, sockets, ground, gear) of every
  part against a clean copy of `HEAD` (`git archive HEAD Tools/PartForge/partforge | tar -x -C <tmp>`). A raw hash of
  vertex order is not repeatable between runs: do not trust it.
- New looks go in as a maker overlay (`styles.MAKERS`, `styles.with_maker`) applied to that part only, and a part's
  own `form` / `detail` / `planned_lines` on `parts.Part`.
- Kit02 is the game's default. For a design iteration, a separate style and output kit can reuse the game's chassis
  names (`Chassis_<Name>`, `Cockpit_<Name>`) and socket order. `wisp_v2` builds the scout alone and `arcus_concept`
  builds the four Arcus classes together.

## The hull method: one filleted skin (`partforge/skin.py`)

Hulls that must look designed (the Arcus line, `partforge/sleek.py`) are **one continuous surface**, not lofts stuck
together:

1. **Tracks** (`skin.tracks`): each section parameter (roof height, chine width, engine radius...) is a list of
   `(z, value)` keys, smoothed with a monotone cubic (no overshoot). Draw side and top silhouettes as tracks.
2. **Section** at each z: a base outline (`skin.chined`, `skin.faceted`, `skin.box`, `skin.rounded`) plus
   `union(shape, k)` steps (engine humps, rotor pylon, wing gloves, a delta flange, a dorsal ridge). The smooth union
   radius `k` is the fillet. Scale `k` with the feature size (`min(k, r * 0.8)`), so a feature that shrinks to zero
   leaves no bump.
3. **Trace**: rays from `centre`; the shape must be star-shaped round it. Put the centre where every feature is visible
   in a straight line (the Halo uses its lower chine height, so the thin delta flange traces).
4. **Thin rows**: dense stations, then rows kept only where the surface bends (`tolerance`), arc-length resampling with
   more points in tight turns (`corner`).
5. **Design lines** are plane cuts (bmesh bisect) in a view (`"side"` (z, y), `"top"` (|x|, z), `"front"` (|x|, y)),
   so every colour edge is a crisp mesh edge:
   - `paint` (two-tone split), `recess` (flush glass set in a dark `rim`), `band` (light lines, frame bars),
     `groove` (panel lines), `vents`.
   - `facing` keeps a line on faces that look into the view; `depth` limits it along the view axis (use it so a top
     line on a flange does not cut the roof).
   - Polylines are simplified (Douglas-Peucker) automatically: every cut costs triangles.
6. Copy into the Builder with `Skin.into(b)`, then `b.snapshot_surface()` before placing surface parts or sockets.

Separate clean pieces stay separate: intake lip rings, nozzles, rotor mast, ducted fans, airfoil fins and wings
(`sleek._surface`: streamwise chords, real airfoil sections), gear legs.

## Matched outlines for blended structures

Use `Skin.build(..., outline_at=...)` when a hull feature grows from the body over a short distance, especially a
rooted fin, fairing, or tapered boom. The default section trace and per-ring arc-length resample are suitable for a stable
outline. In a changing outline, those samples can slide across the new feature and twist otherwise smooth quads.

- Build every affected cross-section with the **same point count and point order**. Keep one index on the fin crown,
  one on each fin shoulder, one on the fillet, and the remaining indices on the matching hull flanks.
- Make the feature/hull blend a smooth function of its local available height or width. A short fixed transition can
  create a ring-shaped crease at the root. Let the blend span enough of the tail to read as one continuous form.
- Round a closed fixed-count outline with a fixed number of Chaikin steps. Two steps are usually enough for a game
  hull. Use three only when the close-up shows a real silhouette failure because the mesh cost doubles.
- Derive every small-section offset from the local thickness. For a thin tip use proportions such as
  `upper = roof - min(.07, span * .20)` and `lower = floor + min(.13, span * .34)`. Fixed offsets such as `roof - .07`
  and `floor + .13` cross each other on a thin tail and make spikes or folded faces.
- End the loft with one clean terminal section that remains larger than a few millimetres. A microscopic additional
  station can make the bevel produce a pointed cap. Inspect the cap above the bevel radius and keep it rounded.
- For replaceable modules, build the static saddle into the hull skin. End the chassis collar at the socket plane and
  overlap its upper ring with the module's base. Keep the module itself separate so it can still be swapped. Check the
  mating plane and the contact circumference in a close-up, not only the assembled silhouette.
- The Blackline Needle, Harrow, and Citadel tails are the reference implementation. `blackline._tail_outline` gives
  the matched ring, and `_hull` passes it to `outline_at`.

### Rotor saddles and socket contact

Use the hull outline for the static mounting structure of a replaceable module. A separate fairing laid onto the roof
can leave a visible seam or rear shelf, even when the audit reports the pieces as intersecting.

1. Raise several roof control points in the matched hull outline around the rotor centre. Choose a smooth falloff
   along z and across the roof, for example a smoothstepped `1 - abs(z - mount_z) / reach`. The central crown gets
   the full lift, the upper shoulder gets less, and the outer shoulder returns to the original roof.
2. Keep the circular bearing foot inside the raised saddle. A bearing radius wider than the saddle makes an
   unsupported horizontal ledge at the rear. On Needle the saddle reaches about 0.5 m across and the bearing foot is
   `root_radius=.38`. Check the actual widths rather than assuming that a large circular foot is supported.
3. End the upper bearing collar exactly at the socket plane. The module sits at `y = socket_y`, so a collar ending
   below it leaves an air gap. Give the collar a radius that overlaps the module's root footprint and extends it
   slightly past the plane where the two surfaces meet.
4. Keep the removable rotor module separate. The static saddle and bearing belong to the chassis mesh. The module's
   internal pivot and blades remain replaceable at the socket.
5. Inspect the mount from the rear and rear-low views. These views expose unsupported shelves and contact gaps that
   disappear in a front three-quarter view. `blackline_scout_mount_detail.py` renders both checks.

### Switchyard rotor-mount failure (owner feedback, 29 Nov 2026)

The roof lift alone did not fix the Switchyard mounts because a separate fairing was still drawn from the centre
deck height. The roof slopes down toward the rear, so the fairing's lower surface lifted away from the hull and left
an unsupported rear shelf. The mesh audit considered the pieces connected through an internal overlap, while the
front three-quarter beauty render hid the gap.

- Treat the raised hull skin as the complete static saddle. If a replaceable bearing collar is needed, begin that
  collar inside the local hull surface and end it at the rotor socket plane. Do not add a second pedestal or plate.
- If a surface part spans several z stations, sample `Builder.hull_y()` at each station. A single centre `deck`
  height is not valid on a sloped roof.
- Ray-cast support-bar feet to the actual hull surface in both x and z. Bars parameterized from the centre deck can
  float at the rear even when they look connected from the front.
- Keep mounting fasteners nearly flush. Tall bolts and end caps make a welded mount look like stacked parts.
- Data transfer or custom-normal correction can blend shading across the seam, but it cannot add missing support
  or remove a rear shelf. Fix the silhouette and contact surface first, then transfer data only for a shading defect.
- A passing floating-piece audit is necessary but not sufficient. Before delivery, inspect a rear-low close-up or
  wireframe view that includes the back edge and both sides of the contact.
- When a mount is shared by named variants, apply the correction to every variant or extract one shared builder.
  Copying the mount into separate modules caused the same defect to survive in Mk II after it was fixed in Mk III.

The working reference is `switchyard_mk3.py::_rotor_mast`: the raised roof section is the saddle, the collar begins
below `deck`, load-bar feet come from side ray hits, and the beauty review includes `comparison_rotor.jpg`.

The matching reference code is in `blackline._tail_outline` for the roof lift, `blackline._rotor_bearing` for the
socket collar, and `blackline._center_rotor_mount` for the Scout placement.

## Lessons (owner feedback, 28 Nov 2026)

- **Rejected:** voxel remesh + decimate or QuadriFlow as the game mesh (sawtooth colour edges, melted engines, rough
  glass edge). Do not ship a remeshed surface.
- **Plan the structural lines** around doors, hatches and cowl joints. On an authored Arcus hull, `detail = {}`
  suppresses scattered mesh fittings. `Part.planned_lines` bypasses the legacy seam grid while still allowing the
  manufacturer-specific panel bake.
- **Keep grooves flush.** A pressed V-groove dents the smooth shading of a game-resolution mesh; colour does the work
  (depth belongs in a baked normal map).
- **Intakes:** the throat cap must sit ahead of the nacelle's own front face, and the hull in front of an intake must
  be clear (lower the roof or waist the cabin ahead of it), or hull shows inside the ring.
- **Thin sharp edges:** a fillet on a very acute corner eats its length. Give flanges a blunt rounded edge (a few cm).
- **Glass** sits flush in a frame and never crosses another part. Cockpit interiors must fit inside the hull: run the
  poke check after any change near the cockpit and move the eye (`sleek.cockpit_eye`) if needed.
- **Do not diagnose chibi proportions from width alone.** On Switchyard, the oversized continuous side visor, short
  vehicle length and tiny wheels created most of the toy read. Lower and localize the glass, stretch the hull around its
  functional volumes, and enlarge the ground contact before adding more armour detail.
- **Proportions follow the concepts.** The owner liked the coaxial rotors and the tails; disliked bulbous, "childish",
  tacked-on shapes.
- Compare main-mesh triangles and atlas dimensions against the same chassis and finish. For scale, the reviewed
  Wisp went from 27,650 to 32,704 main-mesh triangles with its new silhouette and from a 1K to a 2K atlas. The
  original Scout dropped from 15,686 to 9,914 when more fittings moved into textures. Measure frame time in Unity
  when making a runtime performance claim.

## Art-directing a chassis bake

- Establish the maker at gameplay distance. Arcus uses shaped shoulders, open swept tail fairings, framed indigo
  glazing and a thin illuminated edge. Adapt the fairing to each hull's proportions. The original line carries
  heavier armour plates, recessed fans and louvres. Keep geometry for silhouette, deep openings and moving gear.
- Put shallow recesses, captive fasteners, grilles and traces into the existing normal, material, colour and emission
  atlases. `texture.texture_sets` selects the profile per chassis. `panels.apply` writes the relief in the UV tangent
  frame and edits the paint swatch IDs so the finish works with runtime skins. Limit detail to eligible paint and
  exclude glass and moving gear. When reducing colour-map resolution, check that the normal atlas retains its detail.
- If a livery looks accidental, locate the texture in relation to the part it describes. On the Halo, the repeating
  equipment cells competed with the actual windows and door. Its layout in `panels._halo_trim` puts the identifier
  inside the sliding-door jambs, tread directly outside the threshold, cooling grilles between nacelle joints and
  paired stripes on the fins. Leave quiet paint between these features. Check lettering direction on both sides.
- Route a body-specific correction using the chassis spec's body type so renamed variants inherit it. Keep shared
  profiles available for broader style changes. The Surface detail panel exposes scale, fitting coverage, normal
  depth, light colour and lit coverage.

## Render review and delivery

For a texture review, use **Bake selected chassis preview** in the PartForge panel or run the matched-camera Cycles
review from the repo root in PowerShell:

```powershell
& 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe' -b --python-exit-code 1 -P Tools/PartForge/wisp_review.py -- halo
```

The review script uses the production unwrap and factory-skin bake. Select `baseline` for the original Wisp,
`v2` for the Mk II, `rugged` for the original Scout, or `lance`, `aegis`, or `halo` for the other Arcus bodies.
Images go to `Tools/PartForge/previews/WispV2`. The `v2` run also writes the packed Wisp scene. For before/after
comparisons, preserve the previous image before rerunning the same target. Match camera, light and framing.
Inspect a full-chassis view for silhouette and a close-up of the specific join or marking under review. For Halo,
use `halo_cargo.jpg` to check the door lettering and step.

Share the rendered image as soon as it is ready, with a clickable path. Export and game verification can follow
when they are in scope. Refresh any existing comparison sheet that shows the revised asset.

## Geometry and export checks

- For a quick geometry pass, use the palette view or Eevee. Check fitted modules in the `build.generate` showcase
  when a change affects sockets or clearance.
- For blended joints, make three views before baking: a matte clay close-up, a topology material that mixes a
  `ShaderNodeWireframe` with the surface, and orthographic side and rear views. Clay exposes geometry folds. The wire
  exposes shifting rows and crowded fans. Side and rear silhouettes expose spikes and cap problems. A normal map can
  hide geometry problems, so do not judge these joins from the textured beauty render alone.
- After cockpit or hull changes near the pilot, cast rays up, left, right, back and down from the cockpit vertices.
  Run `audit.run(chassis + modules)` for floating pieces, socket placement and ground clearance. Report chassis
  findings separately from the six previously observed dock-prop findings.
- Compare unaffected parts with the order-independent fingerprint described above. After an unwrap or export-path
  change, exercise the full export in a scratch folder. For a delivered editable scene, reopen the saved blend,
  check its packed preview maps, and rebuild through the panel.

## Generic bmesh notes (from the original skill)

- Build with `bmesh.new()`, `bm.verts.new`, `bm.faces.new`; free the bmesh when done; `bmesh.ops.recalc_face_normals`
  before writing to a mesh.
- Prefer exact geometry from code to modifier stacks you cannot inspect; bake modifiers with
  `new_from_object(obj.evaluated_get(depsgraph))` when the result must be a plain mesh.
- Smooth shading with a sharp-edge angle and weighted normals (`geo._weighted_normals`) keeps flat panels flat and
  curves smooth.
