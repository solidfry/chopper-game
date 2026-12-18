"""Apply the same metre-scale relief to V11 Blender builds and keep both sets editable."""
import sys,json,hashlib,base64
from pathlib import Path
import bpy
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'v11'))
sys.dont_write_bytecode=True
import showroom

styles=json.loads((ROOT/'surfaces.json').read_text())
plates=json.loads((ROOT/'plates.json').read_text())

class Treatment:
    output=ROOT
    def __init__(self):
        self.images={}
        self.joined=json.loads((ROOT/'joined/fit.json').read_text())

    def source(self,key,path,binding):
        if key not in self.joined:
            return path,binding
        pair=self.joined[key]
        assert binding['sha256']==pair['source']
        return ROOT/'joined'/path.name,dict(binding,baseHash=pair['source'],sha256=pair['sha256'])

    def glaze(self,mat):
        nodes=mat.node_tree.nodes
        link=mat.node_tree.links.new
        bsdf=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
        def constant(name,value):
            socket=bsdf.inputs[name]
            for edge in list(socket.links):
                mat.node_tree.links.remove(edge)
            socket.default_value=value
        constant('Metallic',0)
        constant('IOR',1.5)
        # Preserve the moulded gasket while keeping paint damage off the glass.
        normal=next((n for n in nodes if n.type=='NORMAL_MAP' and n.uv_map=='RimUV'),None)
        if normal:
            link(normal.outputs[0],bsdf.inputs['Normal'])
        else:
            constant('Normal',(0,0,0))
        rim=next((n for n in nodes if n.label=='RimUV'),None)
        def make(kind,x,y):
            n=nodes.new('ShaderNode'+kind)
            n.location=(x,y)
            return n
        fresnel=make('Fresnel',-1420,-3040)
        fresnel.inputs['IOR'].default_value=1.5
        reflect=make('Math',-1210,-3040)
        reflect.operation='MAXIMUM'
        link(fresnel.outputs[0],reflect.inputs[0])
        link(make('NewGeometry',-1420,-3200).outputs['Backfacing'],reflect.inputs[1])
        opacity=make('Math',-770,-3040)
        opacity.operation='MULTIPLY_ADD'
        opacity.label='Laminated glass'
        opacity.inputs[1].default_value=.34 if rim else .18
        opacity.inputs[2].default_value=1-opacity.inputs[1].default_value
        link(reflect.outputs[0],opacity.inputs[0])
        alpha=opacity.outputs[0]
        if rim:
            coverage=next(e.to_node for e in rim.outputs['Alpha'].links if e.to_node.type=='MAP_RANGE')
            tint=next(e.to_node for e in coverage.outputs[0].links if e.to_node.type=='MIX_RGB')
            tint.inputs[2].default_value=(.004,.015,.022,1)
            seal=make('MixRGB',-540,-3040)
            seal.label='Opaque seal'
            seal.inputs[1].default_value=(1,1,1,1)
            link(coverage.outputs[0],seal.inputs[0])
            link(alpha,seal.inputs[2])
            alpha=seal.outputs[0]
        else:
            constant('Base Color',(.004,.015,.022,1))
            constant('Roughness',.095)
        link(alpha,bsdf.inputs['Alpha'])

    def interiors(self,scene):
        cabins=json.loads((ROOT/'interiors.json').read_text())
        materials=[]
        for i,rgb in enumerate(cabins['palette']):
            mat=bpy.data.materials.new('Flight deck '+str(i))
            mat.diffuse_color=(*rgb,1)
            mat.roughness=.68
            mat.use_nodes=True
            bsdf=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            bsdf.inputs['Base Color'].default_value=(*rgb,1)
            bsdf.inputs['Roughness'].default_value=.68
            # Low ambient cabin lighting survives the short review bounce limit.
            bsdf.inputs['Emission Color'].default_value=(*rgb,1)
            bsdf.inputs['Emission Strength'].default_value=.52
            materials.append(mat)
        for parent in list(scene.objects):
            key=parent.get('partId')
            if key not in cabins['parts']:
                continue
            data=cabins['parts'][key]
            mesh=bpy.data.meshes.new(key+' interior')
            mesh.from_pydata([(x,-z,y) for x,y,z in data['points']],[],[f[1:] for f in data['faces']])
            for mat in materials:
                mesh.materials.append(mat)
            for face,info in zip(mesh.polygons,data['faces'],strict=True):
                face.material_index=info[0]
            deck=bpy.data.objects.new(mesh.name,mesh)
            parent.users_collection[0].objects.link(deck)
            deck.parent=parent
            deck['interiorFor']=key
            deck.hide_render=parent.hide_render
            deck.hide_viewport=parent.hide_viewport

    def coating(self,part,binding):
        if not binding['atlas'] and part['slot'] in ('core','cab','wings','boost','tail'):
            coat=styles[part['brand']]['coats'].get(binding['name'])
            if coat:
                metal,rough,gain=coat
                return dict(binding,metalness=metal,roughness=rough,wearGain=gain)
        return binding

    def weather(self,panel):
        return styles[panel[0]]['weather'] if panel else 1

    def select(self,part,binding):
        if not binding['atlas']:
            spec=plates.get(part['id'],{}).get(binding['name'])
            if spec:
                return tuple(spec[:2])

    def shade(self,mat,panel,wear):
        key,strength=panel
        style=styles[key]
        if key not in self.images:
            path=ROOT/'textures'/(key+'.png')
            assert hashlib.sha256(path.read_bytes()).hexdigest()==style['sha256']
            im=bpy.data.images.load(str(path))
            im.alpha_mode='CHANNEL_PACKED'
            im.colorspace_settings.name='Non-Color'
            im.pack()
            self.images[key]=im
        mat['plate']=key
        mat['relief']=strength
        nodes=mat.node_tree.nodes
        # Per-maker chip band along hard edges (same value as materialworks.js).
        for n in nodes:
            if n.type=='MAP_RANGE' and any(l.to_node.label=='Edge Wear Placement' for l in n.outputs[0].links):
                n.inputs['From Max'].default_value=style.get('chip',.017)
        link=mat.node_tree.links.new
        def make(kind,x,y):
            n=nodes.new('ShaderNode'+kind)
            n.location=(x,y)
            return n
        def put(socket,v):
            if isinstance(v,bpy.types.NodeSocket):
                link(v,socket)
            else:
                socket.default_value=v
        def math(op,a,b,x,y):
            m=make('Math',x,y)
            m.operation=op
            put(m.inputs[0],a)
            put(m.inputs[1],b)
            return m.outputs[0]
        uv=make('UVMap',-2120,-3100)
        uv.uv_map='PlateUV'
        tex=make('TexImage',-1900,-3100)
        tex.image=self.images[key]
        tex.label='Pressed sheet'
        if 'origin' in style:
            tex.extension='EXTEND'
        link(uv.outputs[0],tex.inputs[0])
        normal=make('NormalMap',-1510,-2880)
        normal.uv_map=uv.uv_map
        normal.inputs['Strength'].default_value=strength
        link(tex.outputs['Color'],normal.inputs['Color'])
        link(normal.outputs[0],nodes['Bump'].inputs['Normal'])
        def mask(label,a,b,y):
            n=make('MapRange',-1540,y)
            n.label=label
            n.interpolation_type='SMOOTHSTEP'
            n.inputs[1].default_value=a
            n.inputs[2].default_value=b
            n.inputs[4].default_value=strength
            link(tex.outputs['Alpha'],n.inputs[0])
            return n.outputs[0]
        low=mask('Rolled seam',.488,.15,-3100)
        high=mask('Screw head',.518,.785,-3440)
        weather=min(1,wear*style['weather'])
        bsdf=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
        colour=bsdf.inputs['Base Color']
        shade=make('MixRGB',-1020,-2960)
        shade.blend_type='MULTIPLY'
        link(math('MULTIPLY',low,.30+.34*weather,-1280,-2920),shade.inputs[0])
        link(colour.links[0].from_socket,shade.inputs[1])
        shade.inputs[2].default_value=(0,0,0,1)
        polish=make('MixRGB',-760,-2950)
        brightening=(.13+.42*weather)*(.35 if 'origin' in style else 1)
        link(math('MULTIPLY',high,brightening,-1020,-3250),polish.inputs[0])
        link(shade.outputs[0],polish.inputs[1])
        polish.inputs[2].default_value=(.39,.38,.34,1)
        link(polish.outputs[0],colour)
        rough=bsdf.inputs['Roughness']
        dull=math('MULTIPLY',low,.12,-1240,-3510)
        bright=math('MULTIPLY',high,style['polish']*(.28+.34*weather),-1240,-3700)
        adjust=math('SUBTRACT',dull,bright,-1010,-3510)
        value=math('ADD',rough.links[0].from_socket,adjust,-770,-3510)
        link(math('MAXIMUM',value,.08,-550,-3510),rough)

    def project(self,mesh,mount,primitives):
        if not any('plate' in m for m in mesh.materials):
            return
        pos=np.array([v.co[:] for v in mesh.vertices])[:,[0,2,1]]*[1,1,-1]
        tris=np.array([t.vertices[:] for t in mesh.polygons])
        points=pos[tris]
        axis=np.abs(np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0])).argmax(axis=1)
        uv=np.zeros((len(tris),3,2),dtype=np.float32)
        x,y,z=np.moveaxis(points+mount,2,0)
        # Mirror the span across the centreline (same rule as project.mjs).
        uv[:,:,0]=np.where(axis[:,None]==0,np.abs(z),x)
        uv[:,:,1]=np.where(axis[:,None]==1,np.abs(z),y)
        slots=np.array([p.material_index for p in mesh.polygons])
        for index,mat in enumerate(mesh.materials):
            if 'plate' not in mat:
                continue
            style=styles[mat['plate']]
            select=slots==index
            _,_,count,bits=plates[mesh.name][primitives[index]['name']]
            assert select.sum()==count
            if 'origin' in style:
                uv[select,:,0]=-x[select]-style['origin'][0]
                uv[select & (axis!=2)]=0
            uv[select]/=style['span']
            active=np.unpackbits(np.frombuffer(base64.b64decode(bits),dtype='u1'),bitorder='little')[:count]
            uv[np.flatnonzero(select)[active==0]]=0
        assert np.isfinite(uv).all()
        mesh.uv_layers.new(name='PlateUV').data.foreach_set('uv',uv.ravel())
        mesh.uv_layers.active_index=0

if __name__=='__main__':
    for key in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else showroom.BINDINGS):
        showroom.build(key,Treatment())
