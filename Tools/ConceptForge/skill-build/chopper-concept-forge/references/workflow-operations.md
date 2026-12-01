# Chopper Concept Forge Operations

## Repository Paths

Run commands from the `chopper-game` repository root.

```text
Tools/ConceptForge/build_workflows.py
Tools/ConceptForge/validate_workflows.py
Tools/ConceptForge/run_workflow.py
Tools/ConceptForge/make_turnaround_sheet.py
Tools/ConceptForge/render_turnaround_guides.py
Tools/ConceptForge/workflows/
```

The installed Comfy Desktop instance is normally:

```text
E:\ComfyUI\ComfyUI\ComfyUI
```

Its local API runs at `http://127.0.0.1:8188` while Comfy Desktop is open. If the local API is unavailable, run `Tools/ConceptForge/launch_comfy.ps1` and use `http://127.0.0.1:8189`.

## Model Requirements

Checkpoint:

```text
Juggernaut-XL-v9-RunDiffusionPhoto-v2.safetensors
```

ControlNet:

```text
SDXL\controlnet-canny-sdxl-1.0\diffusion_pytorch_model_V2.safetensors
```

Install missing models with:

```powershell
.\Tools\ConceptForge\install_model.ps1
.\Tools\ConceptForge\install_controlnet.ps1
```

Both installers target `E:\ComfyUI\ComfyUI\ComfyUI` by default. Pass `-ComfyRoot` when the installation is elsewhere.

## Install and Validate Workflows

```powershell
.\Tools\ConceptForge\install_workflows.ps1
python .\Tools\ConceptForge\validate_workflows.py --server http://127.0.0.1:8188
```

The validator checks every node type and UI link against the live ComfyUI registry. A missing model path is reported separately from graph errors.

## Generate Orthographic Guides

The neutral clay render is the preferred image-to-image guide because it gives the image model room to add the full cyberpunk material treatment.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' `
  --background Tools\PartForge\blend\Kit02.blend `
  --python Tools\ConceptForge\render_turnaround_guides.py -- --clay
```

Outputs:

```text
Tools/ConceptForge/output/turnaround_guides_clay/turnaround_front.png
Tools/ConceptForge/output/turnaround_guides_clay/turnaround_rear.png
Tools/ConceptForge/output/turnaround_guides_clay/turnaround_side.png
Tools/ConceptForge/output/turnaround_guides_clay/turnaround_top.png
```

Upload all four to ComfyUI input with the same filenames. The API form is:

```powershell
curl.exe -s -X POST `
  -F 'image=@Tools\ConceptForge\output\turnaround_guides_clay\turnaround_front.png;type=image/png;filename=turnaround_front.png' `
  -F 'type=input' -F 'overwrite=true' `
  http://127.0.0.1:8188/upload/image
```

Repeat for `rear`, `side` and `top`.

## Run Guided Turnaround

```powershell
python .\Tools\ConceptForge\run_workflow.py `
  .\Tools\ConceptForge\workflows\05_Guided_Turnaround_API.json `
  --server http://127.0.0.1:8188 `
  --output .\Tools\ConceptForge\output\turnaround_final
```

The graph returns four separate images. Do not substitute a single 2 x 2 text prompt for this step.

Combine only after visual inspection:

```powershell
python .\Tools\ConceptForge\make_turnaround_sheet.py `
  .\Tools\ConceptForge\output\turnaround_final `
  --output .\Tools\ConceptForge\examples\final_cyberpunk_turnaround.png
```

## Master and Module Workflows

```powershell
python .\Tools\ConceptForge\run_workflow.py `
  .\Tools\ConceptForge\workflows\01_Chopper_Master_Concepts_API.json `
  --server http://127.0.0.1:8188 `
  --output .\Tools\ConceptForge\output\master
```

`02_Module_Variants_API.json` and `03_Module_Swap_API.json` require `chopper_master_cutout.png` in ComfyUI input. The PNG's transparent region becomes the inpaint mask. Alpha zero is replaced. Preserve the rest of the aircraft.

## Editing Prompts and Graphs

1. Change style, slot text or graph structure in `build_workflows.py`.
2. Run `python .\Tools\ConceptForge\build_workflows.py`.
3. Run `install_workflows.ps1` to refresh Comfy Desktop.
4. Validate against the live API.
5. Run one graph through `run_workflow.py` and inspect every image.

Use `prompt_pack.json` for chassis, cockpit, tail, rotor, engine, gear, nose and pylon concepts. Keep the common keyed collar language across slots.

## Failure Diagnosis

- **Three-quarter view from a front/rear prompt:** the camera is not locked. Use workflow 05 and verify the correct guide is connected.
- **Warped or duplicated aircraft:** multiple views are being generated in one diffusion canvas. Split them into independent branches.
- **View is correct but dark or monochrome:** verify the clay guides are uploaded, the Canny node uses them, and the ControlNet is loaded. Increase material prompting before weakening geometry control.
- **ControlNet warning after installing the model:** restart Comfy Desktop or refresh its model list. Confirm `/models/controlnet` contains the nested SDXL model path.
- **No output:** check the Comfy Desktop queue and server console. `run_workflow.py` raises the ComfyUI status error when execution fails.
