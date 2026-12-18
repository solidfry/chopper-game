# Map and city performance plan

Status: Proposed, 18 December 2026. This plan follows a review of CityForge, the generated City01 and City04
outputs, and the Unity import, rendering, physics, traffic, and Netcode for Entities integration.

The goal is to reduce client frame cost, map load cost, and dedicated-server memory while preserving the current city
layout, collision behavior, destruction rules, late-join state, and visual identity.

## Baseline

These values come from the generated manifests and the committed Unity import code. They are static counts, not
Profiler timings.

| Metric | City01, New Wreck City | City04, Satan's Cauldron |
|---|---:|---:|
| Damageable building placements | 621 | 359 |
| Static city parts | 5 | 6 |
| Visual-only shack placements | 0 | 2,227 |
| Collider boxes placed | 10,145 | 8,832 |
| Placed triangles at LOD0, LOD1 and LOD2 | 3.29M, 1.23M and 0.073M | 1.98M, 0.914M and 0.068M |
| Realtime point lights retained by the importer | 172 from 821 | 248 from 1,782 |
| Particle systems created | 232 | 324 |
| Traffic vehicles requested by the current settings | 1,119 | 804 |

Important baseline facts:

- City01 places 621 damageable buildings and five map-wide city parts.
- City04 places 359 damageable buildings, six map-wide city parts, and 2,227 shacks with no colliders.
- Every placed model currently carries three LOD mesh objects. City04 therefore bakes roughly 7,800 LOD renderer
  entities before root entities and other helpers.
- City01 `City_Utilities` has 229,556 LOD0 triangles, 170,044 LOD1 triangles, 1,428 LOD2 triangles and 2,267
  colliders inside one map-wide LOD Group.
- City04 `City_Utilities` has 214,232 LOD0 triangles, 179,044 LOD1 triangles and 2,804 colliders. `City_Shanties`
  has 183,660 LOD0 triangles, 113,940 LOD1 triangles and an empty LOD2.
- `ROAD_BUDGETS` currently allows road LOD1 to retain 95 percent of LOD0 triangles. Building styles allow 80
  percent. Towers and megatowers retain 64 to 77 percent in LOD1.
- The map scene adds gameplay and city SubScenes unconditionally. Dedicated-server stripping removes top-level
  presentation objects, while the city SubScene remains in the server build.

## Objectives

1. Load only simulation data on dedicated servers.
2. Keep the shared client simulation dataset separate from client-only presentation data.
3. Replace map-wide city meshes with spatial cells aligned to the 384 m terrain grid.
4. Represent repeated non-collidable decor as compact client instance data.
5. Limit active realtime lights, particle emitters and expensive shading through runtime locality and LOD materials.
6. Reduce collider shape count while preserving flight and weapon collision behavior.
7. Keep one compact authoritative city state in Netcode, with infrequent ruin state isolated from frequent weapon holes.
8. Restore spatial culling for traffic without networking vehicles.

## Architecture targets

The generated city load will have three layers.

```
Gameplay SubScene
  spawn points, match rules, netcode settings

CitySimulation SubScene, loaded by server and client
  terrain supporting mesh colliders
  one static physics body per damageable building
  tiled collider bodies for non-damageable city parts
  city markers, MapFog and city ghost entities

CityPresentation SubScene, loaded by clients
  terrain and backdrop renderers
  building visual entities keyed by the shared building ID
  instanced shack and decor data
  lights, emitters, traffic, reflection probes and post effects
```

The same `CityBuilding.Id` links a simulation building entity to its client visual entity. Clients load both the
simulation and presentation layers. Servers load only gameplay and simulation. The map ID and map catalogue entry stay
the same for both sides.

These rules stay fixed throughout the work:

- CityForge remains an offline generator. City layouts and colliders stay baked and deterministic.
- Damageable buildings remain individual static physics bodies so a hit identifies the building and ruin collision swaps
  remain cheap.
- Non-damageable colliders remain compounded per spatial tile.
- Only mutable gameplay state uses Netcode ghosts. Buildings, shacks, lamps, particles and traffic do not become
  per-placement ghosts.
- City fall and ruin effects remain client-only. The server continues to own health, state transitions, collision swaps
  and hits on choppers.

