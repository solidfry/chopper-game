# Chopper Game — Multiplayer Overhaul, Customisation & Progression Plan

## Context

**Last worked on: 10 Dec 2023** (commit `a91a30fb`). Unity 2022.3.14f1, Netcode for GameObjects (NGO) 1.7, UGS Matchmaker + Multiplay. Last work: "build 21", music/SFX, main-menu items, score stop at match end. Only Free For All existed then. (Now, on `v2`: Free For All, Team Deathmatch and Capture the Nuke are live; see `Assets/Chopper/Data/Modes/GameModeCatalog.asset`.) Team/lobby code was commented out (`Networking/LobbyManager.cs`). `Enums/Chassis.cs` (Light/Medium/Heavy) and `PlayerData` SO (level, XP, K/D) were placeholders with no logic.

**Why change:** the current netcode is slow, easy to cheat, and its server host is gone.

Problems found:
1. **Every bullet is a `NetworkObject`** — spawn/despawn + server Rigidbody + a networked impact particle per hit (`PlayerAttackManager.FireServer`, `AmmoEffectServer.DoDestroy`, `ServerParticleHandler`). Largest bandwidth/CPU cost.
2. **Client-authoritative movement** (`Networking/ClientNetworkTransform.cs`). No prediction or reconciliation (see TODO in `PlayerManager.HandleMovement`).
3. **Client controls its own health**: `NetworkHealth.SetPlayerHealthServerRpc`, client-reported crash and out-of-bounds damage.
4. **Hit detection = server physics collisions** on Rigidbody bullets. No lag compensation, so shots that hit on screen miss on server.
5. **Firing bugs** (`WeaponSlot.Firing`): loop does not yield while cooldown > 0 (can freeze the main thread); the same `IEnumerator` is reused, so firing can fail after the first stop.
6. **Jobs misuse**: `TempJob` alloc + `Schedule().Complete()` each frame for 3-line maths (`MovementController`, `AmmoEffect*`, `HandleProjectileRb`). Slower than plain code.
7. `DoShakeCameraClientRpc` goes to all clients; only the owner needs it.
8. **Multiplay hosting was shut down on 1 Apr 2026** — `Server/ServerStartup.cs` cannot get allocations. `AwaitAllocationId` also has an inverted check.
9. Duplicated `MAXPLAYERS` (`ConnectionApprovalHandler`, `ServerStartup`); global static `GameEvents` hide data flow.

**Decisions (from user):** Unity 6.6, Netcode for Entities (built in) + Edgegap hosting behind Unity Matchmaker. Steam for identity and friends.

### Locked decision: move to Netcode for Entities
- **Status:** final. No prototype or go/no-go gate. No fallback to Netcode for GameObjects.
- **Why:** built-in prediction, rollback and lag compensation (the hardest parts for a fast physics shooter); much lower bandwidth and server CPU; built into Unity 6.6; Unity's direction (NGO 3.0 runs on Netcode for Entities from 6.7 LTS); small codebase, and the netcode needs a rewrite anyway.
- **Accepted costs:** ECS learning curve; flight feel must be re-tuned for Unity Physics; hybrid ECS simulation + GameObject presentation bridge; fewer tutorials and assets.
- **Rule:** no new gameplay or netcode work in NGO. NGO code stays only until its ECS replacement exists, then it is deleted.

---

## 0. Original vision (2023 design notes) and how it maps onto v2

Source: the owner's Obsidian notes for the first build (GPG314 Studio 4, `E:/Mind/Mind/Uni/GPG314 - Studio 4`:
Prototype Plan, Case Study 1, Design & Branding, playtest notes, devlogs). Read 29 Oct. Use it as the north star when a
design choice is open.

**Identity.** *Airwing: Nitro*: a loud, over-the-top multiplayer chopper combat game about building *your* chopper
from parts and taking it into team battles. Handling: Battlefield 3/4/2042 helicopters ("easy to use, hard to master").
Ownership: Power Quest, MechWarrior Online, War Thunder (the machine is yours; a culture around it). Look: 80s retro
and gritty: Airwolf, Blood Dragon, Cyberpunk 2077, Stranger Things, Inscryption; "found under a couch, slotted into a
Nintendo". Music: metal (Metallica, Megadeth); a blend with dark synth is fine (owner, 29 Oct).

**Already in v2:** Battlefield flight model, modular sockets and hangar, 80s CRT HUD, screen shake / boost feel,
lock-on and homing missiles, lead indicator, out-of-bounds timer, crash and roof damage, loss of lift on the side.

**To carry over (owner TODO, 29 Oct):**
- **Classes as rock-paper-scissors.** Original: Scout draws Assaults away; Assault guards its transport and kills the
  enemy transport; Heavy/Transport is the only class that can lift the nuke. v2 mapping: Lifter = Heavy (the heaviest,
  done in the handling pass); Gunship = the "Interceptor" (hunts Assaults). Write a counter table (who beats whom, and
  why) and tune weapons and parts to it.
- **Parts with abilities, chassis-only part lines.** "Each part gives benefits, disadvantages and unique abilities";
  parts fit only their chassis, so each chassis plays in its own way. See section 5, "Parts, upgrade chains and
  chassis variants".
- **Mode "Retrieval".** 6v6: steal the enemy nuke and bring it home; only the Heavy (Lifter) can carry it. Merge with
  section 7's Capture the Nuke (name, team size, carrier rule).
- **Ownership.** Name your chopper; its own stats and history; decals; part mastery.
- **Single player.** Score on speed, kills and style points with online rankings; story framing: defend the nation's
  nuclear arsenal ("Launch, launch, launch!" radio intro). Maps onto bots (section 7a) as PvE "interdiction" missions.
- **Level.** "A rainy cyberpunk city in the desert": fog, clouds, rain on the windscreen. Lesson from tests: a dark
  ground and too much glow made height hard to read; the city generator (7a2) must give clear ground and height cues.
- **Cockpit.** An 80s car dashboard (Nissan 300ZX, Cyberpunk vehicle screens), glowing interior lights.
- **Flight help (every playtest).** Flight tutorial / obstacle course in the training range; options for auto-hover
  when W is released and auto-stabilise at low speed, off while firing (built in 2023; v2 has `AutoLevel`, off).
- **Gun aim assist.** Main week-12 feedback: hard to hit players. Soft lock: the reticle tracks a target near the aim
  point (guns; missiles already lock).
- **Analytics.** Time to first kill, shots before first kill, crashes by type, most-used weapon, damage per weapon,
  accuracy, fight heat map (balance data for the handling pass and parts).

## 1. Target tech stack

| Area | Choice |
|---|---|
| Engine | Unity 6.6 (6000.6, supported release, out 1 Sep 2026), URP. Move to 6.7 LTS when it ships |
| Simulation | Entities + Netcode for Entities (built-in core package since 6.5, version fixed to editor) + Unity Physics |
| Presentation | GameObjects for UI, HUD, audio, VFX, Cinemachine 3 (via ghost "presentation" GameObjects) |
| Transport | Unity Transport (UTP), DTLS on |
| Services | `com.unity.services.multiplayer` (Sessions + Matchmaker), Authentication, Cloud Save, Cloud Code, Leaderboards, Remote Config |
| Hosting | Edgegap, started by a Cloud Code allocator from Matchmaker |
| Steam | Steamworks.NET → session ticket → Unity Authentication Steam provider |
| Tools | Netcode Profiler (official since 6.5), Multiplayer Play Mode (replaces ParrelSync), Network Simulator |

Unity 6.6 features to use:
- Built-in Netcode for Entities (editor requires the built-in version).
- Native `Dictionary` serialisation — use for module/stat tables in SOs.
- **Watch out:** new projects default to no domain reload on Enter Play Mode. Static state (`Events/GameEvents.cs`, `Utilities/Singleton.cs`) will not reset. ECS removes most of this; reset any remaining statics with `[RuntimeInitializeOnLoadMethod(SubsystemRegistration)]`.
- Future: NGO 3.0 runs on Netcode for Entities 7.0 from 6.7 LTS. Our ECS choice follows Unity's direction.
- Netcode Profiler modules: prediction/interpolation ticks per snapshot.
- `GhostVariantBakedOverride` to override ghost component sync in bakers.
- Thin client worlds — run 20–30 bot clients in one editor for load tests.
- Prefab registration before world creation (simpler loadout prefab setup).

Remove: `com.unity.services.multiplay`, `com.unity.services.matchmaker` (now in multiplayer package), `com.unity.multiplayer.samples.coop`, ParrelSync, `com.unity.ide.vscode`.

## 1b. Code modernisation (all code, not only netcode)

**Goal:** modern, testable code. No global singletons where possible.

Current state: 25 scripts use `Singleton<T>` / `SingletonPersistent<T>` / `SingletonNetwork<T>` (`Utilities/Singleton.cs`), `.Instance` or `NetworkManager.Singleton`. `Events/GameEvents.cs` has 41 static events used as a global bus.

### Rules
- **No `Singleton<T>` base classes.** Delete `Utilities/Singleton.cs` at the end of the port.
- **ECS singletons are allowed.** `SystemAPI.GetSingleton<T>()` (match state, game mode config, nuke state) is per-world data, not a global object. It works with server/client worlds and thin clients.
- **GameObject side uses dependency injection** with **VContainer**: one root `LifetimeScope` (services: auth, matchmaking, Steam, save, audio, settings) and child scopes per scene (menu, hangar, match). Classes get dependencies by constructor or `[Inject]`, behind interfaces (`IMatchmakingService`, `IPlayerProfileService`, `IAudioService`, `INotificationService`).
- **Plain C# services, not MonoBehaviours**, when no Unity lifecycle is needed (e.g. `MatchmakerClient`, `ProfileLoader` logic, `ColourManager`).
- **Replace static `GameEvents`:**
  - Simulation events (kill, death, hit, nuke state) → ECS components/buffers, read by presentation systems.
  - UI/presentation events → typed message bus scoped by VContainer (VContainer + MessagePipe), or ScriptableObject event channels for designer-wired events.
  - No `static event` / `static Action` fields.
- **Async:** use `Awaitable` (Unity 6) or UniTask with `CancellationToken` (cancel on scene unload / destroy). No `async void` except UI event handlers. No polling loops with `Task.Delay` (current `MatchmakerClient.PollTicketStatus`).
- **No domain reload safe:** no static mutable state, so Unity 6.6 fast Enter Play Mode works without bugs.

### Other modern practice
- **Assembly definitions** per feature (`Chopper.Simulation`, `Chopper.Presentation`, `Chopper.Services`, `Chopper.UI`, `Chopper.Tests`). Faster compile, clear dependencies (presentation can read simulation, never the reverse).
- **C# style:** `readonly` structs for data, `sealed` classes by default, file-scoped namespaces, nullable annotations on new service code, `[SerializeField] private` fields (no public fields like `Weapon.firingCooldownTimer`).
- **Data:** ScriptableObjects for design data (chassis, modules, weapons, modes) → baked to ECS blob assets. Native `Dictionary` serialisation in 6.6 for lookup tables.
- **UI:** move **all** UI to UI Toolkit (see below). No new UGUI.

### UI Toolkit migration (all UI)
- **Scope:** every screen in `Assets/Scripts/UI/**` and `UI/HUD/**` — main menu, navigation, game mode select, notifications, profile/avatar, scoreboard, match menu, end-match screen, timers, transitions, and the in-flight HUD. Plus the new hangar and progression screens.
- **Structure:** UXML for layout, one shared USS theme (green cyberpunk: colour tokens, fonts, glow borders, scanline overlay) + per-screen USS. Reusable custom controls with `[UxmlElement]` (Unity 6): `StatBar`, `StatTile`, `CyberButton`, `NotificationToast`, `PlayerCard`, `CountdownTimer`.
- **Data binding:** use Unity 6 runtime data binding (`dataSource` + `[CreateProperty]`) to view-model classes. ECS presentation systems write values (health, speed, altitude, score, timer) into the view models; UI never reads ECS or netcode directly.
- **HUD:**
  - Speed, altitude, health, ammo, timer, kill feed → screen-space UI Toolkit panel.
  - Compass and reticle (now `CompassShapes.cs`, `Reticle.cs` with Shapes) → custom `VisualElement`s drawn with `Painter2D` (vector API).
  - World markers (enemies, nuke, bases) → screen-space elements positioned from world-to-screen each frame (pooled), or world-space UI Toolkit panels where 3D placement is needed (`CanvasMovement.cs`, `WorldPlane.cs`).
- **Navigation/input:** UI Toolkit focus navigation with Input System UI module; gamepad + keyboard + mouse. Replaces `NavigationManager`, `NavButtonHandler`, `ButtonManager`, `UIKeyPressEvent`, `UIButtonPressEvent`.
- **Transitions:** USS transitions + `experimental.animation` for screen fades and the glitch effect (replaces `TransitionController` / `TransitionData`).
- **Audio:** UI sounds from a small `UISoundBinder` that hooks control callbacks to `IAudioService` (replaces `UIAudioClipRequester`).
- **Glow / retro look:** see section 3b, "Retro 80s HUD look" (HUD to RenderTexture + CRT full-screen pass). MK Glow is removed; post-processing does not affect overlay UI Toolkit panels. Get neon glow from USS (layered borders, `text-shadow`, soft gradient images) or render the panel to a RenderTexture inside the camera stack where real bloom is needed (hangar).
- **Shapes asset:** keep only if the hangar 3D scene still needs it; remove from UI.
- **Order:** new screens (hangar, progression, matchmaking/party) first in UI Toolkit; then menus; HUD last, during Phase 2 when health/ammo come from ECS. Delete each UGUI prefab/script when its UI Toolkit version works.
- **Input:** keep the generated `PlayerControls` class; read input in one ECS input system that writes the `ICommandData`.
- **Quality:** `.editorconfig` + Roslyn analysers; Unity Test Framework edit-mode tests for services and loadout validation, play-mode tests for netcode (prediction, lag-comp tick alignment).
- **Remove dead code:** commented-out `ServerStartup.cs`, `TempNetworkGameManager.cs`, commented blocks in `LobbyManager.cs`, unused jobs (`Weapons/Jobs`, `PlayerInteraction/Jobs`).

### Order
Do this together with the ECS port, feature by feature — not as a separate pass. Each feature that moves to ECS also moves its GameObject side to DI and drops its singleton/static events. New code (services, hangar, progression) follows these rules from day one.

## 1c. Systemic design (applies to every core system)

**Goal:** few, shared mechanisms instead of one-off code per feature. Each system has clear control points for config and editor tools.

Rules:
- **One config root.** A `GameConfig` ScriptableObject references every system's settings asset (HUD, audio, effects, loadout catalog, match rules, flight/weapon tuning). Systems read config from it, never from scattered constants or inline authoring fields.
- **Data, not code, for content.** Weapons, chassis, modules, modes, sounds and effects are definition assets. Code asks for "the gun fire cue" or "weapon 101"; designers pick values. Definitions bake to ECS components/blobs for simulation.
- **One presentation bridge.** ECS presentation systems get services (audio, effects, HUD models, camera) from one bridge set up when the client world starts — not `FindFirstObjectByType` per system.
- **One event path, simulation → presentation.** Server RPCs and predicted events are read by one dispatcher and published as typed messages (MessagePipe). Feature code subscribes; it does not query RPC entities itself.
- **Shared building blocks.** Pools, cues, view models and setup steps are generic and reused (e.g. `EffectPool`, `SoundCue`).
- **One editor entry point.** A Chopper Setup window: create/repair config assets, set up the open scene, and validate it (missing hosts, missing `NetCodePhysicsConfig`, empty cues, duplicate ids). No one-off menu per feature.
- **Validation at the control point.** Each definition asset validates itself (`OnValidate`), and the setup window lists all problems in one place.
- **Before adding a system:** check whether an existing mechanism covers it; extend that instead of adding a parallel one.

**How it is built now (26 Oct refactor):**
- Config root: `Presentation/Config/GameConfig` → loadout catalog, sound library, combat effects, match music, panel settings, HUD layout. Every asset implements `IValidatedAsset` (`Simulation/Config`).
- Bridge: one scene `PresentationBridge` (config + camera rig) owns a `PresentationContext` (audio, effects, HUD models, camera, events; one `Tick`). `PresentationBridgeSystem` is the only scene search; systems derive from `PresentationSystemBase` and call `TryGetContext`.
- Events: `PresentationEventSystem` is the only reader of RPCs / event entities; it publishes MessagePipe messages (`Events/PresentationMessages.cs`) on the context's `PresentationEvents`. `Feedback/CombatFeedback` and `Feedback/MatchFeedback` subscribe.
- Definitions: `ChassisDefinition` holds `FlightTuning` + `CrashTuning`; weapon modules point to `HitscanWeaponDefinition` / `RocketWeaponDefinition`. `ChopperAuthoring` only references a chassis + default loadout; its baker runs `LoadoutRules.Compute`. The Gunship's base values are calibrated so its default loadout flies exactly like the tuned Little Bird.
- Editor: one window, **Chopper → Setup**: create/repair config, set up chopper prefab, set up open scene, validate (config, prefab, scene, subscene contents).

