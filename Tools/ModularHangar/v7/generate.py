"""Class kit geometry. Run with Blender in background mode from any directory."""
import bpy
import bmesh
import math
from mathutils import Vector
from pathlib import Path
import sys
import json

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from families import FAMILIES,catalog
if '--' not in sys.argv or sys.argv[-1] not in FAMILIES:
    raise ValueError('Specify -- scout, -- assault or -- lifter after generate.py')
CLASS=sys.argv[-1]
CFG=FAMILIES[CLASS]
from forms import hardware,geo,detail,seams
seams.configure(CFG)
from forms.materials import C,FORMS,materials,COATS
from forms.seams import joints
from export_kit import export_part,unity,gltf,audit

ROOT=ROOT/'kits'/CLASS
CAT=catalog(CLASS)
(ROOT/'catalog.json').write_text(json.dumps(CAT,indent=2))
NOSE,BOOM=joints


def split(body,slot):
    """Preserve the designed skin through the joint, then close the cut with an internal bulkhead."""
    bm=body.bm.copy()
    layer=bm.faces.layers.int.get('swatch')
    for plane,keep_front in {'cab':[(NOSE,True)],'core':[(NOSE,False),(BOOM,True)],'tail':[(BOOM,False)]}[slot]:
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
            dist=.00001,plane_co=(0,0,plane),plane_no=(0,0,1),
            clear_outer=not keep_front,clear_inner=keep_front)
        edges=[e for e in bm.edges if e.is_boundary and all(abs(v.co.z-plane)<.0001 for v in e.verts)]
        assert edges,(slot,plane)
        for f in bmesh.ops.holes_fill(bm,edges=edges,sides=0)['faces']: f[layer]=C('gunmetal')
    return bm


def mesh_object(bm,root,group,mats,profile,skin=False):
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
    o=bpy.data.objects.new(root.name+('_skin' if skin else '_hardware'),mesh)
    group.objects.link(o)
    o.parent=root
    if not skin:
        bevel=o.modifiers.new('Machined edges','BEVEL')
        bevel.angle_limit=math.radians(profile['sharp_angle'])
        bevel.width=profile['edge_radius']*.45
        bevel.segments=1
        bevel.harden_normals=True
        normal=o.modifiers.new('Panel weighting','WEIGHTED_NORMAL')
        normal.keep_sharp=True


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    built={}
    trims={}
    for brand in ('Arcus','Switchyard'):
        arc=brand=='Arcus'
        profile=FORMS[brand]
        geo.configure(dict(form=profile))
        group=bpy.data.collections.new(brand)
        bpy.context.scene.collection.children.link(group)
        frame=bpy.data.objects.new(brand+'_'+CLASS,None)
        group.objects.link(frame)
        frame.location.y=0 if arc else 13
        mats=materials(brand)
        body=hardware.hull(CFG,arc)
        for s in CAT['slots']:
            sid=s['id']
            s.update(socket=CAT['interface']+'_'+sid,instances=2 if s.get('paired') else 1,
                     mountUnity=unity(s['mount']),mountGltf=gltf(s['mount']),
                     parents={'core':[],'vent':['boost'],'gear':['cab','core']}.get(sid,['core']))
            socket=bpy.data.objects.new(brand+'_'+s['socket'],None)
            group.objects.link(socket)
            socket.parent=frame
            socket.location=s['mount']
            socket.empty_display_size=.12
            socket.empty_display_type='ARROWS'
            options=[p for p in s['parts'] if p['brand']==brand]
            for index,item in enumerate(options):
                root=bpy.data.objects.new(item['id'],None)
                group.objects.link(root)
                root.parent=socket
                root.empty_display_size=.045
                if sid in ('core','cab','tail'):
                    mesh_object(split(body,sid),root,group,mats,profile,True)
                if sid in hardware.BUILDERS:
                    mesh_object(hardware.BUILDERS[sid](CFG,arc).bm,root,group,mats,profile)
                bpy.context.view_layer.update()
                record,tree,points,faces=export_part(root,item,s)
                record.update(brand=brand,type=item.get('type'),parents=item.get('parents',s['parents']))
                built[item['id']]=(record,tree,points,faces)
                if s.get('paired'):
                    for child in list(root.children):
                        other=child.copy()
                        other.scale.y=-1
                        group.objects.link(other)
                if index:
                    for o in root.children:
                        o.hide_set(True)
                        o.hide_render=True
                if sid=='tail':
                    for style in ('sport','utility'):
                        key=item['id']+style
                        anchor=bpy.data.objects.new(key,None)
                        group.objects.link(anchor)
                        anchor.parent=socket
                        anchor.empty_display_size=.04
                        mesh_object(detail.tail_kit(body,arc,style,CFG["trim"]).bm,anchor,group,mats,profile)
                        bpy.context.view_layer.update()
                        kit=export_part(anchor,dict(id=key,brand=brand),s)
                        kit[0].update(brand=brand,style=style,host=item['id'])
                        trims[key]=kit
                        for o in anchor.children:
                            o.hide_set(True)
                            o.hide_render=True
        body.bm.free()
    checks=audit(CAT,built)
    for key,(record,tree,points,_) in trims.items():
        hits={name for name,(_,other,_,_) in built.items()
              if (built[name][0]['slot']!='tail' or name==record['host']) and tree.overlap(other)}
        assert hits=={record['host']},(key,hits)
        assert max(p.z for p in points)<1.1 and min(p.z for p in points)>-.12
    checks['trimFits']=len(trims)
    manifest=dict(**CAT,trims=[v[0] for v in trims.values()],validation=checks,units='metres',mountSpace='absolute core-local',mirrorGltfAxis='Z',
                  meshToUnity=['-Z','Y','-X'],factoryColors=COATS,parts=[x[0] for x in built.values()])
    (ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/(CLASS+'.blend')))

if __name__=='__main__':
    build()

