"""Which processor Cycles renders and bakes on: the graphics card when there is one, else the CPU."""
import os

import bpy


def use_fastest(scene):
    """Sets the scene to the GPU and returns the name of what is used. PARTFORGE_DEVICE=CPU keeps it on the CPU.
    `--factory-startup` forgets the user's render device, so it is looked up here; a choice made in the preferences is
    respected."""
    scene.cycles.device = "CPU"
    if os.environ.get("PARTFORGE_DEVICE", "").upper() == "CPU":
        return "CPU"
    preferences = bpy.context.preferences.addons["cycles"].preferences
    before = preferences.compute_device_type
    for kind in ([before] if before != "NONE" else ["OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"]):
        try:
            preferences.compute_device_type = kind
        except TypeError:      # not offered on this system
            continue
        cards = [device for device in preferences.get_devices_for_type(kind) if device.type == kind]
        if cards:
            if before == "NONE":
                for device in cards:
                    device.use = True
            scene.cycles.device = "GPU"
            return f"{cards[0].name} ({kind})"
    preferences.compute_device_type = before
    return "CPU"