## 2. Netcode architecture

- **Dedicated server, server-authoritative.** Server tick 60 Hz simulation, snapshot send 30 Hz (`ClientServerTickRate`).
- **Own chopper: client-predicted.** Input is an `ICommandData` (thrust, yaw, pitch, roll, dash, fire bits, aim). Movement code runs in `PredictedSimulationSystemGroup` on client and server. Netcode for Entities rolls back and replays on mismatch.
- **Other choppers: interpolated** (~100 ms buffer, auto-tuned by netcode).
- **Physics:** Unity Physics predicted. Port `MovementController`, `VehicleStabiliser`, `Dash` force maths into a Burst `IJobEntity` (this is where jobs give a real gain — all choppers in one pass).
- **Bandwidth:** ghost importance by distance + relevancy cut-off; quantise rotation/position; static ghosts for pickups/bases.
- **Health, death, respawn, score: server only** ghost fields. Client never writes health.
- **Crash and bounds damage computed on server** from server physics contacts and positions (replaces `NetworkHealth.CalculateEnvironmentalDamage` and `PlayerBoundsHandler` RPCs).

## 3. Hit detection (recommended model)

"Favour the shooter, within limits" — the standard used by modern shooters.

**A. Fast weapons (machine gun, autocannon) — hitscan with lag compensation**
1. Client fires in a predicted input tick. It shows muzzle flash, tracer, sound at once (cosmetic only).
2. Server reads the shot with the client's `InterpolationDelay` (the tick the player saw).
3. Server ray-casts against `PhysicsWorldHistorySingleton` at that tick (enable `EnableLagCompensation` in `NetCodePhysicsConfig`).
4. Cap rewind at **200 ms**. Players with higher ping must lead targets. This stops "shot behind cover" for the victim.
5. Use short ray **segments per tick** with travel time and drop if the gun needs a ballistic feel (still lag-compensated, still no ghost per bullet).

**B. Slow weapons (rockets, missiles, bombs) — predicted projectile ghosts**
- Predicted spawn on the shooter's client, matched with the server ghost by spawn tick + id.
- Server simulates; no target rewind (others can dodge what they see).
- Area damage from `AmmoStats.ExplosionRadius` with server overlap test.

**C. Feedback**
- Hit marker and damage numbers only from a server `HitConfirm` event (sent to shooter) — no fake hits.
- Victim gets damage direction indicator + camera shake (owner-only event).
- Impact VFX: clients play from replicated hit events. No networked particle objects.

**D. Anti-cheat basics**
- Server checks fire rate, ammo, heat, and that the aim ray starts near the server muzzle position.
- Rate-limit inputs; drop clients that send too many.

## 3b. Targeting, guided weapons and the dynamic HUD (design, not built yet)

Goal: kinetic cyberpunk dogfights. Locks, missile warnings and countermeasures give fights a rhythm; the HUD reads the world at a glance.

### Targeting system (server-authoritative)
- **Targetable** component on anything that can be locked: choppers, ground vehicles, turrets, bases, the nuke. Fields: heat signature (rises with speed, dash, damage, carrying the nuke), team, size class (air / ground / structure).
- **Seeker** comes from the weapon definition: type (heat, radar, laser-painted), lock cone, range, lock time, line of sight required, target classes (air, ground or both).
- **Lock flow:** the client shows the lock building (predicted, cosmetic); the **server** runs the same lock test (cone, range, line of sight through the physics world, heat) and owns `LockState { Target, Progress, Locked }`. Fire with a lock = guided; fire without = dumb-fire.
- **Victim warnings:** the server tells the target "being locked" and "missile inbound" (owner-only RPCs → messages), so the HUD and sound can warn.
- **Countermeasures** (utility modules): flares break heat locks and decoy missiles in flight; chaff breaks radar locks; smoke blocks laser painting and line of sight. Cooldown-based, server-checked.

### Guided weapons
- **Heat-seeking missiles, air and ground.** One `GuidedMissileDefinition`, tuned per variant:
  - Air-to-air: fast, high turn rate, proportional navigation (gain ~3–4), proximity fuse.
  - Air-to-ground: slower, top-attack profile (climb, then dive), impact fuse, more splash.
  - Seekers can be fooled by flares and by hotter targets in the cone.
- **Cluster missiles:** fly to a split point (distance, timer or proximity), then release N submunitions in a cone. Area denial, strong against ground targets and groups.
- **Networking:** guided missiles change course, so unlike today's straight rockets they need **ghosts**. The server simulates them and clients interpolate. The owner shows a predicted missile at once, matched to the server ghost by spawn tick. This revisits the section 3B deviation: straight rockets stay ghost-free; guided ones become ghosts. Submunitions are not ghosts: they come from the cluster's split event, with a server seed for their spread.

### More cyberpunk weapons (candidates; all data-driven definitions)
| Weapon | Slot | Idea |
|---|---|---|
| Swarm micro-missiles | Pylon | 8–12 small heat seekers, weak each; saturate flares |
| Railgun | Nose (late unlock) | Charge, then a hitscan line through targets; long cooldown, big screen shake |
| EMP burst | Utility | Area: disables locks, HUD and weapons of nearby enemies for a short time |
| Chain lightning arc | Nose | Short-range hitscan that jumps to nearby targets |
| Hack dart | Pylon | Sticks, then scrambles the target's HUD and steering for a few seconds |
| Seeker drones | Utility | 2 small drones that orbit, then attack your locked target |
| Smart mines | Pylon | Drop; arm; home short range on air targets that come close |
| Plasma lance / pulse laser | Nose (late unlock) | Beam; heat build-up; lasers stay a late unlock (owner preference) |
| Thermal decoy | Utility | Hotter fake target that pulls missiles away |

Each new weapon = a definition asset + a server system per *behaviour* (hitscan, ballistic, guided, cluster, beam, area effect), not per weapon. New weapons should mostly be new data.

