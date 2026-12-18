"""Use one orthographic camera and one Cycles lighting rig for each Gunship."""
from pathlib import Path
import sys, bpy
from mathutils import Vector, Matrix
from math import radians

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import cycles_gpu
sources={'kit02':ROOT.parents[1]/'PartForge/blend/Kit02_MaterialWorks.blend',
         'v11':ROOT.parent/'v11/gunship.blend','v12':ROOT/'gunship.blend'}
for version in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sources):
    bpy.ops.wm.open_mainfile(filepath=str(sources[version]),load_ui=False)
    scene=bpy.context.scene
    bpy.context.view_layer.update()
    forge=version=='kit02'
    # Reorient the Kit02 +Y boom to the modular +X axis. Keep metre scale.
    align=(Matrix.Rotation(radians(-90),4,'Z') @ bpy.data.objects['Show_Gunship'].matrix_world.inverted()
           if forge else Matrix.Translation((0,-36,0)))
    keep=[]
    for obj in list(scene.objects):
        if obj.type=='MESH' and not obj.hide_render and (obj.name.startswith('Show_Gunship') if forge
                else obj.name in bpy.data.collections['Gunship'].objects):
            keep.append((obj,align@obj.matrix_world))
        elif obj.type in ('LIGHT','MESH'):
            obj.hide_render=True
    assert len(keep)>=8
    for obj,world in keep:
        obj.parent=None
        obj.matrix_world=world
    scene.world=bpy.data.worlds.new('Neutral test')
    scene.world.color=(.175,.19,.21)
    def place(data,position,target):
        obj=bpy.data.objects.new('Review',data)
        scene.collection.objects.link(obj)
        obj.location=position
        obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
        return obj
    for point,energy,width in [((-4,-5,8),1500,5),((1,5,4),1400,4),((1,-6,1),375,6)]:
        light=bpy.data.lights.new('Studio','AREA')
        light.energy,light.size=energy,width
        place(light,point,(0,0,.4))
    scene.render.engine='CYCLES'
    cycles_gpu.configure(scene)
    scene.cycles.samples=12
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=2
    scene.render.film_transparent=False
    scene.render.use_compositing=False
    scene.render.resolution_x,scene.render.resolution_y=1152,648
    scene.render.resolution_percentage=100
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=0
    scene.view_settings.gamma=1
    scene.render.image_settings.file_format='JPEG'
    scene.render.image_settings.quality=97
    for label,target,direction,width in [('armour',(-2.04,0,.26),(-.59,-1,.26),5.45),
                                         ('mount',(.63,-1,.16),(.32,-1,.21),4.34)]:
        camera=place(bpy.data.cameras.new(label),Vector(target)+Vector(direction)*16,target)
        camera.data.type='ORTHO'
        camera.data.ortho_scale=width
        scene.camera=camera
        scene.render.filepath=str(ROOT/f'{version}-{label}.jpg')
        bpy.ops.render.render(write_still=True)
