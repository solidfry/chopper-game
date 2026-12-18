"""Choose a render backend for this Blender process only."""
import bpy

def configure(scene):
    prefs=bpy.context.preferences.addons['cycles'].preferences
    for backend in ('OPTIX','CUDA','HIP','METAL','ONEAPI'):
        try:
            prefs.compute_device_type=backend
            prefs.refresh_devices()
        except (TypeError,RuntimeError):
            continue
        found=[d for d in prefs.devices if d.type==backend]
        if not found:
            continue
        for d in prefs.devices:
            d.use=d.type==backend
        scene.cycles.device='GPU'
        if backend=='OPTIX':
            scene.cycles.denoiser='OPTIX'
        print('Hangar Cycles',backend,[d.name for d in found],flush=True)
        return
    scene.cycles.device='CPU'
    print('No compatible Cycles accelerator detected. Using CPU.',flush=True)
