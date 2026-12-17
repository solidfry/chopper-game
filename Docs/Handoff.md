# Chopper game — handoff (updated 17 Dec 2026)

Read this first. Plan: `Docs/MultiplayerOverhaulPlan.md`. Rules for AI sessions: `CLAUDE.md`.
Closed tickets: [HandoffArchive.md](HandoffArchive.md) (19 Nov to now), [HandoffHistory.md](HandoffHistory.md) (older). Search them; do not read them in full.

**Keep this file short (about 15,000 characters):** one short entry for each open item. When an item is closed, move its text to the archive.

## 1. Where things are

| Item | Value |
|---|---|
| Branch | `v2` (all new work). `main` is the old 2023 game. |
| Engine | Unity 6.6 (6000.6.7f1), URP (Render Graph, Forward+) |
| Netcode | Netcode for Entities + Unity Physics. Server-authoritative, owner-predicted choppers. |
| Map names (owner, 14 Dec) | `Map_SatansCauldron` (volcano, lava) = **Satan's Cauldron**; `Map_NewWreckCity` (desert basin) = **New Wreck City**. Set in `Data/Maps/MapCatalog.asset`; screens use `PresentationContext.MapName`. Scene and asset names stay City01 / City04. |
| Code | `Assets/Chopper` (assemblies in `Assets/Chopper/README.md`). The old game code (`Assets/Scripts`) and the 5 old scenes were deleted 14 Dec; git has them. Left from the old game, still read by the setup tools: scenes `City01` and `City04` (sources of the maps and HomeCity), `Assets/Prefabs` (`ChopperNetworked` and its parts, bullet and rocket prefabs), `Assets/Legacy/NGO/Data`. |
| Play scene | **`Assets/Scenes/TrainingRange.unity`**. Its subscene `TrainingRange_Gameplay` holds the gameplay content. Other scenes start only a local world (no server, no chopper). |
| Setup | **Chopper → Setup** window: *Do all*, then *Validate*. Fix what it lists. |
| Local path | `D:\Uni\Unity\AirwingNitrov2\chopper-game` (Windows; MCP for Unity connected on 6 Nov) |
| Working with Claude | Cloud sessions cannot run Unity (the network blocks Unity downloads), so code is written without compiling. To compile and test with Claude, run Claude Code on your PC with MCP for Unity (`com.coplaydev.unity-mcp`, port 6400), or run the Unity CLI there. |

## 2. Current release (17 Dec)

| Item | Value |
|---|---|
| Server | Image `0.1.19` on Edgegap version `0.1.3`, code as in `4f685aae` |
| Client zip | `Builds/AirwingNitro_Windows_c1e83a1d.zip`. Older clients do not work with this server. |
| New in it | Building destruction, steps 1 to 5 (`Docs/BuildingDestructionDesign.md`) |
| Checked | EditMode 679/679. Local nuke match on both city maps (1 client, 8 bots): 0 exceptions, 0 tick errors, worst client frame 27 ms. Online match 17 Dec (`b510e3bec6f5`, New Wreck City, 2 test clients and bots, 2 natural nukes): server, first client and a client that joined after the nuke had the same city check numbers; the next match started with a whole city; 0 exceptions, server 60 ticks/s. Editor match 17 Dec (real server and client, hits made by a script): a falling building killed a bot 3 m from its wall and did not hurt one 14 m away, and the pilot got the kill; a client that joined late had the same 2 tower holes. Not seen online: holes in towers, a death by a falling building. The kill feed picture of a falling building is newer than the uploaded client. |

