"""Build assembled, editable MaterialWorks review scenes from the exact export streams."""
from pathlib import Path
import sys
import json
import hashlib
import struct

import bpy
import numpy as np
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
from materials import MAPS, atlas, templates
KITS = HERE / 'kits'

PROFILE = json.loads((HERE / 'profile.json').read_text())
BINDINGS = json.loads((HERE / 'bindings.json').read_text())
RIMS = json.loads((HERE / 'rims/index.json').read_text())


def make_material(source, role, binding, colour, wear, maps, decals, accent, patina):
    """Retain the actual box projections, mask weights, exposure mixes and inverted bump."""
    material = source.copy()
    material.use_fake_user = False
    nodes, links = material.node_tree.nodes, material.node_tree.links
    label = {n.label: n for n in nodes if n.label}
    bsdf = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
    def attribute(key, x, y):
        n = nodes.new('ShaderNodeAttribute')
        n.attribute_name = n.label = key
        n.location = (x, y)
        return n
    def replace(socket, value):
        for link in list(socket.links):
            links.remove(link)
        if isinstance(value, bpy.types.NodeSocket):
            links.new(value, socket)
        else:
            socket.default_value = value
    def calc(op, a, b, x, y):
        n = nodes.new('ShaderNodeMath')
        n.operation = op
        n.location = (x, y)
        replace(n.inputs[0], a)
        replace(n.inputs[1], b)
        return n.outputs[0]
    painted = role in PROFILE['painted']
    metal = role in PROFILE['metals']
    label['Wear Amount'].inputs[1].default_value = wear if painted or metal else 0
    label['Tint Painted Armour'].inputs[1].default_value = 0
    ao = attribute('Contact', -1070, 820).outputs['Fac']
    ao_mix = label['Factory AO']
    def ink(base, name, image, index):
        if name=='RimUV':
            uv=nodes.new('ShaderNodeUVMap')
            uv.uv_map=name
            uv.location=(-2360,400)
            tex=nodes.new('ShaderNodeTexImage')
            tex.image,tex.label=image,name
            tex.location=(-2140,410)
            links.new(uv.outputs[0],tex.inputs[0])
            bevel=nodes.new('ShaderNodeNormalMap')
            bevel.uv_map=name
            bevel.location=(-1700,220)
            bevel.inputs['Strength'].default_value=.85
            links.new(tex.outputs['Color'],bevel.inputs['Color'])
            replace(nodes['Bump'].inputs['Normal'],bevel.outputs[0])
            mask=nodes.new('ShaderNodeMapRange')
            mask.location=(-1810,540)
            mask.interpolation_type='SMOOTHSTEP'
            mask.inputs['From Min'].default_value=.26
            mask.inputs['From Max'].default_value=.985
            links.new(tex.outputs['Alpha'],mask.inputs[0])
            tint=nodes.new('ShaderNodeMixRGB')
            tint.location=(-1530,530)
            tint.inputs[1].default_value=(.014,.018,.022,1)
            tint.inputs[2].default_value=(.013,.032,.049,1)
            links.new(mask.outputs[0],tint.inputs[0])
            rough=calc('MULTIPLY',mask.outputs[0],binding['roughness']-.435,-1430,230)
            replace(bsdf.inputs['Roughness'],calc('ADD',.435,rough,-1220,230))
            return tint.outputs[0]
        # XY are local mask coordinates. Z gates the print to the host face,
        # including on negative-scale instances of the same wing.
        y = 1940 + 570 * index
        coord = attribute(name, -2520, y)
        xyz = nodes.new('ShaderNodeSeparateXYZ')
        xyz.location = (-2270, y-275)
        links.new(coord.outputs['Vector'], xyz.inputs[0])
        tex = nodes.new('ShaderNodeTexImage')
        tex.image, tex.label = image, name
        tex.location = (-2270, y)
        tex.extension = 'REPEAT' if name=='ScreenUV' else 'CLIP'
        if name=='StencilUV' and image.name.startswith('wings'):
            info=nodes.new('ShaderNodeObjectInfo')
            info.location=(-2920,y-315)
            flip=calc('MULTIPLY',info.outputs['Object Index'],2,-2740,y-315)
            hand=calc('SUBTRACT',flip,1,-2550,y-315)
            mid=calc('SUBTRACT',xyz.outputs['X'],.5,-2110,y-425)
            u=calc('MULTIPLY',mid,hand,-1930,y-425)
            pair=nodes.new('ShaderNodeCombineXYZ')
            pair.location=(-1580,y-425)
            links.new(calc('ADD',u,.5,-1760,y-425),pair.inputs[0])
            links.new(calc('SUBTRACT',1,xyz.outputs['Y'],-1760,y-570),pair.inputs[1])
            links.new(pair.outputs[0],tex.inputs[0])
        else:
            links.new(coord.outputs['Vector'], tex.inputs[0])
        rgb = nodes.new('ShaderNodeSeparateColor')
        rgb.location = (-1930, y)
        links.new(tex.outputs[0], rgb.inputs[0])
        def layer(channel,pigment,under,offset):
            x = -1710 + offset
            opacity = calc('MULTIPLY',rgb.outputs[channel],xyz.outputs['Z'],x,y)
            mix = nodes.new('ShaderNodeMixRGB')
            mix.location = (x+180,y)
            replace(mix.inputs[0],opacity)
            replace(mix.inputs[1],under)
            replace(mix.inputs[2],pigment)
            return mix.outputs[0]
        if name=='ScreenUV':
            return layer(0,tuple(c+d for c,d in zip(colour,(.041,.052,.057,0))),base,0)
        if name=='StencilUV':
            enamel=(.78,.765,.665,1) if sum(colour[:3])/3 < .42 else (.022,.027,.033,1)
            base=layer(0,enamel,base,0)
        return layer(1,accent,base,380)
    if maps:
        for n in nodes:
            if n.type != 'TEX_IMAGE' or n.label.startswith('MaterialWorks '):
                continue
            key = next(key for key in MAPS if n.image.name.endswith('_' + key + '.png'))
            n.image = maps[key]
        replace(ao_mix.inputs[2], calc('MULTIPLY', ao, label['Runtime AO Remap'].outputs[0], -480, 1020))
    else:
        # Tiled parts carry scalar PBR values and contact AO instead of a unique atlas.
        base = colour
        for index,(name,image) in enumerate(decals.items()):
            base = ink(base,name,image,index)
        replace(ao_mix.inputs[1], base)
        replace(ao_mix.inputs[2], ao)
        replace(label['Tint Painted Armour'].inputs[0], float(painted))
        replace(bsdf.inputs['Emission Color'], (0, 0, 0, 1))
        if role in ('red', 'hot', 'green') or role == 'paint' and colour[2] > .9:
            replace(bsdf.inputs['Emission Color'], colour)
            bsdf.inputs['Emission Strength'].default_value = binding.get('emissiveIntensity', .42 if role == 'paint' else 1)
        if 'RimUV' not in decals:
            replace(nodes['Bump'].inputs['Normal'], (0, 0, 0))
        for channel, prop in [('Metallic','metalness'), ('Roughness','roughness')]:
            if prop=='roughness' and 'RimUV' in decals:
                continue
            value = binding[prop]
            replace(bsdf.inputs[channel].links[0].from_node.inputs[1], (value, value, value, 1))
        replace(label['Metal Surface Mask'].inputs[0], binding['metalness'] if metal else 0)
        replace(label['Paint and Metal Wear Mask'].inputs[0], float(painted))
        edge = attribute('EdgeDistances', -1200, -1000)
        separate = nodes.new('ShaderNodeSeparateXYZ')
        separate.location = (-970, -1000)
        links.new(edge.outputs['Vector'], separate.inputs[0])
        x, y, z = separate.outputs
        distance = calc('MINIMUM', calc('MINIMUM', x, y, -775, -1050), z, -560, -1050)
        chip = nodes.new('ShaderNodeMapRange')
        chip.location = (-345, -1050)
        chip.interpolation_type = 'SMOOTHSTEP'
        chip.inputs['From Min'].default_value = .0003
        chip.inputs['From Max'].default_value = .017
        chip.inputs['To Min'].default_value = 1
        chip.inputs['To Max'].default_value = 0
        links.new(distance, chip.inputs[0])
        replace(label['Edge Wear Placement'].inputs[1], chip.outputs[0])
        if patina and (painted or metal):
            # Match the broader wear pass in materialworks.js. Keep Kit02's
            # fine bump and metal response and add the low-frequency colour
            # variation lost when its original factory atlas is replaced.
            mapping=nodes.new('ShaderNodeMapping')
            mapping.label='Part-space patina'
            mapping.location=(-2500,-1700)
            mapping.inputs['Scale'].default_value=(.32,)*3
            mapping.inputs['Location'].default_value=(.81,.12,.34)
            links.new(nodes['Texture Coordinate'].outputs['Object'],mapping.inputs[0])
            def sample(key,y):
                source=label['MaterialWorks '+key]
                tex=nodes.new('ShaderNodeTexImage')
                tex.image=source.image
                tex.projection=source.projection
                tex.projection_blend=source.projection_blend
                tex.label='Patina '+key
                tex.location=(-2240,y)
                links.new(mapping.outputs[0],tex.inputs[0])
                return tex.outputs[0]
            def ramp(name,value,low,high,factor,x,y):
                remap=nodes.new('ShaderNodeMapRange')
                remap.location=(x,y)
                remap.label=name
                remap.interpolation_type='SMOOTHSTEP'
                remap.inputs['From Min'].default_value=low
                remap.inputs['From Max'].default_value=high
                remap.inputs['To Max'].default_value=factor
                links.new(value,remap.inputs[0])
                return remap.outputs[0]
            def coat(name,mode,base,factor,tone,x,y):
                mix=nodes.new('ShaderNodeMixRGB')
                mix.location=(x,y)
                mix.label=name
                mix.blend_type=mode
                replace(mix.inputs[0],factor)
                replace(mix.inputs[1],base)
                replace(mix.inputs[2],tone)
                return mix.outputs[0]
            finish=bsdf.inputs['Base Color']
            original=finish.links[0].from_socket
            broad=sample('SCRATCHES',-1610)
            dent=calc('MULTIPLY',sample('DENTS',-1950),.08,-1900,-1890)
            grime=calc('ADD',broad,dent,-1710,-1650)
            amount=min(1,patina*label['Wear Amount'].inputs[1].default_value)
            dirt=ramp('Grime',grime,.28,.47,amount,-1510,-1610)
            aged=coat('Weathered paint','MULTIPLY',original,dirt,(.69,.715,.72,1),-1280,-1600)
            edgegrain=calc('MULTIPLY',sample('EDGEWEAR',-2310),.45,-1910,-2190)
            grain=calc('ADD',broad,edgegrain,-1710,-2160)
            fine=calc('MULTIPLY',label['MaterialWorks DENTS'].outputs[0],.2,-1690,-2340)
            combined=calc('ADD',grain,fine,-1490,-2140)
            rate=ramp('Chipped edges',combined,.24,.52,amount*.86,-1270,-2120)
            exposed=calc('MULTIPLY',rate,chip.outputs[0],-1050,-2010)
            replace(finish,coat('Edge metal','MIX',aged,exposed,(.46,.421,.346,1),-820,-1780))
    # Discard the disconnected Gunship atlas, leaving only the live factory graph.
    used = set()
    def visit(node):
        if node in used:
            return
        used.add(node)
        for socket in node.inputs:
            for link in socket.links:
                visit(link.from_node)
    visit(next(n for n in nodes if n.type == 'OUTPUT_MATERIAL'))
    for n in list(nodes):
        if n not in used:
            nodes.remove(n)
    material.diffuse_color = colour
    return material


