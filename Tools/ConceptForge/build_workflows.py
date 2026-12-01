#!/usr/bin/env python3
"""Build the Chopper Concept Forge ComfyUI workflow files.

The generated UI workflows use only nodes shipped with ComfyUI 0.46.1.  Keep
this script as the source of truth and rerun it after changing a prompt or the
model required by the pipeline.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable


HERE = Path(__file__).resolve().parent
WORKFLOW_DIR = HERE / "workflows"
RUNTIME_WORKFLOW_DIR = HERE / "runtime" / "user" / "default" / "workflows" / "ChopperConceptForge"

MODEL_NAME = "Juggernaut-XL-v9-RunDiffusionPhoto-v2.safetensors"
MODEL_URL = (
    "https://huggingface.co/RunDiffusion/Juggernaut-XL-v9/resolve/main/"
    "Juggernaut-XL_v9_RunDiffusionPhoto_v2.safetensors?download=true"
)
CONTROLNET_NAME = "SDXL\\controlnet-canny-sdxl-1.0\\diffusion_pytorch_model_V2.safetensors"
CONTROLNET_URL = "https://huggingface.co/xinsir/controlnet-canny-sdxl-1.0/resolve/main/diffusion_pytorch_model_V2.safetensors"

STYLE = (
    "near-future cyberpunk military helicopter concept design, one cohesive modular aircraft, "
    "high-tech combat machine built from interchangeable armoured pods and exposed structural spines, "
    "brutal angular hard-surface forms with clean softened chamfers, sculpted carbon-composite armour, "
    "dark graphite and gunmetal bodywork, red-oxide replacement panels, brushed titanium linkages, "
    "flush access hatches, integrated cooling channels, protected cable buses, compact sensor arrays, "
    "restrained functional cyan emissive vents and connectors, amber warning beacons, low chisel nose, "
    "armoured low-glare cockpit visor, practical military hardware, subtle wear around service edges, "
    "shared illuminated keyed mounting collars, industrial design concept art, crisp readable silhouette, "
    "physically plausible rotor mechanics, no readable text, no logos, no decorative neon strips, "
    "no magical glowing energy aura"
)

NEGATIVE = (
    "low quality, blurry, flat lighting, toy, plastic, friendly cartoon, clean sci-fi spaceship, "
    "smooth bubble car, ornamental neon, duplicate aircraft, malformed rotor, floating parts, "
    "impossible structure, broken symmetry, clipped silhouette, one-piece welded airframe, "
    "rust bucket, antique machinery, primitive exposed wire tangle, fantasy magic, energy aura, "
    "two aircraft, multiple aircraft, overlapping helicopters, duplicated helicopter, view sheet, "
    "contact sheet, warped geometry, fused parts, hangar clutter, photo background, text, watermark, "
    "logo, UI, labels, numbers, callouts, collage border"
)

MASTER_PROMPT = (
    f"{STYLE}. Full completed combat chopper as a modular kit, clean orthographic three-quarter "
    "product render isolated on a seamless warm-grey studio background with no hangar and no props. "
    "Slight exploded-view spacing at the primary couplings so the cockpit pod, central chassis core, "
    "slab tail assembly, five-blade rotor, engine nacelles, landing gear and nose weapon are "
    "unmistakably bolt-on modules. Every keyed collar, service connector and structural hardpoint is "
    "visible. The aircraft must read as designed for swapping complete assemblies, with a practical "
    "gunship silhouette, balanced camera framing, soft studio key light and restrained amber rim light."
)

EXPLODED_PROMPT = (
    f"{STYLE}. Orthographic exploded-view technical illustration of one complete modular attack "
    "helicopter kit on a clean cool-grey studio background. Separate the aircraft along one central "
    "structural spine. The detachable armoured cockpit pod floats in front, followed by the angular "
    "chassis core, slab tail boom and rotor assembly, with twin engine nacelles above the wings and "
    "landing gear beneath the belly. Every major assembly has visible shared keyed collars, service "
    "connectors, structural rails and bolt-on hardpoints. Cyan light appears only in sensor lenses, "
    "cooling slots and module status marks. Amber appears only in warning beacons and rotor tips. "
    "The parts form one coherent exploded assembly with consistent spacing and camera perspective. "
    "No environment, no floating debris, no second aircraft, no text, no labels, no callout lines."
)

TURNAROUND_COMMON = (
    f"{STYLE}. Product-design orthographic render of ONE complete modular combat chopper on a plain "
    "seamless cool-grey studio background. Dark graphite armoured tandem cockpit, two round shoulder "
    "engine intakes, five-blade main rotor, long flat slab tail boom with tail rotor, pistol-grip nose "
    "sensor and minigun, retractable landing gear. Restrained cyan sensor lines and amber rotor tips. "
    "Centered, entire aircraft inside the frame with generous margin, no perspective distortion, "
    "no labels, no arrows, no callouts, no second aircraft."
)

VIEW_PROMPTS = {
    "front": f"{TURNAROUND_COMMON} Exact FRONT ELEVATION, nose pointing toward the viewer, perfectly symmetrical aircraft.",
    "rear": f"{TURNAROUND_COMMON} Exact REAR ELEVATION, tail pointing toward the viewer, perfectly symmetrical aircraft.",
    "side": f"{TURNAROUND_COMMON} Exact LEFT SIDE PROFILE, flat orthographic elevation, nose pointing left, rotor blades visible above the aircraft.",
    "top": f"{TURNAROUND_COMMON} Exact TOP PLAN VIEW looking straight down, nose pointing to the top edge, rotor blades clearly separated from the fuselage.",
}

GUIDED_STYLE = (
    "full-colour near-future cyberpunk production concept render of this exact modular military "
    "helicopter, preserve the source orthographic silhouette, mechanical proportions, rotor layout, "
    "hardpoint positions and complete aircraft framing. Replace the dark preview materials with "
    "clearly readable sculpted graphite and gunmetal composite armour, oxide-red service panels, "
    "brushed titanium linkages, protected cable buses, flush access hatches and compact sensors. "
    "Use bright three-point studio lighting, strong material separation, restrained functional cyan "
    "emissive vents and amber warning lights. The aircraft must be cleanly visible against a medium "
    "grey background with no crushed blacks. Practical military hardware, subtle service wear, "
    "physically plausible mechanics, no readable text, no logos, no extra aircraft."
)

GUIDED_VIEWS = {
    "front": f"{GUIDED_STYLE}. Exact straight-on FRONT elevation. Preserve the reference camera and symmetry.",
    "rear": f"{GUIDED_STYLE}. Exact straight-on REAR elevation. Preserve the reference camera and symmetry.",
    "side": f"{GUIDED_STYLE}. Exact flat LEFT SIDE PROFILE. Preserve the reference camera and full rotor span.",
    "top": f"{GUIDED_STYLE}. Exact TOP-DOWN orthographic plan view. Preserve the reference camera and rotor plan.",
}

VARIANT_PROMPT = (
    f"{STYLE}. Replace only the transparent masked module on this exact helicopter. MODULE TO DESIGN: "
    "a near-future cyberpunk cockpit pod with a low armoured tandem visor, narrow cyan-lit sensor "
    "slits, faceted carbon cheek panels, protected lenses and a keyed rear mounting collar. Preserve "
    "the canonical attachment envelope and forward-facing axis. Match the source image's camera, "
    "scale, perspective, lighting direction, material response and pixel sharpness. Meet the adjacent "
    "chassis at the same structural seam. Preserve all unmasked pixels, every other module, the pose, "
    "framing and background exactly. No labels, no text and no second aircraft."
)

SWAP_PROMPT = (
    f"{STYLE}. Replace only the transparent masked region with an alternate cockpit module for this "
    "exact helicopter. New part: a low-profile cyberpunk armoured tandem cockpit with sculpted "
    "carbon cheek armour, two narrow cyan-lit visor slits, protected sensor lenses and a keyed rear "
    "mounting collar. "
    "Match the source image's camera, scale, perspective, focal length, lighting direction, paint wear, "
    "material response and pixel sharpness. The replacement must meet the surrounding chassis at the "
    "same structural seam. Preserve all unmasked pixels, all other modules, the pose, framing and "
    "background exactly."
)


def clip_prompt(prompt: str) -> dict[str, Any]:
    return {
        "class_type": "CLIPTextEncode",
        "inputs": {
            "text": prompt,
            "clip": ["1", 1],
        },
    }


def checkpoint() -> dict[str, Any]:
    return {
        "class_type": "CheckpointLoaderSimple",
        "inputs": {"ckpt_name": MODEL_NAME},
        "_meta": {"title": "SDXL concept-art checkpoint"},
    }


def sampler(
    *,
    seed: int,
    positive: str,
    negative: str,
    latent: str,
    steps: int = 28,
    cfg: float = 5.5,
) -> dict[str, Any]:
    return {
        "class_type": "KSampler",
        "inputs": {
            "seed": seed,
            "steps": steps,
            "cfg": cfg,
            "sampler_name": "dpmpp_2m",
            "scheduler": "karras",
            "denoise": 1.0,
            "model": ["1", 0],
            "positive": [positive, 0],
            "negative": [negative, 0],
            "latent_image": [latent, 0],
        },
        "_meta": {"title": "Concept sampler"},
    }


def empty_latent(width: int, height: int, batch: int = 1) -> dict[str, Any]:
    return {
        "class_type": "EmptyLatentImage",
        "inputs": {"width": width, "height": height, "batch_size": batch},
        "_meta": {"title": f"Latent {width}x{height} x{batch}"},
    }


def decode(samples: str) -> dict[str, Any]:
    return {
        "class_type": "VAEDecode",
        "inputs": {"samples": [samples, 0], "vae": ["1", 2]},
        "_meta": {"title": "Decode concept"},
    }


def load_image(filename: str) -> dict[str, Any]:
    return {
        "class_type": "LoadImage",
        "inputs": {"image": filename},
        "_meta": {"title": f"Guide: {filename}"},
    }


def save(images: str, prefix: str) -> dict[str, Any]:
    return {
        "class_type": "SaveImage",
        "inputs": {"images": [images, 0], "filename_prefix": prefix},
        "_meta": {"title": "Save concept"},
    }


def master_api() -> dict[str, Any]:
    return {
        "1": checkpoint(),
        "2": clip_prompt(NEGATIVE),
        "3": clip_prompt(MASTER_PROMPT),
        "4": empty_latent(1344, 896),
        "5": sampler(seed=726031, positive="3", negative="2", latent="4"),
        "6": decode("5"),
        "7": save("6", "ChopperConceptForge/01_master"),
        "8": clip_prompt(EXPLODED_PROMPT),
        "9": empty_latent(1344, 896, batch=4),
        "10": sampler(seed=726032, positive="8", negative="2", latent="9"),
        "11": decode("10"),
        "12": save("11", "ChopperConceptForge/01_exploded"),
    }


def variants_api() -> dict[str, Any]:
    workflow = {
        "1": checkpoint(),
        "2": clip_prompt(NEGATIVE),
        "3": clip_prompt(VARIANT_PROMPT),
        "4": {
            "class_type": "LoadImage",
            "inputs": {"image": "chopper_master_cutout.png"},
            "_meta": {"title": "Master with transparent swap-zone mask"},
        },
        "5": {
            "class_type": "VAEEncodeForInpaint",
            "inputs": {
                "pixels": ["4", 0],
                "vae": ["1", 2],
                "mask": ["4", 1],
                "grow_mask_by": 24,
            },
            "_meta": {"title": "Encode masked module"},
        },
    }
    for index in range(4):
        sampler_id = str(6 + index)
        decode_id = str(10 + index)
        save_id = str(14 + index)
        workflow[sampler_id] = sampler(
            seed=726041 + index,
            positive="3",
            negative="2",
            latent="5",
        )
        workflow[decode_id] = decode(sampler_id)
        workflow[save_id] = save(decode_id, f"ChopperConceptForge/02_module_variants/{index + 1:02d}")
    return workflow


def swap_api() -> dict[str, Any]:
    return {
        "1": checkpoint(),
        "2": clip_prompt(NEGATIVE),
        "3": clip_prompt(SWAP_PROMPT),
        "4": {
            "class_type": "LoadImage",
            "inputs": {"image": "chopper_master_cutout.png"},
            "_meta": {"title": "Master with transparent swap-zone mask"},
        },
        "5": {
            "class_type": "VAEEncodeForInpaint",
            "inputs": {
                "pixels": ["4", 0],
                "vae": ["1", 2],
                "mask": ["4", 1],
                "grow_mask_by": 24,
            },
            "_meta": {"title": "Encode masked module"},
        },
        "6": sampler(seed=726051, positive="3", negative="2", latent="5"),
        "7": decode("6"),
        "8": save("7", "ChopperConceptForge/03_module_swap"),
    }


def turnaround_api() -> dict[str, Any]:
    workflow = {
        "1": checkpoint(),
        "2": clip_prompt(NEGATIVE),
    }
    view_sizes = {
        "front": (1024, 1024),
        "rear": (1024, 1024),
        "side": (1536, 768),
        "top": (1024, 1024),
    }
    next_id = 3
    for index, (name, prompt) in enumerate(VIEW_PROMPTS.items()):
        prompt_id = str(next_id)
        latent_id = str(next_id + 1)
        sampler_id = str(next_id + 2)
        decode_id = str(next_id + 3)
        save_id = str(next_id + 4)
        width, height = view_sizes[name]
        workflow[prompt_id] = clip_prompt(prompt)
        workflow[latent_id] = empty_latent(width, height)
        workflow[sampler_id] = sampler(
            seed=726061,
            positive=prompt_id,
            negative="2",
            latent=latent_id,
        )
        workflow[decode_id] = decode(sampler_id)
        workflow[save_id] = save(decode_id, f"ChopperConceptForge/04_turnaround/{name}")
        next_id += 5
    return workflow


def guided_turnaround_api() -> dict[str, Any]:
    workflow = {
        "1": checkpoint(),
        "2": clip_prompt(NEGATIVE),
        "3": {
            "class_type": "ControlNetLoader",
            "inputs": {"control_net_name": CONTROLNET_NAME},
            "_meta": {"title": "SDXL Canny geometry lock"},
        },
    }
    next_id = 4
    for name, prompt in GUIDED_VIEWS.items():
        load_id = str(next_id)
        prompt_id = str(next_id + 1)
        latent_id = str(next_id + 2)
        canny_id = str(next_id + 3)
        control_id = str(next_id + 4)
        sampler_id = str(next_id + 5)
        decode_id = str(next_id + 6)
        grade_id = str(next_id + 7)
        save_id = str(next_id + 8)
        view_sizes = {
            "front": (1024, 1024),
            "rear": (1024, 1024),
            "side": (1536, 768),
            "top": (1024, 1024),
        }
        width, height = view_sizes[name]
        workflow[load_id] = load_image(f"turnaround_{name}.png")
        workflow[prompt_id] = clip_prompt(prompt)
        workflow[latent_id] = empty_latent(width, height)
        workflow[canny_id] = {
            "class_type": "Canny",
            "inputs": {
                "image": [load_id, 0],
                "low_threshold": 0.20,
                "high_threshold": 0.55,
            },
            "_meta": {"title": f"Canny {name} silhouette"},
        }
        workflow[control_id] = {
            "class_type": "ControlNetApplyAdvanced",
            "inputs": {
                "positive": [prompt_id, 0],
                "negative": ["2", 0],
                "control_net": ["3", 0],
                "image": [canny_id, 0],
                "strength": 1.25,
                "start_percent": 0.0,
                "end_percent": 0.92,
                "vae": ["1", 2],
            },
            "_meta": {"title": f"Lock {name} orthographic geometry"},
        }
        workflow[sampler_id] = {
            "class_type": "KSampler",
            "inputs": {
                "seed": 726081,
                "steps": 30,
                "cfg": 6.5,
                "sampler_name": "dpmpp_2m",
                "scheduler": "karras",
                "denoise": 1.0,
                "model": ["1", 0],
                "positive": [control_id, 0],
                "negative": [control_id, 1],
                "latent_image": [latent_id, 0],
            },
            "_meta": {"title": f"Style {name} view"},
        }
        workflow[decode_id] = decode(sampler_id)
        workflow[grade_id] = {
            "class_type": "AdjustBrightness",
            "inputs": {"images": [decode_id, 0], "factor": 1.35},
            "_meta": {"title": f"Lift {name} presentation"},
        }
        workflow[save_id] = save(grade_id, f"ChopperConceptForge/05_guided_turnaround/{name}")
        next_id += 9
    return workflow


def ui_node(
    node_id: int,
    node_type: str,
    title: str,
    pos: tuple[int, int],
    size: tuple[int, int],
    widgets: list[Any],
    inputs: Iterable[tuple[str, str]] = (),
    outputs: Iterable[tuple[str, str]] = (),
) -> dict[str, Any]:
    properties: dict[str, Any] = {
        "Node name for S&R": node_type,
        "cnr_id": "comfy-core",
        "ver": "0.46.1",
    }
    if node_type == "CheckpointLoaderSimple":
        properties["models"] = [
            {"name": MODEL_NAME, "url": MODEL_URL, "directory": "checkpoints"}
        ]
    if node_type == "ControlNetLoader":
        properties["models"] = [
            {"name": CONTROLNET_NAME, "url": CONTROLNET_URL, "directory": "controlnet"}
        ]
    return {
        "id": node_id,
        "type": node_type,
        "title": title,
        "pos": list(pos),
        "size": list(size),
        "flags": {},
        "order": 0,
        "mode": 0,
        "inputs": [
            {"name": name, "type": value_type, "link": None}
            for name, value_type in inputs
        ],
        "outputs": [
            {"name": name, "type": value_type, "slot_index": index, "links": []}
            for index, (name, value_type) in enumerate(outputs)
        ],
        "properties": properties,
        "widgets_values": widgets,
    }


def assign_links(
    nodes: list[dict[str, Any]],
    links: list[tuple[int, int, int, int]],
) -> list[list[Any]]:
    """Attach graph links to UI input/output records.

    Each tuple is (origin_id, origin_slot, target_id, target_input_slot).
    """
    by_id = {node["id"]: node for node in nodes}
    encoded_links: list[list[Any]] = []
    for link_id, (origin_id, origin_slot, target_id, target_slot) in enumerate(links, 1):
        origin = by_id[origin_id]
        target = by_id[target_id]
        link_type = origin["outputs"][origin_slot]["type"]
        target_input = target["inputs"][target_slot]
        origin["outputs"][origin_slot]["links"].append(link_id)
        target_input["link"] = link_id
        encoded_links.append([link_id, origin_id, origin_slot, target_id, target_slot, link_type])
    return encoded_links


def finalize_ui(nodes: list[dict[str, Any]], links: list[list[Any]]) -> dict[str, Any]:
    # A stable topological order is enough for the frontend. The graph itself
    # determines execution order.
    for order, node in enumerate(nodes):
        node["order"] = order
    return {
        "id": "00000000-0000-0000-0000-000000000000",
        "revision": 0,
        "last_node_id": max(node["id"] for node in nodes),
        "last_link_id": max((link[0] for link in links), default=0),
        "nodes": nodes,
        "links": links,
        "groups": [],
        "config": {},
        "extra": {
            "ds": {"scale": 0.72, "offset": [80, 80]},
            "concept_forge": {
                "version": 1,
                "comfyui": "0.46.1",
                "checkpoint": MODEL_NAME,
            },
        },
        "version": 0.4,
    }


def master_ui() -> dict[str, Any]:
    nodes = [
        ui_node(1, "CheckpointLoaderSimple", "SDXL concept-art checkpoint", (40, 60), (340, 110), [MODEL_NAME], outputs=[("MODEL", "MODEL"), ("CLIP", "CLIP"), ("VAE", "VAE")]),
        ui_node(2, "CLIPTextEncode", "Shared negative", (40, 230), (420, 230), [NEGATIVE], inputs=[("clip", "CLIP")], outputs=[("CONDITIONING", "CONDITIONING")]),
        ui_node(3, "CLIPTextEncode", "MASTER CHOPPER PROMPT", (500, 50), (620, 310), [MASTER_PROMPT], inputs=[("clip", "CLIP")], outputs=[("CONDITIONING", "CONDITIONING")]),
        ui_node(4, "EmptyLatentImage", "Master latent", (40, 520), (300, 120), [1344, 896, 1], outputs=[("LATENT", "LATENT")]),
        ui_node(5, "KSampler", "Generate master", (1160, 40), (320, 310), [726031, "randomize", 28, 5.5, "dpmpp_2m", "karras", 1.0], inputs=[("model", "MODEL"), ("positive", "CONDITIONING"), ("negative", "CONDITIONING"), ("latent_image", "LATENT")], outputs=[("LATENT", "LATENT")]),
        ui_node(6, "VAEDecode", "Decode master", (1520, 40), (220, 100), [], inputs=[("samples", "LATENT"), ("vae", "VAE")], outputs=[("IMAGE", "IMAGE")]),
        ui_node(7, "SaveImage", "Save master", (1780, 40), (320, 420), ["ChopperConceptForge/01_master"], inputs=[("images", "IMAGE")]),
        ui_node(8, "CLIPTextEncode", "CYBERPUNK EXPLODED KIT PROMPT", (500, 430), (620, 390), [EXPLODED_PROMPT], inputs=[("clip", "CLIP")], outputs=[("CONDITIONING", "CONDITIONING")]),
        ui_node(9, "EmptyLatentImage", "Four exploded variants", (40, 850), (300, 120), [1344, 896, 4], outputs=[("LATENT", "LATENT")]),
        ui_node(10, "KSampler", "Generate exploded kit", (1160, 420), (320, 310), [726032, "fixed", 28, 5.5, "dpmpp_2m", "karras", 1.0], inputs=[("model", "MODEL"), ("positive", "CONDITIONING"), ("negative", "CONDITIONING"), ("latent_image", "LATENT")], outputs=[("LATENT", "LATENT")]),
        ui_node(11, "VAEDecode", "Decode exploded kit", (1520, 420), (220, 100), [], inputs=[("samples", "LATENT"), ("vae", "VAE")], outputs=[("IMAGE", "IMAGE")]),
        ui_node(12, "SaveImage", "Save exploded kit", (1780, 420), (320, 420), ["ChopperConceptForge/01_exploded"], inputs=[("images", "IMAGE")]),
    ]
    links = assign_links(nodes, [
        (1, 0, 5, 0),
        (1, 1, 2, 0),
        (1, 1, 3, 0),
        (1, 1, 8, 0),
        (2, 0, 5, 2),
        (3, 0, 5, 1),
        (4, 0, 5, 3),
        (5, 0, 6, 0),
        (1, 2, 6, 1),
        (6, 0, 7, 0),
        (8, 0, 10, 1),
        (2, 0, 10, 2),
        (9, 0, 10, 3),
        (1, 0, 10, 0),
        (10, 0, 11, 0),
        (1, 2, 11, 1),
        (11, 0, 12, 0),
    ])
    return finalize_ui(nodes, links)


def variants_ui() -> dict[str, Any]:
    nodes = [
        ui_node(1, "CheckpointLoaderSimple", "SDXL concept-art checkpoint", (40, 60), (340, 110), [MODEL_NAME], outputs=[("MODEL", "MODEL"), ("CLIP", "CLIP"), ("VAE", "VAE")]),
        ui_node(2, "CLIPTextEncode", "Shared negative", (40, 220), (420, 230), [NEGATIVE], inputs=[("clip", "CLIP")], outputs=[("CONDITIONING", "CONDITIONING")]),
        ui_node(3, "CLIPTextEncode", "MODULE VARIANT PROMPT", (500, 40), (660, 410), [VARIANT_PROMPT], inputs=[("clip", "CLIP")], outputs=[("CONDITIONING", "CONDITIONING")]),
        ui_node(4, "LoadImage", "SOURCE + TRANSPARENT SWAP MASK", (40, 510), (360, 460), ["chopper_master_cutout.png"], outputs=[("IMAGE", "IMAGE"), ("MASK", "MASK")]),
        ui_node(5, "VAEEncodeForInpaint", "Encode masked module", (470, 530), (300, 130), [24], inputs=[("pixels", "IMAGE"), ("vae", "VAE"), ("mask", "MASK")], outputs=[("LATENT", "LATENT")]),
    ]
    graph_links = [
        (1, 1, 2, 0),
        (1, 1, 3, 0),
        (4, 0, 5, 0),
        (1, 2, 5, 1),
        (4, 1, 5, 2),
    ]
    for index in range(4):
        sampler_id = 6 + index
        decode_id = 10 + index
        save_id = 14 + index
        nodes.extend([
            ui_node(sampler_id, "KSampler", f"Replacement {index + 1}", (870, 40 + index * 390), (320, 310), [726041 + index, "fixed", 28, 5.5, "dpmpp_2m", "karras", 1.0], inputs=[("model", "MODEL"), ("positive", "CONDITIONING"), ("negative", "CONDITIONING"), ("latent_image", "LATENT")], outputs=[("LATENT", "LATENT")]),
            ui_node(decode_id, "VAEDecode", f"Decode replacement {index + 1}", (1230, 40 + index * 390), (220, 100), [], inputs=[("samples", "LATENT"), ("vae", "VAE")], outputs=[("IMAGE", "IMAGE")]),
            ui_node(save_id, "SaveImage", f"Save replacement {index + 1}", (1490, 40 + index * 390), (320, 420), [f"ChopperConceptForge/02_module_variants/{index + 1:02d}"], inputs=[("images", "IMAGE")]),
        ])
        graph_links.extend([
            (1, 0, sampler_id, 0),
            (3, 0, sampler_id, 1),
            (2, 0, sampler_id, 2),
            (5, 0, sampler_id, 3),
            (sampler_id, 0, decode_id, 0),
            (1, 2, decode_id, 1),
            (decode_id, 0, save_id, 0),
        ])
    links = assign_links(nodes, graph_links)
    return finalize_ui(nodes, links)


def swap_ui() -> dict[str, Any]:
    nodes = [
        ui_node(1, "CheckpointLoaderSimple", "SDXL concept-art checkpoint", (40, 60), (340, 110), [MODEL_NAME], outputs=[("MODEL", "MODEL"), ("CLIP", "CLIP"), ("VAE", "VAE")]),
        ui_node(2, "CLIPTextEncode", "Shared negative", (40, 220), (420, 230), [NEGATIVE], inputs=[("clip", "CLIP")], outputs=[("CONDITIONING", "CONDITIONING")]),
        ui_node(3, "CLIPTextEncode", "REPLACEMENT MODULE PROMPT", (500, 40), (660, 450), [SWAP_PROMPT], inputs=[("clip", "CLIP")], outputs=[("CONDITIONING", "CONDITIONING")]),
        ui_node(4, "LoadImage", "SOURCE + TRANSPARENT SWAP MASK", (40, 510), (360, 460), ["chopper_master_cutout.png"], outputs=[("IMAGE", "IMAGE"), ("MASK", "MASK")]),
        ui_node(5, "VAEEncodeForInpaint", "Encode masked module", (470, 530), (300, 130), [24], inputs=[("pixels", "IMAGE"), ("vae", "VAE"), ("mask", "MASK")], outputs=[("LATENT", "LATENT")]),
        ui_node(6, "KSampler", "Generate replacement", (1200, 40), (320, 310), [726051, "randomize", 28, 5.5, "dpmpp_2m", "karras", 1.0], inputs=[("model", "MODEL"), ("positive", "CONDITIONING"), ("negative", "CONDITIONING"), ("latent_image", "LATENT")], outputs=[("LATENT", "LATENT")]),
        ui_node(7, "VAEDecode", "Decode swapped chopper", (1560, 40), (220, 100), [], inputs=[("samples", "LATENT"), ("vae", "VAE")], outputs=[("IMAGE", "IMAGE")]),
        ui_node(8, "SaveImage", "Save swapped chopper", (1820, 40), (320, 420), ["ChopperConceptForge/03_module_swap"], inputs=[("images", "IMAGE")]),
    ]
    links = assign_links(nodes, [
        (1, 1, 2, 0),
        (1, 1, 3, 0),
        (1, 0, 6, 0),
        (3, 0, 6, 1),
        (2, 0, 6, 2),
        (4, 0, 5, 0),
        (1, 2, 5, 1),
        (4, 1, 5, 2),
        (5, 0, 6, 3),
        (6, 0, 7, 0),
        (1, 2, 7, 1),
        (7, 0, 8, 0),
    ])
    return finalize_ui(nodes, links)


def turnaround_ui() -> dict[str, Any]:
    nodes = [
        ui_node(1, "CheckpointLoaderSimple", "SDXL concept-art checkpoint", (40, 60), (340, 110), [MODEL_NAME], outputs=[("MODEL", "MODEL"), ("CLIP", "CLIP"), ("VAE", "VAE")]),
        ui_node(2, "CLIPTextEncode", "Shared negative", (40, 220), (420, 230), [NEGATIVE], inputs=[("clip", "CLIP")], outputs=[("CONDITIONING", "CONDITIONING")]),
    ]
    graph_links = [
        (1, 1, 2, 0),
    ]
    view_sizes = {
        "front": (1024, 1024),
        "rear": (1024, 1024),
        "side": (1536, 768),
        "top": (1024, 1024),
    }
    next_id = 3
    for index, (name, prompt) in enumerate(VIEW_PROMPTS.items()):
        column = index % 2
        row = index // 2
        x = 40 + column * 780
        y = 570 + row * 760
        prompt_id = next_id
        latent_id = next_id + 1
        sampler_id = next_id + 2
        decode_id = next_id + 3
        save_id = next_id + 4
        width, height = view_sizes[name]
        nodes.extend([
            ui_node(prompt_id, "CLIPTextEncode", f"{name.upper()} VIEW PROMPT", (x, y), (660, 360), [prompt], inputs=[("clip", "CLIP")], outputs=[("CONDITIONING", "CONDITIONING")]),
            ui_node(latent_id, "EmptyLatentImage", f"{name} latent", (x, y + 400), (300, 120), [width, height, 1], outputs=[("LATENT", "LATENT")]),
            ui_node(sampler_id, "KSampler", f"Generate {name}", (x + 700, y + 40), (320, 310), [726061, "fixed", 28, 5.5, "dpmpp_2m", "karras", 1.0], inputs=[("model", "MODEL"), ("positive", "CONDITIONING"), ("negative", "CONDITIONING"), ("latent_image", "LATENT")], outputs=[("LATENT", "LATENT")]),
            ui_node(decode_id, "VAEDecode", f"Decode {name}", (x + 1060, y + 40), (220, 100), [], inputs=[("samples", "LATENT"), ("vae", "VAE")], outputs=[("IMAGE", "IMAGE")]),
            ui_node(save_id, "SaveImage", f"Save {name}", (x + 1320, y + 40), (320, 420), [f"ChopperConceptForge/04_turnaround/{name}"], inputs=[("images", "IMAGE")]),
        ])
        graph_links.extend([
            (1, 1, prompt_id, 0),
            (1, 0, sampler_id, 0),
            (prompt_id, 0, sampler_id, 1),
            (2, 0, sampler_id, 2),
            (latent_id, 0, sampler_id, 3),
            (sampler_id, 0, decode_id, 0),
            (1, 2, decode_id, 1),
            (decode_id, 0, save_id, 0),
        ])
        next_id += 5
    links = assign_links(nodes, graph_links)
    return finalize_ui(nodes, links)


def guided_turnaround_ui() -> dict[str, Any]:
    nodes = [
        ui_node(1, "CheckpointLoaderSimple", "SDXL concept-art checkpoint", (40, 60), (340, 110), [MODEL_NAME], outputs=[("MODEL", "MODEL"), ("CLIP", "CLIP"), ("VAE", "VAE")]),
        ui_node(2, "CLIPTextEncode", "Shared negative", (40, 220), (420, 230), [NEGATIVE], inputs=[("clip", "CLIP")], outputs=[("CONDITIONING", "CONDITIONING")]),
        ui_node(3, "ControlNetLoader", "SDXL Canny geometry lock", (40, 500), (420, 100), [CONTROLNET_NAME], outputs=[("CONTROL_NET", "CONTROL_NET")]),
    ]
    graph_links = [(1, 1, 2, 0)]
    next_id = 4
    for index, (name, prompt) in enumerate(GUIDED_VIEWS.items()):
        column = index % 2
        row = index // 2
        x = 40 + column * 840
        y = 700 + row * 1040
        load_id = next_id
        prompt_id = next_id + 1
        latent_id = next_id + 2
        canny_id = next_id + 3
        control_id = next_id + 4
        sampler_id = next_id + 5
        decode_id = next_id + 6
        grade_id = next_id + 7
        save_id = next_id + 8
        view_sizes = {
            "front": (1024, 1024),
            "rear": (1024, 1024),
            "side": (1536, 768),
            "top": (1024, 1024),
        }
        width, height = view_sizes[name]
        nodes.extend([
            ui_node(load_id, "LoadImage", f"{name.upper()} GUIDE", (x, y), (340, 420), [f"turnaround_{name}.png"], outputs=[("IMAGE", "IMAGE"), ("MASK", "MASK")]),
            ui_node(prompt_id, "CLIPTextEncode", f"{name.upper()} STYLE PROMPT", (x + 330, y), (620, 330), [prompt], inputs=[("clip", "CLIP")], outputs=[("CONDITIONING", "CONDITIONING")]),
            ui_node(latent_id, "EmptyLatentImage", f"{name} canvas", (x + 330, y + 370), (280, 120), [width, height, 1], outputs=[("LATENT", "LATENT")]),
            ui_node(canny_id, "Canny", f"Canny {name}", (x, y + 470), (280, 130), [0.20, 0.55], inputs=[("image", "IMAGE")], outputs=[("IMAGE", "IMAGE")]),
            ui_node(control_id, "ControlNetApplyAdvanced", f"Lock {name} geometry", (x + 340, y + 520), (330, 220), [1.25, 0.0, 0.92], inputs=[("positive", "CONDITIONING"), ("negative", "CONDITIONING"), ("control_net", "CONTROL_NET"), ("image", "IMAGE"), ("vae", "VAE")], outputs=[("positive", "CONDITIONING"), ("negative", "CONDITIONING")]),
            ui_node(sampler_id, "KSampler", f"Style {name}", (x + 1040, y), (320, 310), [726081, "fixed", 30, 6.5, "dpmpp_2m", "karras", 1.0], inputs=[("model", "MODEL"), ("positive", "CONDITIONING"), ("negative", "CONDITIONING"), ("latent_image", "LATENT")], outputs=[("LATENT", "LATENT")]),
            ui_node(decode_id, "VAEDecode", f"Decode {name}", (x + 1400, y), (220, 100), [], inputs=[("samples", "LATENT"), ("vae", "VAE")], outputs=[("IMAGE", "IMAGE")]),
            ui_node(grade_id, "AdjustBrightness", f"Lift {name} presentation", (x + 1660, y), (280, 100), [1.35], inputs=[("images", "IMAGE")], outputs=[("IMAGE", "IMAGE")]),
            ui_node(save_id, "SaveImage", f"Save {name}", (x + 1980, y), (320, 420), [f"ChopperConceptForge/05_guided_turnaround/{name}"], inputs=[("images", "IMAGE")]),
        ])
        graph_links.extend([
            (1, 1, prompt_id, 0),
            (load_id, 0, canny_id, 0),
            (prompt_id, 0, control_id, 0),
            (2, 0, control_id, 1),
            (3, 0, control_id, 2),
            (canny_id, 0, control_id, 3),
            (1, 2, control_id, 4),
            (1, 0, sampler_id, 0),
            (control_id, 0, sampler_id, 1),
            (control_id, 1, sampler_id, 2),
            (latent_id, 0, sampler_id, 3),
            (sampler_id, 0, decode_id, 0),
            (1, 2, decode_id, 1),
            (decode_id, 0, grade_id, 0),
            (grade_id, 0, save_id, 0),
        ])
        next_id += 9
    links = assign_links(nodes, graph_links)
    return finalize_ui(nodes, links)


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    workflows = {
        "01_Chopper_Master_Concepts_UI.json": master_ui(),
        "02_Module_Variants_UI.json": variants_ui(),
        "03_Module_Swap_UI.json": swap_ui(),
        "04_Multi_View_Turnaround_UI.json": turnaround_ui(),
        "05_Guided_Turnaround_UI.json": guided_turnaround_ui(),
        "01_Chopper_Master_Concepts_API.json": master_api(),
        "02_Module_Variants_API.json": variants_api(),
        "03_Module_Swap_API.json": swap_api(),
        "04_Multi_View_Turnaround_API.json": turnaround_api(),
        "05_Guided_Turnaround_API.json": guided_turnaround_api(),
    }
    for name, data in workflows.items():
        write_json(WORKFLOW_DIR / name, data)
        if name.endswith("_UI.json"):
            write_json(RUNTIME_WORKFLOW_DIR / name, data)
    print(f"Wrote {len(workflows)} workflows to {WORKFLOW_DIR}")
    print(f"Installed UI workflows in {RUNTIME_WORKFLOW_DIR}")


if __name__ == "__main__":
    main()
