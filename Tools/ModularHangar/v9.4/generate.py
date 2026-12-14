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
from forms import geo,detail,seams
from forms.materials import C,FORMS,materials,COATS
from forms.seams import joints
from export_kit import export_part,audit,import_kit
CLASS=sys.argv[-1]
import shutil
import refit, tails, corvid_structure, scout_detail, corvid_airframe
CORVID=CLASS in ('gunship','assault')
BASE=ROOT.parent/('v9.3' if CLASS=='assault' else 'v9.2.2' if CLASS=='scout' else 'v9.2.1' if CORVID else 'v8.3')/'kits'/CLASS
ROOT=ROOT/'kits'/CLASS
CAT=json.loads((BASE/'catalog.json').read_text())
OLD=json.loads((BASE/'manifest.json').read_text())
COATS.update(OLD['factoryColors'])
if CORVID:
    COATS['Corvid']=['555e52','303833','dca74d','233638']
if CLASS=='assault':
    COATS['Corvid']=['475044','242c2a','eba23d','162b30']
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
    changed=set()
    for s in CAT['slots']:
        for item in s['parts']:
            key=item['id']
            if key in tails.SPECS:
                item['description']=tails.SPECS[key][1]
                item['name']={'turnstiletail':'Swept duct','nightfreighttail':'Freight fin',
                              'halotail':'Forked pusher'}.get(key,item['name'])
            if key in tails.SPECS or s['id'] in refit.SLOTS or (CLASS in ('lifter','gunship') and s['id']=='wings'):
                changed.add(key)
    if CORVID:changed={CLASS,CLASS+'boost',CLASS+'wings'}
    if CLASS=='assault':changed.add('assaultcab')
    if CLASS=='scout':
        changed={p['id'] for p in OLD['parts'] if p['slot'] in scout_detail.SLOTS}
    (ROOT/'catalog.json').write_text(json.dumps(CAT,indent=2))
    keep=[p for p in OLD['parts'] if p['id'] not in changed]
    retained=[r for r in OLD['trims'] if r['host'] not in changed]
    built,trims=import_kit(BASE,CAT,(keep,retained))
    source={r['id']:r for r in OLD['parts']}
    for row,brand in enumerate(['Arcus','Switchyard','Corvid','Vanta']):
        profile=FORMS[brand]
        geo.configure(dict(form=profile))
        group=bpy.data.collections.new(brand)
        bpy.context.scene.collection.children.link(group)
        frame=bpy.data.objects.new(brand+'_'+CLASS,None)
        group.objects.link(frame)
        frame.location.y=row*16
        mats=materials(brand)
        def parent(name,obj):
            o=bpy.data.objects.new(name,None)
            group.objects.link(o)
            o.parent=obj
            o.empty_display_size=.05
            return o
        for s in CAT['slots']:
            sid=s['id']
            options=[p for p in s['parts'] if p['brand']==brand and p['id'] in changed]
            if not options:continue
            socket=parent(brand+'_'+s['socket'],frame)
            socket.location=s['mount']
            for index,item in enumerate(options):
                key=item['id']
                root=parent(key,socket)
                old=source[key]
                if key in tails.SPECS:
                    shell=tails.build(key)
                    for style in ('sport','utility'):
                        k=key+style
                        anchor=parent(k,socket)
                        kit=detail.tail_kit(shell,False,style,tails.SPECS[key][0])
                        mesh_object(kit.bm,anchor,group,mats,profile)
                        bpy.context.view_layer.update()
                        result=export_part(anchor,dict(id=k,brand=brand),s)
                        result[0].update(brand=brand,style=style,host=key)
                        trims[k]=result
                        for o in anchor.children:o.hide_set(True);o.hide_render=True
                    mesh_object(shell.bm,root,group,mats,profile,True)
                elif CLASS=='scout' and sid=='wings':
                    skin,kit=scout_detail.wing(brand)
                    mesh_object(skin.bm,root,group,mats,profile,skin=True,flat=brand in ('Corvid','Switchyard'))
                    mesh_object(kit.bm,root,group,mats,profile,fittings=True)
                elif CORVID:
                    skin,kit=(corvid_airframe.build(CLASS) if sid=='cab' else corvid_structure.build(CLASS,sid))
                    mesh_object(skin.bm,root,group,mats,profile,skin=True,flat=sid!='core')
                    mesh_object(kit.bm,root,group,mats,profile,fittings=True)
                else:
                    extra=refit.restore(CLASS,BASE,old,s,group,root,mats)
                    if hasattr(extra,'fittings'):
                        hardware=extra.fittings.bm
                        if len(hardware.faces):mesh_object(hardware,root,group,mats,profile,fittings=True)
                        else:hardware.free()
                    if len(extra.bm.faces):mesh_object(extra.bm,root,group,mats,profile)
                    else:extra.bm.free()
                bpy.context.view_layer.update()
                out=export_part(root,item,s)
                old.update(out[0])
                built[key]=(old,*out[1:])
                if s.get('paired'):
                    for child in list(root.children):
                        other=child.copy()
                        other.scale.y=-1
                        group.objects.link(other)
                if index:
                    for o in root.children:o.hide_set(True);o.hide_render=True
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

if __name__=='__main__':build()
