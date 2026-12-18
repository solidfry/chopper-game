# Modular Hangar V11 interchange kit

This archive contains the model and material inputs for an importer. The browser viewer and editable Blender files are separate. Open the V11 viewer in the workspace for the reference appearance. No Unity scenes, prefabs or runtime shaders have been changed.

## Assembly

* The four folders in `kits` correspond to Scout M1, Gunship M2, Assault M3 and Lifter M4. Select a preset in `manifest.json`, then resolve each slot to a part ID in that class. Replacing a core preserves the other seven IDs. Keep each kit's `unityChassisId` and paint with the build.
* Each GLB is in metres relative to its slot. Mount offsets are absolute in the core frame. Use `mountGltf` for glTF, or convert a local point to Unity with `(-Z,Y,-X)` and add `mountUnity` once. The conversion reverses handedness. Adjust winding and tangents if the importer has not done so.
* For a paired slot, mirror its second instance on local glTF Z or Unity X before applying the mount. Each mesh stores one side. Published triangle counts include both instances.
* A trim uses its host tail's transform. Equip only the selected sport or utility trim for that host. Factory tails have no additional trim.
* The wire index maps part IDs to float32 little-endian XYZ endpoint pairs in local glTF space. Each segment occupies 24 bytes. Mirror and mount it exactly like the part.
* `catalog.json` contains the selectable options. `manifest.json` adds geometry records, trims, factory colours and validation counts. `sourceId` identifies the inherited marking layout for a new variant. Preserve the variant's own ID when saving.

## Surface contract

`bindings.json` maps class and part ID to a material recipe, GLB SHA-256 and primitive settings in GLB order. `profile.json` supplies the five recipes, role groups and wear defaults. Retain split normals, UV0 and linear contact shading from `COLOR_0`. Where present, `_EDGE` holds three distances in metres. Interpolate before taking their minimum. The viewer fades edge exposure between 0.3 and 17 mm.

| Input | Interpretation |
|---|---|
| textures/wear.png | Linear R dents, G scratches and B edge wear. Tile in part space with the recipe scale. |
| textures/Corvid.png | sRGB factory colour, sampled only on batches bound to the Corvid atlas |
| textures/CorvidSurface.png | Linear R metallic, G roughness and B occlusion |
| textures/CorvidNormal.png | Linear tangent normal, with Y orientation matched to UV convention |
| textures/CorvidSkin.png | Linear R paint eligibility and G edge exposure |
| textures/CorvidEmission.png | sRGB emissive colour |

The Corvid atlas applies only to retained M4 booster, rotor and wing batches. Use each primitive's atlas flag. The M4 booster shell and dark panels now use metric projection. Other parts use role-based PBR, local projection and the paint palette. The archived source excerpts under `reference` document application order, finish overrides, stencils, panel detail, glass and weathering. They require Three.js and the viewer environment.

## Cockpit rims

Each glazed cockpit has a `rim` entry in `bindings.json`. The corresponding `rims/*.png` is a linear, channel-packed texture. RGB stores a tangent-space normal with positive green pointing up the image. Alpha is an independent mask for the seal and glass. Load without premultiplication. Use `smoothstep(0.26, 0.985, alpha)` for the glass fraction. The seal has roughness 0.435. The viewer uses normal strength 0.85. The solid Lifter cab has no rim texture.

The four enclosed Corvids have solid armour and no glass materials. Their optional glass variants have the same stats. The 16 glazed cabs use an extra UV layer generated per vertex at load time. UV0 stays intact. Using local glTF position in metres, form `P = (X + 0.55*Y, 0.86*atan2(Z, Y + rise))`. Compute `UV = (P - origin) / size` with the values in `rims/index.json`. This is a top-left image convention. For Blender use `(U, 1-V)` and derive tangents from that UV layer. For Three.js use the calculated top-left UV and invert the normal's green channel. Every entry includes the source mesh and PNG hashes. Regenerate these maps after editing a cockpit.

## Corvid markings and intakes

The four linear masks in `stencils/` are shared by the editable Blender scenes and this kit. Check their SHA-256 hashes against `stencils/masks.json`. Use bottom-left UV coordinates and clip markings outside the image. Respect the marking toggle.

* For `stencil.mask`, red selects enamel and green selects the paint accent. Read `placement` as `[a, b, width, height, reach]` in assembled glTF metres. On the side panels use `u = 0.5 + (X-a) * sign(Z) / width` and `v = 0.5 + (Y-b) / height` where `abs(Z) >= reach`. On the upper wings use `u = 0.5 + (X-a) * sign(Z) / width` and `v = 0.5 - (abs(Z)-b) / height` where the normal's Y component exceeds 0.5. Use the assembled Z sign after mirroring so the lettering faces the reader at each wingtip.
* The M2 and M3 wingtip emblems use the green channel of `core.png`. For `badge = [a, b, size, reach]`, sample at `(((X-a)*144/size+74)/512, ((Y-b)*144/size+74)/160)` where `abs(Z) >= reach`.
* On all four intake screens the lip and recess are geometry. Project `screen.png` on the outward black face in local glTF coordinates before mirroring, where the normal's Z component is below −0.94. For `screenPitch = [dx, dy]` repeat at `(X/dx, Y/(2*dy))`. The tile spans 21 × 36.4 mm and contains two staggered rows. See `reference/v11/src/materialworks.js` for filtering at a distance. The intake pattern stays on when markings are hidden.

A generic glTF reader shows baseline materials. Recreate the additional layers in a target shader or an approved bake before judging parity. The production MaterialWorks bake and Unity performance review are separate decisions. `SHA256SUMS` covers every payload file in the zip.
