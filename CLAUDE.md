# Chopper game — notes for Claude

- Start with `Docs/Handoff.md` (current state, open problems, next steps). Closed tickets: `Docs/HandoffArchive.md` (19 Nov 2026 to now) and `Docs/HandoffHistory.md` (older): search them, do not read them in full. Keep the handoff short: when a ticket is closed, move its text to the top of the archive. Plan and progress: `Docs/MultiplayerOverhaulPlan.md`. Work on branch `v2`. New code lives in `Assets/Chopper` (see its README for assemblies).
- **Think systemically** (plan section 1c): one config root, data-driven definitions, one presentation bridge, one simulation→presentation event path, shared building blocks, one editor setup/validation window. Extend an existing mechanism before adding a new one.
- No singletons, no static mutable state, no new UGUI.
- Unity 6.6 deprecations: no managed components (`AddComponentObject`, class `IComponentData`) — use `UnityObjectRef<T>` in unmanaged components; use `FindAnyObjectByType`, not `FindFirstObjectByType`. Server is authoritative; clients never write health, score or hits.
- Code is often written without the editor: say so, and list the editor steps the user must do.
- **Audio:** use `Tools/Audio/Cyberpunk Audio Processor` (docs: `Docs/AudioProcessorTool.md`) before you add a new audio-tweak script.
- The user wants short replies in ASD-STE100 Simplified English, as dot points.

- **Third-party packs** live in `Assets/ThirdParty` (art, effects, audio). Exceptions that must stay at their own paths: `UniStorm Weather System` (its scripts hard-code the path), `TextMesh Pro`, `ExternalDependencyManager`, `Plugins`.
- **Source assets are git-ignored:** a fresh clone has no audio libraries and no large Asset Store packs. Read `Docs/SourceAssets.md` before you work with them, or when a file in them is missing. Run `git lfs install` before you clone (music is in Git LFS).
