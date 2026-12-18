"""Reopen the four packed review files and check the exported cockpit surfaces."""
import json
import sys
from pathlib import Path

import bpy
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
review=HERE.parent/'v12' if '--v12' in sys.argv else HERE
plates=json.loads((review/'plates.json').read_text()) if review!=HERE else {}
for cls, parts in json.loads((HERE/'bindings.json').read_text()).items():
    bpy.ops.wm.open_mainfile(filepath=str(review/(cls+'.blend')), load_ui=False)
    kit = json.loads((HERE/'kits'/cls/'manifest.json').read_text())
    meshes = {o['partId']:o.data for o in bpy.context.scene.objects if o.type=='MESH' and 'interiorFor' not in o}
    assert meshes.keys()==parts.keys()
    visible = {o['partId'] for o in bpy.context.scene.objects if o.type=='MESH' and 'interiorFor' not in o and not o.hide_render}
    assert visible=={part for p in kit['presets'] if p['group']=='Factory' for part in p['build'].values()}
    if review!=HERE:
        decks={o['interiorFor']:o for o in bpy.context.scene.objects if 'interiorFor' in o}
        assert decks.keys()=={k for k,b in parts.items() if 'rim' in b}
        for k,o in decks.items():
            assert o.parent.data==meshes[k] and o.hide_render==o.parent.hide_render
            def tree(mesh):
                return BVHTree.FromPolygons([v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons],all_triangles=True)
            assert not tree(o.data).overlap(tree(meshes[k])), k
        if cls=='lifter':
            # The pressure wall must intercept sight lines before they can
            # reach either of the two mating faces at the socket plane.
            interior=tree(decks['cargocab'].data)
            for y in range(-9,10):
                for z in range(-4,9):
                    hit,normal,_,_=interior.ray_cast((-.25,y/10,z/10),(1,0,0))
                    assert hit is not None and -.085<hit.x<-.051 and normal.x<-.99,(hit,normal)
            print('247 Cargo back-wall sight lines clear the socket',flush=True)
    images = set()
    for key,mesh in meshes.items():
        assert mesh.uv_layers.active and 'EdgeDistances' in mesh.attributes and 'Contact' in mesh.attributes
        assert len(mesh.materials)==len(parts[key]['primitives'])
        projected=set()
        for mat,binding in zip(mesh.materials,parts[key]['primitives'],strict=True):
            spec=plates.get(key,{}).get(binding['name']) if not binding['atlas'] else None
            assert mat.get('plate')==(spec[0] if spec else None),(key,mat.name)
            if spec:
                assert 'PlateUV' in mesh.uv_layers and mesh.uv_layers.active_index==0
                assert mat.node_tree.nodes['Bump'].inputs['Normal'].is_linked
            if review!=HERE and binding['name']=='glass':
                bsdf=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
                assert bsdf.inputs['Alpha'].is_linked and not bsdf.inputs['Metallic'].is_linked
                assert bsdf.inputs['Metallic'].default_value==0
            masks = set()
            for node in mat.node_tree.nodes:
                if node.type=='TEX_IMAGE':
                    assert node.image and node.image.packed_file, (mat.name,node.name)
                    images.add(node.image.name)
                    if node.label.startswith('MaterialWorks '):
                        masks.add(node.label.split()[-1])
                    if node.label=='RimUV':
                        projected.add(node.label)
                        assert node.label in mesh.uv_layers and node.inputs[0].is_linked
                        assert node.outputs['Color'].is_linked and node.outputs['Alpha'].is_linked
                    if node.label in ('ScreenUV','StencilUV','BadgeUV'):
                        projected.add(node.label)
                        assert node.label in mesh.attributes and node.inputs[0].is_linked
                        assert any(p.vector.z>.5 for p in mesh.attributes[node.label].data)
            assert masks=={'EDGEWEAR','SCRATCHES','DENTS'}, (mat.name,masks)
        spec=parts[key]
        expected=set()
        if 'rim' in spec:
            expected.add('RimUV')
        if 'screenPitch' in spec:
            expected.add('ScreenUV')
        if 'stencil' in spec:
            expected.add('StencilUV')
            if 'badge' in spec['stencil']:
                expected.add('BadgeUV')
        assert projected==expected,(key,projected,expected)
    print(cls,len(meshes),'meshes',len(images),'packed images',flush=True)
    if cls=='assault':
        # A reversed flare behind the Aegis wing used to push the surface
        # out by roughly 90 mm. Check both flanks below the shoulder.
        mesh=meshes['aegis']
        tree=BVHTree.FromPolygons([v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons],all_triangles=True)
        for side in (-1,1):
            for h in (0,-.18,-.32):
                widths=[]
                for i in range(22):
                    hit,_,_,_=tree.ray_cast((1.43+i*.01,side*2,h),(0,-side,0))
                    assert hit is not None
                    widths.append(abs(hit.y))
                assert all(0<=w-q<.004 for w,q in zip(widths,widths[1:])),(side,h,widths)
        print('132 Aegis shoulder samples taper continuously',flush=True)

    def role(mat):
        # Blender appends .001 etc. when two finishes share a material name.
        return mat.name.split('.')[0].split()[-1]
    def area(key):
        mesh = meshes[key]
        return sum(poly.area for poly in mesh.polygons if role(mesh.materials[poly.material_index])=='glass')
    closed, glass = (kit['slots'][1]['parts'][i] for i in (2,4))
    assert closed['stats']==glass['stats']
    a,b = area(closed['id']),area(glass['id'])
    print('Glazing areas',a,b,flush=True)
    assert a==0 and b>0
    if cls=='lifter':
        samples={'shell':0,'glass':0}
        for key in ('lifter','liftercab','lifterglass'):
            mesh=meshes[key]
            tree=BVHTree.FromPolygons([v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons],all_triangles=True)
            def check_surface(origin,direction):
                _,_,idx,_=tree.ray_cast(origin,direction)
                assert idx is not None,(key,origin)
                surface=role(mesh.materials[mesh.polygons[idx].material_index])
                assert surface==('shell' if key=='liftercab' else 'glass'),(key,origin,surface)
                samples[surface]+=1
            for side in (-1,1):
                stations=(1.22,.39,-.455,-1.30,-2.08) if key=='lifter' else (2.01-1.57,)
                for f in stations:
                    for offset in (-.132,0,.132):
                        for h in (.255,.38,.505):
                            check_surface((-f+offset,3*side,h),(0,-side,0))
                if key!='lifter':
                    for f,h in ((3.60,.768),(3.86,.693),(4.16,.518)):
                        check_surface((1.57-f,3*side,h),(0,-side,0))
                    for x in (.125,.235):
                        check_surface((-8,x*side,.774),(1,0,0))
        print(samples['glass'],'Corvid glass samples and',samples['shell'],'sealed cockpit samples',flush=True)
        for name in ('nightfreightcab','cargocab'):
            mesh = meshes[name]
            tree = BVHTree.FromPolygons([v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons],all_triangles=True)
            for lateral in [-.5,-.32,-.12,.12,.32,.5]:
                for height in [.34,.41,.5]:
                    _,_,idx,_ = tree.ray_cast((-8,lateral,height),(1,0,0))
                    mat = mesh.materials[mesh.polygons[idx].material_index]
                    assert role(mat)=='glass', (name,lateral,height,mat.name)
        print('Both front windscreens passed',flush=True)