## 1. Baseline capture and budget reporting

Status: Todo

Files:

- New `Tools/CityForge/check_city_budget.py`
- `Tools/CityForge/cityforge/audit.py`
- New Unity EditMode budget checks in `Assets/Chopper/Tests/EditMode/CityPerformanceBudgetTests.cs`
- Profiler markers in `CityTrafficSystem`, `CityFallSystem`, `CityRuinSystem`, the new decor system and the new
  light and emitter pool system
- This document, with measured results added under a new `Measurements` section

Work:

1. Make the reporting script read both manifests and terrain files. Report buildings, city parts, decor instances,
   collider boxes, LOD triangles, map-wide bounds, lights, emitters and traffic paths by map and by spatial tile.
2. Add a clear warning when a generated city part spans more than two cells, uses an empty LOD, exceeds a LOD budget,
   or leaves a non-collidable visual in simulation data.
3. Record Unity client captures on New Wreck City and Satan's Cauldron at street level, 300 m altitude, skyline distance,
   during sustained fire on towers and during a nuke.
4. Record CPU, GPU, frame time, main-thread presentation cost, render entities, chunks, mesh memory, texture memory,
   realtime lights, active particle systems and load time.
5. Record dedicated-server memory, load time, tick cost, physics cost and retained client-only assets.
6. Store the reference machine and graphics quality beside the measurements. Do not use absolute milliseconds from a
   different machine as permanent pass or fail gates.

Acceptance:

- Both maps have before numbers from the same client build and quality setting.
- Both maps have dedicated-server memory and entity counts.
- The reporting script reproduces the baseline table in this plan.
- Every later phase can compare the same scenarios without manual manifest counting.

## 2. Split ruin state from weapon-hole state

Status: Todo

Dependency: None. This can run alongside the scene split.

Files:

- `Assets/Chopper/Simulation/City/CityState.cs`
- `Assets/Chopper/Simulation/City/CityStateAuthoring.cs`
- `Assets/Chopper/Simulation/City/BuildingDamage.cs`
- `Assets/Chopper/Simulation/City/BuildingDamageSystem.cs`
- `Assets/Chopper/Simulation/City/CityBlastSystem.cs`
- `Assets/Chopper/Simulation/City/CityRuinSystem.cs`
- `Assets/Chopper/Presentation/Effects/CityFallSystem.cs`
- `Assets/Chopper/Editor/Setup/CityAssets.cs`
- New `Assets/Chopper/Simulation/City/CityBiteState.cs`
- New `Assets/Chopper/Simulation/City/CityBiteStateAuthoring.cs`
- New generated prefab `Assets/Chopper/Prefabs/CityBiteState.prefab`
- `Docs/BuildingDestructionDesign.md`

Work:

1. Keep `CityState` and `CityStateBits` as the infrequent ruin-state ghost. Keep it in interpolated mode with
   static optimization enabled.
2. Add a replicated `Revision` value to `CityState`. Increment it on the server whenever the ruin bitfield changes.
   The client `CityRuinSystem` scans buildings only when the revision changes or on its first ready tick.
3. Move the fixed 64-slot `CityBite` buffer to a second singleton ghost. Preserve the current quantization of 0.25 m
   for position and radius.
4. Set a send-rate cap on the cosmetic hole ghost only if the resulting visual latency is acceptable in play. Measure
   the packet and visual difference before choosing the value.
5. Size `CityStateBits` per map. City01 needs 39 words for 621 buildings and City04 needs 23 words for 359 buildings.
   Keep the current maximum-sized fallback for maps that exceed the planned capacity.
6. Update `CityFallSystem` to read the hole ghost through its own singleton lookup.
7. Keep building IDs and bit ordering unchanged. A client and server built from different ghost layouts must remain
   incompatible.

Acceptance:

- Firing at towers changes only the hole ghost. The ruin-state ghost continues to use Netcode static optimization.
- City01 allocates 39 ruin words and City04 allocates 23.
- A late joiner sees the same ruin states and tower holes.
- A new round clears both ghosts.
- Existing destruction tests pass. Add coverage for per-map word counts, revision-gated updates and separate reset
  behavior.
- The local multiplayer late-join test prints matching `[City]` check numbers and matching late-join holes.

