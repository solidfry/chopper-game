"""Render the packed Corvid materials independently of the browser. No scene writes."""
from pathlib import Path
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import cycles_gpu
glazing='--glass' in sys.argv
if glazing:
    HERE=HERE.parent/'v12'
shots=[
        ('gunship','Gunship',2,(.62,1.42,.06),(.34,1,.19),3.86),
        ('lifter','Lifter',2,(-3.18,.48,.17),(-.69,1,.29),4.96),
        ('gunship','Lance',0,(-2.19,.53,.29),(-.37,1,.215),3.95),
        ('scout','Scout',2,(-2.03,.48,.32),(-.35,1,.15),3.46)]
if glazing:
    shots=[('scout','Wisp',0,(-2.04,.45,.35),(-.74,1,.23),3.55),
           ('gunship','Harrow',3,(-2.47,.42,.42),(-.74,1,.23),4.3),
           ('assault','Citadel',3,(-2.43,.64,.5),(-.74,1,.23),4.13),
           ('lifter','Cargo',3,(-3.19,.7,.32),(-.74,1,.23),4.32)]
for cls,name,row,center,offset,width in shots:
    bpy.ops.wm.open_mainfile(filepath=str(HERE/(cls+'.blend')),load_ui=False)
    scene=bpy.context.scene
    for obj in scene.objects:
        if obj.type=='MESH' and obj.name not in bpy.data.collections[name].objects:
            obj.hide_render=True
        if obj.type=='LIGHT':
            obj.location.y=18*row-obj.location.y
            obj.rotation_euler=(Vector((0,18*row,0))-obj.location).to_track_quat('-Z','Y').to_euler()
    target=Vector(center)+Vector((0,18*row,0))
    camera=scene.camera
    camera.location=target+Vector(offset)*10
    camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale=width
    scene.render.engine='CYCLES'
    cycles_gpu.configure(scene)
    scene.cycles.samples=64 if glazing else 12
    scene.cycles.max_bounces=2
    scene.cycles.use_denoising=True
    scene.render.resolution_x=1040
    scene.render.resolution_y=690
    scene.render.image_settings.quality=96
    scene.render.filepath=str(HERE/(name.lower()+'-blender.jpg'))
    bpy.ops.render.render(write_still=True)
