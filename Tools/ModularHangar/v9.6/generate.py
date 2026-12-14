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
from forms import geo,seams,detail
from forms.materials import FORMS,materials,COATS
from export_kit import export_part,audit,import_kit
CLASS=sys.argv[-1]
import shutil
import tails
BASE=ROOT.parent/'v9.5'/'kits'/CLASS
ROOT=ROOT/'kits'/CLASS
CAT=json.loads((BASE/'catalog.json').read_text())
OLD=json.loads((BASE/'manifest.json').read_text())
COATS.update(OLD['factoryColors'])
seams.configure(FAMILIES[CLASS])
if CLASS=='lifter':
    seams.configure(dict(FAMILIES[CLASS],sections=[(1.22,-1.17,1.304),(.948,-.569,1.063)]))

def mesh_object(bm,root,group,mats,profile,skin=False,fittings=False,flat=False):
    layer=bm.faces.layers.int.get('swatch')
    offset=Vector(root.parent.location)
    for v in bm.verts:
        x,y,z=v.co
        v.co=Vector((-z,x,y))-offset
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    # On a newly capped shell Blender can choose the inside as the exterior.
    # Correct the winding in the mesh so single-sided rendering works in both engines.
    if skin and bm.calc_volume(signed=True)<0:
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    bm.normal_update()
    for f in bm.faces:
        f.material_index=f[layer]
        f.smooth=not flat
    for e in bm.edges:
        limit=(13 if CLASS=='scout' else 19) if skin else profile['sharp_angle']
        e.smooth=e.calc_face_angle(0)<math.radians(limit)
    mesh=bpy.data.meshes.new(root.name)
    for m in mats: mesh.materials.append(m)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    o=bpy.data.objects.new(root.name+('_skin' if skin else '_hardware'),mesh)
    group.objects.link(o)
    o.parent=root
    if not skin and not fittings:
        bevel=o.modifiers.new('Machined edges','BEVEL')
        bevel.angle_limit=math.radians(profile['sharp_angle'])
        bevel.width=profile['edge_radius']*.45
        bevel.segments=1
        bevel.harden_normals=True
        normal=o.modifiers.new('Panel weighting','WEIGHTED_NORMAL')
        normal.keep_sharp=True



def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    changed={p['id'] for p in OLD['parts'] if p['brand']=='Switchyard' and p['slot']=='tail'}
    assert len(changed)==1 and changed<=tails.SPECS.keys()
    (ROOT/'catalog.json').write_text(json.dumps(CAT,indent=2))
    keep=[p for p in OLD['parts'] if p['id'] not in changed]
    retained=[r for r in OLD['trims'] if r['host'] not in changed]
    built,trims=import_kit(BASE,CAT,(keep,retained))
    slot=next(s for s in CAT['slots'] if s['id']=='tail')
    for row,item in enumerate(p for p in slot['parts'] if p['id'] in changed):
        tail(row,item,slot,built,trims)
    checks=audit(CAT,built,trims)
    for key,(record,tree,points,_) in trims.items():
        hits={name for name,(part,other,_,_) in built.items()
              if (part['slot']!='tail' or name==record['host']) and tree.overlap(other)}
        assert hits=={record['host']},(key,hits)
    checks['trimFits']=len(trims)
    manifest=dict(**CAT,trims=[v[0] for v in trims.values()],validation=checks,
                  factoryColors=COATS,parts=[x[0] for x in built.values()])
    (ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2))
    if CLASS=='lifter':
        for tex in ('Vanta.png','Corvid.png'):shutil.copyfile(BASE/tex,ROOT/tex)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/(CLASS+'.blend')))

def tail(row,item,slot,built,trims):
    brand=item['brand']
    key=item['id']
    profile=FORMS[brand]
    geo.configure(dict(form=profile))
    group=bpy.data.collections.new(brand)
    bpy.context.scene.collection.children.link(group)
    def parent(name,obj=None):
        o=bpy.data.objects.new(name,None)
        group.objects.link(o)
        o.parent=obj
        o.empty_display_type='PLAIN_AXES'
        o.empty_display_size=.05
        return o
    frame=parent(brand+'_'+CLASS)
    frame.location.y=16*row
    mats=materials(brand)
    socket=parent(brand+'_'+slot['socket'],frame)
    socket.location=slot['mount']
    root=parent(key,socket)
    shell=tails.build(key)
    for style in ('sport','utility'):
        k=key+style
        anchor=parent(k,socket)
        kit=detail.tail_kit(shell,False,style,tails.SPECS[key][0])
        mesh_object(kit.bm,anchor,group,mats,profile)
        bpy.context.view_layer.update()
        result=export_part(anchor,dict(id=k,brand=brand),slot)
        result[0].update(brand=brand,style=style,host=key)
        trims[k]=result
        for o in anchor.children:o.hide_set(True);o.hide_render=True
    mesh_object(shell.bm,root,group,mats,profile,skin=True)
    bpy.context.view_layer.update()
    result=export_part(root,item,slot)
    check_assembly(*result)
    old=next(p for p in OLD['parts'] if p['id']==key)
    old.update(result[0])
    built[key]=(old,*result[1:])

def check_assembly(record,tree,points,faces):
    # Verify the exported triangles, including small lights and flash strips.
    # Panel edges may have duplicate vertices across material boundaries.
    parents=list(range(len(faces)))
    def root(i):
        while i!=parents[i]:
            parents[i]=parents[parents[i]]
            i=parents[i]
        return i
    def join(i,j):
        parents[root(i)]=root(j)
    seen={}
    for i,face in enumerate(faces):
        for index in face:
            key=tuple(round(x,5) for x in points[index])
            join(i,seen.setdefault(key,i))
    for i,j in tree.overlap(tree):join(i,j)
    groups={}
    for i,face in enumerate(faces):
        groups.setdefault(root(i),[]).extend(points[j] for j in face)
    if len(groups)>1:
        centres=[tuple(round(x,3) for x in sum(group,Vector())/len(group))
                 for group in sorted(groups.values(),key=len)[:-1]]
        raise ValueError(('Detached geometry',record['id'],centres))

if __name__=='__main__':build()