## 3. Split server simulation data from client presentation data

Status: Todo

Dependency: Phase 1.

Files:

- `Tools/CityForge/cityforge/build.py`
- `Tools/CityForge/cityforge/terrain.py`
- `Tools/CityForge/cityforge/shanties.py`
- `Assets/Chopper/Editor/Setup/CityAssets.cs`
- `Assets/Chopper/Editor/Setup/MapSceneSetup.cs`
- `Assets/Chopper/Editor/Setup/ServerSceneStrip.cs`
- `Assets/Chopper/Simulation/City/CityBuilding.cs`
- `Assets/Chopper/Simulation/City/CityBuildingAuthoring.cs`
- `Assets/Chopper/Simulation/City/CityRuinBakingSystem.cs`
- `Assets/Chopper/Presentation/Effects/CityFallSystem.cs`
- `Assets/Chopper/Simulation/Visuals/CityTrafficAuthoring.cs`
- New `Assets/Chopper/Simulation/City/CityBuildingVisual.cs`
- New `Assets/Chopper/Simulation/City/CityBuildingVisualAuthoring.cs`
- New `Assets/Chopper/Simulation/Visuals/MapFogAuthoring.cs`
- New generated scenes `Assets/Scenes/City01_Simulation.unity`, `Assets/Scenes/City01_Presentation.unity`,
  `Assets/Scenes/City04_Simulation.unity` and `Assets/Scenes/City04_Presentation.unity`

Manifest changes:

1. Add a schema version to the manifest and terrain files.
2. Separate `buildings` and `cityParts` into placement records with a `role` of `shared`, `server` or
   `client`.
3. Move decorative shacks into a new `visualInstances` array. Each entry stores the model name, position, yaw and
   tile. The simulation layer does not read this array.
4. Export explicit light and emitter owners. A damaged building must be able to disable the outlets it owns.
5. Export the shared building count used to size `CityStateBits`.

Unity changes:

1. Split `CityAssets.BuildScene` into a simulation scene builder and a presentation scene builder.
2. The simulation scene contains terrain colliders, damageable building bodies, tiled prop colliders, markers,
   `CityState`, the hole ghost and `MapFog`.
3. The presentation scene contains renderable terrain and backdrop objects, building visual roots, decor data, lights,
   emitters, traffic, reflection probes, atmosphere and post effects.
4. A building visual root carries `CityBuildingVisual` with the shared building ID. The simulation building carries
   `CityBuilding` with the same ID. Client systems resolve one from the other through an ID lookup.
5. Split the current `CityBuildingAuthoring` bake responsibilities. Collider and ruin data stay on the simulation
   entity. `CityBuildingPart` render references move to the presentation entity.
6. Split `CityTrafficAuthoring` so `MapFogAuthoring` belongs to the simulation layer and the vehicle meshes,
   materials, trails, cranes and haze belong to the presentation layer.
7. Make `MapSceneSetup` add the gameplay and simulation SubScenes for every build. Add the presentation SubScene under
   a marked root that `ServerSceneStrip` removes from dedicated-server builds.
8. Keep the map catalogue scene name and announced map ID unchanged. Clients load the same top scene and receive both
   layers. Servers receive the gameplay and simulation layers.

Acceptance:

- A dedicated-server build contains no city render meshes, building LOD entities, shack data, light objects, particle
  companion objects, traffic meshes or materials, reflection probes, cameras or post effects.
- A dedicated-server physics query and destruction test produces the same building hit, ruin shape and chopper-hit
  results as the client simulation layer.
- The client still loads one map scene and receives the same announced map ID.
- `CityFallSystem` resolves ruins and holes by building ID across the two layers.
- Nuke, late join and new-round reset behavior remain unchanged.

## 4. Instance client-only decor

Status: Todo

Dependency: Phase 3.

Files:

- `Tools/CityForge/cityforge/shanties.py`
- `Tools/CityForge/cityforge/build.py`
- `Assets/Chopper/Editor/Setup/CityAssets.cs`
- New `Assets/Chopper/Simulation/Visuals/CityDecorAuthoring.cs`
- New `Assets/Chopper/Presentation/Effects/CityDecorSystem.cs`
- `Tools/CityForge/README.md`

