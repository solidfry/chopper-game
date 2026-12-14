# Chopper (new code)

All new code goes here. The old code (`Assets/Scripts`) was deleted on 14 Dec 2026; git has it.

| Assembly | Contains | May reference |
|---|---|---|
| `Chopper.Simulation` | ECS components, systems, bakers (Netcode for Entities). Runs on client and server. | Unity packages only |
| `Chopper.Services` | Plain C# services: sign-in, matchmaking, save, Steam, audio. Interfaces + implementations. | Unity packages only |
| `Chopper.Services.Steam` | Steamworks.NET sign-in ticket. Compiles only when the Steamworks.NET package is installed (`CHOPPER_STEAM`). | Services |
| `Chopper.Presentation` | Bridges ECS → GameObjects: VFX, audio, camera, HUD view models. | Simulation, Services |
| `Chopper.UI` | UI Toolkit screens, custom controls, USS/UXML. Reads view models only. | Presentation, Services |
| `Chopper.App` | Composition root (VContainer `RootLifetimeScope`) and start-up flow. | Services, Services.Steam |
| `Chopper.Editor` | The **Chopper → Setup** window: create/repair config, set up prefab and scene, validate. Add new setup steps and checks there. | Simulation, Presentation, UI |
| `Chopper.Tests.EditMode` | Edit-mode tests. | All of the above |

Rules (see `Docs/MultiplayerOverhaulPlan.md`, section 1b):
- Dependencies point one way. Simulation never references Presentation or UI.
- No `Singleton<T>`, no `static event`, no static mutable state.
- New code never goes into `Assembly-CSharp` (our assemblies cannot reference it).
- Systemic design (plan section 1c): settings hang off `GameConfig`; content is definition assets; presentation systems derive from `PresentationSystemBase`; simulation events reach presentation only through `PresentationEventSystem` → messages.