- **Rebuild server and client together** after a change to a ghost field, an RPC or the input. Build both from one commit.
- Release: `Tools/Edgegap/release.ps1 -Version <new> -InPlace 0.1.3`. The plan allows 2 app versions and 1 running server.
- Local match: `Tools/MpTest/local-match.ps1`. Add `-Hidden` when Unity or ComfyUI is open: the test stops when less than 2 GB of memory is free, and the script still exits with code 0. Logs: `Tools/Edgegap/fetch-logs.ps1`, then `Tools/MatchLogs/summarize.py`.
- **Spectators** (`Docs/SpectatorDesign.md`): live list, action camera released; free camera, cockpit view and free rotation built 17 Dec (client only, server 0.1.19 is enough), not released. Test: `local-match.ps1 -Spectate all`. Next: a live match behind the home menu (step 4).
- **`-autoMatch` starts once, 2 s after the home screen opens** (`HomeView.OpenHangar`): when the PC still loads then, the test window stays on the home screen (seen 16 Dec, 1 of 2 windows). Test windows only. Fix: try again until the hangar opens. `-join` windows do not save XP: give them `-account ID`.
- Flak Turret damage 2 (was 4), full bot match on City01: 5 of 47 deaths (before: 16 of 48). One match, so keep watching it.

## 3. What to do next

**Goal: the first real playtest, 2 to 4 people, planned for 2027 (owner, 16 Dec).** Checklist: `Docs/PlaytestChecklist.md`.

1. **Flak Turret and AA truck:** owner judges the look, sound and balance. Details: `Docs/GroundVehicleDesign.md`.
2. **Owner tests that need other hardware:** a second PC (custom game, invite, party on one team), a real gamepad, a slower PC.
3. **Owner checks** (section 4).
4. **Before launch, not needed for the playtest:** production environment (the owner adds the secrets in the Unity Dashboard), leaderboards, Steam achievements, unlock locks on (`ProgressionSettings.locksOn` is 0 while the game is in test), the server checks the match id.

**Released 16 Dec: server 0.1.18 on Edgegap, client `Builds/AirwingNitro_Windows_ed48f953.zip` (both needed: new match phase and round number). Local build test: two rounds to the end screen, 0 exceptions, 60 ticks/s. Replaced by 0.1.19.**
- **Capture the Nuke rounds:** blast → `MatchPhase.RoundOver` (16 s = the whole explosion, `NukeRounds.OverSeconds`; `NukeCameraSystem` shows it from 620 m, "ROUND 1 LOST • 0 - 1") → round 2 countdown → play with the clock that was left. `MatchState.Underway` = match on, also between rounds (stats, live list). Test: `local-match.ps1 -TestBlast 50`. Seen in the editor and in a build, both rounds to the end screen (16 Dec).
- **End screen:** result and team score on top, tabs SUMMARY / SCOREBOARD / AWARDS (Q / E, shoulder buttons), all colours from the key colour. A spectator starts on SCOREBOARD.
- **On the ground (16 Dec):** pitch and roll 25 %, turn 40 %, no lean into a turn (`Landed.cs`).
- **Test without enemies:** Chopper → Play Without Enemies, or `-noEnemies` on a server: no bots, turrets or trucks. In the editor, the variable `CHOPPER_ARGS` takes every server switch (`-testBlast 20`).
- **Fixes:** a team win was saved as a draw without win XP (`MatchGrant.WinnerFor`); a landed chopper at street level was "out of the combat area" (`ArenaBounds.BelowFloor`); "·" looked like a 5 in the display font (use "•"; a test checks it).
- **Map scenes renamed (16 Dec)** to match the shown names. The art kits stay City01 / City04; the link is `MapSceneSetup.MapNames`.

**Open work, no date:**
- **Nuke light on the buildings** (owner, 16 Dec): the blast lights the city round it.
- **Building destruction** (owner, 16 Dec): steps 1-5 are released (0.1.19, 17 Dec): the nuke brings buildings down, weapons bring down small ones and make holes in towers (`Docs/BuildingDestructionDesign.md`, section 8). Next: the owner judges the look, the crash sound and the balance. Decisions agreed 16 Dec (section 11).
  (a wall that is gone changes flight, bot paths and line of fire) and what is only looks. Collapse sounds: `Docs/KhronSoundsManifest.md`.