Work:

1. Bake `visualInstances` into a compact blob grouped by tile and mesh variant. Store transforms as positions and yaws.
2. Bake the 15 shack mesh variants once. Keep their two or three visual LODs, with a far material for distant draws.
3. Add a client-only presentation system that builds per-tile, per-variant draw lists and submits them through
   `RenderMeshInstanced` or an equivalent batched renderer.
4. Select LODs while filling each variant's instance list. Give each draw batch bounds for its spatial tile so Unity
   can frustum-cull the whole batch.
5. Do not create a physics body, ghost or simulation entity for decorative shacks.
6. Keep the shack positions and yaws identical to the current layout preview.

Acceptance:

- City04's 2,227 shacks produce zero per-shack ECS entities and zero server entities.
- No shack collider is added. Shanty row colliders and movement collision remain unchanged.
- City04 keeps all 15 shack models and approximately the same visible triangle totals.
- A camera looking away from a district does not submit that district's shack batches.
- The reported client render-entity count drops by at least 75 percent for City04 placements, with the exact count
  recorded by the budget test.

## 5. Replace map-wide city parts with spatial tiles

Status: Todo

Dependency: Phase 3.

Files:

- New or shared helper in `Tools/CityForge/cityforge/terrain.py` or `Tools/CityForge/cityforge/tiles.py`
- `Tools/CityForge/cityforge/roads.py`
- `Tools/CityForge/cityforge/shanties.py`
- `Tools/CityForge/cityforge/cranes.py`
- `Tools/CityForge/cityforge/build.py`
- `Tools/CityForge/cityforge/audit.py`
- `Assets/Chopper/Editor/Setup/CityAssets.cs`

Work:

1. Use `terrain.CHUNK_SIZE`, currently 384 m, as the single tile size for terrain and city parts.
2. Add a deterministic tile assignment helper based on a primitive's world-space footprint. Keep geometry that crosses
   a boundary continuous. Split long sweeps at cell crossings where the split is clean. Otherwise assign the piece to
   one tile and allow a documented overhang into its neighbour.
3. Build `City_Roads`, `City_Freeway`, `City_SkyRoads`, `City_Utilities`, `City_Shanties` and `City_Cranes`
   as collections of tile-sized `Building` objects. Use names such as `City_Utilities_03_05`.
4. Clip the road-area polygon to tile rectangles. Assign lamps, bridge pieces, portals and their colliders to the same
   tile as their geometry.
5. Route racks, pylons, sky walks, street props, shanty clusters, decks, cables, stairs and row colliders into the
   matching tile.
6. Export a visual tile model and a collider tile record. The simulation scene instantiates only collider tile records.
   The presentation scene instantiates only renderable tile prefabs.
7. Give every visual tile its own LOD Group, local bounds and LOD data. Give every collider tile its own static compound
   body and internal BVH.
8. Give `City_Shanties` an explicit coarse LOD2 for decks and supports, or mark its far LOD as an intentional cull and
   configure the transition accordingly. An accidental zero-triangle LOD is an audit failure.

Acceptance:

- No generated city part spans the whole map. Target a maximum horizontal span of one tile plus a documented boundary
  overhang, normally at most 480 m.
- Every collider belongs to the same tile as its visual source.
- Road surfaces, bridges, freeway ramps and sky roads remain continuous across tile boundaries.
- Shanty row colliders still cover the shacks they represent.
- A camera and physics query only intersect the tiles in their spatial range.
- Tile triangle and collider totals are reported by the new budget script.

## 6. Pool realtime lights and particle emitters

Status: Todo

Dependency: Phase 3 and light and emitter owner data.

Files:

- `Assets/Chopper/Editor/Setup/CityAssets.cs`
- `Assets/Chopper/Simulation/Visuals/CityAtmosphereAuthoring.cs`
- `Assets/Chopper/Presentation/Effects/CityFallSystem.cs`
- New `Assets/Chopper/Presentation/Effects/CityLightPoolAuthoring.cs`
- New `Assets/Chopper/Presentation/Effects/CityLightPoolSystem.cs`
- New `Assets/Chopper/Presentation/Effects/CityEmitterPoolAuthoring.cs`
- New `Assets/Chopper/Presentation/Effects/CityEmitterPoolSystem.cs`
- New shared presentation settings asset or additions to the existing rendering settings

