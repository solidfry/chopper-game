"""Class kit geometry. Run with Blender in background mode from any directory."""
import bpy
import bmesh
import math
from mathutils import Vector
from pathlib import Path
import sys
import json

ROOT=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path[:0]=[str(ROOT),str(ROOT.parent/'v8')]
from families import FAMILIES
from forms import geo,seams
from forms.materials import FORMS,materials,COATS
from export_kit import export_part,audit,import_kit
CLASS=sys.argv[-1]
assert CLASS=='gunship', 'Run with -- gunship'
import surfaces
BASE=ROOT.parent/'v10.1'/'kits'/CLASS
ROOT=ROOT/'kits'/CLASS
CAT=json.loads((BASE/'catalog.json').read_text())
OLD=json.loads((BASE/'manifest.json').read_text())
COATS.update(OLD['factoryColors'])
seams.configure(FAMILIES[CLASS])

def mesh_object(bm,root,group,mats,profile):
    layer=bm.faces.layers.int.get('swatch')
    offset=Vector(root.parent.location)
    for v in bm.verts:
        x,y,z=v.co
        v.co=Vector((-z,x,y))-offset
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.normal_update()
    for f in bm.faces:
        f.material_index=f[layer]
        f.smooth=True
    for e in bm.edges:
        e.smooth=e.calc_face_angle(0)<math.radians(profile['sharp_angle'])
    mesh=bpy.data.meshes.new(root.name)
    for m in mats: mesh.materials.append(m)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    o=bpy.data.objects.new(root.name+'_hardware',mesh)
    group.objects.link(o)
    o.parent=root

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    changed={key for recipes in surfaces.RECIPES.values() for key in recipes}
    expected={p['id'] for p in OLD['parts'] if p['slot'] in ('core','cab','boost','wings')}
    assert changed==expected, ('M2 recipe mismatch',changed^expected)
    (ROOT/'catalog.json').write_text(json.dumps(CAT,indent=2))
    keep=[p for p in OLD['parts'] if p['id'] not in changed]
    retained=[r for r in OLD['trims'] if r['host'] not in changed]
    built,trims=import_kit(BASE,CAT,(keep,retained))
    for row,brand in enumerate(surfaces.RECIPES):
        build_parts(row,brand,changed,built)
    checks=audit(CAT,built,trims)
    for key,(record,tree,points,_) in trims.items():
        hits={name for name,(part,other,_,_) in built.items()
              if (part['slot']!='tail' or name==record['host']) and tree.overlap(other)}
        assert hits=={record['host']},(key,hits)
    checks['trimFits']=len(trims)
    manifest=dict(**CAT,trims=[v[0] for v in trims.values()],validation=checks,
                  factoryColors=COATS,parts=[x[0] for x in built.values()])
    (ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/(CLASS+'.blend')))

def build_parts(row,brand,changed,built):
    profile=FORMS[brand]
    geo.configure(dict(form=profile))
    group=bpy.data.collections.new(brand)
    bpy.context.scene.collection.children.link(group)
    def parent(name,obj=None):
        o=bpy.data.objects.new(name,None)
        group.objects.link(o)
        o.parent=obj
        o.empty_display_size=.04
        return o
    frame=parent(brand+'_'+CLASS)
    frame.location.y=16*row
    mats=materials(brand)
    for slot in CAT['slots']:
        for item in slot['parts']:
            key=item['id']
            if key not in changed or item['brand']!=brand:continue
            socket=parent(brand+'_'+slot['socket'],frame)
            socket.location=slot['mount']
            root=parent(key,socket)
            old=next(p for p in OLD['parts'] if p['id']==key)
            extra=surfaces.restore(BASE,old,slot,group,root,mats)
            mesh_object(extra.bm,root,group,mats,profile)
            bpy.context.view_layer.update()
            result=export_part(root,item,slot)
            old.update(result[0])
            built[key]=(old,*result[1:])
            if slot.get('paired'):
                for child in list(root.children):
                    copy=child.copy()
                    copy.scale.y=-1
                    group.objects.link(copy)
if __name__=='__main__':build()