- **Spectator views** (owner, 16 Dec): free camera, cockpit view of the pilot in view, free rotation round the subject (`Docs/SpectatorDesign.md`).
- **Ground units:** the tank; ground targets for Ground Seeker and Cluster Missiles; a ground role for bots.
- **Weapons:** owner review per family (`Docs/WeaponFeelPlan.md`, step 6), then tune. Loop sound for fast guns other than the minigun. Bots do not use Guided Rockets.
- **Balance to watch:** missile share of kills; Flak Turret; no overtime when a nuke is planted at the end of the time (owner's call).
- **Icons** (`UI/Icons`, set by `IconAssets` in setup step 1): in all menus, hangar and lobby. `UiIcon.Show` picks a symbol by name. `IconGlitchBinding` flickers one or two icons every few seconds (off with REDUCE FLICKER / EFFECTS). HUD keys: a tab (`hud-key`) on the top right corner of the card the key works, outside its layout. Pad and mouse buttons are characters of our font `Assets/Fonts/ChopperKeys` (`KeyIcons` picks Xbox, PlayStation or Nintendo), so they work in any label.
- **Hangar:** show it while matchmaking searches. Repair Drone has no model (Validate lists it).
- **HUD:** more weapon markers; tune the look in play.
- **Sound:** sounds inside effect-pack prefabs (e.g. `explosion_fire`) have full echo and no air dulling. Move them to cues.
- **Performance:** the stop as a match opens is fixed (17 Dec, client only): 75-92 ms before, 32-37 ms now, 3 runs on one PC. It was code compiled at its first use, when the first chopper comes after the lobby; `CodeWarmUp` compiles it at boot on a background thread. About 25 ms of it is Unity's own ghost spawn. City fight on a slower PC is not measured.
- **Kit02:** `Prop_AA_Hull` uses the palette material until the next full kit export.
- **Skins:** no skin sheet for the new chassis lines; check camo on the white Arcus hulls.

## 4. Owner checks owed

- **Cockpits (15 Dec):** city maps at night; 13 of the 16 cockpits in play. Run `Tools/PartForge/cockpit_gaps.py` after changes.
- **Weapons:** weapon review scene (look, sound, kick); the new gun sounds, Guided and Smart Rockets in a match; flares and smoke; repair drone; lead ring on a crossing player.
- **Match start:** confirm that a respawn has no rotor spin-up.
- **Chassis:** fly one of each maker; tune traits and unlock levels (`Editor/Setup/ChassisLines.cs`); rewrite the placeholder slogans; Arcus default paint; bay close button.
- **Screens:** Kode Mono font, terminal colour, HUD group colours, default size of the screen grid (now 3 px, 6 % gap).
- **HUD in a team match:** friend blue `#4d9dff`, reticle per weapon, hit marker and hit pulse, prompts at the top, TURRET DOWN popup, 24 m pick-up dome, keys 1-5.
- **Sound:** fly low between towers, then above the roofs: more or less echo, more or less muffling? Nuke sounds, lock and missile warnings, rain, new music (drop tracks in `Data/Audio/MusicLibrary.asset`).
- **Look:** moon, fog at night (F8 viewer), crash feel, lights key L, base look, menu camera.
- **Profile and results:** PILOTS section; maker mark on the results card.

## 5. Open problems

| Problem | Likely cause | Next action |
|---|---|---|
| Burst "not a known entry point" messages | Stale Burst cache after big code changes | Clear `Library/BurstCache` |
| Only tested with thin clients, bot windows and one editor on Edgegap (29 Oct: 4 players, 170 ms, 2% loss, smooth; 18 Nov: 2 bot windows, RTT 36-53 ms) | - | A test with people, in client builds (editor stalls cause catch-up snaps). Planned for 2027 |
| MessagePipe without a DI container (`PresentationEvents`) | API not checked in an editor before | Watch for errors on first message |
| URP render errors in the console, seen once on 6 Nov after a recompile: NullReferenceException in `ReflectionProbeManager.UpdateGpuData`, InvalidOperationException for `ZBinningJob` | Unknown. Stack is editor view rendering, not game code | Did not return in the next play run. If they return, note what was open and running |
| Allocator is on the development environment only | Production not set up | Before launch (section 3, item 4) |
| Fog map and cloud deck cover only 2.4 km round the camera | Fog map size (`EnvironmentSettings` > Fog Map > Size) | Widen, or fade the deck out at the edge, if it shows from high up |
| Dark square in the night sky (seen 6 Dec, top centre) | Not found. 9 Dec: City04 night, 16 sky views at 100 m and 300 m; the moon (a 1 km UniStorm plane, x10 size) draws as a round disc, its texture alpha is right; no other object in the sky | Watch only: the owner has not seen it again (15 Dec). No known fix. If it shows again, note map, height and where you looked (F8 fog viewer on or off) |
| Rain sound after the ambience change, and the fog look at night, not owner-checked | New 6 Dec | Owner listens and looks (F8 viewer) |
| Server stops about 3.7 s while it loads the map (before players are in the match) | City subscene load on half a core | Watch only: the port opens after the map is ready |
| Edgegap log: "Expected server to always update once per frame" | Most likely the shared CPU, not our code | Compare `[Load]` lines on a bigger machine before a code change |

## 6. Architecture in one page (plan section 1c)

```
Simulation (ECS, client + server)          Presentation (client)                 UI (UI Toolkit)
  Flight / Combat / Match / Session   RPCs   PresentationEventSystem  messages    ChopperHudView
  Loadout + Definitions (assets)    ──────►  (only RPC reader)       ────────►    UISoundBinder
                                             PresentationContext ◄── PresentationBridge (scene)
                                             (audio, effects, HUD models, camera, events)
Config root: GameConfig asset → loadout catalog, sound library, effects, music, panel settings, HUD layout
Editor: Chopper → Setup (create/repair config, prefab, scene, subscene; validate)
```

Rules:
- Settings hang off `GameConfig`.
- Content is definition assets.
- Presentation systems derive from `PresentationSystemBase`.
- Simulation events reach presentation only as messages.
- No singletons and no static state.
- The server decides health, hits and score.
- New setup steps and checks go into the Setup window.

**Unity 6.6 traps:**
- Managed components are deprecated: use `UnityObjectRef<T>`.
- Use `FindAnyObjectByType`, not `FindFirstObjectByType`.
- `UpdateAfter(PhysicsSystemGroup)` from another group is ignored: put post-physics systems in `PhysicsSystemGroup` with `OrderLast`.
- `PhysicsWorldHistorySingleton` needs the `Unity.NetCode.Physics` assembly reference.
- **Stale Burst code (seen 28 Oct, twice):** the compiled Burst job can keep running with an old layout. This happens after `ChopperInput` changes (input buffer garbled: bools lost, chopper ignores input). It also happens after a field is added to a struct that a Burst job reads (e.g. `ChopperFlightConfig`): forces are silently wrong (chopper "has no force"). Fix: stop play, delete `Library/BurstCache` (or close Unity first), recompile. Quick check: turn off Jobs → Burst → Enable Compilation; if the bug goes away, it is the cache.
- A `ComponentLookup` field set in `OnCreate` can run stale in Burst (NRE). Use `SystemAPI.GetComponentLookup` in `OnUpdate`.
- Never start a long build from an MCP `execute_code` call: the editor deadlocks. Queue it with `EditorApplication.delayCall`.
- Test windows need `-profile pN`, else they share one account (matchmaker 429). A killed searching window leaves its ticket in the queue.
- Delete `Library/BurstCache` only while Unity is idle; else Burst gives linker errors. If a system still fails at line 1 after a new field, rebuild its DLL too.
- The server has one job worker: a long job blocks all other jobs. Divide it over ticks (`GroundNavBakeSystem`, `CellsPerTick`).

## 7. Owner preferences

- The world is a **gritty, kinetic cyberpunk**: keep the old game's feel wherever possible. Examples: the HUD that moves with the chopper, the pitched explosion gun sound, lasers as a late unlock.
- The hangar and UI are green cyberpunk, with a 3D wireframe chopper. The camera focuses on each socket.
- HUD: retro 80s look — CRT / vector-display shader or post-processing over the HUD (plan section 3b).
- Weapons: heat-seeking missiles (air and ground), cluster missiles and other cool cyberpunk weapons; a dynamic HUD overlay with targeting (plan section 3b).
- Choppers will become fully modular ("lego" modules on chassis sockets). The current chopper is a placeholder.
  - Target modularity (owner reference): https://www.fab.com/listings/a090fe12-34f9-4eab-9ca8-5f979a29e01f
  - Parts are generated procedurally in Blender (`Tools/PartForge`, see its README), not Asset Forge (its blocks look too childish). Kits in `Assets/Chopper/Art/Kits`. To tweak: open `Tools/PartForge/blend/Kit02.blend` in Blender 5.x, allow scripts, N → PartForge. Plan section 5, "Part kits and authoring pipeline".
- Replies to the owner: short dot points, in ASD-STE100 Simplified English.

## 8. Key files

| Area | Files |
|---|---|
| Bootstrap / spawn | `Simulation/ChopperBootstrap.cs`, `Simulation/Session/*` (incl. dev `SessionDiagnosticsSystem`); spawn points: `SpawnPointAuthoring`, `SpawnSettings`, `SpawnScoring`, `SpawnProbe`, `ChopperRespawnSystem`, setup `Editor/Setup/SpawnAssets.cs` |
| Special views | `Simulation/Combat/Optics.cs` (`VisionMode`, `VisionMath`), `Presentation/Camera/VisionLook.cs`, `VisionEffects.cs`, `VisionSystem.cs`, `VisionGlow.shader`; state and key: `ZoomState.ToggleVision`; new mode = enum value + `VisionMath.Signal` case + `VisionLook.Default` case + a module row in `WeaponRosterAssets` |
| Zoom | `Simulation/Combat/Optics.cs` (`OpticsConfig`, `ZoomMath`), `Simulation/Definitions/OpticsDefinition.cs`, `Presentation/Camera/ZoomState.cs`, key in `PresentationContext.Tick`, FOV in `ChopperCameraRig.Follow`, turn scale in `ChopperInputSystem`; tests: `ZoomTests` |
| Weapon roster | Behaviours: `Simulation/Combat/PylonFireSystem.cs`, `RocketSystem.cs`, `Rockets.cs` (`RocketFlight`), `HitscanWeapon.cs` (`GunDamage`); data: `Simulation/Definitions/RocketWeaponDefinition.cs`, `HitscanWeaponDefinition.cs`; content: `Editor/Setup/WeaponRosterAssets.cs` (new weapon = a row there, or an asset by hand); tests: `WeaponRosterTests` |
| Progression | `Simulation/Progression/Progression.cs` (`LevelCurve`, `XpRates`, `MasterySplit`), `ProgressionSettings.cs`, `LoadoutGate.cs` (`PlayerProgress`, `LoadoutGateSystem`); server record: `Presentation/Profile/ServerProgress.cs`, `Services/Auth/ProfileCloud.cs`, `CloudCode/ChopperAllocator/Project/ProgressStore.cs`; `Presentation/Profile/*` (`PlayerProfile`, `ProfileRules`, `ProfileService`, `ProfileUnlocks`); `Presentation/Results/MatchXp.cs`; locks: `Simulation/Loadout/LoadoutRules.cs`, `LoadoutTypes.cs` (`IPlayerUnlocks`); setup: `Editor/Setup/ProgressionAssets.cs` |
| Flight | `Simulation/Flight/ChopperFlightSystem.cs`, `FlightTuning.cs`, `ChopperAuthoring.cs`, `ChopperPredictionSmoothing.cs` |
| Combat | `Simulation/Combat/*` (`HitscanFireSystem`, `PylonFireSystem`, `WeaponLimits`, `RocketSystem`, `ApplyDamageSystem`, `EnvironmentDamageSystem`) |
| Match | `Simulation/Match/MatchScoreSystem.cs` (players by `PlayerId`, `Simulation/Session/ConnectionOwner.cs`) |
| Bots | `Simulation/Bots/*`: shared step `BotFlight`; client `BotPilotSystem`; server `ServerBots.cs` (`ServerBot`, `BotIds`, `BotFill`, `BotNames`), `ServerBotFillSystem`, `ServerBotSystem`, `BotSettings`; setup `Editor/Setup/BotAssets.cs`; data `Data/Bots` |
| Loadout | `Simulation/Loadout/*` (`LoadoutCode`, `LoadoutBuilder`, `LoadoutApplySystem`, `SocketAuthoring`), `Simulation/Definitions/*`, data in `Assets/Chopper/Data/Loadout` |
| Modules (visual) | `Presentation/Visuals/ModuleVisualSystem.cs`, setup in `Editor/Setup/SocketAssets.cs` |
| Presentation | `Presentation/Bridge/*`, `Events/*`, `Feedback/*`, `Audio/*`, `Effects/*`, `Hud/*`, `Visuals/*` |
| UI | `UI/Hud/ChopperHud.uxml/.uss`, `ChopperHudView.cs`, theme in `UI/Theme` |
| HUD look | `Presentation/Hud/HudLook*.cs`, `HudLook.shader`; settings `Data/Hud/HudLookSettings.asset`; setup `Editor/Setup/HudLookAssets.cs` |
| Editor | `Editor/Setup/*` (window, asset factories, validator) |
| Markers | `Presentation/Hud/WorldMarker*.cs`, `UI/Hud/WorldMarkerView.cs` |
| UI components | HUD and Options use Unity 6.6 `PanelRenderer` (not `UIDocument`); views bind in `RegisterUIReloadCallback` and rebind when the panel rebuilds. A `UIDocument` next to a `PanelRenderer` shows the UI twice (Validate checks it). |
| Options | `UI/Options/*` (overlay), `Presentation/Bridge/InputSettingsSystem.cs`, `Simulation/Input/PlayerInputSettings.cs` |
| Hangar | `Presentation/Hangar/*` (`HangarModel`, `HangarStage`, `WireframeMesh`, `LoadoutChoiceStore` + `LoadoutChoiceSystem`), `UI/Hangar/*`, `Simulation/Session/LocalSession.cs`, setup `Editor/Setup/HangarSetup.cs`, data `Data/Hangar` |
| City buildings | `Tools/CityForge` (Blender: `generate.py`, `cityforge/specs.py`, `kit.py`, `buildings.py`, `audit.py`); output `Assets/Chopper/Art/City/City01`; Unity import `Editor/Setup/CityAssets.cs` (step 8) |
| Tests | `Tests/EditMode/*` (HUD models, HUD look, markers, cluster, health, loadout rules, loadout code, guidance, audio, hangar model, wireframe, saved choice, damage model, weapon limits, spawn scoring, bot fill) |
| Audio tool | `Editor/AudioEffects/*` (`CyberpunkAudioProcessorWindow`, `AudioEffectProcessor`, `AudioEffectChain`, `EditorAudioPreview`, `EditorTransportIcons`); window **Tools > Audio > Cyberpunk Audio Processor**; docs `Docs/AudioProcessorTool.md` |
| Sound libraries | `E:\Sounds` (32 GB, not in the repo): `Docs/Sounds/ESoundsManifest.md` (all packs, fit notes), `Docs/Sounds/ESoundsFiles.csv` (every file, length, format), `Docs/KhronSoundsManifest.md` (Khron detail). |