Work:

1. Keep the generated light list as source data. Keep the existing map-wide light-pool texture as the primary lamp,
   flood, pad, shanty and lava contribution to buildings and terrain.
2. Create a fixed pool of realtime point lights on the client. Move them to the nearest selected outlets using camera
   and player positions with a hysteresis distance so lights do not swap every frame.
3. Start with a configurable budget of 32 active realtime lights. Scale it by graphics quality.
4. Create a fixed pool of plume emitters by kind. Move and restart them at the nearest active outlets within a configurable
   distance. Start with a budget of 32 active emitter systems.
5. Remove the separate prewarmed base ParticleSystem per outlet. Use one effect graph or one pooled system per active
   outlet, or use a static emissive card beyond the active distance.
6. Mark outlets owned by a fallen building as disabled. The pool skips them and `CityFallSystem` retains its current
   behavior of stopping lights and plumes on that building.
7. Do not create realtime light or particle companion objects in the simulation scene.

Acceptance:

- The client never has more than 32 active realtime point lights from city lighting at the default quality.
- The client simulates no more than 32 active buildable plume systems at the default quality.
- Distant city blocks retain their lamp glow through the light-pool texture.
- Moving toward a light or emitter promotes it without visible popping. Hysteresis and fade values are tuned in play.
- Buildings that fall stop their owned pooled lights and emitters.
- Low graphics quality reduces both active counts without changing gameplay visibility or fog behavior.

## 7. Tighten LODs and add cheap far materials

Status: Todo

Dependency: Phase 5 for tile-local LODs.

Files:

- `Tools/CityForge/cityforge/styles.py`
- `Tools/CityForge/cityforge/roads.py`
- `Tools/CityForge/cityforge/build.py`
- `Tools/CityForge/cityforge/kit.py`
- `Tools/CityForge/cityforge/audit.py`
- `Tools/CityForge/make_city_graphs.py`
- `Assets/Chopper/Editor/Setup/CityAssets.cs`
- `Assets/Chopper/Art/Shaders/BuildingWear.hlsl`
- `Assets/Chopper/Art/Shaders/BuildingWear.shadergraph`
- `Assets/Chopper/Art/Shaders/TerrainBiome.hlsl`
- `Assets/Chopper/Art/Shaders/TerrainBiome.shadergraph`
- New `Assets/Chopper/Art/Shaders/BuildingFar.hlsl`
- New `Assets/Chopper/Art/Shaders/BuildingFar.shadergraph`
- Generated material `Assets/Chopper/Art/City/<kit>/Materials/<kit>_Buildings_Far.mat`

Work:

1. Replace the single global LOD screen-height pair with per-model and per-type thresholds in the manifest. Keep
   skyline landmarks readable. Move small blocks, industrial pieces, road props and shacks to cheaper LODs sooner.
2. Set and audit initial budgets. Small buildings target LOD1 at no more than 35 percent of LOD0. Towers and megatowers
   target LOD1 at no more than 40 percent. LOD2 targets 5 to 8 percent. Road tiles target LOD1 at no more than 40
   percent. Record justified exceptions for hero landmarks.
3. Assign a second source material to LOD1 and LOD2 in CityForge. Remap it to `<kit>_Buildings_Far.mat` during city
   import.
4. Implement the far shader with palette colour, palette emission, simple animated lights, retained vertex wear where
   useful, and the light-pool texture. Remove interior-room math, triplanar detail, fractal noise and detail normal
   mapping from LOD1 and LOD2.
5. Add a simple far terrain material or shader path for chunks beyond close range. It can use masks, biome colours and
   light pools while skipping triplanar detail and repeated noise.
6. Export the current biome values as structured material constants. Set them on building and terrain materials during
   import. Remove per-pixel `BiomeTable` row sampling from the hot path.
7. Keep full `BuildingWear` and `TerrainBiome` shading for close LOD0 surfaces. Validate that close-up appearance is
   unchanged.
8. Strip unwear vertex colours from LOD2 if neither the mesh nor far shader reads them. Keep any vertex attribute that
   the far shader still uses.

Acceptance:

- All buildings and road tiles pass the new triangle budgets or carry an explicit audited exception.
- The weighted LOD1 triangle total falls by at least 35 percent on both maps from the baseline.
- LOD1 and LOD2 prefabs reference the far material. LOD0 retains the full materials.
- The shader graphs compile in Unity without errors. Close comparison screenshots of towers, blocks, shanties, roads and
  terrain remain visually acceptable.
- The terrain and building materials no longer sample `BiomeTable` per pixel.
- The budget report lists material assignment and triangle ratios by LOD.

## 8. Reduce collider shapes and use native shapes where appropriate

Status: Todo

Dependency: Phase 5 for tiled props.

Files:

- `Tools/CityForge/cityforge/kit.py`
- `Tools/CityForge/cityforge/buildings.py`
- `Tools/CityForge/cityforge/roads.py`
- `Tools/CityForge/cityforge/shanties.py`
- `Tools/CityForge/cityforge/audit.py`
- `Assets/Chopper/Editor/Setup/CityAssets.cs`
- `Assets/Chopper/Simulation/City/CityRuinShape.cs`
- `Assets/Chopper/Simulation/City/CityRuinBakingSystem.cs`
- `Assets/Chopper/Tests/EditMode/CityDestructionTests.cs`

Work:

1. Extend manifest collider records with a shape kind. Keep boxes as the default. Add sphere and capsule support first.
   Add convex hull support only if a measured case needs it.
2. Replace three-box approximations for round tanks and towers with a single appropriate shape when the shape matches the
   expected flight and weapon hit behavior.
3. Set initial collider budgets by building kind. Small buildings target three to five main shapes. Towers target four
   to eight main shapes. Landmarks receive individual review because pads, rings and spokes affect gameplay.
4. Drop collision from rooftop vents, small air-conditioning units, thin stilts, cables and decorative clutter that does
   not need to stop a chopper or weapon. Keep main volumes, major roof huts, tanks large enough to matter and landing
   pads.
5. Update the audit so the 2.6 m coverage rule distinguishes gameplay-relevant volumes from decorative detail.
6. Keep the current batched ruin swap. For non-box shapes, either keep the shape below the cut or drop it when its
   centre lies above the cut. Update the ruin cutter tests for both outcomes.
7. Verify each tile's collider body and the ordinary props compound with raycasts and chopper casts.

Acceptance:

- Collider budgets are enforced by `audit.py`.
- City01 building collider boxes fall from 7,138 to the agreed per-kind budgets. City04 building boxes fall from 3,779
  to the agreed budgets. Record the final counts.
- No invisible wall is added outside the visible building.
- A chopper, bullet and explosion produce the same building ID and damage behavior for retained surfaces.
- Main masses, roof pads, landing surfaces and large rooftop obstacles remain solid.
- Ruin collision height, rubble boxes for box shapes, and building fall damage still match the design rules.

## 9. Add spatial culling to client traffic

Status: Todo

Dependency: Phase 1 for traffic profiling.

Files:

- `Assets/Chopper/Presentation/Effects/CityTrafficSystem.cs`
- `Assets/Chopper/Simulation/Visuals/CityTrafficAuthoring.cs`
- `Assets/Chopper/Simulation/Visuals/TrafficSettings.cs`

Work:

1. Keep traffic client-only and keep the existing Burst movement job.
2. Divide drawn vehicle matrices into spatial cells and model buckets. Give each `RenderMeshInstanced` call bounds for
   its cell rather than the current 20 km map bounds.
3. Pass camera frustum planes to the movement and draw preparation job. Keep movement state current for vehicles outside
   the frustum, while leaving their matrices out of the draw list.
4. Keep distance fading and the current vehicle cap. Add optional lower far-detail density or an update tier only after
   profiling shows the movement job needs it.
5. Carry the current signal-stop search index per vehicle if the junction search becomes visible in profiles.

Acceptance:

- No traffic draw uses map-wide bounds.
- Vehicles outside the camera frustum or draw distance are absent from draw batches.
- Traffic never creates server entities, colliders or ghosts.
- Vehicle density and visible behavior match the existing look at the tested settings.
- Traffic CPU and GPU cost are recorded for both maps before and after.

## 10. Integration, rollout and signoff