def geometry(path, record, bindings, material, mount):
    blob = path.read_bytes()
    assert hashlib.sha256(blob).hexdigest() == bindings['sha256']
    size = struct.unpack_from('<I', blob, 12)[0]
    doc = json.loads(blob[20:20+size])
    def read(index):
        a = doc['accessors'][index]
        v = doc['bufferViews'][a['bufferView']]
        assert not v.get('byteStride')
        width = {'VEC3':3, 'VEC2':2, 'SCALAR':1}[a['type']]
        dtype = {5126:'<f4', 5125:'<u4'}[a['componentType']]
        start = 28 + size + v.get('byteOffset', 0) + a.get('byteOffset', 0)
        return np.frombuffer(blob, dtype, a['count']*width, start).reshape(-1, width)
    vertices, normals, uvs, distances, contact, triangles, indices = [], [], [], [], [], [], []
    mesh = bpy.data.meshes.new(record['id'])
    offset = 0
    for i, (p, binding) in enumerate(zip(doc['meshes'][0]['primitives'], bindings['primitives'], strict=True)):
        a = p['attributes']
        pos, normal = read(a['POSITION']), read(a['NORMAL'])
        uv = read(a['TEXCOORD_0']).copy()
        uv[:,1] = 1 - uv[:,1]
        face = read(p['indices']).reshape(-1,3)
        triangles.append(face + offset)
        indices.extend([i] * len(face))
        vertices.append(pos[:,[0,2,1]] * [1,-1,1])
        normals.append(normal[:,[0,2,1]] * [1,-1,1])
        uvs.append(uv)
        distances.append(read(a['_EDGE']) if '_EDGE' in a else np.ones_like(pos))
        contact.append(read(a['COLOR_0'])[:,0])
        offset += len(pos)
        mesh.materials.append(material(binding, doc['materials'][p['material']]))
    faces = np.concatenate(triangles)
    mesh.from_pydata(np.concatenate(vertices).tolist(), [], faces.tolist())
    mesh.polygons.foreach_set('material_index', indices)
    mesh.polygons.foreach_set('use_smooth', np.ones(len(faces), dtype=bool))
    mesh.uv_layers.new(name='UVMap').data.foreach_set('uv', np.concatenate(uvs)[faces.ravel()].ravel())
    mesh.attributes.new('Contact', 'FLOAT', 'POINT').data.foreach_set('value', np.concatenate(contact))
    mesh.attributes.new('EdgeDistances', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.concatenate(distances).ravel())
    def project(name,u,v,mask):
        coords = np.column_stack((u,v,mask)).astype(np.float32)
        mesh.attributes.new(name,'FLOAT_VECTOR','POINT').data.foreach_set('vector',coords.ravel())
    x,span,height=np.concatenate(vertices).T
    if 'rim' in bindings:
        rim=RIMS[record['id']]
        assert rim['source']==bindings.get('baseHash',bindings['sha256'])
        uv=np.column_stack((x+.55*height,.86*np.arctan2(-span,height+rim['rise'])))
        uv=(uv-rim['origin'])/rim['size']
        uv[:,1]=1-uv[:,1]
        mesh.uv_layers.new(name='RimUV').data.foreach_set('uv',uv[faces.ravel()].astype(np.float32).ravel())
        mesh.uv_layers.active_index=0
    if 'screenPitch' in bindings:
        dx,dy=bindings['screenPitch']
        project('ScreenUV',x/dx,height/(2*dy),np.concatenate(normals)[:,1]>.94)
    if 'stencil' in bindings:
        spec=bindings['stencil']
        x=x+mount[0]
        z=mount[2]-span
        height=height+mount[1]
        a,b,w,h,reach=spec['placement']
        wing=record['slot']=='wings'
        u=(x-a)/w
        v=((np.abs(z) if wing else height)-b)/h
        visible=(np.concatenate(normals)[:,2]>.5) if wing else np.abs(z)>=reach
        project('StencilUV',.5+(u if wing else u*np.sign(z)),.5+v,.88*visible)
        if 'badge' in spec:
            a,b,size,reach=spec['badge']
            project('BadgeUV',((x-a)*144/size+74)/512,((height-b)*144/size+74)/160,
                    .79*(np.abs(z)>=reach))
    mesh.normals_split_custom_set_from_vertices(np.concatenate(normals).tolist())
    mesh.update()
    return mesh


