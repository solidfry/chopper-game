# Chopper Concept Forge

This is a ComfyUI pipeline for generating a modular chopper and a family of interchangeable parts using the existing local ComfyUI installation. It targets ComfyUI **0.46.1** and uses only built-in nodes.

The system has five workflows.

1. **Master concepts** generates a complete near-future cyberpunk chopper plus four interchangeable-component exploded kit directions.
2. **Module variants** produces four contextual replacements for one selected slot. Edit the module prompt for cockpit, chassis, tail, rotor, engine, gear, nose or pylon.
3. **Module swap** paints one swappable region with an alpha mask and regenerates that module inside the existing render. The rest of the chopper is preserved by the VAE mask.

4. **Multi-view turnaround** renders front, rear, side and top as four independent images so SDXL cannot fuse neighbouring silhouettes.

5. **Guided turnaround** uses four exact orthographic PartForge renders plus an SDXL Canny ControlNet. The geometry stays locked to the guide while the model applies the full-colour cyberpunk treatment. This is the recommended workflow for production views.

The guide renders are generated directly from the existing PartForge Gunship:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' `
  --background Tools\PartForge\blend\Kit02.blend `
  --python Tools\ConceptForge\render_turnaround_guides.py -- --clay
```

This writes separate front, rear, side and top images to `output/turnaround_guides_clay`. Upload each file to ComfyUI input as `turnaround_front.png`, `turnaround_rear.png`, `turnaround_side.png` and `turnaround_top.png`. The workflow then renders one aircraft per image. The four-view sheet is assembled only after generation, so diffusion cannot merge or warp neighbouring views.

## Quick start

The UI files are already generated. To add them to the existing Comfy Desktop installation, run:

```powershell
.\install_workflows.ps1
```

Restart ComfyUI if the workflow list does not refresh, then select one of the **ChopperConceptForge** workflows. The installer targets the installed instance at `E:\ComfyUI\ComfyUI\ComfyUI` by default.

For an isolated API/test instance that keeps inputs and outputs inside this project, run:

```powershell
.\launch_comfy.ps1
```

Then open <http://127.0.0.1:8189>. This launcher uses the same installed ComfyUI Python environment, node registry and models directory.

The installed checkpoint is `Juggernaut-XL-v9-RunDiffusionPhoto-v2.safetensors`; the guided turnaround also uses `SDXL/controlnet-canny-sdxl-1.0/diffusion_pytorch_model_V2.safetensors`. Both are installed in the existing ComfyUI model folders. The model installers remain available for setting up another machine.

The same UI files can be dragged into the existing Comfy Desktop workspace from `workflows/`. The `_API.json` versions are for `/prompt` automation.

To queue an API workflow and copy its images into this folder:

```powershell
python .\run_workflow.py .\workflows\01_Chopper_Master_Concepts_API.json --output .\output
```

After running the multi-view workflow:

```powershell
python .\make_turnaround_sheet.py .\output\turnaround --output .\output\turnaround_sheet.png
```

To regenerate all six graph files after editing prompts:

```powershell
python .\build_workflows.py
```

## Recommended sequence

1. Run `01_Chopper_Master_Concepts_UI.json` with a fixed seed until the master silhouette works.
2. Save the master PNG to the pipeline input folder, add an alpha transparency mask over only the module to replace, and run `03_Module_Swap_UI.json`.
3. Before swapping a newly designed part, run `02_Module_Variants_UI.json` for that slot. Change `MODULE TO DESIGN`, its variation notes and the seed.
4. Keep the master seed fixed while exploring modules. Change the module seed or prompt to create alternatives without shifting the whole aircraft design.

Use `prompt_pack.json` as the source for slot language. Its chassis and module families match the names and attachment assumptions in `Tools/PartForge`.

## What is shared

All workflows use the same style block, negative prompt, checkpoint and SDXL sampler configuration. The prompt pack locks the attachment interface to a circular keyed collar with four load lugs and two recessed service connectors. This makes the parts look interchangeable in concept art and gives PartForge a consistent target for the next geometry pass.

The concept pipeline pushes the current art direction toward near-future cyberpunk: angular composite armour, armoured visors, dark graphite structure, red-oxide repair panels, restrained cyan system illumination, amber beacons and practical work lights. It intentionally excludes readable labels because diffusion text is unreliable. Names and slot IDs belong in filenames and the prompt pack.

## Masking guidance

The swap workflow uses `LoadImage`'s alpha as its mask, then expands the edge by 24 pixels through `VAEEncodeForInpaint`.

- Mask the whole removable envelope, including the attachment collar and any part hidden behind the module.
- Leave a small band of the surrounding chassis visible so the model has lighting and material context.
- Keep the source resolution unchanged. The masked image and output must retain the same camera and perspective.
- If the replacement drifts, lower CFG or use a tighter prompt that specifies the source's exact material and lighting.

## Validation

With the project-local ComfyUI server running, execute:

```powershell
.\validate_workflows.py
```

The validator checks every node class and graph link against the running installation's `/object_info` registry. Model files are checked separately because the pipeline intentionally supports swapping in another SDXL checkpoint.
