# Modular chopper project handoff

**Current work** · V13.4 glass and Vanta review is done ([notes](v12/README.md#v134-glass-and-vanta-review)). V13.5, the final geometry audit, is in progress ([notes](v12/README.md#v135-geometry-audit-in-progress)): z-fighting fixed, mirror errors next. · [V12 MaterialWorks review and rebuild](v12/README.md) · [Viewer](v12/index.html) · [V11 visual feedback and geometry](v11/HANDOFF.md)

The two-manufacturer baseline below describes the original prototype.

## Design intent

Give players ownership of a helicopter they assemble piece by piece, inspired by the customization in Armored Core VI. A core contributes its shape, stats, ability and tradeoffs. Compatibility follows the chassis interface and slot across manufacturers. **Switching between compatible cores must preserve every other equipped part and the player's accent color.** **Every part must also take the cosmetic skins of the older game models** (owner, 18 Dec 2026). Check this in V13.6 with the Unity skin system.

Keep this prototype isolated in `Tools/ModularHangar`. Leave PartForge, ConceptForge and the Unity game untouched during prototyping. The user liked the current low-fidelity Blender and Three.js prototype. Improve visual fidelity incrementally toward PartForge quality while retaining interchangeable parts. Unity conversion is a later phase.

## Working baseline

Both manufacturers use the same M1 interface. Each column is a complete example build. Any row can be swapped independently, giving 256 combinations before paint.

| Slot ID | Arcus | Switchyard |
|---|---|---|
| core | Kestrel · Slipstream | Bastion · Fortify |
| cab | Vista | Vault |
| rotor | Swift | Atlas |
| tail | Halo | Fork |
| wings | Dart | Anvil |
| boost | Surge | Hammer |
| vent | Flare | Vector |
| gear | Glide skids | Rover wheels |

Wings, boosters and exhausts are mirrored pairs. Exhausts mate with either booster. Landing gear swaps as one assembly. Speed, agility, armor and lift are provisional additive scores. Chassis abilities are descriptions only.

## Resume work

- Open `index.html` offline. The viewer supports orbit, fixed views, exploded assembly, stat previews, randomization, accent colors and browser-local saves.
- Treat `catalog.json` as the source for stable IDs, mounts and stats. Edit geometry in `generate.py` and viewer behavior in `src/app.js`. The generated outputs are `M1.blend`, `meshes.json` and `hangar.js`. See [README.md](README.md) for rebuild and test commands.
- Last checks passed for 16 meshes, 28 attachment contacts, all 256 stat combinations and representative Edge interactions including swapping cores and saving/loading. Contact checks do not establish full clearance. All 256 builds have not been visually inspected.
- For Unity, retain the slot-to-part ID map and accent color. Preserve mount origins, convert axes once and plan for richer mesh attributes. No Unity import, flight simulation or production materials are implemented.
- The user prefers delegating UI work to local Qwen or a cheaper model. LM Studio profiles are `local/qwen-worker` for routine work and `local/qwen-engineer` for more involved coding at `http://127.0.0.1:1234`. Load one at a time.
