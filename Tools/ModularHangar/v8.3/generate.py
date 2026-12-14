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
if CLASS=='lifter':
    import lifters as family
elif CLASS=='scout':
    import scouts as family
else:
    raise ValueError("Run with -- lifter or -- scout")
seams.configure(FAMILIES[CLASS])
family.configure()
BASE=ROOT.parent/'v8'/'kits'/CLASS
ROOT=ROOT/'kits'/CLASS
CAT=json.loads((BASE/'catalog.json').read_text())
OLD=json.loads((BASE/'manifest.json').read_text())
family.describe(CAT)
COATS.update(family.COLOURS)
(ROOT/'catalog.json').write_text(json.dumps(CAT,indent=2))
NOSE,BOOM=joints


def split(body,slot):
    """Preserve the designed skin through the joint, then close the cut with an internal bulkhead."""
    bm=body.bm.copy()
    layer=bm.faces.layers.int.get('swatch')
    for plane,keep_front in {'cab':[(NOSE,True)],'core':[(NOSE,False),(BOOM,True)],'tail':[(BOOM,False)]}[slot]:
        if CLASS=='scout' and plane==BOOM:continue # Existing closed tail socket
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
    # On a newly capped shell Blender can choose the inside as the exterior.
    # Correct the winding in the mesh so single-sided rendering works in both engines.
    if skin and bm.calc_volume(signed=True)<0:
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    bm.normal_update()
    for f in bm.faces:
        f.material_index=f[layer]
        f.smooth=True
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
    if not skin:
        bevel=o.modifiers.new('Machined edges','BEVEL')
        bevel.angle_limit=math.radians(profile['sharp_angle'])
        bevel.width=profile['edge_radius']*.45
        bevel.segments=1
        bevel.harden_normals=True
        normal=o.modifiers.new('Panel weighting','WEIGHTED_NORMAL')
        normal.keep_sharp=True


def check_bulkheads(built):
    # Contacts alone do not catch a step under the belly of a mixed assembly.
    for plane,outline in joints.items():
        mate='cab' if plane>0 else 'tail'
        expected=max(x for x,y in outline),min(y for x,y in outline),max(y for x,y in outline)
        for key,(part,_,points,_) in built.items():
            if part['slot'] not in ('core',mate):continue
            ring=[v for v in points if abs(-v.x-plane)<.0001]
            for sign in (-1,1):
                actual=max(sign*v.y for v in ring),min(v.z for v in ring),max(v.z for v in ring)
                assert max(abs(a-b) for a,b in zip(expected,actual))<.009,(key,plane,actual)

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    keep=[r for r in OLD['parts'] if r['slot'] not in family.REBUILD[r['brand']]]
    built,trims=import_kit(BASE,CAT,(keep,OLD['trims'] if CLASS=='scout' else []))
    for row,brand in enumerate(family.REBUILD):
        vanta=brand=='Vanta'
        profile=FORMS[brand]
        geo.configure(dict(form=profile))
        group=bpy.data.collections.new(brand)
        bpy.context.scene.collection.children.link(group)
        frame=bpy.data.objects.new(brand+'_'+CLASS,None)
        group.objects.link(frame)
        frame.location.y=row*15
        mats=materials(brand)
        body=family.hull(brand)
        for s in CAT['slots']:
            sid=s['id']
            if sid not in family.REBUILD[brand]:continue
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
                if sid in family.BUILDERS:
                    assembly=family.BUILDERS[sid](brand)
                    mesh_object(assembly.bm,root,group,mats,profile,brand=='Corvid' and sid!='gear')
                bpy.context.view_layer.update()
                record,tree,points,faces=export_part(root,item,s)
                record.update(brand=brand,type=item.get('type'),parents=item.get('parents',s['parents']))
                if sid=='rotor':record['sweptDiscsUnity']=assembly.discs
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
                        mesh_object(detail.tail_kit(body,vanta,style,family.TRIM[brand]).bm,anchor,group,mats,profile)
                        bpy.context.view_layer.update()
                        kit=export_part(anchor,dict(id=key,brand=brand),s)
                        kit[0].update(brand=brand,style=style,host=item['id'])
                        trims[key]=kit
                        for o in anchor.children:
                            o.hide_set(True)
                            o.hide_render=True
        body.bm.free()
    check_bulkheads(built)
    checks=audit(CAT,built,trims)
    if CLASS=='lifter':
        import shutil
        project=BASE.parents[4]
        for brand,file in {
            'Corvid':'Assets/Chopper/Art/Kits/Kit02/Textures/Kit02_Lifter_factory_Colour.png',
            'Vanta':'Tools/PartForge/cache/Blackline/chassis_preview/Lifter/Blackline_Lifter_factory_Colour.png'
        }.items():
            shutil.copyfile(project/file,ROOT/(brand+'.png'))
    for key,(record,tree,points,_) in trims.items():
        hits={name for name,(_,other,_,_) in built.items()
              if (built[name][0]['slot']!='tail' or name==record['host']) and tree.overlap(other)}
        assert hits=={record['host']},(key,hits)
        if CLASS=='lifter':assert max(p.z for p in points)<1.1 and min(p.z for p in points)>-.12
    checks['trimFits']=len(trims)
    manifest=dict(**CAT,trims=[v[0] for v in trims.values()],validation=checks,
                  factoryColors=COATS,parts=[x[0] for x in built.values()])
    (ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/(CLASS+'.blend')))

if __name__=='__main__':
    build()

