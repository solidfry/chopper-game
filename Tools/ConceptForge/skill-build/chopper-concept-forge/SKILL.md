---
name: chopper-concept-forge
description: Build and run the chopper-game ComfyUI concept pipeline for modular parts, alternate components and exact orthographic turnarounds. Use for chopper concept generation or changes to Tools/ConceptForge workflows.
---

# Chopper Concept Forge

Use the existing `chopper-game` ComfyUI pipeline. Locate the repository root from the current workspace and confirm that `Tools/ConceptForge` exists before running commands.

## Workflow Selection

- Use `01_Chopper_Master_Concepts` for a hero chopper plus four exploded modular-kit directions.
- Use `02_Module_Variants` to replace one masked component with four contextual alternatives.
- Use `03_Module_Swap` for one controlled component replacement.
- Use `04_Multi_View_Turnaround` for rapid text-only turnaround exploration.
- Use `05_Guided_Turnaround` as the production path for front, rear, side and top views.

## Non-Negotiable View Rule

Generate each orthographic direction as its own image. Do not ask SDXL to place multiple aircraft in a single diffusion canvas, because it blends silhouettes, duplicates parts and produces three-quarter views.

For reliable views, use `05_Guided_Turnaround_UI.json`. It expects these uploaded inputs:

- `turnaround_front.png`
- `turnaround_rear.png`
- `turnaround_side.png`
- `turnaround_top.png`

The guides come from the PartForge Gunship. The Canny ControlNet must remain enabled to lock the camera and silhouette while the image model changes materials and lighting.

## Operating Sequence

1. Read [references/workflow-operations.md](references/workflow-operations.md) for the exact commands, installed paths and troubleshooting.
2. Use the running Comfy Desktop API at `http://127.0.0.1:8188` when available.
3. Generate and upload the four orthographic guides before running `05_Guided_Turnaround_API.json`.
4. Run `Tools/ConceptForge/run_workflow.py` to queue the graph and copy outputs into the requested project folder.
5. Inspect every saved view. Reject any output whose camera is not exactly front, rear, side or top.
6. Use `make_turnaround_sheet.py` only after the four individual images pass inspection.
7. Run `validate_workflows.py --server http://127.0.0.1:8188` after changing workflow JSON or generator code.

## Source of Truth

Edit `Tools/ConceptForge/build_workflows.py`, then regenerate all UI and API files. Do not hand-edit generated JSON files as the long-term change.

Keep `Tools/ConceptForge/prompt_pack.json` aligned with PartForge chassis names, slot names and the shared keyed attachment interface. Keep readable labels and callouts out of diffusion renders. Put naming in filenames and the prompt pack instead.

For modular swaps, preserve the unmasked image exactly. Mask the full removable envelope, including the attachment collar, and keep some surrounding chassis visible for lighting and material context.
