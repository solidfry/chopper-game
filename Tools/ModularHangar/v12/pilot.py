"""Bake the PartForge skin channels and compare reloaded normals for all cabs.
Run with Blender in background mode. All node edits are in memory.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib, json, sys
import bpy
import numpy as np

ROOT=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path[:0]=map(str,[ROOT,ROOT.parent,ROOT.parent/'v11',ROOT.parents[1]/'PartForge'])
import cycles_gpu
from partforge import runtime
from rims import png

from cockpits import CLASSES,cockpits,source

SIZE=2048
UV='BakeUV'

def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.hide_viewport=False
    bpy.context.view_layer.update()
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj

def unwrap(obj):
    # Weld only the throwaway UV mesh. Source splits encode contact, wear
    # distances, panel projections and the custom normals used by the bake.
    mesh=obj.data
    coords,indices=np.unique(np.array([v.co[:] for v in mesh.vertices]),axis=0,return_inverse=True)
    corners=indices.ravel()[[loop.vertex_index for loop in mesh.loops]]
    tmp=bpy.data.meshes.new('Charts')
    tmp.from_pydata(coords.tolist(),[],corners.reshape(-1,3).tolist())
    temp=bpy.data.objects.new('Charts',tmp)
    bpy.context.scene.collection.objects.link(temp)
    select(temp)
    tmp.uv_layers.new(name=UV)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=.91,island_margin=.003,scale_to_bounds=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    assert np.array_equal(corners,[loop.vertex_index for loop in tmp.loops])
    coords=np.empty((len(corners),2),dtype='<f4')
    tmp.uv_layers[UV].data.foreach_get('uv',coords.ravel())
    assert np.isfinite(coords).all() and coords.min()>=-1e-5 and coords.max()<=1.00001
    a,b,c=coords.reshape(-1,3,2).transpose(1,0,2)
    areas=np.abs((b-a)[:,0]*(c-a)[:,1]-(b-a)[:,1]*(c-a)[:,0])*.5
    # Clipped seams can be thinner than Blender's projection precision.
    # Keep their original triangle indices and give each a separate padded
    # chart in a reserved row. Never hide a collapsed panel with this path.
    tiny=np.flatnonzero(areas==0)
    if len(tiny):
        assert len(tiny)*24<=SIZE and all(tmp.polygons[int(i)].area<1e-7 for i in tiny)
        coords[:,1]*=(SIZE-24)/SIZE
        row=np.array([[7,7],[17,7],[7,17]],dtype=np.float32)
        for j,i in enumerate(tiny):
            coords[3*i:3*i+3]=(row+[24*j,SIZE-24])/SIZE
        areas=np.abs((b-a)[:,0]*(c-a)[:,1]-(b-a)[:,1]*(c-a)[:,0])*.5
    print(len(areas),'faces, coverage',areas.sum(),'sliver charts',len(tiny),flush=True)
    assert np.all(areas>0)
    bpy.data.objects.remove(temp,do_unlink=True)
    bpy.data.meshes.remove(tmp)
    select(obj)
    layer=mesh.uv_layers.new(name=UV)
    layer.data.foreach_set('uv',coords.ravel())
    mesh.uv_layers.active=layer
    layer.active_render=True
    mesh.update()
    return coords

def signals(mat,role):
    tree=mat.node_tree
    nodes=tree.nodes
    labels={n.label:n for n in nodes if n.label}
    surface=next(n for n in nodes if n.type=='OUTPUT_MATERIAL').inputs['Surface']
    shader=surface.links[0].from_socket
    emission=nodes.new('ShaderNodeEmission')
    def connect(value,socket):
        if isinstance(value,bpy.types.NodeSocket):
            tree.links.new(value,socket)
        else:
            socket.default_value=value
    def channels(*values):
        node=nodes.new('ShaderNodeCombineXYZ')
        for s,v in zip(node.inputs,values):
            connect(v,s)
        return node.outputs[0]
    def product(a,b):
        node=nodes.new('ShaderNodeMath')
        node.operation='MULTIPLY'
        connect(a,node.inputs[0])
        connect(b,node.inputs[1])
        return node.outputs[0]
    # Bake a material code alongside actual stencil coverage. Mask out
    # both stencil inks so skin changes cannot recolour rescue markings.
    ink=0
    if 'StencilUV' in labels:
        tex=next(n for n in nodes if n.label=='StencilUV' and n.type=='TEX_IMAGE')
        rgb=next(e.to_node for e in tex.outputs[0].links if e.to_node.type=='SEPARATE_COLOR')
        add=nodes.new('ShaderNodeMath')
        add.operation='MAXIMUM'
        for i in (0,1):
            opacity=next(e.to_node for e in rgb.outputs[i].links if e.to_node.type=='MATH')
            connect(opacity.outputs[0],add.inputs[i])
        ink=add.outputs[0]
    code={'shell':1,'dark':2,'glass':4}.get(role,3)
    ids=channels(code/4,ink,1.)
    edge=labels['Edge Wear Placement'].inputs[1].links[0].from_socket
    wear=channels(edge,labels['MaterialWorks Wear'].outputs[0],
                  labels['MaterialWorks SCRATCHES'].outputs[0])
    target=nodes.new('ShaderNodeTexImage')
    def set_pass(kind,image):
        target.image=image
        nodes.active=target
        if kind=='NORMAL':
            connect(shader,surface)
        else:
            connect(ids if kind=='ID' else wear,emission.inputs[0])
            connect(emission.outputs[0],surface)
    return set_pass

def bake(scene,setters,kind):
    im=bpy.data.images.new(kind,SIZE,SIZE,alpha=False,float_buffer=True,is_data=True)
    for setup in setters:
        setup(kind,im)
    scene.cycles.samples=6 if kind=='NORMAL' else 1
    scene.cycles.filter_width=1.0 if kind=='NORMAL' else .01
    assert 'FINISHED' in bpy.ops.object.bake(type='NORMAL' if kind=='NORMAL' else 'EMIT',
        margin=6,margin_type='EXTEND',normal_space='TANGENT',uv_layer=UV)
    data=np.empty((SIZE,SIZE,4),np.float32)
    im.pixels.foreach_get(data.ravel())
    bpy.data.images.remove(im)
    assert np.isfinite(data).all()
    return data[:,:,:3]

def run(cls,part,variant,path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    cycles_gpu.configure(scene)
    scene.cycles.use_denoising=False
    obj=bpy.data.objects[part]
    recipe=json.loads((ROOT.parent/'v11/bindings.json').read_text())[cls][part]
    if variant=='harrowcab-joined':
        recipe['sha256']=json.loads((ROOT/'joined/fit.json').read_text())[part]['sha256']
    assert recipe['sha256']==hashlib.sha256(source(cls,part,variant).read_bytes()).hexdigest()
    roles=[p['name'] for p in recipe['primitives']]
    assert {'shell','dark'}<=set(roles)<={'shell','dark','hot','green','joint','metal','trim','red','rubber','paint','glass'}
    assert not any(p['atlas'] for p in recipe['primitives'])
    for other in scene.objects:
        if other.type=='MESH':
            other.hide_render=other!=obj
    uv=unwrap(obj)
    setters=[signals(mat,role) for mat,role in zip(obj.data.materials,roles,strict=True)]
    ids,wear,normal=[bake(scene,setters,key) for key in ('ID','WEAR','NORMAL')]
    return uv,recipe,ids,wear,normal

def write_maps(part,dest,uv,recipe,ids,wear,normal):
    dest.mkdir(exist_ok=True,parents=True)
    code=np.rint(ids[:,:,0]*4).astype(int)
    ink=ids[:,:,1]>.01
    glass=code==4
    assert ink.any(), (part,'missing stencil')
    assert set(np.unique(code))==({0,1,2,3,4} if 'rim' in recipe else {0,1,2,3}),part
    active=((code==1)|(code==2))&~ink
    # Use the existing threshold and tone contract. There is no exhaust
    # contribution on this cockpit. Keep generic wear off hardware and ink.
    edge,grain,scratch=np.clip(wear[active],0,1).T
    surface=dict(swatch=code[active]-1,dirt=.22*grain,soot=np.zeros_like(edge),
                 edge=edge,chips=np.minimum(.92,.42*grain+.5*scratch),blotch=scratch)
    masks,values=runtime.maps(surface,['hull','hull_dark','hull_light'],.65)
    mask=np.zeros((SIZE,SIZE,4),np.float32)
    mask[:,:,3]=.5
    packed=np.zeros_like(mask)
    packed[:,:,3]=1
    mask[active],packed[active]=masks,values
    # Glass uses its separate RimUV normal and opacity in both passes.
    normal[(code==0)|glass]=(.5,.5,1)
    unit=np.linalg.norm(normal*2-1,axis=2)
    # Filtered normal samples contract at hard edges. Restore unit length.
    assert np.all(unit>1e-6)
    normal=(normal-.5)/unit[:,:,None]+.5
    assert np.allclose(np.linalg.norm(normal*2-1,axis=2),1,atol=1e-5)
    assert np.std(normal[active,0])>.003
    blobs={'BakeUV.bin':uv.tobytes()}
    for name,rgba in [('Normal',np.dstack((normal,np.ones_like(code,dtype=np.float32)))),
                      ('SkinMask',mask),('SkinWear',packed)]:
        encoded=np.rint(np.clip(rgba[::-1],0,1)*255).astype('uint8')
        blobs[name+'.png']=png(encoded)
    def quantize(x):
        return np.rint(x*255)/255
    # Exercise the same runtime reference with a solid paint row and the
    # packed 8-bit channels. Cover paint, all protected materials and ink.
    samples=np.concatenate([np.flatnonzero(m.ravel())[::67] for m in [active,code==3,ink,glass]])
    n=len(samples)
    vectors=np.zeros((n,3),np.float32)
    base=vectors+.16
    scalar=np.ones(n,np.float32)
    data=dict(mask=quantize(mask.reshape(-1,4)[samples]),wear=quantize(packed.reshape(-1,4)[samples]),
              colour=base,metallic=scalar*.2,smoothness=scalar*.26,emission=vectors,
              occlusion=scalar,position=vectors,normal=vectors,height=scalar)
    row=np.zeros((runtime.TABLE_WIDTH,4),np.float32)
    row[0,:3]=(.11,.22,.17)
    row[12,:3]=(.32,.32,.32)
    row[13,:3]=1
    paint=active.ravel()[samples]
    checks=[]
    for amount in (0,.65,1.):
        row[5]=(.3,.42,amount,amount)
        colour,metal,smooth,emission=runtime.shade(row,data)
        for out,original in zip([colour,metal,smooth,emission],[base,data['metallic'],data['smoothness'],vectors]):
            assert np.allclose(out[~paint],original[~paint]) and np.isfinite(out).all()
        checks.append(int((metal[paint]>.8).sum()))
    print('Runtime samples',n,'exposed metal',checks,flush=True)
    assert checks[0]==0<checks[1]<checks[2]<paint.sum()
    meta=dict(part=part,source=recipe['sha256'],resolution=SIZE,corners=len(uv),
              glassTexels=int(glass.sum()),stencilTexels=int(ink.sum()),
              samples=n,paintSamples=int(paint.sum()),exposed=checks,
              sha256={k:hashlib.sha256(v).hexdigest() for k,v in blobs.items()})
    for path,buffer in blobs.items():
        (dest/path).write_bytes(buffer)
    (dest/'index.json').write_text(json.dumps(meta,indent=2)+'\n')

def proof(part,dest,path,prefix):
    from mathutils import Vector
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    cycles_gpu.configure(scene)
    scene.cycles.samples=32
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=3
    scene.render.resolution_x,scene.render.resolution_y=1056,620
    scene.render.image_settings.quality=97
    cab=bpy.data.objects[part]
    cab.hide_viewport=False
    bpy.context.view_layer.update()
    for obj in scene.objects:
        if obj.type=='MESH':
            visible=obj==cab or obj.get('interiorFor')==part
            obj.hide_render=obj.hide_viewport=not visible
        if obj.type=='LIGHT':
            obj.location.y+=cab.matrix_world.translation.y
    # Measure the visible silhouette in camera space, including the
    # mount offset and the manufacturer's position in the showroom.
    camera=scene.camera
    camera.rotation_euler=Vector((.56,1,-.26)).to_track_quat('-Z','Y').to_euler()
    rotation=camera.rotation_euler.to_matrix()
    projected=[rotation.transposed()@(cab.matrix_world@v.co) for v in cab.data.vertices]
    low,high=[Vector(map(fn,zip(*projected))) for fn in (min,max)]
    center=rotation@((low+high)*.5)
    camera.location=center+rotation@Vector((0,0,12))
    camera.data.ortho_scale=max(high.x-low.x,(high.y-low.y)*1056/620)*1.12
    def render(label):
        scene.render.filepath=str(ROOT/(prefix+label+'.jpg'))
        bpy.ops.render.render(write_still=True)
    render('original')
    mesh=cab.data
    layer=mesh.uv_layers.new(name=UV)
    layer.data.foreach_set('uv',np.fromfile(dest/'BakeUV.bin',dtype='<f4'))
    im=bpy.data.images.load(str(dest/'Normal.png'))
    im.colorspace_settings.name='Non-Color'
    for mat in mesh.materials:
        if any(node.label=='RimUV' for node in mat.node_tree.nodes):
            continue
        nodes=mat.node_tree.nodes
        link=mat.node_tree.links.new
        tex=nodes.new('ShaderNodeTexImage')
        tex.image=im
        coords=nodes.new('ShaderNodeUVMap')
        coords.uv_map=UV
        link(coords.outputs[0],tex.inputs[0])
        normal=nodes.new('ShaderNodeNormalMap')
        normal.uv_map=UV
        link(tex.outputs[0],normal.inputs['Color'])
        bsdf=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
        link(normal.outputs[0],bsdf.inputs['Normal'])
    render('reloaded')

def process(cls,part,variant,dest,prefix):
    print('Baking',variant,flush=True)
    path=ROOT/(cls+'.blend')
    # The packed M2 showroom holds the fitted pair. Generate a temporary
    # standard showroom for the shared M2 socket, with its own corner UVs.
    with TemporaryDirectory() as temp:
        if variant=='harrowcab':
            import studio
            treatment=studio.Treatment()
            treatment.joined={}
            treatment.output=Path(temp)
            studio.showroom.build(cls,treatment)
            path=Path(temp)/path.name
        write_maps(variant,dest,*run(cls,part,variant,path))
        proof(part,dest,path,prefix)


if __name__=='__main__':
    jobs=list(cockpits())
    filters=set(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    assert filters<=set(CLASSES)|{job[2] for job in jobs},filters
    for job in jobs:
        if not filters or filters.intersection((job[0],job[2])):
            process(*job)
