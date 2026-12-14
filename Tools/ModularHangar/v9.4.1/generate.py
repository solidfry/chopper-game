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
import shutil
import refit, lance, corvid_structure, tempfile
BASE=ROOT.parent/'v9.4'/'kits'/CLASS
# Source the skin before the old raised panels were added, so no decorative
# surfaces remain underneath the new details or in wireframe mode.
SKINS=ROOT.parent/('v8.3' if CLASS in ('scout','lifter') else 'v8')/'kits'/CLASS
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
    changed={p['id'] for p in OLD['parts'] if p['brand']=='Arcus'
             and (p['slot']=='boost' or p['id'] in ('wisp','lance'))}
    if CLASS=="assault":changed.add("assault")
    (ROOT/'catalog.json').write_text(json.dumps(CAT,indent=2))
    keep=[p for p in OLD['parts'] if p['id'] not in changed]
    retained=[r for r in OLD['trims'] if r['host'] not in changed]
    built,trims=import_kit(BASE,CAT,(keep,retained))
    source={r['id']:r for r in OLD['parts']}
    for brand in (['Arcus','Corvid'] if CLASS=='assault' else ['Arcus']):
        build_selected(brand,changed,source,built)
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

def build_selected(brand,changed,source,built):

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
    frame.location.y=16 if brand=='Corvid' else 0
    mats=materials(brand)
    for s in CAT['slots']:
        options=[p for p in s['parts'] if p['id'] in changed and p['brand']==brand]
        if not options:continue
        socket=parent(brand+'_'+s['socket'],frame)
        socket.location=s['mount']
        for index,item in enumerate(options):
            key=item['id']
            root=parent(key,socket)
            old=source[key]
            if key=='assault':
                skin,kit=corvid_structure.build('assault','core')
                mesh_object(skin.bm,root,group,mats,profile,skin=True)
                mesh_object(kit.bm,root,group,mats,profile,fittings=True)
            else:
                if key=='lance':
                    # Sample a fresh clean core through the same profile and
                    # socket fitting path as the original GLB.
                    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
                        mesh_object(lance.build(),root,group,mats,profile,skin=True)
                        bpy.context.view_layer.update()
                        export_part(root,item,s,stage=Path(tmp)/old['asset'])
                        for o in list(root.children):
                            bpy.data.objects.remove(o,do_unlink=True)
                        extra=refit.restore(CLASS,Path(tmp),old,s,group,root,mats)
                else:
                    extra=refit.restore(CLASS,SKINS,old,s,group,root,mats)
                if hasattr(extra,'fittings'):
                    hardware=extra.fittings.bm
                    if len(hardware.faces):mesh_object(hardware,root,group,mats,profile,fittings=True)
                    else:hardware.free()
                if len(extra.bm.faces):mesh_object(extra.bm,root,group,mats,profile,fittings=True)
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

if __name__=='__main__':build()