### Dynamic HUD overlay
- **World markers** (screen-space, pooled UI Toolkit elements, positioned from world-to-screen each frame): enemies and friends (team colour, distance, health bar when close), ground targets, nuke, bases, objective arrows at the screen edge when off-screen.
- **Targeting:** lock brackets that close in as the lock builds; a "LOCK" tone; a lead indicator (where to aim the gun for the target's velocity); a target info panel (name, chassis, distance, health).
- **Threat warnings:** "LOCK" and "MISSILE" alerts with direction arrows and a distance tick; a countermeasure-ready indicator; a missile-warning tone that speeds up as the missile closes in.
- **Kinetic feel:** markers jitter and glitch briefly on hits, an EMP or a hack; the frame sways (as now).
- **Data path:** simulation → messages (lock, warning, marker) → `PresentationContext` → HUD view models. No HUD code reads ECS directly; markers are driven by one `WorldMarkerSystem` that fills a pooled marker list in the HUD model.

### Retro 80s HUD look (shader / post-processing)
Goal: the HUD looks like a glowing 80s vector/CRT display, not flat UI.

- **How:** the HUD panel renders into a RenderTexture (`PanelSettings.targetTexture`) instead of straight to screen. A URP full-screen pass (Render Graph `FullScreenPassRendererFeature` with a Shader Graph material) draws that texture over the game with the effect. One extra full-screen pass; the HUD texture can run at a lower resolution for performance.
- **Effects (all optional, per preset):** phosphor glow/bloom on the HUD only, scanlines, slight barrel distortion, chromatic aberration at the edges, vignette, flicker and noise, phosphor persistence (short ghost trail on moving elements via last-frame blend), colour quantise / limited palette.
- **Driven by gameplay:** the HUD model feeds the material — glitch bands and colour split on hits, strong distortion on EMP and hack, flicker at low hull, a pulse on a missile lock. Same data path as the rest: messages → `PresentationContext` → HUD model → `HudLook` material properties.
- **Per-element effects:** Unity 6 Shader Graph UI materials on UI Toolkit elements (glow on lock brackets, animated scan sweep on the ring) where a full-screen pass is too coarse.
- **Control point:** a `HudLookSettings` asset on `GameConfig` (presets "Clean", "Vector", "CRT 84"; intensities). The player options get a "reduce flicker / effects" toggle (accessibility, photosensitivity). Validate checks the settings, the material and the renderer feature.
- **Also:** the hangar uses the same look for its UI, so menus, hangar and HUD feel like one device.

### Built (27 Oct, written without the editor — needs a compile + play check)
- Decisions (owner): Battlefield-like missile ghosts (server-owned, interpolated for others, predicted spawn for the shooter); auto-lock; some missiles cannot dumb-fire (`RequiresLock`); one selected pylon weapon, cycled.
- Simulation: `Targetable` (class, heat), server `TargetLockSystem` (cone, range, line of sight, lock time, flares block), `TargetLock` + `ThreatState` ghost fields; `PylonWeapon` buffer + `PylonSelection` + `PylonFireSystem` (rocket or guided); `GuidedMissile` ghost + `GuidedMissileSystem` (lead pursuit, proximity fuse, server detonation, `MissileDetonatedRpc`); flares (`CountermeasureSystem`); shared `Explosions` helper.
- Data: `GuidedMissileDefinition` (Weapon_HeatSeekerAA: air, needs lock; Weapon_HeatSeekerAG: ground, can dumb-fire), `CountermeasureDefinition` (Ability_Flares) via new `ModuleAbilityDefinition`; module Ground Seeker (115). Default Gunship: rocket pod + homing missiles + flares.
- Presentation: missile visual per ghost, impacts, flare bursts; HUD lock brackets, MISSILE / LOCK WARNING (blink faster as a missile closes in), missile direction ring, selected pylon, flares ready; lock / locked / warning / missile tones (`TargetingFeedback`).
- Input: Fire3 (Space, triggers) = flares; mouse wheel / X / D-pad right = next pylon (`Flight/CyclePylon` action, 7 Nov; Tab is now the scoreboard).
- Setup: missile ghost prefab, definitions, links, effect and sound slots; training targets become root pre-spawned ghosts.
- Tests: `GuidanceTests`.

### Retro HUD look — built (27 Oct, written without the editor — needs a compile + play check)
- `HudLook` (owned by `PresentationContext`): the HUD view attaches its `UIDocument`; with a look preset on, the document moves to a runtime copy of its panel settings with `targetTexture` = a screen-size render texture (`renderScale`). Clean preset or no settings = plain overlay UI, no pass.
- `HudLookRendererFeature` (URP, Render Graph): one blit pass after post-processing, last game camera only, skipped while the global `_ChopperHudLook` is 0 (menus, scene view, Clean). Shader `Hidden/Chopper/HudLook` (HLSL, not Shader Graph): glow (8 taps), scanlines, barrel curvature, edge colour split, vignette, noise, flicker, torn glitch bands. HUD only; the game view stays clean. HUD texture treated as premultiplied alpha.
- All shader values are global properties from C#, so no material asset changes in play mode.
- `HudLookModel` (plain C#, `HudLookModelTests`): damage → glitch (grows with damage, decays); low hull → flicker; own lock → pulse; missile urgency → noise; death / spawn → drop-out / boot-up; `Disrupt(strength, seconds)` for EMP and hack. Reduce effects: no flicker, glitch/pulse/noise × 0.25.
- `HudLookSettings` on `GameConfig`: default preset, render scale, Vector and CRT 84 profiles, reactions. Player choice saved in PlayerPrefs (`HudLook.Preset`, `HudLook.ReduceEffects`); no options UI yet.
- Setup step 1: settings asset + the feature on every URP renderer under Assets. Validate: settings, feature present, shader set, feature on.
- Phosphor persistence (built after): two HUD-size history RTHandles in the feature, ping-pong; pass 1 = max(HUD, last × decay), decay = exp(−dt / PersistenceTime) from C#; the composite adds the trail where the HUD is not drawn. Strength 0 = no history pass.
- Options overlay (built after): `OptionsMenuView` (Escape / Start) sets preset, reduce effects and volumes; blocks flight input and sets mouse steer / sensitivity / invert through `PlayerInputSettings`.
- Not built yet: per-element UI materials, menus/hangar on the same look.

### Markers, lead, cluster — built (27 Oct, written without the editor — needs a compile + play check)
- `WorldMarkerSystem` (client, the one ECS reader for markers) fills `WorldMarkerModel` on `PresentationContext.Markers`: every other `Targetable` with `Health` in 2 km, closest 24, edge clamp + arrow angle when off screen or behind (`WorldMarkerModel.Place`), distance in 10 m steps, health bar under 400 m, lock target flag. One `Changed` event per frame.
- `WorldMarkerView` (UI): a fixed pool of 24 elements made once; text only set when the distance changes. USS `hud-marker*`, `hud-lead*`.
- Lead indicator: selected pylon = rocket → aim point from `Guidance.InterceptTime` (rockets keep the chopper's velocity, so the maths is relative to the chopper). Target = lock target, else the target nearest the nose in a 15° cone within rocket range. The hitscan gun has no lead (instant hit).
- Cluster missiles: `ClusterConfig` on `GuidedMissileDefinition` → `PylonWeapon` → `GuidedMissile`. Server splits near the target (`SplitDistance`) or on a timer (no proximity fuse), spawns submunitions as `Rocket`s (`RocketSystem` flies and damages them), sends one `ClusterSplitRpc` with a seed; clients rebuild directions with `Cluster.Direction` and publish `RocketLaunched` per submunition. Data: `Weapon_ClusterMissile`, module 116 "Cluster Missiles".
- Tests: `WorldMarkerModelTests`, `ClusterTests`, intercept tests in `GuidanceTests`.
- Swarm micro-missiles (built after): salvo data on `GuidedMissileDefinition` (count, interval ≥ 1 tick, fan cone, flare resistance) → `PylonWeapon`; `PylonFireSystem` fires shot 0 on the trigger and the rest from predicted `PylonWeaponState.SalvoRemaining/SalvoTimer` (one spawn per tick, so predicted spawns match). Fan direction from `Cluster.Direction` with a per-shooter seed; `Salvo.IgnoresFlares` spreads flare-proof missiles evenly. Data: `Weapon_SwarmMissiles`, module 117 "Swarm Pod".

### Build order
1. `Targetable` component and the server lock system (heat seeker), `LockState`, warning RPCs → messages → HUD lock brackets + warnings.
2. Guided missile ghost (air-to-air), proportional navigation, proximity fuse; flares.
3. Air-to-ground variant; ground targets in the training range.
4. Cluster missiles; swarm micro-missiles (**both built, not compiled**).
5. World markers + lead indicator (**built, not compiled**); then the other weapons one behaviour at a time.
6. Retro HUD look: HUD to RenderTexture + full-screen CRT pass + `HudLookSettings`; then gameplay-driven glitches. **Built (not compiled), see above.**

## 4. Matchmaking — seamless flow

Flow: **Launch → Steam auto sign-in → Main menu → Play (one button) → Loadout screen while searching → Match → Results → Play again (stays in party).**

- **Steam sign-in:** Steamworks.NET gets a session ticket → `AuthenticationService.SignInWithSteamAsync`. No login screen.
- **Party:** Multiplayer Services Session as party. Invite through Steam friends overlay (`SteamFriends` rich presence + join-game command line). Party joins matchmaking as one ticket.
- **Queues:** `quickplay` (any mode), `ffa`, `tdm`, `ctn`. Rules: team size, skill band widening over time, region via Edgegap/QoS latency.
- **Server start:** Matchmaker → Cloud Code allocator → Edgegap deploy → IP:port back to clients. Keep a small pool of warm servers in peak hours to cut wait time.
- **Backfill:** keep current backfill idea, port to new SDK. Join-in-progress allowed until 50% of match time.
- **Reconnect:** store session id; on crash/disconnect offer "Rejoin" for 2 min; server keeps chopper slot.
- **Bots** fill empty slots in FFA/TDM so matches start fast (bots = thin-client-style AI using same input command).
- Server reads matchmaker payload: mode, team assignment, player loadouts.
- **Relay friend matches (owner TODO, 29 Oct):** a step before hosted servers: a player hosts (client + server worlds, like training) and friends join through Unity Relay with a join code, using Multiplayer Services Sessions (`WithRelayNetwork`). No Edgegap, no dedicated build; good for playtests with friends. Later the same session code points at Edgegap servers.

## 5. Chopper customisation

### Chassis (4)
| Chassis | Role | HP | Speed | Slots |
|---|---|---|---|---|
| **Scout** (Light) | Flank, scout, fast nuke runs | Low | Very high | Nose, 1 pylon, 1 utility |
| **Gunship** (Medium) | All-round | Mid | Mid | Nose, 2 pylons, 1 utility |
| **Assault** (Heavy) | Tank, base defence | High | Low | Nose, 2 pylons, 1 turret, 1 utility |
| **Lifter** (Support) | Winch, repair, best nuke carrier | Mid | Mid-low | Nose, 1 pylon, 2 utility, winch |

### Modules
- **Rotor** — agility vs top speed.
- **Engine** — thrust, boost/dash charges, heat.
- **Armour** — HP vs weight.
- **Nose weapon** — MG, autocannon, chain lightning; late unlocks: railgun, pulse laser / plasma lance (see 3b).
- **Pylons** — rockets, heat-seeking missiles (air-to-air, air-to-ground), cluster missiles, swarm micro-missiles, bombs, smart mines, hack darts (see 3b).
- **Turret** (Assault only) — auto-aim flak.
- **Utility** — flares, chaff, smoke, thermal decoy, repair drone, seeker drones, EMP, shield.
- **Cosmetic** — paint, decals, rotor trails (no stats).

### Rules
- **Weight budget** per chassis. Weight changes speed/turn rate (keeps choices meaningful).
- Data: `ChassisDefinition`, `ModuleDefinition`, `WeaponDefinition` ScriptableObjects (extend `Weapons/ScriptableObjects/WeaponType.cs`, `AmmoType.cs`, `WeaponStats`). Baked to blob assets for ECS.
- Loadout = list of small ids (`ushort` per slot). Sent in matchmaker ticket; **server validates** ownership + weight before spawn.
- Stats applied as ECS components (`ChopperStats`, `WeaponSlot` buffer). Visuals attach module meshes to chassis sockets.
- Up to 5 saved loadouts per player; swap at respawn.

### Modular build: "lego" sockets (runtime built 27 Oct, not compiled yet)
Goal: every chopper is a chassis plus modules that snap onto socket locations. The current ghost (Cobra model, copied old materials, rotor spin on the root) is a placeholder until this exists.

What exists already: chassis slot lists, module slot types, `ModuleDefinition.Visual` (unused), `LoadoutRules` (validate + stats), weapons baked from modules, Setup/Validate window.

Plan:
1. **Sockets on the chassis.** Each chassis prefab has `SocketAuthoring` markers: slot type + index (e.g. `Pylon 0`, `Pylon 1`), plus a hangar focus pose (camera position, FOV, chopper rotation). Slot order on `ChassisDefinition` = socket order.
2. **Module prefabs.** Each module's visual prefab snaps to its socket (pivot = attach point). A module carries its own presentation data: rotor spin rate, lights, smoke, muzzle points. Rotor spin moves from the chopper root to rotor modules.
3. **Loadout on the network.** Server spawns the chassis ghost and stores the loadout (chassis id + `ushort` per slot) in a small ghost buffer. Clients attach module visuals locally from the catalog — no visual data on the wire.
4. **Per-player stats and weapons.** At spawn the server validates the player's loadout (`LoadoutRules.Validate`, unlocks from Cloud Save), then applies `LoadoutRules.Compute` and the weapon modules — replacing today's baked default loadout. Weapon muzzle offsets come from the socket, not `WeaponDefinition.MuzzleOffset`.
5. **Hangar.** The wireframe hangar uses the same sockets and module prefabs, so the hangar shows exactly what flies.
6. **Setup and Validate.** Checks: every chassis has a socket for each slot; every module has a visual; socket and slot types match; focus pose set.

Decisions (owner, 27 Oct): one ghost per chassis; module visuals are pooled GameObjects; sockets before the CRT HUD. Open: damage states per module.

**Built (27 Oct, written without the editor — needs a compile + play check)**
- `LoadoutCode` (chassis id + 8 × `ushort` in two `ulong`s) and the `ChopperLoadout` ghost component; `AppliedLoadout` (local).
- `SocketAuthoring` → `ChassisSocket` buffer on the ghost. Sockets are the attach points and the muzzle points.
- `LoadoutBuilder` (one place that turns chassis + modules + sockets into flight, health, crash, gun, pylons, flares); used by the baker and at runtime.
- `LoadoutApplySystem` (client + server): applies `ChopperLoadout` when it changes. Server validates and falls back to the chassis default.
- Per-player loadout: `LoadoutChoice` (client) → `GoInGameRequest` → `RequestedLoadout` (server connection) → spawn and respawn pick the chassis prefab (`ChassisPrefab` buffer on the spawner).
- Every ghost has every weapon component; zero config = no weapon (gun, flares, reticle skip it).
- `ModuleVisualSystem`: pooled module visuals follow their sockets (colliders off).
- Setup: placeholder sockets on `ChopperGhost` (nose and pylons from the old weapon slots, the rest guessed), each chassis gets the ghost and a default loadout, module art from PolygonMilitary (`SM_Veh_Heli_Attach_Minigun`, `Rocket_Pod_02`, `Missle_01`, `Flare_01`, `Winch_01`), spawner gets catalog + missile prefab. Validate checks sockets per slot, weapon/utility visuals and the spawner.
- Not used: old `Assets/Prefabs/Weapons/*` — they carry the old NGO `Weapon` script (missing).
- Tests: `LoadoutCodeTests`.
- Done 29 Oct: the hangar sets `LoadoutChoice` (saved choice, read by the client world). Next: own model + sockets per chassis (see "Part kits and authoring pipeline" below); rotor spin moves to rotor modules; module damage states.

### Part kits and authoring pipeline (design, 28 Oct — not built)
**Reference (owner):** https://www.fab.com/listings/a090fe12-34f9-4eab-9ca8-5f979a29e01f — "this is the type of modularity I want". What matters from it: the chopper is built from separate modular components that snap together. Kenney Asset Forge works the same way, so it is the tool for this. (Exact contents of the Fab asset not checked; not needed for the design.)

**Tool (changed 28 Oct, owner):** procedural generation in Blender, not Asset Forge (its built-in blocks look too childish; we would have to make our own anyway). **Built:** `Tools/PartForge` — Python + Blender (`bpy` from PyPI or a Blender install) builds every part from numbers and a seed, exports FBX with socket empties, a palette material and a manifest, and renders previews. See its README. Asset Forge stays optional for quick block-outs.

**Two layers (keep them apart):**
1. **Gameplay modules** (built): slot, stats, weapon, `ModuleDefinition.Visual`, sockets on the chassis. Unchanged.
2. **Visual parts** (new): the look of a chassis or module is made from kit parts (body, nose, tail boom, skids, rotor mast, pods). Parts have no stats. First version: parts are put together **offline** in Asset Forge and exported as one model per chassis / module, so the runtime (sockets, `ModuleVisualSystem`, hangar) stays as it is. Decision (owner, 28 Oct): start offline. Later, optional runtime cosmetic parts (a "Cosmetic" slot type with no stats) if players should swap looks in the hangar.

**Conventions (one kit per chassis family, written down before art starts):**
- Grid: one Asset Forge grid step = a fixed size in metres (pick once, e.g. 0.25 m); every part on that grid so parts and modules line up.
- Axes: +Z forward, +Y up, origin at the chassis centre of mass (flight code uses the root).
- **Socket markers:** a small custom marker block per slot type (Nose, Pylon, Turret, Utility, Rotor, Engine, Armour). Its position and +Z are the attach point and the muzzle direction. Index by name (`SOCKET_Pylon_0`, `SOCKET_Pylon_1`) or by left-to-right order.
- Module parts: pivot = attach point, so a module snaps onto any socket of its type.
- Colour: palette swatches (mapped to the style guide `UI/Theme/ChopperTheme.uss` `--palette-*`) are the material ids. Export now bakes real texture sets (unique UVs, normal, occlusion, wear and grime) and paints every skin over them; see "Skins" below.
- Budget: a triangle limit per chassis and per module (set after the first test).

**Unity side (to build after the spike):**
- `Assets/Chopper/Art/Kits/<Kit>/` for exported FBX/glTF.
- `ChopperKitPostprocessor` (editor `AssetPostprocessor`): on import, find socket marker nodes, record their transforms, hide their meshes; apply the kit material.
- Setup step "Build chassis from kit": makes or updates the chassis prefab variant (model + `SocketAuthoring` children at the markers + the ghost/physics setup the current `ChopperGhost` has) and links `ChassisDefinition.Prefab`. Module models: link `ModuleDefinition.Visual`. Same "create only what is missing" rule as the other steps.
- Validate: a socket for every chassis slot, marker names known, one material, triangle budget, module pivots near the origin, scale on the grid.
- The in-game visualiser is the hangar (above): it uses the same prefabs and sockets, so what you see is what flies.

**Asset Forge spike (no longer needed for the main path; kept for reference):** make three test blocks (a body, a pod, a marker), import them into Asset Forge as custom blocks, snap a tiny chopper, export FBX and glTF, import into Unity. Check:
- Does the export keep block / node names? (If not: find markers by a unique marker colour instead, and set slot types in a small mapping asset.)
- Scale, pivot and axes as expected?
- One material + palette texture, or one material per colour?
- Does your Asset Forge edition import custom blocks? (If not: build parts in Blender and use Asset Forge only with its own kits for blocking out.)

**PartForge Kit01 — built 28 Oct (generated and checked in Blender; not yet opened in Unity):**
- 4 chassis (Scout, Gunship, Assault, Lifter; 3.1–4.0k triangles) with sockets for every slot in the game's slot order; 23 modules (guns, pods, racks, bombs, utilities, turret, winch, 3 rotors, 3 engines; 0.2–1k triangles) with catalog ids in the manifest.
- `Assets/Chopper/Art/Kits/Kit01/` (FBX, palette maps, manifest). Previews in `Tools/PartForge/previews/`.
- Setup step 5 `KitAssets`: texture import (point, uncompressed, sRGB per map), one URP Lit kit material (base, metallic/smoothness, emission), remap on every model. Validate: kit material present, every model remapped.
- Done (29 Oct): Setup step 6 `KitChassis` "Build chassis from kit": `Prefabs/Chassis/Chopper_<Chassis>.prefab` = variant of `ChopperGhost` (ghost and physics setup) with the kit model, `SocketAuthoring` on the model's `SOCKET_*` markers, a box collider round the model, the chassis's default loadout; links `ChassisDefinition.Prefab` (kit chassis match chassis assets by name) and kit modules to `ModuleDefinition.Visual` by the manifest's module ids (placeholder art is replaced, other art kept). Rotor spin is data (`ModuleDefinition.VisualSpin`, applied by `ModuleVisualSystem`). No loadout choice → the default chassis's own prefab. Validate: chassis still on the placeholder, module without kit art.
- Next: socket scale; colliders per chassis (compound); muzzle at the barrel tip.

**Art direction — styles (28 Oct):** `Tools/PartForge/partforge/styles.py` + `ART_DIRECTION.md`. Owner direction: gritty dystopia / near future. Style "dystopia" → **Kit02** (now the default): chisel nose, armoured visor with view slits, slab boom, heavy facets, slat cage armour, external pipes, one-sided retrofits, primer/rust/soot wear, matte paint, sodium and red work lights instead of neon strips (~8–9k triangles per chassis). Style "neon" → Kit01 (first look). Both kits are in `Assets/Chopper/Art/Kits`; the Setup kit step imports both. Body types per chassis (owner, 28 Oct): **attack** (Apache-like) for Gunship and Assault (Assault: grille snout + top taper), **heavy** for Lifter (heavy-lifter hull, ~3 m wide; rotor layouts single / tandem / coaxial / quad), **utility** for Scout; **assault** (blocky) kept as an option. Game work this needs: show the rotor module on every `SOCKET_Rotor_n` (extra hubs) at the socket's scale (quad 0.34); bigger colliders for the Lifter. Blender panel (owner request, 28 Oct): `partforge/ui.py`, sidebar tab "PartForge" in `Tools/PartForge/blend/<kit>.blend` (loads on open when scripts are allowed): sliders for every style value and chassis shape, Rebuild / Auto rebuild (<1 s), Export kit to Unity, Render previews, Save style (`Tools/PartForge/styles/<name>.json`, usable with `--style`). Later: faction styles, decals, damage-state models.

**Materials and skins — built 28 Oct (in Blender; not yet in Unity):** export unwraps every part (UV0; the palette cell is UV1), bakes per texture set (one per chassis, one shared by all modules) a normal map, occlusion and surface data (model-space position and normal, swatch id, edge and cavity masks), then paints each skin (`Tools/PartForge/partforge/skins.py`: pattern in 3D model space, so no UV seams; only painted armour takes the skin; edge wear, chips, crevice dirt, rain streaks and exhaust soot on top). 10 skins: Factory, Woodland, Desert, Arctic Digital, Urban Splinter, Jungle Tiger, Night City (neon hex), Outrun (synthwave), Interceptor, Night Stalker. Unity: Setup step 5 makes a URP Lit material per set and skin and a `SkinLibrary` per kit (id, name, unlock level, materials per set), linked in `GameConfig`. Cosmetic only, so no gameplay data. Next: skin id in the loadout (server checks unlocks), client system that swaps materials (Entities Graphics `MaterialMeshInfo`), hangar picker. Owner decision (29 Oct, after the A/B in the editor): **runtime skins** are the game's method; baked skin maps are no longer exported (style key `baked_skins` brings them back). Earlier (28 Oct): add a runtime skin shader and keep the baked skins for A/B. **Built (not compiled):** `Art/Shaders/ChopperSkin.hlsl` as a Shader Graph custom function (Shader Graph gives Entities Graphics support; the graph is made by hand from `Art/Shaders/README.md`); per texture set only skin-free maps (base = first skin, `SkinMask`, `SkinWear`); a skin = one row of a table texture built from `SkinLibrary` looks, so new skins are data only and one material serves all skins; `ChopperSkin` ghost field from the player's request, `SkinApplySystem` sets the per-entity `_SkinIndex`; `SkinPreview` component for the A/B. PartForge's `runtime.py` is the shader's numpy twin (matches the baked skins to about 0.5 %).

**Build order:** PartForge kit (done) → open in Unity, check look and scale (done) → "Build chassis from kit" + module links (done) → Gunship kit replaces the placeholder `ChopperGhost` (done: it is only the fallback now) → tune shapes in `kits.py` → (later) runtime cosmetic parts.

### Handling pass — built 29 Oct (tested in the editor)
Each chassis now flies differently (owner: "the Lifter should be the heaviest"). Values are a table against the tuned
Gunship (`LoadoutAssets.Handlings`, applied to the chassis assets):

| Chassis | Top speed | Turn | Climb | Boost | Response (stick → rotor/turn) |
|---|---|---|---|---|---|
| Scout | ×1.2 (640 km/h at full tilt) | ×1.2 | ×1.0 | 28 m/s², 3 s | ×1.3 (snappy) |
| Gunship | 539 km/h | 69 °/s | 11.9 m/s² | 24 m/s², 3.5 s | ×1 |
| Assault | ×0.85 | ×0.8 | ×0.95 | 22 m/s², 4 s | ×0.8 |
| Lifter | ×0.8 | ×0.7 (slowest) | ×1.25 (strongest) | 20 m/s², 4.5 s | ×0.65 (heaviest) |

- Found: hover lift always cancels gravity and the tilt push grows with it, so a higher GravityScale made a chassis
  *faster*. The tilt thrust is now divided by the gravity change; top speed and push come only from the table.
- Modules: new stats `SpeedMultiplier` (thins the forward drag; top speed scales exactly) and `BoostPowerMultiplier`.
  Agile and Heavy-Lift rotors −5 % top speed (agility / lift vs speed), Turbine +8 % speed, Boost Engine +15 % boost
  power, Heavy Armour −5 % speed. Full weight also costs 8 % top speed.
- `FlightEstimate`: the builder and the hangar use the same maths, so the hangar bars show real units (HULL, SPEED
  km/h, TURN °/s, CLIMB, BOOST, REFILL s) and the chassis differences, not only module multipliers.

### Parts, upgrade chains and chassis variants (owner TODO, 29 Oct — design not started)
**More tweaks from parts.** The player shapes the chopper with parts that trade one thing for another:
- More parts per slot, each with a clear trade (speed vs turn vs lift vs hull vs boost vs weight), plus parts that add
  a behaviour (e.g. a rotor that keeps lift when damaged, an engine with a second boost charge, armour that resists
  one damage type).
- **Progression chains:** each part line is a short tree, not a flat list. Example, rotors: Standard → Agile →
  Racing (fastest turn) or Standard → Heavy-Lift → Tandem-sync (most lift). A tier unlocks by player level plus
  use of the tier before it (part mastery: XP earned while flying with it). Ties into section 6 (chassis mastery,
  currency for side-grades).
- **Trim (optional):** a small slider per part line in the hangar (e.g. rotor pitch: ±10 % speed against turn), no
  cost, so two players with the same parts can still differ.
- Data: a `PartLine` definition (ordered tiers, branch parents, unlock rules) over the existing `ModuleDefinition`s;
  the server validates ownership and trims like the loadout (`LoadoutRules`). Hangar: the module list becomes the
  chain view (owned / next / locked).

**Chassis variants.** Each chassis class gets several variants with a different model base, a slightly different
handling and their own ability, in the same role:
- Example, Lifter class: a tandem-rotor heavy lifter (Chinook-like: most lift, slow) and a single-rotor
  utility/naval lifter (Sea King-like: faster, better winch reach, can land on water). Real aircraft are references
  only; in-game names and shapes are our own.
- Same for the others: e.g. Scout (light observation vs stealth scout), Gunship (tandem-seat attack vs armed
  utility), Assault (armoured gunship vs flying fortress with two turrets).
- Data: `ChassisDefinition` gets a `ChassisClass` (Scout / Gunship / Assault / Lifter); a variant = its own chassis
  asset (id, model prefab, sockets, handling row, slot layout within the class pattern, signature ability).
  Matchmaking, team limits and balance work by class. Hangar: class tabs, then a variant picker.
- Art: PartForge gets a body type per variant (own hull, nose, boom, rotor layout) and Setup step 6 builds one
  ghost prefab per variant, as now per chassis.
- **First variant wanted (owner, 3 Nov): a quad Lifter.** PartForge already builds it: `heavy` body with
  `rotor_layout: "quad"` (four ducted fans on arms, a ring with a glowing lip; `parts.py` `_heavy_rotors`). The shipped
  Lifter uses `tandem`. Rule: a different body = a chassis variant; a different part on the same body (e.g. a ducted
  rotor with a rim) = a module (`parts.py` part + `ModuleDefinition`, `allowedChassis` if it fits only some chassis).
  Order:
  1. **Socket scale first (blocker; done 9 Nov, see handoff):** the quad hubs have socket scale 0.34 in the kit manifest, but the game uses 1.0
     (handoff: "next: socket scale"). Read `scale` into `SocketAuthoring` (Setup step 6) and apply it in
     `ModuleVisualSystem` and `HangarStage`. Without it, full-size blades show through the ducts. It also fixes the
     extra hubs of the tandem and coaxial layouts.
  2. `ChassisClass` on `ChassisDefinition`.
  3. A second Lifter spec in `kits.py` (`rotor_layout: "quad"`, own name and seed); PartForge, then Setup steps 5-6.
  4. Its own handling row and stats (e.g. faster and better turn, less lift than the tandem Lifter).
  5. Hangar: chassis cards grouped by class, then a variant picker.

### Rockets and a rich weapon roster (owner TODO, 29 Oct — step 1 built 14 Nov, not compiled)
- **Rocket lead reticle always on** while a rocket pylon is selected (now it shows only in some cases).
- **Rocket systems** as pylon modules with clear trades: slow heavy rockets (big splash), fast light rockets (weak,
  long range), aim-guided rockets (follow the reticle while the button is held), smart rockets (proximity fuse, small
  course correction), salvo pods (many small rockets). Data: more `RocketWeaponDefinition` fields (speed, damage,
  splash, salvo, guidance mode, fuse) on the existing pylon path.
- **Plenty of weapons, guns and abilities**, so customisation is intricate and rich: more guns (rate vs damage vs
  range vs heat), more pylon weapons (section 3b list), more utility abilities (chaff, decoys, drones, EMP, shield,
  repair). Each one a definition asset; chassis-only lines and upgrade chains from "Parts, upgrade chains and chassis
  variants".

**Step 1 as built (14 Nov, written without the editor):** no new behaviour system. The rocket behaviour got data:
gravity, drag, a proximity fuse (with a target class) and salvos. So a bomb is a rocket with gravity and almost no push,
an air mine is a rocket with drag and a fuse, flak is a rocket with a fuse. Rockets stay non-ghosts: the path still
follows from the launch alone, and server, client visuals and lead reticle share `RocketFlight`. Guns got damage falloff.

| Id | Module | Slot | Trade | Account level |
|---|---|---|---|---|
| 104 | GAU-19 Heavy MG | Nose | 450 rpm x 14, 650 m, slow to overheat | 2 |
| 105 | Rotary Cannon | Nose | 1500 rpm x 4.5, 450 m, half damage at range, overheats in 3.5 s | 7 |
| 106 | 30mm Chain Gun | Nose | 150 rpm x 42, 750 m | 12 |
| 107 | Railgun | Nose | 30 rpm x 90, 1200 m, 3 shots to overheat | 30 |
| 108 | M134 Minigun Mk II | Nose | chain tier of 101: longer burst (chassis mastery 4) | 0 |
| 118 | Light Rockets | Pylon | 220 m/s, weak, 24 rounds | 2 |
| 119 | Heavy Rockets | Pylon | 95 m/s, small drop, 14 m blast, 4 rounds | 6 |
| 120 | Salvo Pod | Pylon | 6 rockets per pull in a 3 degree fan, 3 salvos | 9 |
| 122 | Flak Rockets | Pylon | 6 m proximity fuse on aircraft, 8 rounds | 11 |
| 124 | Rocket Pod Mk II | Pylon | chain tier of 111: 19 rounds, faster (chassis mastery 4) | 0 |
| 113 | Bombs (had no weapon) | Pylon | gravity 25, 18 m blast, 4 rounds | 10 |
| 114 | Air Mines (had no weapon) | Pylon | stops and waits 25 s, 10 m fuse, 5 rounds | 12 |

**Zoom (14 Nov, written without the editor):** an optics module (Utility slot, own weight) gives zoom levels; the
nose gun limits them (`MaxZoom`: Minigun 2x ... Railgun 10x), so a strong scope pays off only on a long-range gun. One
key cycles the steps. Local only: camera FOV and turn speed. Modules: 136 Targeting Optics (2x, 4x), 137 Long-Range
Scope (3x, 6x, 10x). Open decision: an own Optics slot (needs a ninth loadout slot; `LoadoutCode` holds 8).

**Special views (14 Nov, written without the editor):** an optics module can also have a view on its own key: Night
Sight (amplified light), Thermal Imager (hot things glow: engines, boost, missiles; sees through fog), Kinetic Tracker
(only what moves glows; a hover is not seen), Deep Scan (targets through walls at 250 m, dark picture). Local picture
only: a post volume plus glow quads, looks as data on `CameraSettings`. Ideas not built: signal scope (shows who locks
you and the lock line), wire view (edge lines of terrain for low flight in fog; needs a full-screen shader), decoy
view (shows which flare or decoy is false), damage view (enemy hull state as colour).

**Not in step 1:** aim-guided rockets and smart rockets with course correction (the path is then not known at launch, so
they need a ghost like the missiles: build them on `GuidedMissile` with a new seeker type), the 3b candidates (EMP,
chain lightning, hack darts), more utility abilities, and per-weapon visuals and sounds (all rocket types share one
effect set; next: an effect set id on the weapon definition, looked up in `CombatEffectsSettings`).

### Customisation UI (hangar scene)
- **Look:** green cyberpunk HUD (dark background, neon green lines, scanlines, glitch on change). Reuse MK Glow (`Assets/_MK`) and Shapes (`Assets/ThirdParty/Shapes`) for neon lines and UI frames.
- **Chopper view:** 3D wireframe render of the chassis. URP full-screen/renderer feature or a wireframe Shader Graph (barycentric edges) in green. Installed modules render solid-glow; empty sockets pulse.
- **Socket data:** each chassis prefab has named socket transforms (`Nose`, `PylonL`, `PylonR`, `Turret`, `Utility`, `Rotor`, `Engine`, `Armour`). Each socket also has a **focus pose** (camera position, FOV, chopper rotation).
- **Focus behaviour:** select a slot → Cinemachine 3 blends camera to that socket's virtual camera (zoom in), chopper turntable rotates to the socket's rotation (eased, ~0.4 s). Back → return to overview orbit. Idle → slow auto-rotate.
- **Slot in/out:** module mesh slides/snaps into socket with a short "lock" animation + SFX; old module slides out. Wireframe "scan" sweep over the changed part.
- **Side panel:** module list (owned/locked), stat bars with before/after delta (speed, agility, HP, weight budget bar). Locked items show unlock level.
- **Input:** mouse, keyboard and gamepad (Input System UI navigation; reuse `UI/NavigationManager.cs`, `NavButtonHandler.cs`).
- **Code:** `HangarController` (state: Overview / SlotFocus / ChassisSelect), `SocketFocusPose` component, `LoadoutPreview` (spawns module meshes on sockets). Data comes from the same SOs as gameplay. Loadout save → Cloud Save.
- Also show this screen while matchmaking searches (Section 4).
- **Built 29 Oct (tested in the editor):** hangar scene from Setup step 7. Differences from the design above: no Cinemachine or MK Glow/Shapes (a small camera blend in `HangarStage`, URP bloom, baked feature-line meshes); the focus pose is automatic from the socket position (per-socket poses optional); a "show paint" view for skins; launch starts a local session (`LocalSession`) until Phase 3 matchmaking. Loadout saved in PlayerPrefs (Cloud Save later). Not yet: slide-in animations, scan sweep, matchmaking overlay, way back from the match.
- [x] **New layout (owner TODO, 31 Oct; built 3 Nov, not yet compiled):** replace the two side panels and the chassis tabs. References: `Docs/References/hangar-callouts.png` (overview) and `Docs/References/hangar-slot-grid.png` (slot open).
  - No tabs at the top: the top bar is kept for the main game navigation (later).
  - Overview (callouts reference): the chopper in the middle; a line from each socket to a small slot card (module icon, name, "+" when empty), drawn in screen space from the socket position each frame.
  - Slots: a grid of slot tiles along the bottom of the screen (the same slots as the callouts; either opens the slot).
  - Chassis: a small grid of chassis cards (not tabs).
  - Stats: float next to the chopper (big numbers + bars with before/after delta, as in the slot-grid reference), not in a side panel.
  - Slot open (slot-grid reference): title "SELECT <SLOT>", a grid of that slot's modules (icon, name, weight cost, lock icon, tick on the fitted one, an "empty" tile), and a detail block for the hovered module (name, description, EQUIPPED). Hover = stat preview, click = fit, as now. Back / Escape closes it. The camera focus on the socket stays.
  - **Remember the build per chassis** across sessions (now only the last chassis's build is saved; the others reset on restart).
  - **Saved builds (presets):** several named builds per chassis; pick, save, rename, delete. Saved locally first (`LoadoutChoiceStore`), Cloud Save later (Phase 5).
  - **3D view:** the rendered (painted) chopper always shows; the green wireframe becomes a subtle overlay on it (no paint / wireframe toggle). Less bloom.
  - `HangarModel` keeps the logic (slots, options, stats, focus) and gains builds; the layout is `Hangar.uxml` / `Hangar.uss` / `HangarView`; the render change is `HangarStage` and the hangar scene's volume.
  - **Built 3 Nov (not yet compiled):** all points above. Callout cards in two columns beside the chopper (socket left of the centre = card on the left), kept in socket order without overlap, gliding when the chopper turns; lines drawn by `UI/Hangar/CalloutLines.cs`; socket screen points from `HangarStage.TryGetSlotViewportPoint`. Builds per chassis and presets in `LoadoutChoiceStore` (PlayerPrefs keys `Chopper.Hangar.Build.<chassis>` and `Chopper.Hangar.Presets.<chassis>`; `IHangarPrefs` for tests). Overlay material `HangarOverlay` (old `HangarLine`, dimmed under the bloom threshold); `HangarFill` deleted; bloom 1.4 → 0.8. Tests: `HangarModelTests` (builds, presets, preset text, detail).
  - 3 Nov (owner request, not yet compiled): the idle spin eases to a stop while the mouse is over the chopper or near it (`HangarSettings.spinHoldMargin`, `spinEaseSeconds`), so the callout cards hold still. Slot focus picks the view by the socket's side: left or right of the centre line (Scout pylons) = that side, a little from the front; front or back on the centre line = front or back; the middle = front left. Before, the rotor disc made the chopper "wide", so pylons counted as "middle" and showed from the front left.
  - **Polish (3 Nov, compiled, checked in play):** drag / right stick turns the chopper (fling, spin pause, ±60° in a slot); scan-line build for a new chassis and fitted modules (`HangarSettings.Scan` material); fitted modules slide in; rotors stop while their slot is open or a new one builds; hangar sound cues (fit, remove, focus, scan) in `SoundLibrary`.
  - **Focus views (3 Nov, checked in play):** automatic per slot, no hand-tuned poses: frame the module's bounds in the gap between the panels, distance from its size, side / 3/4 / whole-chopper (armour) views, rotor = the overview angle zoomed to fit (no turn), camera under the rotor disc for modules below it, and a clear-view test (body and module mesh colliders from readable copies in the `WireframeLibrary`) that picks the first unblocked view. `SocketAuthoring` poses (`useSocketPoses`) stay as a manual override. Lifter: the engine module mounts at the back of both side pods (two Engine sockets, the second repeats the module).
  - Not yet: module icons on tiles and cards (the tile shows a text mark: +, X, EQUIPPED, LOCKED); idea: Setup step 7 renders each module's wireframe to a small texture (`ModuleDefinition` icon field).

## 5b. Pilots (owner TODO, 7 Nov 2026 — steps 1 to 5 built 7 Nov, not compiled)

The player picks a pilot as well as a chopper. Any pilot flies any chassis. A pilot gives one passive bonus (with a small cost) and one active ability.

- **Names:** call signs that say what the pilot does. No personal names (no "Greg", no "John").
- **Select screen:** fighting-game style (owner).
  - A grid of portrait tiles. The picked pilot shows large on one side.
  - The call sign slams in with a glitch flash, then the passive and ability cards and a few stat bars.
  - "LOCK IN" ends the pick.
  - Placement: a PILOT step before the hangar's chassis cards (or a tab beside them). Same UI Toolkit style as the hangar (Karnivore, neon on dark, scan-line build-in, hangar sound cues).
  - Online: the pilot id goes in the matchmaking request and the go-in-game request, next to the loadout. The server checks it.
- **Data (systemic, plan 1c):**
  - Each pilot is a `PilotDefinition` asset: id, call sign, portrait, one-line role, `PilotModifiers` and one ability definition.
  - The pilots are listed in the `LoadoutCatalog` (the server already reads it), not in a separate catalog.
  - `LoadoutBuilder` applies the modifiers, so there is one code path for the baker and for runtime (like modules). Example: repair time = chassis `RepairTuning.Seconds` × the pilot's repair multiplier. `RepairConfig` is already per chopper.
- **Shared building block:** a server-side `StatusEffect` buffer on each chopper, for damage over time, a shield, stealth, overclock and jam.
  - One server system ticks the buffer.
  - Damage over time goes in as normal `DamageEvent`s with the source. So kill credit, hit markers, hit sparks and the repair interrupt all work with no extra code.
  - Replicate only what the HUD and effects need (kind, time left).
- **Abilities:** one key: F, and D-pad up on a gamepad. Each ability has a cooldown, shown on the HUD beside flares. The server runs it; the client predicts only its look.

Starting roster (passive / active ability; numbers are first guesses):

| Call sign | Role | Passive (cost) | Active ability |
|---|---|---|---|
| APOTHECARY | Field medic | Repair 40% faster; the lock after a hit is 1.5 s (less boost energy) | **Nanite Cloud**: heal 30% over 5 s, and a hit does not stop it |
| VIPER | Poison rounds | Gun hits corrode: +30% of the hit as damage over 3 s (gun damage −5%) | **Venom Belt**: 8 s of double corrosion |
| PYRE | Incendiary | Rocket and missile hits burn: +25% over 4 s (fewer rockets per pod) | **Napalm Salvo**: the next salvo leaves fire on the ground for 6 s |
| WRAITH | Stealth | Lower heat signature: enemy locks take 40% longer (hull −10%) | **Ghost**: 4 s where seekers cannot lock you, and missiles in flight lose you |
| BULWARK | Tank | 15% less damage taken (slower turns) | **Aegis**: a 4 s shield that takes the next 50 damage |
| HOTWIRE | Engines | Boost recharges 35% faster (more crash damage) | **Overclock**: 4 s of endless boost |
| OVERWATCH | Sensors | Locks build 30% faster (gun damage −10%) | **Ping**: shows every enemy through walls for 5 s |
| HEX | Electronic war | Your hits glitch the victim's HUD (HUD look) (gun damage −5%) | **Blackout**: a 150 m EMP; enemy locks drop and cannot start for 3 s |
| SCRAPPER | Salvage | A kill gives back 25% hull (repair is 20% slower) | **Strip Down**: drop flares and armour for a short burst of speed |
| RAMJET | Brawler | Ram damage x2 to others, half to you (heavier: slower climb) | **Battering Ram**: 2 s armoured dash; impacts do not hurt you |

Build order:
1. `PilotDefinition`, the catalog and modifiers in `LoadoutBuilder` (repair, boost, lock and damage multipliers). The pilot id goes on the loadout. **Built 7 Nov.**
2. The select screen. **Built 7 Nov.**
3. The `StatusEffect` buffer and damage over time (Viper, Pyre). **Built 7 Nov** as `DamageOverTime` (shield, stealth and overclock join it in step 4).
4. Active abilities (key, cooldown, HUD). **Built 7 Nov** (see below).
5. Portraits and voice lines. **Built 7 Nov, placeholders** (see below).

Built (7 Nov, written without the editor, not compiled):
- **Data:**
  - `Simulation/Loadout/PilotDefinition.cs`: `PilotDefinition` and `PilotModifiers`, with `Effects()` for the card lines.
  - The 10 pilots are in `Data/Loadout/Pilots` (Setup step 1, `Editor/Setup/PilotAssets.cs`) and are linked in the `LoadoutCatalog`.
- **Loadout:**
  - `LoadoutCode.PilotId` travels in the ghost loadout, the go-in-game request and the saved choice (`LoadoutChoiceStore.Pilot`).
  - `LoadoutBuilder.ApplyPilot` scales hull, turn, lift, boost recharge, repair, gun damage, lock time and pylon rounds.
  - It also writes `PilotTraits` and the `Targetable` heat and lock resistance.
  - The server sends a corrected loadout back when the pilot id is unknown.
- **Combat** (server):
  - `ApplyDamageSystem`:
    - scales damage taken (all hits, and crashes again);
    - gun hits corrode and blasts burn (`DamageOverTime`; the same source and kind merges);
    - a kill heals the killer (SCRAPPER);
    - a hit from HEX jams the victim's HUD (`DamageTakenRpc.Jam`);
    - damage-over-time pulses give no hit marker, only the kill.
  - `DamageOverTimeSystem` deals the damage over time in 0.5 s pulses with the source. So kill credit counts, and corrosion or burn also stops a repair.
  - `EnvironmentDamageSystem`: RAMJET rams. `TargetLockSystem`: the target's lock-time scale (WRAITH).
- **Client:**
  - `StatusLook` (ghost) shows acid-green corrosion sparks and flames on the hull.
  - Damage-over-time ticks give no sound, shake or ring.
  - HEX hits call `HudLook.Disrupt`.
- **Select screen:**
  - `PilotSelectModel` (Presentation/Hangar) and `PilotSelectView` (UI/Hangar), with a PILOT card in the hangar overview.
  - A full-screen select screen: a monogram portrait, the call sign slams in with a flash, the passive, green and red effect chips, the ability card (name, text, cooldown), the roster grid (hover or focus shows, click or LOCK IN picks), and locked pilots by level.
  - Tests: `PilotTests`.
- **Abilities (step 4, built 7 Nov):**
  - Data: `PilotAbilitySettings` on each pilot (kind, cooldown, duration, strength, radius). Setup step 1 gives older pilot assets their ability once.
  - On the chopper: `AbilityConfig`, and `AbilityState` (ghost; unquantized timers, `Uses` counter).
  - Key F or D-pad up (`ChopperInput.Ability`, read from the devices).
  - `PilotAbilitySystem` is predicted like flares.
  - Where each ability acts:
    - Ghost: the flare decoy window, with no flares.
    - Strip Down: flares and the decoy window, plus endless boost.
    - Overclock, Strip Down and Battering Ram: the boost tank does not drain (`ChopperFlightSystem`).
    - Aegis: the shield takes damage first, but not bounds damage.
    - Battering Ram: no crash or ram damage.
    - Venom Belt and Napalm Salvo: damage over time x2.
    - Nanite Cloud: the server heals.
    - Blackout: other choppers in reach lose their locks and cannot lock for 3 s (`TargetLockSystem`).
    - Ping: every enemy on the HUD markers at any range, with health.
  - Simplified from the table:
    - Napalm Salvo is "6 s of double burn"; it leaves no ground fire.
    - Strip Down drops no armour.
  - HUD: an ability line under flares ("[F] AEGIS", "AEGIS 2.4", "AEGIS 12"), and a SYSTEMS JAMMED warning with a HUD glitch.
  - Looks that everyone sees: a blue shield shell, green nanites, a glow at the guns, pink tail sparks for endless boost, and a cyan Blackout ring.
  - Own sounds: on use, when ready again, and when jammed.
  - Tests: `AbilityTests`.
- **Portraits and voices (step 5, built 7 Nov, placeholders):**
  - `UI/Hangar/PilotPortrait.cs` draws a neon helmet per pilot (helmet, visor and extras chosen from the pilot id) on the big card and the tiles. A `portrait` texture on the pilot asset replaces it.
  - Voice lines `Assets/Sound/Voice/Pilots/<CALLSIGN>_Select.ogg` (announcer) and `_Ability.ogg` (radio call) are made by `Tools/Voice/make_pilot_voices.sh` (espeak-ng with radio and announcer filters). Setup step 1 links them.
  - Where they play: the select screen says the call sign on each new pilot shown, and plays the radio call on LOCK IN. In a match, your pilot's radio call plays when the ability starts (`IAudioService.PlayVoice`: one voice at a time, `SoundLibrary.VoiceGroup`).
  - Swap in real art and voices later on the pilot assets.
- **Names:** call signs show in the kill feed and the leader line ("VIPER 3"; `PilotNamesSystem`), and your own call sign shows under your score. The pilot id is in the matchmaking ticket (`pilot`).
- **Not yet:**
  - a full scoreboard: **built 7 Nov, not compiled** (hold Tab / gamepad View; also on the results; see the handoff 4e).

## 6. Account progression

- **Player level (XP)** from match play: kill, assist, objective (nuke carry/arm/defuse), win, match complete.
- **Chassis mastery level** per chassis → unlocks that chassis's modules and cosmetics.
- **Currency** (earned only, no real money at first) → buy cosmetics / module variants.
- **Stats:** existing `PlayerData` fields (kills, deaths, assists, wins, losses, matches) move to Cloud Save.
- **Server-authoritative grants:** dedicated server posts match results to Cloud Code (service account); Cloud Code writes XP/currency/stats. Client can only read.
- **Leaderboards:** per season, per mode. Skill rating (Glicko-2 or TrueSkill-style) stored in Cloud Save, used by Matchmaker.
- **Steam:** achievements + stats via Steamworks (mirrors key milestones). Steam avatar/name for profiles (`UI/PlayerAvatarImage.cs`, `ProfileLoader.cs`).
- **Player names in the kill feed and scoreboard (owner, 7 Nov):** with Steam and profiles, show each player's own name.
  - Format: `NAME [VIPER]`, so the call sign stays visible.
  - The server gets the name with the profile (not from the client's word alone), keeps it on the connection, and sends it to every client next to the network id (like `ScoreRpc`).
  - `MatchHudModel.PilotName` is the one place that builds names today ("YOU", "VIPER 3", "PILOT 3"); add a name table there like the call-sign table (`SetCallSign`).
  - Clean the names: length cap and no control characters (`LoadoutChoiceStore.CleanName` does this for preset names).
- **Remote Config** for XP rates, unlock costs, weapon tuning without new builds.

### 6a. Profile data (built 11 Nov, local; server-written later)

What exists now (all in `Assets/Chopper/Presentation/Profile`, tests `ProfileTests`):
- `PlayerProfile`: one serializable record (JsonUtility; `version` field for format steps). XP total; matches, wins, draws;
  lifetime kills, deaths, shots, hits, damage dealt and taken, best streak, longest kill, first bloods, crashes, bounds
  deaths, rams, missile hits, missiles dodged, flares, repairs, hull mended, abilities; award counts by title; unlocked
  achievements with time; the last 10 matches (time, result, place of N, K/D, score, XP, pilot, awards).
- `ProfileRules.Record` (pure) adds one match; `Achievements` (15 lifetime goals, ids are save keys) unlock from it.
- `IProfileStore`: `PrefsProfileStore` now (PlayerPrefs key `Chopper.Profile`). `ProfileService` loads, records and saves.
- `IPlayerIdentity`: name, avatar texture, source. `LocalIdentity` now ("OPERATOR", no avatar).
- Flow now: the server counts the match stats (`MatchStatsSystem`) and sends them to every client; the client's results
  model works out awards and XP and records the match in the local profile. **A player could edit their local save:
  fine for now, not for ranked play.**
- Screens: the results screen, and the home screen's profile page (profile card > PILOT PROFILE).

Target (server managed; the screens do not change, only the store and who writes):
1. **Who writes:** the dedicated server, at match end, posts each player's stats, awards and result to a **Cloud Code**
   module (service account). Awards and XP move to the server side (the pure `MatchAwards` / `MatchXp` / `ProfileRules`
   code can run in the server build or be ported to the Cloud Code module), so clients only display results.
2. **Where it lives:** **Cloud Save**, player data, in a protected access class (server writes, the client reads):
   - `profile`: the `PlayerProfile` record above (totals, award counts, achievements).
   - `recent_matches`: the last 10 (or 20) summaries, kept small.
   - Later: `mastery` per chassis, `currency`, `unlocks` (they gate loadouts: the server checks them at spawn).
   - Full match logs stay out of Cloud Save (they are the Edgegap match logs for analysis).
3. **Leaderboards** (UGS Leaderboards): season kills, wins, XP; a skill rating later for the Matchmaker.
4. **Steam:**
   - `SteamIdentity : IPlayerIdentity`: persona name, and the large friend avatar
     (`SteamFriends.GetLargeFriendAvatar` > `SteamUtils.GetImageRGBA` > a `Texture2D`, flipped). The avatar can arrive
     after the name: raise `Changed`. Screens already fall back to the pilot portrait while it is null.
   - Sign-in: Steam session ticket > Unity Authentication (Steam provider), so Cloud Save keys on the Steam account.
   - Achievements: mirror the `Achievements` ids as Steam achievements; set them when the profile unlocks one.
   - Other players' names and avatars (scoreboard, results cards): the server sends each player's display name with the
     network id (see the names item above); avatars are fetched on the client from the Steam id.
5. **Moving over:** read the local `Chopper.Profile` once at first online sign-in and offer it as the start (or drop
   it: local stats are not trusted). Then `CloudProfileStore` replaces `PrefsProfileStore` in `PresentationContext`.

### 6a-1. Three progression tracks (design agreed 13 Nov — step 1 built 13 Nov, written without the editor)

**One XP source, three tracks.** A match gives one XP number (`MatchXp`, as now). The same XP goes to:
- **Account** (all of it).
- **Chassis class mastery**: the share of flight time on each `ChassisClass` in the match.
- **Pilot mastery**: the share of flight time with each pilot in the match.

The server counts the seconds flown per chassis class and per pilot (next to `MatchStatsSystem`).

**What each track unlocks** (each track has its own job, so they do not compete):
| Track | Unlocks | Power? |
|---|---|---|
| Account level (cap about 50) | Breadth: chassis, pilots, weapon families (rocket types, guns; lasers and the railgun late) | New options |
| Chassis mastery (per class, cap about 20) | Depth: part chain tiers (`PartLine`: rotor, engine, armour) for that class, variants, chassis skins | Side-grades |
| Pilot mastery (per pilot, cap about 15) | Identity: portrait styles, titles for the name plate, voice sets, pilot skins | None |

- Rule: an unlock is a trade, not a plain upgrade. The weight budget keeps a new player competitive.
- Part chain tier rule: the parent tier is unlocked AND chassis mastery is at level N. This replaces "part mastery"
  from the parts section (one less track).

**Data (one mechanism for all items):**
- `ProgressionSettings` asset on `GameConfig`: XP rates (the `MatchXp` constants move here), one level curve per track,
  the caps, the XP factor for bot kills.
- As built (simpler than first proposed): no `UnlockRule` struct and no `PartLine` asset. An item keeps its
  `unlockLevel` (account) and a module adds `masteryLevel` (mastery of the chassis class it is fitted on) and
  `parent` (the tier before it). Both levels must be reached. Pilots and skins get a mastery field when they need one.
- Pure code: `LevelCurve.Level(xp)`, `MasterySplit` (XP by flight time), `LoadoutRules.Validate` (`MasteryLocked`).
- `IPlayerUnlocks` grows: `Level`, `ChassisLevel(class)`, `PilotLevel(id)`, `Owns(id)` (for later purchases).
- `LoadoutRules.Validate` also checks the pilot and the skin: this is the server check for skin unlocks.

**Storage:** `PlayerProfile` version 2 adds `chassisXp` (class, XP) and `pilotXp` (pilot id, XP).
- Only XP is stored. Levels and unlocks are worked out from XP and the settings: no unlock list to migrate, and the
  curve can change later.

**Server authority (in steps):**
1. Local (now): the client records, as today. The hangar shows the locks. Not safe for ranked play.
2. The server holds a `PlayerProgress` component on the player entity (account level, chassis levels, pilot levels).
   `ChopperRespawnSystem` validates the loadout against it. Bots (`BotIds.IsBot`) pass every check and get no grant.
3. Cloud: at connect the server reads the player's protected Cloud Save data through Cloud Code; at match end it posts
   the results and Cloud Code runs the same pure grant code. The client only reads.

**Limits against farming:** XP only when the match completes; bot kills give a factor (0.5 proposed); no XP in local
or private sessions.

**Screens:** results (three bars: account, chassis, pilot), home profile (three tracks), hangar chassis card (mastery
bar; the module list becomes the chain view), pilot select (pilot level and next reward).

**Build order:** 1) pure rules, settings asset, profile v2, tests. 2) screens. 3) server component and spawn check.
4) Cloud Code and Cloud Save.

**Decisions (owner, 13 Nov):** mastery per chassis class; pilot rewards cosmetic only; weapons on the account track;
bot kill XP factor 0.5 (not built: needs a bot kill count in the match stats, step 3); currency later.

**Progress:** steps 1 to 4 built 13 and 14 Nov (not compiled, not run). Flight time per chassis is not counted: a
connection has one loadout for a match.

**Step 4 as built:** the game server (not Cloud Code) works out awards, XP and the new record with the game's own
rules, so there is one copy of the rules; Cloud Code only stores the record (protected Cloud Save) and refuses a write
from a player. The server reads the record at join (the unlock check then uses real numbers) and writes it after the
match. The client reads its record after sign-in and keeps it as the local save. See `CloudCode/README.md`. Lock switch: `locksOn` on the settings asset (off). Limits: see the handoff, section 4a.

## 6b. Asset Store candidates: weather and effects (owner, 11 Nov — not imported)

The owner owns these. ECS does not matter for them: weather and effects are client presentation only (GameObjects in
the match scene, never in a subscene, stripped from the server build), driven by the replicated map conditions
(`Simulation/Visuals/MapConditions.cs`). The real test is **Unity 6 + URP with Render Graph** support. Plan: one
adapter per asset behind `EnvironmentSettings`, so assets can be swapped.

| Asset | Use | Notes (not checked against the current store pages) |
|---|---|---|
| [UniStorm](https://assetstore.unity.com/packages/tools/particles-effects/unistorm-volumetric-clouds-sky-modular-weather-and-cloud-shadows-2714) | Weather, sky, clouds, time of day | Has a URP version, kept up to date. It drives sun, fog, sky and ambient itself: it would fight `EnvironmentSettings`, the height fog and the city look. Either let it own the sky or use only its precipitation and lightning. First choice of the two weather assets. |
| [Weather Maker](https://assetstore.unity.com/packages/tools/particles-effects/weather-maker-volumetric-clouds-and-weather-system-for-unity-60955) | Weather, volumetric clouds | Built for the built-in pipeline first; URP support has been partial; not sure it is still maintained. Check for Unity 6 URP first. |
| [L.V.E 2023](https://assetstore.unity.com/packages/tools/terrain/l-v-e-2023-lava-volcano-environment-2023-253816) | Lava, volcano (City04) | Lava flows, glow, eruptions, smoke. Check that it ships a URP package. |
| [Fire & Smoke Dynamic Nature](https://assetstore.unity.com/packages/vfx/particles/fire-explosions/fire-smoke-dynamic-nature-217775) | Crash fires, wrecks, building smoke, PYRE burn | Particles: low risk. Check whether it uses VFX Graph or Shuriken (they plug into `EffectPool` differently). |
| [Procedural Lightning](https://assetstore.unity.com/packages/tools/particles-effects/procedural-lightning-high-performance-and-shocking-lightning-34217) | Storm lightning, HEX Blackout, EMP, chain lightning weapon | Script-driven lines, works in URP, cheap: low risk. |

Order when picked up: Procedural Lightning and Fire & Smoke first (low risk), then UniStorm on a copy of a map scene.

## 7. Game modes

Shared: server `MatchStateMachine` (port `GameLogic/NetworkMatchStateMachine.cs` + states `InitialisingGame` → `PreGame` → `StartGame` → `InProgressGame` → `PostGame`). `GameMode` SO extended with `ModeType`, score limit, time limit, respawn rules, team count.

- **Free For All** — port as-is (score from `Networking/ScoreManager.cs`).
- **Team Deathmatch** — 2 teams (`Enums/Team.cs`), team spawns, friendly fire off, first to N team kills or most at time-out. Revive `TeamDataBuilder` and lobby team UI.
  - **Build steps (18 Nov, Claude; started without asking, owner said "just roll"):** one mode value from the server to every system, no second code path.
    1. **Simulation core.** `MatchMode` (FreeForAll, TeamDeathmatch) on `MatchState`, picked once at server start by `MatchModeSource` (`-mode tdm` arg, else env `MATCH_MODE` from the allocator, else FFA). `Team` ghost component (0 none, 1 A, 2 B) on the player entity and on the chopper ghost (re-bake). `MatchScoreSystem`: new players join the smaller team; team scores on `MatchState` (`TeamScores`, one per team; `MatchRules.TeamCount` 2 to 8, owner 18 Nov: "flexible so we can add more than 2 teams"), `MatchRules.TeamScoreLimit`, winner team at limit or time-out (tie = draw). `ApplyDamageSystem`: friendly fire off (same non-zero team, not self). Pure rules in `TeamRules` with EditMode tests.
    2. **Targeting and AI.** `TargetLockSystem` and bot target choice skip team mates; spawn choice keeps distance from enemies only; `RepairDrone.PickTarget` heals an aimed team mate in range.
    3. **Presentation.** RPCs carry team (`ScoreRpc.Team`, `MatchStateRpc` mode, team scores, winner team). `MatchHudModel` team scores and the scoreboard by team; world markers in team colours (ally Dream Cyan, enemy Lightning Yellow); results "TEAM A WINS".
    4. **Services.** `Matchmaker/Tdm.mmq` (2 teams of 1-4), the allocator sets `MATCH_MODE` from the queue name, `GameModeCatalog` tdm Available with queue `tdm`; deploy queue and module (editor Deployment).
- **Capture the Nuke** — 2 teams, each with a base.
  - States: `AtSpawn → Carried(team) → Dropped(30 s, then reset) → Arming(team, progress) → Armed(team) → Carried to enemy base → Detonated (round win)`.
  - **Carry:** chopper hooks nuke by winch (slung-load physics). Carrier is slower and cannot use pylons. Lifter carries faster.
  - **Arm:** hold the nuke in your base arm zone for 20 s. Progress pauses if enemies are in the zone. Progress decays if empty.
  - **Attack:** armed nuke must be flown to the enemy base and dropped in their zone. Enemy can shoot it down (drops it) or defuse it in their zone (hold 10 s).
  - Best of 3 rounds. Score bonus for carry/arm/defuse feeds progression.
  - ECS: `NukeState` ghost component (server-owned), trigger zones via Unity Physics triggers, HUD markers on all clients.
  - **Build steps (20 Nov, Claude; owner: "Capture the nuke sounds good").** Same pattern as TDM: one mode value, no second code path. Defaults picked (owner can change): one nuke on a pad in the map centre; any chopper can hook it (Lifter faster, later); armed nuke stays armed when dropped; first to 2 round wins.
    1. **Rules (done 20 Nov).** `MatchMode.CaptureTheNuke` (`-mode ctn`, queue name `ctn`), a team mode. Pure `NukeRules.Tick` (`Simulation/Match/NukeRules.cs`): AtSpawn → Carried → Dropped (30 s, then reset) → armed in own zone (20 s, paused when contested, decays out of zone) → detonate in enemy zone; defuse in own zone (10 s, paused when contested). `NukeRounds.Winner` (first to 2). `NukeState` ghost component. 8 EditMode tests (`NukeRulesTests`).
    1b. **Pad turrets (owner, 20 Nov: "protected by turrets that respawn on a timer"; done 20 Nov).** `TurretAuthoring` / `TurretConfig` / `TurretState` / `TurretSystem` (`Simulation/Combat`): server-run gun turret; nearest enemy chopper in range and in sight, barrel turns at a set rate to the lead point, fires the shared `ActiveBullet` rounds (same damage, falloff, match log; weapon name TURRET). Team 0 = neutral (shoots everyone; the pad turrets), team N spares its team (later: base defence). Destroyed: down for `RespawnSeconds` (45 s), then full health. Pure `TurretRules`, 6 tests. Played 20 Nov with a turret made in code: 24 shots, chopper 80 -> 24 hp; down, no fire, back at 300 hp after the timer. Still to do: turret prefab (pre-spawned ghost, like the training target) placed round the pad by the step 2 Setup; client look (barrel turns from `TurretState.Aim`, tracers from `ShotCount`, wreck when `Down`); tuning (range 260 m, 4 dmg, 0.15 s, 450 m/s, 70 deg/s, spread 1.5 deg, 300 hp).
    2. **ECS core (done 20 Nov, played).** `NukeAuthoring` (pre-spawned ghost, PartForge `Prop_Nuke`, no collider), `NukeBaseAuthoring` (team, radius 45 m; TrainingRange x = -350 / +350), `NukePadAuthoring` with 4 turrets; all placed by Setup step 4. `NukeSystem` (server): hook timer (owner 20 Nov: 5-10 s; `NukeHookConfig` per chopper from the loadout: 10 s / 12 m, Heavy Winch 5 s / 18 m via new module stats `HookTimeMultiplier`, `HookRangeMultiplier`, `CarrySpeedMultiplier`), nuke hangs 6 m under the carrier, dropped = on the ground below, `NukeRules`, detonation = `NukeRoundWon` -> `MatchScoreSystem` counts rounds as team scores (kills give no team score in CTN), first to 2 ends the match. `NukeState.HookProgress` / `HookTeam` replicated for the HUD. Played (MATCH_MODE=ctn): hook in 10 s, carry, arm in own base, detonate in enemy base (score 1-0, new nuke on the pad), carrier killed -> nuke on the ground. Base spawns and round reset done 20 Nov (owner: spawn grouped at the base, take off together): `NukeBaseSpawn` grid, `NukeRoundStart` -> all players respawn there after 3 s. Still open: the carry speed is not applied yet (step 3).
    2-old. Nuke ghost prefab and pad (with 3-4 pad turrets), a base zone per team (map authoring + Setup step), `NukeSystem` (server) gathers carrier, zone and contest each tick and runs `NukeRules`; kills give no team score in CTN; round end, reset of nuke and spawns, match end on `NukeRounds.Winner`.
    3. **Carry.** Hook: hover slow and low over the nuke; a simple rope (spring) under the chopper first, slung-load physics later. Carrier is slower and cannot fire pylons. Shot down = drop where it falls.
    4. **Presentation.** Nuke and zone markers, arm and defuse bars, round banner, nuke blast effect (bench first), sounds; scoreboard shows rounds.
    5. **Bots and services.** Bot needs: hook, escort, defend, defuse. `Matchmaker/Ctn.mmq`, `GameModeCatalog` ctn Available.

## 7a. Bots and AI units (owner TODO, 29 Oct — air bots built 13 Nov; ground: mobile AA written 15 Dec, see `Docs/GroundVehicleDesign.md`)

Bot AI with proper path finding and a needs-based decision system, for **air and land units**.
- **Decisions — needs based (utility AI):** each bot scores its needs every few ticks (survive: health, threats, locks on it; fight: targets in range, ammo; objective: nuke carry/arm/defuse, bases; regroup: team-mates) and does the highest-scoring action. Weights per bot role and difficulty in definition assets (data-driven, like the loadout).
- **Path finding:** air — 3D (A* over a coarse voxel grid or a sparse octree baked from the level colliders, plus local obstacle avoidance by ray casts); land — Unity AI Navigation NavMesh (or A* on a 2D grid). One path query service shared by both.
- **Server only:** bots run on the server. Air bots drive the same `ChopperInput` as players (the `ScriptedPilot` seam built for the 4-player test), so flight, prediction and rules stay the same. Land units get their own input/movement component.
- **Fits:** section 4 (bots fill empty slots), section 7 (modes: objectives become needs), Phase 6 (bots), Phase 7 load tests (bots and thin clients).

### 7a-1. Server bots that fill empty slots (design agreed 13 Nov — built 13 Nov, written without the editor)

State: built as designed below; not compiled or played. Editor steps: `Docs/HandoffHistory.md` 4a.

**Decisions (owner, 13 Nov):** target 4 players, max 4 bots; names marked (`[BOT] RAZOR`); ground units: only a hook now.

**Owner without a connection**
- New `PlayerId { int Value }` on each player entity: a connection (id = its `NetworkId`, added by `GoInGameServerSystem`) or a server bot entity (id = 1001 + slot; `BotIds`).
- Spawn (`ChopperRespawnSystem`), score (`MatchScoreSystem`), stats (`MatchStatsSystem`) and the match log query `PlayerId`, not `NetworkId`.
- `ConnectionOwner` on a chopper points at the player entity (connection or bot). RPCs to one player (`ApplyDamageSystem` hit and damage RPCs) are skipped when the owner has no `NetworkId`. `ChopperSpawning` sets `CommandTarget` only for a connection.
- `PlayerScoreCleanup` tells clients that a bot left (`PlayerLeftRpc`), the same as a player.

**Spawn**
- A bot entity has `PlayerId`, `ServerBot`, `RespawnTimer`, `RequestedLoadout`, `LinkedEntityGroup`. `ChopperRespawnSystem` treats it like a player. The chopper ghost gets `GhostOwner { NetworkId = bot id }`; clients see a normal interpolated ghost.

**Shared code**
- The per-bot step (situation, brain, navigator, pilot) moves out of `BotPilotSystem` into one shared struct (component lookups + `Step`). The client `BotPilotSystem` and the new server `ServerBotSystem` call it.
- Server input: `ServerBotSystem` runs in `PredictedSimulationSystemGroup` after `CopyCommandBufferToInputSystemGroup` and writes `ChopperInput` directly (the copy system zeroes input with no commands). An `InputEvent` with `Set()` counts as pressed for that tick.
- Each bot has its own `BotHandling` (from its roster row's profile); the `BotHandling` singleton stays for the client bot and the grid cell size.

**Count**
- Pure `BotFill`: bots wanted = target − humans in game, clamped to 0..max. No humans = no bots (an idle server still stops; `ServerLifecycle` counts connections only).
- A player joins: remove one bot: a dead one first, else the one with the fewest kills. New bot: the lowest free slot.

**Names and ids**
- `BotSettings` asset on `GameConfig` (`Data/Bots/BotSettings.asset`): target players, max bots, name tag, roster rows (name, `BotProfile`, loadout). Baked on the spawner (`BotFillRules` + `BotRosterEntry` buffer).
- Slot n = id 1001 + n = roster row n (wraps). Clients read the name from the same asset by id (`PilotNamesSystem` → `MatchHudModel`), so there is no new network data.

**Other**
- NavGrid: the server bake starts when `BotFillRules` is baked with max bots > 0 (not only when a `BotPilotState` exists).
- Match end: in post-game bots hover and do not fire; the brain resets at the next match.
- Setup: step 1 makes `BotSettings` and links it; step 4 gives it to the spawner; Validate: empty roster, duplicate names, bad loadouts, missing profiles.
- Tuning: a profile per roster row (easy and hard bots in one match). Guided missiles: some roster rows get a seeker loadout (the brain already uses seekers; not tested in play). Ground units: a `Kind` field on the bot entity only.
- Tests: `BotFill` (count, which bot goes), `BotIds`, names.

**CPU (estimate, not measured):** a bot costs a player's chopper plus about 0.05–0.15 ms per tick of thinking; a path search can spike to 2–5 ms, so one search per tick for all bots. Read the `[Load]` line before the max goes up.

**Risks:** written without the editor; the `PlayerId` change touches spawn, score, stats and log together; input write order in the prediction group; bot ids 1001+ in `GhostOwner` not tested with netcode; stale Burst cache after the refactor; the spawn code under it was not compiled at the time.

## 6c. Sky, weather, time of day and terrain (research, 13 Nov — not built)

**Current state (checked in the repo):**
- Terrain: CityForge numpy height field, 3072 m square, 6 m grid, 64 chunks of 384 m with 3 LODs (edge chunks half
  detail), about 378k triangles at LOD0 for the whole map (8.7k max per chunk), plus a 41k far backdrop and an 11k
  skyline. Mesh collider per chunk from LOD0. Map-wide masks and a 1.5 m/texel normal map carry the small detail.
  Verdict: cheap. Unity Terrain would not be faster. The limit is realism (6 m grid, no erosion), not performance.
  Still to measure in a build: GPU frame time on the terrain pass, physics broadphase cost of 64 mesh colliders.
- Sky: `MapConditions` (TimeOfDay, Weather enums) and `EnvironmentSettings` exist; only Night + Clear, baked into the
  scenes; server pick + replication not built.
- UniStorm is imported (UNISTORM_PRESENT). This version already has Render Graph passes for atmospheric fog, clouds,
  cloud shadows and sun shafts (Unity 6.6 URP is Render Graph only; Compatibility Mode was removed in 6.4).
  It owns `RenderSettings` (skybox, sun, fog, ambient) and uses a static `UniStormSystem.Instance`.
  PostProcessing v1 came with it: built-in pipeline only, does nothing in URP; remove it.

**Plan: sky, weather, time of day**
- 13 Nov: steps 1 and 2 written (server pick + announcement, EnvironmentSystem, UniStorm driver). Not done: shaders reading `_ChopperCityLights` / `_ChopperWetness`, height fog tint from UniStorm, APV lighting scenarios, server-build stripping of UniStorm, quality per preset.
1. Server picks conditions per match (map entry: allowed times and weathers, weights) into a replicated singleton
   (`MapConditions` ghost component). Time is fixed per match (fair, and lighting can be pre-baked); optional slow drift
   later from the server tick, so every client sees the same sky.
2. Client: one `IEnvironmentDriver` behind `EnvironmentSettings`. First driver: UniStorm, in its own assembly
   (`Chopper.Presentation.UniStorm`, define constraint UNISTORM_PRESENT) so the asset can be swapped or removed. It calls
   `SetTime`, `ChangeWeatherInstantly`, `ChangeCameraSource` (the chase camera), and owns sky, sun, moon, clouds,
   precipitation, lightning and ambient. Our side keeps: height fog pass (tinted from UniStorm's fog colour), city
   emissives and street lights on by time of day, cockpit and HUD looks, audio (weather loops through our mixer, not
   UniStorm's own sounds and music: turn those off).
3. Lighting per time of day: Adaptive Probe Volumes with lighting scenarios (one per TimeOfDay) instead of the current
   probe folders; reflection probes re-rendered per scenario.
4. Server build: strip UniStorm (client presentation only). Weather that changes play (fog range, rain on sensors,
   wind on flight) is simulation data in `MapConditions`, not UniStorm.
5. Test cost per HUD/quality preset: volumetric clouds and sun shafts off or low on the Performant preset.

**UniStorm: to do in the Unity editor (owner, after the 13 Nov code)**
1. Compile. UniStorm now has asmdefs (`UniStorm`, `UniStorm.Editor` + asmref in `Scripts/Effects/Editor`). If a
   reference is missing (e.g. TextMeshPro, Cinemachine), add it to `UniStorm.asmdef`. Demo scenes show missing
   scripts (PostProcessing v1 removed): ignore or delete the demo scenes.
2. Window > UniStorm > Add URP Renderer Features, on every URP renderer asset used by the game (High, Performant).
   Check the order next to our HUD look feature (UniStorm fog and clouds before it).
3. `MapCatalog`: set Times and Weathers per map. Press Setup 10 (adds the Environment object with the UniStorm driver,
   bakes the allowed sets). Check the driver's weather table (Ash uses "Hazy" as a stand-in).
4. Play with the EnvironmentSettings preview override: each time of day and each weather. Tune on the UniStorm
   prefab copy or the driver: hours per time, cloud quality, fog density, sun and moon intensity.
5. Fog: UniStorm atmospheric fog and our height fog pass stack. Pick one owner of distance fog (UniStorm), keep the
   height fog for low valley haze, and lower its density.
6. City lights and wet ground: make the BuildingWear and TerrainBiome graphs read `_ChopperCityLights` (0 by day) and
   `_ChopperWetness`; the street lamp and floodlight GameObjects should turn off by day.
7. Lighting per time: Adaptive Probe Volumes with one lighting scenario per TimeOfDay; reflection probes per time.
8. Server build: keep UniStorm out (strip the Environment object in `ServerSceneStrip`; the assembly may stay).
9. Measure frame time per preset (volumetric clouds and sun shafts low or off on Performant).
10. Audio: route UniStorm weather sounds to our Ambient mixer group, or replace them with our cues.

**Plan: terrain**
- Keep the CityForge mesh-chunk path (works with subscenes, Entities Graphics, Unity Physics, LODs). Unity Terrain does
  not bake into Entities: no rendering from a subscene, and Unity Physics has no TerrainCollider baker (Won't Fix);
  it would need a custom baker plus a GameObject terrain outside the subscene.
- Add realism in the generator (free, scripted, same for every map):
  1. New terrain styles: `alpine` (ridges, peaks, valleys, tree line, snow) and `ravine` (deep cut with side gullies,
     overhang-free walls, a river floor). Domain-warped ridged noise for ranges.
  2. Erosion pass on a fine grid (1–2 m) in numpy: hydraulic (droplet or grid flow with sediment) plus thermal
     (talus angle). Output the eroded height for the meshes (resampled to 3–4 m in the play area, 6–12 m outside),
     and flow, sediment and slope masks plus the 1 m normal map for the shader (the detail you see up close).
  3. Finer grid near the play space only (chunk step by distance), so triangle count stays near today's.
  4. Collider: optional `Unity.Physics.TerrainCollider.Create` from the RAW height map in a small custom baker, in place
     of 64 mesh colliders (exact, less memory). Measure before switching.
  5. Rock and cliff meshes (instanced) on steep faces for silhouettes; trees/props as instanced meshes, not Terrain trees.
- Optional outside tools (heightmap in, our chunker out): Unity Terrain Tools (free package: erosion brushes, RAW
  import/export) for hand-sculpted maps. Gaea Community and World Machine Basic are free for non-commercial use only
  (Gaea free export 1024 px): use for tests; a commercial release needs Gaea Indie ($99).
- Terrain shading stays ours (TerrainBiome graph, world-space masks). MicroSplat is only for Unity Terrain, and its URP
  module is paid.

**Terrain progress (13 Nov, Python only, not yet in Unity):**
- Done: steps 1 to 3. `terrain.shape` alpine and ravine (styles `alpine` = City05, `ravine` = City06), erosion
  (`cityforge/erosion.py`, droplet + thermal, 6 → 3 → 1.5 m, about 60 s per map), budget mesh detail (`terrain.mesh`),
  detail masks (`<kit>_TerrainDetail.png`: slope, sediment, snow, flow). City01 and City04 output is unchanged (checked).
- Cost at the same 380k LOD0 budget: the same mix as today (6 m play area, 12 m outside). A 3 m mesh everywhere in the
  play area would be about 1.2M LOD0 triangles; the 6 m mesh is within about 0.2 m of the 3 m field, so detail stays in
  the 1.5 m normal map. Raise `mesh.budget` to buy 3 m chunks where the error is biggest.
- Open: alpine peaks reach about 860 m in the flight area (40 m under the 900 m ceiling): raise the ceiling or cap the
  peaks. No buildings or full previews for City05 / City06 yet (layout is only a size). The TerrainBiome shader does not
  read the detail texture yet (snow uses the `alpine` biome's cover height). Steps 4 (TerrainCollider) and 5 (rock
  meshes) not started.

## 7a2. City building generator (owner TODO, 29 Oct — first version built 3 Nov)

**Built (3 Nov, Blender side only, not yet in Unity):** `Tools/CityForge` (see its README). Uses PartForge's builder
and palette. 20 buildings (megatowers, twin towers with sky bridges, landmarks, towers, blocks, slums, industrial), 3 LODs each, box colliders, `RoofPad` / `Roof`
markers, manifest, audit (floating parts, colliders, clear zones, budgets), previews by day and night.
Owner (3 Nov): cyberpunk scale, extremely tall skyscrapers → type `mega` (300 to 550 m, wall pads, sky-lobby rings,
billboards) and previews with the Kit02 choppers for scale. Then sky bridges (`Mega_Twins`: glass bridges and a sky
deck with a pad) and high-tech landmarks (`Landmark_Twist`, `_Halo`, `_Orb`). Then terrain (`cityforge/terrain.py`):
3 km desert basin, flat city floor, storm-drain channel through the city into a canyon out through the rim, 14
mesas with flat tops (MesaTop markers), plateau rim; 64 chunk FBX with LODs, 16-bit RAW height map, terrain manifest.
Then map edges (rim wall up to about 400 m, far backdrop to 20 km, distant skyline, haze in the previews) and the city
layout (`layout.py`: about 220 buildings in zones on a 1000 x 800 m floor, 21 building variants, bridges over the
channel). For the Unity step: fog, a cloud ceiling at 600 to 800 m, a sandstorm wall at the flight bounds.
Then a road-first layout (main roads, local street grids turned per area, lot splits; `RESEARCH.md`), road meshes
(streets, lights, bridges, roads out to tunnel portals in the rim and into the canyon), an elevated freeway along the
storm drain, a sky road loop round the core and a spiral ramp.
Then biome terrain shading: biome-free masks in the terrain vertex colours (flow, hollow, made ground, scree), 6 biome
presets (desert, rain desert, arctic, jungle, volcanic, toxic) as a biome table, `TerrainBiome.hlsl` +
`TerrainBiome.shadergraph` (not yet compiled), the same rules in the Blender previews. Output in
`Assets/Chopper/Art/City/City01`.
Then (4 Nov) wear and grime: per-vertex masks (occlusion, splash, drip, sky) graded by `BuildingWear.hlsl` +
graph; CC0 detail maps (Poly Haven, ambientCG) in both shaders. Unity Setup step 8 (`CityAssets.cs`, written without
the editor): materials, building prefabs, city scene `Assets/Scenes/City01.unity` for a SubScene. Next: run step 8
and fix compile errors in the editor, a match scene with the city, Blender panel.
Then (4 Nov) map styles: a style sets biome, terrain shape, building mix; second map City04 (`crater`: volcanic
crater, lava moat, refinery). More map ideas in `Tools/CityForge/README.md`.
Realism plan (owner order, 4 Nov): 1. terrain (ground marks; droplet erosion, boulders and lava lumps in the mesh
were tried and removed: they looked broken. Now: map-wide surface textures, masks and a normal map with gullies,
1.5 m per texel, read by the shader; big gullies in the mesh); 2. connecting
detail (refinery pipe network, stairs and walkways, cables, yard vehicles, street props, more footprints); 3. building
surfaces (interior-mapped windows, per-copy variation, panel detail, wet roads); 4. light and air (steam and smoke VFX,
heat haze, height fog, SSAO, reflection probes, local and animated lights); 5. life (traffic, drones) last. Life first version (6 Nov, Unity side not compiled): CityForge traffic paths and vehicle models, `CityTrafficSystem` draws them instanced (see the CityForge README, "Traffic"). Then (6 Nov, not compiled): signals and queues at junctions, pink tail-light trails on the flying cars, sweeping searchlights on the roofs (`Art/Shaders/LightBeam.shader`). Then tower cranes (slewing jibs, floodlight cones) and heat shimmer over the lava (`HeatHaze.shader`). Next for life: pedestrians on the sky walks (owner: not worth it yet).


A procedural generator for **city buildings**, like PartForge for the choppers (`Tools/PartForge`): code + numbers in Blender (Python and geometry nodes), so a change is a re-run, not a re-model.
- **Same pipeline:** style values (gritty dystopia, neon accents from the style guide), a Blender N-panel with Rebuild, seeds for chance details, an audit, preview sheets, export to FBX + manifest in `Assets/Chopper/Art/...`, and a Setup window step that imports and links them (one config root, data-driven).
- **Parts:** footprints and storey stacks (towers, blocks, slums, industrial), roof kit (vents, antennas, signs, landing pads), facade modules (windows, neon signage, pipes, balconies), wear and grime by the same bake / runtime-skin path as the choppers.
- **Game needs:** LODs and simple colliders (boxes) per building, few materials (texture sets), sockets or markers for gameplay (spawn points, objective zones, bot path-finding hints from section 7a).
- **Fits:** section 7 (mode maps), section 7a (bot navigation: the air grid / octree is baked from these colliders).

## 7b. Status of `v2` branch (checked 25 Oct 2026)

`origin/v2` = 1 commit on top of `main`: `fa63b932` "v2 fixes" (26 May 2026). 474 files; most are asset-store materials re-saved by the upgrade.

| Plan item | v2 status |
|---|---|
| Upgrade engine | **Done to 6000.3.10f1 (6.3 LTS)**, not 6.6 yet |
| Package updates | **Done**: URP 17.3, Cinemachine 3.1.6, Input System 1.18, NGO 2.11.2, Multiplayer Tools 2.2.8, Test Framework 1.6 |
| API fixes for upgrade | **Done**: `rb.velocity` → `linearVelocity` (`Dash.cs`, `VehicleStabiliser.cs`); `Cinemachine` → `Unity.Cinemachine` + noise API (`CameraShakeManager.cs`, `PlayerCameraManager.cs`, `PlayerManager.cs`, `OutputHudValues.cs`) |
| Remove Multiplay | **Done**: `services.multiplay`, `services.matchmaker`, coop samples, vscode removed. `ServerStartup.cs` fully commented out |
| Multiplayer Services package | **Added** (`com.unity.services.multiplayer` 2.2.2) but no code uses it yet |
| Matchmaking | **Off**: `MatchmakerClient` sign-in hook commented out; no server start path |
| Firing bugs, server authority, hit detection | Not started |
| Netcode for Entities / ECS | Not started (still NGO) |
| Steam (test ID), Edgegap (first deploy works) | Started |
| Progression, TDM/CTN | Not started |
| ParrelSync | Still in manifest (remove; use Multiplayer Play Mode) |

**Effect on roadmap:** start all new work from `v2`, not `main`. Phase 0 is ~70% done. Left in Phase 0: 6.3 → 6.6 upgrade, add Entities / Netcode for Entities / Unity Physics, remove NGO + ParrelSync, fix `WeaponSlot` firing bugs (only if NGO build must stay playable during the port), delete the commented-out `ServerStartup.cs`.

## 7c. Progress log (25 Oct 2026)

**Phase 0 — done.**
- Unity 6.6 (6000.6.7f1). MK Glow, Buto, GameAnalytics removed (incompatible). Renderers on Forward+.
- Packages: Entities, Entities Graphics, Netcode for Entities, Unity Physics (6.6.0), VContainer 1.19.0, MessagePipe 1.8.2, UniTask 2.5.11, MCP for Unity.
- NGO and ParrelSync removed. NGO gameplay code kept for reference in `Assets/Scripts/_LegacyNGO~` (not compiled).
- `.gitattributes`, `.editorconfig`, `Chopper.*` assembly definitions (`Assets/Chopper/README.md`).
- `ChopperBootstrap`: menus run with a local world only; `TrainingRange` scene starts a local server + client.

**Phase 1 — in progress.**
- Done: `TrainingRange` scene (ground, pillars, targets), owner-predicted chopper ghost (`Assets/Chopper/Prefabs/ChopperGhost.prefab`), GoInGame spawn, input, chase camera, Rigidbody interpolation (fixes per-tick jitter).
- Flight model (`ChopperFlightSystem`): Battlefield 6 Little Bird target — gravity ×1.6, collective, tilt compensation, rate-based rotation, anisotropic drag, weathervane, dash. No flight assist (auto-level off).
- Controls: W/S collective, Left Ctrl descend, A/D yaw, mouse = pitch/roll (aim-style, 0.12 deg/px), arrows also pitch/roll, Shift dash.
- **Parked: flight feel tuning.** "Feels better" — revisit later. Knobs: `ChopperAuthoring` on the prefab, `MouseDegreesPerPixel` + pitch invert in `ChopperInputSystem`, camera FOV/pull-back on `ChopperCameraRig`.
- HUD (26 Oct, written without the editor — needs a compile + play check): UI Toolkit speed/altitude/dash panel. `ChopperHudModel` (bindable view model) + `LocalChopperHudSystem` in `Chopper.Presentation/Hud`; `ChopperHudView` + UXML/USS in `Chopper.UI/Hud`; shared theme `UI/Theme/ChopperTheme.uss`. Set up with **Chopper → Setup**. Edit-mode tests: `ChopperHudModelTests`.
- Done (29 Oct): 4-player test with 3 thin clients at RTT ~170 ms, 10 ms jitter, 2% loss: every chassis, no errors, 0–1 render hitch per ~5,600 frames per chopper. Thin clients fly by `ScriptedPilot`; the server sets each connection's `CommandTarget` to its chopper (thin clients send input without a ghost id).
- Done 29 Oct: editor "Server Tick Batching" warnings profiled and fixed (they were lone editor GC hitches: incremental GC, no HUD garbage per frame, 60-frame warning window in dev). Left: a test with real people in Multiplayer Play Mode.

**Phase 2 — started (26 Oct, written without the editor — needs a compile + play check).**
- `Simulation/Combat`: `Health` (server-written ghost field), `DamageEvent` buffer (server only), `HitscanWeaponConfig/State`, `HitConfirmRpc`.
- `HitscanFireSystem`: predicted fire rate; server ray-cast against `PhysicsWorldHistorySingleton` at the shooter's interpolation delay, capped at 200 ms. Falls back to no rewind if the history is missing.
- `ApplyDamageSystem` (server): applies damage, sends `HitConfirmRpc` to the shooter (hit / kill).
- `ChopperRespawnSystem` (server): dead chopper despawns, new one after `ChopperSpawner.RespawnDelay` (3 s). Spawn code shared in `ChopperSpawning`.
- Input: `ChopperInput.Fire` from `Flight/Fire1` (LMB, Q, RB). Health and gun baked from `ChopperAuthoring` (100 HP, 750 rpm, 8 dmg, 600 m) until Phase 4 modules.
- HUD: health readout (red when low), gun reticle at the aim point, hit/kill marker from server confirms only.
- `TrainingTargetAuthoring`: server-only damageable target that resets after 3 s, for single-player hit tests.
- Editor steps: add `NetCodePhysicsConfig` (Lag Compensation on) to the TrainingRange subscene; add `TrainingTargetAuthoring` to the targets; add `ArenaBoundsAuthoring` and size it to the map.
- Crash damage (`EnvironmentDamageSystem`, server): from speed loss per tick, so colliders need no collision events. Out-of-bounds damage from `ArenaBoundsAuthoring` (box in the subscene); HUD shows "RETURN TO COMBAT AREA".
- Kill credit: `LastAttacker` — a crash/bounds death within 5 s of a hit counts as the attacker's kill.
- FFA match (`Simulation/Match`, server): `MatchScoreSystem` keeps kills/deaths per connection, timer (600 s), score limit (20), post-game (10 s), then next match. Clients get `ScoreRpc`, `KillFeedRpc`, `PlayerLeftRpc`, `MatchStateRpc`. Optional `MatchRulesAuthoring` in the subscene. No damage after the match ends.
- HUD match layer (stays visible while dead): timer, your K/D, leader, kill feed, VICTORY/DRAW banner. `MatchHudModel` + `MatchHudSystem`.
- Rockets (RMB, E, LB): `RocketFireSystem` (predicted fire rate), `RocketSystem` (server: one ray segment per tick, direct + splash damage with falloff, no self damage). Rockets are not ghosts: straight flight, so clients draw them from `RocketLaunchRpc` (others) or `LocalRocketLaunch` (own, at once). `Presentation/Effects/RocketVisualSystem` draws them with the existing prefabs (see effects line below).
  - Deviation from section 3B: no predicted projectile ghosts. Simpler and cheaper; revisit for guided missiles (they need ghosts).
- Gun effects: `HitscanWeaponState.ShotCount` ghost field; `Presentation/Effects/GunEffectsSystem` shows muzzle flash, bullet visual and impact for every chopper.
- Effects use the existing prefabs (Sci-Fi Arsenal, as the old game): gun `BulletRed` + `RedFireSmallMuzzleFlash` + `RedFireImpact`; rockets `OrangeRocketMissile` + `RocketMuzzleFlashOrange` + `RedFireRocketImpactV3`. Set in `Data/Effects/CombatEffectsSettings.asset` (made by **Chopper → Setup**). Projectiles are pooled (`EffectPool`); flashes and impacts are not, because the pack's `SciFiLightFade` destroys its light.
- Hits taken: server sends `DamageTakenRpc` to the victim only → camera shake (`ChopperCameraRig.AddShake`) + red damage direction ring on the HUD (`DamageFeedbackSystem`).
- Left: real VFX/audio, player names (Steam, Phase 3), 4-player Network Simulator test of all of Phase 2.

**Audio (26 Oct, written without the editor).**
- `Presentation/Audio`: `SoundCue` (clip variations, volume/pitch jitter, 2D/3D, mixer group, voice limit, cooldown), `SoundLibrary` (every sound the code asks for), `IAudioService` → `AudioService` (32 pooled one-shot voices, loop voices, music cross-fade, volumes saved in PlayerPrefs), owned by the `PresentationContext`.
- `ChopperAudioSystem`: rotor loop per chopper (own mostly 2D, others 3D, pitch with speed), dash sound, out-of-bounds alarm loop.
- Hooked in: gun fire (per shot, voice-limited), hit/kill confirm (one per frame), damage taken, match end. Effect prefab sounds (rockets, explosions) go to the Effects mixer group; `BulletRed`'s per-bullet explosion sound is muted by default.
- `Chopper.UI/Audio/UISoundBinder`: click / hover / focus sounds for every UI Toolkit button in a document.
- Mixer `Audio/AudioMix/Mix.mixer`: exposed `MasterVolume`, `MusicVolume`, `EffectsVolume`, `UIVolume`, `AmbientVolume`.
- **Chopper → Setup** makes `Data/Audio` cues + library from existing sounds; match music is on the `GameConfig`.
- Placeholder picks to replace: gun fire (`shoot_pulsegun`), dash, hit/kill confirm. Old `Assets/Scripts/Audio` (MusicManager, UIAudioManager) can go once menus move to UI Toolkit.

**Phase 4 — started (26 Oct, data and rules only; written without the editor).**
- `Simulation/Loadout`: `ChassisDefinition`, `ModuleDefinition`, `LoadoutCatalog` (ScriptableObjects) → plain `ChassisSpec`/`ModuleSpec`.
- `LoadoutRules.Validate` (server check: chassis/module ids, slot type, chassis-only modules, level, ownership, weight budget) and `LoadoutRules.Compute` (health, weight, lift/turn/dash multipliers with weight penalty). Edit-mode tests: `LoadoutRulesTests`.
- **Chopper → Setup** makes `Assets/Chopper/Data/Loadout`: 4 chassis (with flight tuning), 4 weapon definitions, 23 modules from section 5.
- Left: apply `LoadoutStats` + weapon modules at server spawn, loadout in the GoInGame request / matchmaker ticket, chassis prefabs with sockets, hangar UI.

**Phase 3 — started (26 Oct, code only; needs the editor and accounts to test).**
- `Chopper.Services`: `IPlatformIdentity` (+ `OfflinePlatform`), `IAuthService` → `UnityAuthService` (Steam ticket when available, anonymous otherwise), `IMatchmakingService` (+ `LocalMatchmakingService` for dev), queue names.
- `Chopper.Services.Steam`: `SteamPlatform` (Web API ticket for identity `unityauthenticationservice`, callbacks via VContainer `ITickable`). Compiles only with Steamworks.NET installed.
- `Chopper.App`: `RootLifetimeScope` + `SignInOnStart`.
- Steps for you: add Steamworks.NET (UPM git URL) and a `steam_appid.txt`; set up the Steam provider in the Unity Dashboard; make a prefab with `RootLifetimeScope` and set it as root in VContainer settings.
- Left: real matchmaker (Multiplayer Services sessions + Cloud Code allocator → Edgegap), party, rejoin, server reads the matchmaker payload and checks the loadout with `LoadoutRules.Validate`.
- Done 29 Oct (in the editor): composition root runs; Steamworks.NET (test App ID 480, anonymous sign-in fallback); Linux dedicated server build (Setup window), tested in WSL and Docker.
- Done 29 Oct: **first Edgegap deploy, tested.** Unity no longer hosts servers (Multiplay ended 1 Apr 2026), so Edgegap stays (owner decision, 29 Oct; Relay friend matches remain an option for playtests). Image pushed with `Tools/Edgegap/push.ps1` to `registry.edgegap.com/superhotdancergames-wffvi2kvblrl/airwing-server`; app `airwingnitro` (image `airwing-server`), version `0.1.0` (port `gameport` 7979/UDP, 0.5 vCPU, 1 GB). The editor joined as a client: RTT ~40 ms, no loss, smooth except right after editor stalls. Fixes: client receive queue 256; HUD dark square at low hull.
- Done 29 Oct (compiled, tests pass; needs a new server build): idle stop (`ServerLifecycle.cs`): 300 s with no first player or 120 s empty → Edgegap self-stop (`ARBITRIUM_DELETE_URL`), then quit. Port from `ARBITRIUM_PORT_GAMEPORT_INTERNAL`.

**Look and feel: keep the old game's identity (user TODO, 27 Oct).** The world is a gritty, kinetic cyberpunk; match the old game wherever possible.
- [x] HUD central and moving with the chopper: flight frame (ring, roll horizon, speed/alt right, dash left, hull below) sways up to 24 px against turns.
- [x] Gun sound: the old one (`CloseExplosion_11`, pitch 1.45) on `Cue_GunFire`.
- [x] Lasers are a late unlock (Pulse Laser level 20).
- [x] Chopper look: Setup copies the old `ChopperNetworked` material overrides, rotor spin (SciFiRotation rates → `ChopperVisualsAuthoring` + `RotorSpinSystem`), spot light and smoke onto the ghost.
- [ ] Compare in play with the old build: camera feel (old Cinemachine follow/cockpit cameras), rocket sound/feel, particle look, colours.

**Known follow-ups**
- Cinemachine 2 → 3 upgrade of the old camera prefabs (or drop them; the new rig does not use Cinemachine).
- Export `.blend` models to `.fbx` so the project does not need Blender.
- ~~Pin `com.coplaydev.unity-mcp`~~ — pinned to the commit it was already locked to (`81542a7`). Move to a release tag (v10.3.0 is latest) when you want to update.
- Old scenes (`Multiplayer`, `Training`, `FreeForAll`, `TeamDeathMatch`, `SampleScene`) have missing legacy scripts; delete or rebuild during later phases.

## 7c2. Rotor downwash (owner TODO, 4 Nov 2026 — first version written, not yet run)

Status (4 Nov): `DownwashEffectsSystem` (client, presentation): ray down from each chopper (not itself), strength =
(1 - height / 25 m)² x (0.7 + 0.3 x collective), smoothed; one world-space particle ring per chopper made in code
(circle on the surface, radius 9 → 4 m as it gets lower, puffs move out fast then hang, rise, grow and fade); camera
shake for the own chopper. Settings and material slot in `CombatEffectsSettings` (one dust colour for now: desert sand).
Not yet: surface types from the hit (terrain masks, water, roofs), biome dust colour from the city, decal, grass,
sound change.

When a chopper is close to the ground with its rotors running, dust, dirt, grass, snow and so on blow up from the
ground, realistically. Design notes:
- Presentation only (client): no simulation or netcode change; remote choppers too (rotor speed is a ghost field).
- Per chopper, a short ray (or a few) down from each rotor hub: height above the surface, hit point, hit normal.
  Strength = rotor speed (collective) x (1 - height / ~25 m); nothing above that height.
- Surface type from what the ray hits: terrain (its vertex-colour masks: made ground = concrete/road dust, flow =
  wet mud or water spray, scree = grit) plus the current biome (biome table: sand, snow, ash, grass/leaves, toxic
  dust), roofs and decks (concrete grit, litter), water in the channel (spray rings).
- Effects: a VFX Graph ring of dust moving out from the hit point (radius grows as the chopper gets lower), debris
  bits, a darker ground decal flattening under the rotor, grass bending if there is grass; colour from the biome's
  dust colour (same table as `BuildingWear` dust). One `DownwashEffect` per chopper through the presentation bridge
  (`PresentationSystemBase`), pooled, settings in `GameConfig` (one config root).
- Also feeds feel: camera shake and rotor sound change near the ground; a little visibility loss in thick dust.

## 7d. Feel pass and style guide (28 Oct 2026, tested in play)

**Done**
- Boost replaces dash: held, from a tank; kick, then thrust where the nose aims (down = dive); refills after release. Rotor spools to W/S. Drag in the heading frame (fast flight holds height).
- Camera: inertia lag, boost spring (FOV punch, pull-back), kick shake, engine rumble, HUD glitch on the kick. `SpeedEffects`: bloom (clamped), speed chromatic aberration, boost vignette and flash, speed lines. No motion blur, no lens distortion (both caused visual bugs).
- HUD: segmented `ArcGauge` arcs (boost, hull), boosting state, readouts as style-guide cards. Speed shown from real movement (`MeasuredVelocity`).
- Audio: deep boost kick (distant explosions) and roar (`loop_rocket2`, pitch 0.5).
- Style guide: the Figma palette (GuildMaster file, node 2236-2315) is the theme in `UI/Theme/ChopperTheme.uss` (`--palette-*` + role tokens). Example screens: node 2236-2316.

**Backlog (pick up after the main order in the handoff, or any time)**
- [ ] Feel tuning with the owner: boost length and strength, shake and rumble, camera lag, turn speed (`CameraSettings`, `Chassis_*.asset` → Flight).
- [x] (done, `UI/Results`) Match-end screen from the Figma design: kills (Console Green), deaths (Screamer Red), score (Lightning Yellow) cards, "MATCH ENDED" title.
- [x] (done, `UI/Lobby`, restyled 5 Dec) Lobby screen from the Figma design: team A (Dream Cyan) / team B (Lightning Yellow) player cards, VS mark.
- [x] (done 5 Dec, `c32a5a66`: Home > CUSTOM GAMES) Server list screen from the Figma design.
- [x] (done 11-16 Nov; key rebinding 15 Dec) Menus (home, modes, nav bar with Console Green active tab) from the Figma designs, as part of the UI Toolkit migration (section 1b).
  - 11 Nov: home screen built (`UI/Home`, Setup step 11) with nav, profile card and pilot codex. Match end (results) and profile done. Mode select done (11 Nov evening): PLAY opens a SELECT MODE page (`ModesPage`, data in `GameModeCatalog`); the hangar's FIND MATCH joins the picked mode's queue. Toast notices done (`NotificationFeed`, `PresentationContext.Notify`). Disconnect handling done (toast with the reason, back to Home). 16 Nov: match briefing on the load screen (map, mode, rules, server time and weather, a tip), CONTROLS page on Home (every key, both devices), old UGUI menus removed (scripts, prefabs, 5 menu scenes). Boot is the Home boot log. Left: key rebinding; legacy NGO scenes (Multiplayer, SampleScene, Training, FreeForAll, TeamDeathMatch) and the HUD prefab the old chopper prefab nests.
- [x] (done another way: the HUD uses blue for team mates and red for enemies; team colours are on the scoreboard) Team colours on world markers (Dream Cyan / Lightning Yellow) when TDM exists.
- [ ] Optional: a safe boost "bulge" (always-on lens distortion or a custom pass) if the boost needs more punch.
- [x] **Damage model (owner TODO, 29 Oct; written 5 Nov, compiled and played 6 Nov, owner tuning left: hit points with every hit, impact-speed crash and landing damage, `ChopperHitRpc`, sparks, smoke and fire in `DamageEffectsSystem`; see the handoff, Phase 4 list):** more realistic damage. Particles at the point of impact on the chopper (sparks, smoke; the hit point must travel with the hit message to presentation). Hitting walls or the ground damages the chopper (from the impact speed at the contact, not only the speed loss per tick that `EnvironmentDamageSystem` uses now). Landing too fast damages it (vertical speed at touchdown over a safe limit). Server decides the damage; clients only show effects.
- [ ] **Cockpit view (owner TODO, 29 Oct; all 16 interiors rebuilt 15 Dec, only the rear camera feed is left; built 30 Oct: interiors, head look, default view option, feed boot-up, live screens; left: rear camera feed):** the kit cockpits are opaque, so the pilot sees out through a camera feed. Open: where the interior model comes from (suggestion: PartForge makes a cockpit interior per chassis, in the same Kit02 style, on a cockpit socket; the cockpit camera view already exists in `CameraSettings`). Feel: when the match starts, the view boots as a camera feed (VHS noise, scanlines, roll, colour split), then clears to the normal game view; damage can bring the feed noise back. Extend the existing HUD look (`HudLookRendererFeature`, its boot-up and glitch reactions) with a world-view feed pass, not a new effect system.
  Owner decisions (29 Oct):
  - The cockpit is full of retro cyberpunk detail: small screens with feeds, buttons, dials and the like.
  - The main "window glass" is where the player looks out. It shows the world, and it acts as a screen at the start (the boot-up above), then clears to the normal view.
  - The feeds and dials show **real data** (speed, altitude, hull, boost, ammo, threats, a rear or weapon camera feed). They add realism and atmosphere and are not the focus, but they must be readable when the player looks at them. Feed them from the same HUD models the HUD uses (one data path), drawn on the cockpit screens (render textures / world-space UI Toolkit panels).
  - **Head look:** hold Alt (keyboard) or R3 (gamepad right stick click) (owner, 29 Oct) to look around the cockpit and out of the side windows; release to snap back to the front. Mouse / right stick turns the head while held; flight input is held neutral for that axis meanwhile. A new camera input in `ChopperCameraRig` (yaw/pitch offset on the Mounted view), not a new camera.
  - The cockpit view becomes the **default** view. The player can switch to third person (C / gamepad Y, as now) and set the default view in the options (`CameraSettings` views list + a saved option, like the other `InputOptions`).
- [x] **Magazine size / overheat for weapons (owner TODO, 6 Nov):** nose guns overheat (lockout until 40% heat); rocket pods, missiles and flares have magazines that refill fully a set time after the last shot (a salvo is one round). Values are in the weapon definitions, maths in `Simulation/Combat/WeaponLimits.cs`. Predicted like the fire rate, server decides. HUD: heat arc under the ring, rounds beside the pylon name, a refill bar under the rounds and under the flare count; rounds and heat also on the cockpit Systems page (no refill bar there). Later: manual reload key, overheat sound.
- [x] **HUD depth (owner TODO, 7 Nov):** the HUD is drawn on the inside of a sphere round the pilot: `SphereAngle` on the look presets (replaces the barrel curvature), `HudSphere` (C#) and `HudLook.shader` share the formula, and markers stay on their targets. The Clean preset stays flat.
- [x] **HUD: attitude on the HUD (owner TODO, 7 Nov):** the cockpit's `AttitudeIndicator` (pitch ladder, bank scale, aircraft mark) is now in the HUD flight ring, without its ground fill. Altitude was already on the HUD.
- [x] **Hangar callouts stay still (owner TODO, 6 Nov; done, `dc9bb9a9`):** while the chopper turns, the callout boxes do not move; only their lines update to follow the sockets.
- [x] **Cockpit bevels (owner TODO, 31 Oct; done with the 15 Dec rebuild, `f6ab6ecf`):** add bevels to the cockpit surfaces (PartForge `parts.cockpit`: panel, glare shield, displays, frame, seat edges), so they catch light instead of flat hard edges. Check `--audit` and the palette UVs after.
- [x] **Death break-up (owner TODO, 29 Oct; done 19 Nov, steps 1-3 of `Docs/ChopperDeathDesign.md`):** on death the chopper blows apart and its modules scatter (the socket modules are the natural parts). Small parts: client-only visual debris (pooled, no network cost). Large parts (body sections, rotors): server-simulated physics ghosts with a short lifetime, so they collide with other players the same for everyone; the server decides any damage they deal. Kill credit (owner, 29 Oct): a kill by debris goes to the player who destroyed that chopper (the debris carries the killer's id).

## 8. Phased roadmap

| Phase | Work | Result |
|---|---|---|
| **0. Upgrade** | ~~Upgrade to 6.3, package updates, API fixes, remove Multiplay~~ (done in `v2`). Left: 6.3 → 6.6; add Entities/N4E/Physics; remove NGO + ParrelSync; add VContainer (+ MessagePipe), assembly definitions, .editorconfig | Project opens on 6.6 and runs offline |
| **1. ECS core** | Chopper physics + input in Netcode for Entities; predicted movement; interpolated remotes; presentation GameObjects; HUD/camera bridge | 2+ choppers fly smoothly at 150 ms ping |
| **2. Combat** | Hitscan with lag compensation; predicted projectiles; server health/death/respawn; hit confirm; VFX from events | FFA playable on new netcode |
| **3. Services** | Steam sign-in; Sessions party; Matchmaker queues; Edgegap allocator; backfill; reconnect | One-click Play to a hosted match |
| **4. Customisation** | 4 chassis, module data, weight budget, cyberpunk wireframe hangar with socket focus camera, server validation | Loadouts in matches |
| **5. Progression** | Cloud Code grants, Cloud Save, levels, mastery, unlocks, leaderboards, Steam achievements | Persistent accounts |
| **6. Modes** | TDM, then Capture the Nuke; bots | All 3 modes |
| **UI (runs across phases)** | UI Toolkit theme + controls (Phase 0–1), hangar/party/progression (3–5), menus (3), HUD (2) | No UGUI left |
| **7. Polish/scale** | Load tests with thin clients; bandwidth budget; anti-cheat checks; region tuning | Launch-ready |

## Critical files

- Replace: `Networking/ClientNetworkTransform.cs`, `PlayerInteraction/PlayerAttackManager.cs`, `Weapons/AmmoEffectServer.cs`, `Weapons/AmmoEffectClient.cs`, `Weapons/ServerParticleHandler.cs`, `Interactions/NetworkHealth.cs`, `Server/ServerStartup.cs`, `Networking/MatchmakerClient.cs`.
- Port to ECS systems: `PlayerInteraction/MovementController.cs`, `VehicleStabiliser.cs`, `Abilities/Dash.cs`, `PlayerInteraction/Networking/PlayerManager.cs`, `Networking/ServerSpawnManager.cs`, `Networking/ScoreManager.cs`, `GameLogic/NetworkMatchStateMachine.cs` + states.
- Reuse data: `Weapons/ScriptableObjects/*`, `GameLogic/ScriptableObjects/GameMode.cs`, `MatchData.cs`, `TeamData.cs`, `PlayerData.cs`, `Enums/Chassis.cs`, `Enums/Team.cs`.
- Keep (presentation): `Audio/**`, `Cameras/**`, `Effects/**`.
- Rewrite in UI Toolkit: `UI/**`, `UI/HUD/**` (keep logic only where useful, e.g. `Utilities/Speed.cs`).
- New: `Packages/manifest.json` changes; Cloud Code modules (allocator, match results); Steam bootstrap.

## Verification

- **Each phase:** Multiplayer Play Mode with 4 players + Network Simulator (100–250 ms, 2% loss). Check smooth flight, no rubber-banding.
- **Hit detection test:** shooter at 200 ms ping hits a target that dodges; log client-seen tick vs server rewind tick; hits must match within capsule radius. Add PlayMode tests for lag-comp tick alignment (Unity advise this).
- **Bandwidth:** Netcode Profiler; target < 30 KB/s per client at 12 players in full combat.
- **Load:** 24 thin clients/bots on one server build; server tick stays ≥ 60 Hz.
- **Services:** end-to-end Steam sign-in → party → queue → Edgegap server → match → results written by Cloud Code → XP shown in menu.
- **Cheat checks:** modified client sends fake health/fire rate/loadout → server rejects.