def build(key, treatment=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    kit = KITS / key
    data = json.loads((kit / 'manifest.json').read_text())
    sources = templates()
    atlases = {'Corvid':atlas('Corvid')} if key == 'lifter' else {}
    for maps in atlases.values():
        for im in maps.values():
            if not im.packed_file:
                im.pack()
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new('Studio')
    scene.world.color = (.18,.21,.26)
    wear = PROFILE['lifterWear' if key == 'lifter' else 'factoryWear']
    cache = {}
    masks = {}
    hashes=json.loads((HERE/'stencils/masks.json').read_text())
    def mask(name):
        if name not in masks:
            path=HERE/'stencils'/name
            assert hashlib.sha256(path.read_bytes()).hexdigest()==hashes[name],name
            image=bpy.data.images.load(str(path))
            image.colorspace_settings.name='Non-Color'
            image.pack()
            masks[name]=image
        return masks[name]
    for row, preset in enumerate(p for p in data['presets'] if p['group']=='Factory'):
        group = bpy.data.collections.new(preset['name'])
        scene.collection.children.link(group)
        for slot in data['slots']:
            socket = bpy.data.objects.new(preset['name']+' '+slot['socket'],None)
            socket.empty_display_size = .08
            group.objects.link(socket)
            socket.location = Vector(slot['mount'])+Vector((0,18*row,0))
            for part in data['parts']+data['trims']:
                if part['slot'] != slot['id'] or part['brand'] != data['slots'][0]['parts'][row]['brand']:
                    continue
                brand = part['brand']
                bindings = BINDINGS[key][part['id']]
                def get_material(binding, original):
                    role = binding['name']
                    if treatment:
                        binding=treatment.coating(part,binding)
                    if treatment and role=='glass':
                        binding=dict(binding,roughness=.095,metalness=0)
                    kind = bindings['recipe']
                    decals={}
                    if role=='glass' and 'rim' in bindings:
                        path=HERE/'rims'/bindings['rim']
                        assert hashlib.sha256(path.read_bytes()).hexdigest()==RIMS[part['id']]['sha256']
                        image=bpy.data.images.load(str(path))
                        image.alpha_mode='CHANNEL_PACKED'
                        image.colorspace_settings.name='Non-Color'
                        image.pack()
                        decals['RimUV']=image
                    if role=='black' and 'screenPitch' in bindings:
                        decals['ScreenUV']=mask('screen.png')
                    if role=='shell' and not binding['atlas'] and 'stencil' in bindings:
                        decals['StencilUV']=mask(bindings['stencil']['mask'])
                        if 'badge' in bindings['stencil']:
                            decals['BadgeUV']=mask('core.png')
                    panel=treatment.select(part,binding) if treatment else None
                    cache_key = (brand,kind,json.dumps(binding),tuple((n,i.name) for n,i in decals.items()),panel)
                    if cache_key not in cache:
                        colour = original['pbrMetallicRoughness']['baseColorFactor']
                        accent=tuple((v/255)**2.2 for v in bytes.fromhex(data['factoryColors'][brand][2]))+(1,)
                        patina=treatment.weather(panel) if treatment else float(brand=='Corvid')
                        amount=wear[brand]*binding.get('wearGain',1)
                        mat = make_material(sources[kind], role, binding, colour, amount, atlases.get(binding['atlas']),
                                            decals,accent,patina)
                        if panel:
                            treatment.shade(mat,panel,amount)
                        if treatment and role=='glass':
                            treatment.glaze(mat)
                        detail=' '+part['slot'] if decals else ''
                        mat.name = f'MW {brand} {kind}{detail} {role}' + (' Forge' if binding['atlas'] else '')
                        cache[cache_key] = mat
                    return cache[cache_key]
                path=kit/part['asset']
                if treatment:
                    path,bindings=treatment.source(part['id'],path,bindings)
                mesh = geometry(path, part, bindings, get_material,slot['mountGltf'])
                if treatment:
                    treatment.project(mesh,slot['mountGltf'],bindings['primitives'])
                assert len(mesh.polygons)*slot['instances'] == part['triangles']
                for side in range(slot['instances']):
                    obj = bpy.data.objects.new(part['id']+('_mirror' if side else ''),mesh)
                    group.objects.link(obj)
                    obj.parent = socket
                    obj['partId'] = part['id']
                    obj['socket'] = slot['socket']
                    if side:
                        obj.scale.y = -1
                        if part['slot']=='wings':
                            obj.pass_index = 1
                    obj.hide_render = obj.hide_viewport = part['id'] != preset['build'][slot['id']]
    assert len(bpy.data.meshes) == len(BINDINGS[key])
    if treatment:
        treatment.interiors(scene)
    for mat in sources.values():
        bpy.data.materials.remove(mat)
    for name, location, energy, size in [('Key',(-5,-5,9),1800,5),('Rim',(2,6,5),2100,4),('Fill',(-4,-5,1),360,6)]:
        light = bpy.data.lights.new(name, 'AREA')
        light.energy, light.size = energy, size
        obj = bpy.data.objects.new(name,light)
        scene.collection.objects.link(obj)
        obj.location = location
        obj.rotation_euler = (-obj.location).to_track_quat('-Z','Y').to_euler()
    camera = bpy.data.objects.new('Camera',bpy.data.cameras.new('Review'))
    scene.collection.objects.link(camera)
    camera.location = (-8,-14,5)
    camera.rotation_euler = (Vector((.6,0,.12))-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = dict(scout=9,gunship=12,assault=12,lifter=16)[key]
    scene.camera = camera
    scene.render.engine = 'BLENDER_EEVEE'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.render.resolution_x, scene.render.resolution_y = 1440, 860
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.filepath = '//' + key + '.jpg'
    bpy.context.preferences.filepaths.save_version = 0
    output=treatment.output if treatment else HERE
    bpy.ops.wm.save_as_mainfile(filepath=str(output / (key + '.blend')), compress=True)
    print(key,len(BINDINGS[key]),'parts and trims',len(cache),'materials',flush=True)


if __name__=='__main__':
    for key in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else BINDINGS):
        build(key)