Status: Todo

Work:

1. Regenerate City01 and City04 with rendering disabled. Keep their preview renders unchanged unless the generator
   changes art. Run the normal preview build once before release.
2. Run Unity setup steps 8 and 10 to rebuild city prefabs, both city layers, match scenes, building ghosts and the map
   catalogue links.
3. Rebuild both client and Linux dedicated server. Ghost layout and generated asset changes require matching builds.
4. Run EditMode tests, local play checks and the automated multiplayer test.
5. Repeat the baseline profiling scenarios and update the measurements section.
6. Keep the old and new counts in this document so regressions are visible.

Acceptance matrix:

| Area | Required check |
|---|---|
| CityForge | `--audit` passes for dystopia and crater. Budget report passes with documented exceptions. |
| City01 visuals | Street, mid-altitude, skyline, traffic, lights, plumes, shanty row collision and all ruin states checked. |
| City04 visuals | Street, rim, shanties, refinery, traffic, lights, plumes, lava and all ruin states checked. |
| Destruction | Small buildings fall, towers and landmarks take holes, ruin swaps match, chopper fall damage still works. |
| Network | Two clients see matching city state. A late joiner sees the same nuke ruins and tower holes. A new round clears the city. |
| Dedicated server | No client-only city assets, lights, particles, decor, traffic or probes remain loaded. Server tick cost does not regress. |
| Client performance | Frame, load and render-entity counts improve on the targeted scenarios. No accepted visual regression. |

Suggested rollout:

1. Land the budget report and baseline captures.
2. Land the separate city ghosts and their tests.
3. Land the simulation and presentation scene split with unchanged geometry, shacks still placed as prefabs.
4. Move shacks to instanced decor and verify visual parity.
5. Tile the city parts and verify roads, collision and LOD bounds.
6. Add light and emitter pools.
7. Add far materials, biome constants and tighter LOD budgets.
8. Reduce colliders and add supported native shapes.
9. Group traffic draws by cell.
10. Rebuild, run multiplayer late-join tests and record final measurements.

## Commands and manual checks

Blender builds for the two active maps:

```powershell
blender --background --python Tools/CityForge/generate.py -- --style dystopia --no-render --no-sheet --no-blend
blender --background --python Tools/CityForge/generate.py -- --style crater --no-render --no-sheet --no-blend
```

Building-only audits:

```powershell
blender --background --python Tools/CityForge/generate.py -- --style dystopia --audit
blender --background --python Tools/CityForge/generate.py -- --style crater --audit
```

Late-join multiplayer check after rebuilding the client and Linux server:

```powershell
./Tools/MpTest/local-match.ps1 -Clients 2 -Hidden -TestBlast 50 -LateSeconds 60 -Spectate all -HideSpectator -Minutes 2
```

The Unity Setup window still performs the generated prefab and scene import. Run setup step 8 for city assets, then
step 10 for match scenes. Run the full EditMode suite from the Unity Test Runner and perform the visual and gameplay
checks in the acceptance matrix manually.

## Open tuning values

These start as configurable defaults and should be changed only from measurements:

- Realtime city light budget, initial target 32 per client.
- Active city emitter budget, initial target 32 per client.
- Light and emitter hysteresis distances.
- LOD screen heights per building and tile class.
- Building, road tile and collider budgets.
- Traffic cell size, draw distance and any far-update tier.
- Hole ghost send rate if batching is needed.

## Delivery checklist

- [ ] Budget report implemented and baseline committed to this document.
- [ ] Ruin and hole ghosts separated with tests.
- [ ] Simulation and presentation city layers built separately.
- [ ] Dedicated-server build contains no client-only city content.
- [ ] City04 shacks rendered from instance data with zero per-shack entities.
- [ ] City parts and colliders tiled on the 384 m grid.
- [ ] Pooled realtime lights and emitters active on clients only.
- [ ] Far building and terrain materials active on distant LODs.
- [ ] Biome constants passed through material properties.
- [ ] Collider budgets and supported native shapes implemented.
- [ ] Traffic draw batches use local bounds and camera frustum culling.
- [ ] Client and Linux server rebuilt. EditMode and local multiplayer late-join tests pass.
- [ ] Final profiles and counts recorded in this document.

