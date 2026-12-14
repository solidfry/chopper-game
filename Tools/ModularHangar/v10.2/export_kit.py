"""Write one glTF 2.0 GLB per mount. No Blender exporter preferences or external add-ons."""
import json
import math
import struct
import sys
from pathlib import Path
from collections import defaultdict
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parent / 'kits' / sys.argv[-1]
OUT = ROOT/'parts'
OUT.mkdir(exist_ok=True,parents=True)


def gltf(v):
    return [round(t,6) for t in (v[0],v[2],-v[1])]


def unity(v):
    return [round(t,6) for t in (v[1],v[2],-v[0])]


def evaluated(origin):
    """Collect split normals after bevel/normal modifiers. UV0 tiles every metre."""
    graph=bpy.context.evaluated_depsgraph_get()
    batches=defaultdict(list)
    vertices, triangles, owners=[],[],[]
    for child in origin.children:
        obj=child.evaluated_get(graph)
        mesh=obj.to_mesh()
        mesh.calc_loop_triangles()
        mat=origin.matrix_world.inverted() @ obj.matrix_world
        normal_matrix=mat.to_3x3().inverted().transposed()
        offset=len(vertices)
        vertices.extend(mat @ v.co for v in mesh.vertices)
        normals=[(normal_matrix @ n.vector).normalized() for n in mesh.corner_normals]
        atlas=mesh.uv_layers.get('ForgeUV')
        packed=mesh.uv_layers.get('Packed')
        for tri in mesh.loop_triangles:
            role=mesh.materials[tri.material_index].name
            idx=tuple(offset+i for i in tri.vertices)
            triangles.append(idx)
            owners.append(child.name)
            n=tri.normal
            axis=max(range(3),key=lambda i:abs(n[i]))
            original=bool(obj.get('forge')) or bool(atlas and any(atlas.data[l].uv.length for l in tri.loops))
            for i,l in zip(idx,tri.loops):
                v=vertices[i]
                uv=(v[(axis+1)%3], v[(axis+2)%3])
                if packed:
                    uv=tuple(packed.data[l].uv)
                elif original:
                    u,w=atlas.data[l].uv
                    uv=(u,1-w)
                batches[role,original].append((i,tuple(round(x,5) for x in normals[l]),uv))
        obj.to_mesh_clear()
    return batches,vertices,triangles,owners


def bake_ao(tree,v,n):
    # Local contact occlusion, deliberately independent of the equipped neighbours.
    n=Vector(n)
    u=n.orthogonal().normalized()
    t=n.cross(u)
    p=v+n*.002
    shade=1.
    for d in (n,n+u*1.3,n-u*1.3,n+t*1.3,n-t*1.3):
        distance=tree.ray_cast(p,d.normalized(),.22)[3]
        if distance is not None:
            shade-=.125*(1-distance/.22)
    return round(max(.32,shade),3)


def wear_edges(vertices,triangles):
    # Mesh indices precede UV / normal splits. Reject triangulation diagonals
    # and coplanar material seams, including those between different batches.
    # Restore adjacency across UVs, materials and split normals of packed GLBs.
    welded={}
    ids=[welded.setdefault(tuple(round(v,5) for v in p),i) for i,p in enumerate(vertices)]
    faces=defaultdict(list)
    for a,b,c in triangles:
        normal=(vertices[b]-vertices[a]).cross(vertices[c]-vertices[a]).normalized()
        for edge in ((a,b),(b,c),(c,a)):
            key=tuple(sorted(ids[i] for i in edge))
            if key[0]!=key[1] and normal.length_squared>.5:
                faces[key].append((normal,tuple(sorted(edge))))
    limit=math.cos(math.radians(31))
    return {e for pair in faces.values() if len(pair)==2 and pair[0][0].dot(pair[1][0])<limit
            for n,e in pair}

def wear_corners(records,vertices,edges):
    # Interpolate a distance in metres to each of the three opposite edges.
    # A constant 1 m masks out smooth or internal edges in the shader.
    for t in range(0,len(records),3):
        tri=records[t:t+3]
        a,b,c=(vertices[r[0]] for r in tri)
        area2=(b-a).cross(c-a).length
        height=[]
        for j in range(3):
            u,v=sorted((tri[j-2][0],tri[j-1][0]))
            length=(vertices[u]-vertices[v]).length
            height.append(area2/length if (u,v) in edges and length>1e-6 else None)
        for i,r in enumerate(tri):
            yield (*r,tuple(1. if h is None else h if i==j else 0. for j,h in enumerate(height)))

def export_part(origin,item,slot,stage=None):
    batches,vertices,triangles,owners=evaluated(origin)
    local=BVHTree.FromPolygons(vertices,triangles,all_triangles=True,epsilon=.0001)
    data=bytearray()
    doc=dict(asset=dict(version='2.0',generator='ModularHangar v10.2'),scene=0,
             scenes=[dict(nodes=[0])],nodes=[dict(name=item['id'],mesh=0,
                extras=dict(partId=item['id'],slotId=slot['id']))],
             meshes=[dict(primitives=[])],materials=[],accessors=[],bufferViews=[])
    def stream(values,kind,integer=False):
        dim=len(values[0])
        fmt=struct.Struct('<'+str(dim)+('I' if integer else 'f'))
        start=len(data)
        for row in values:
            data.extend(fmt.pack(*row))
        doc['bufferViews'].append(dict(buffer=0,byteOffset=start,byteLength=len(data)-start,
                                       target=34963 if integer else 34962))
        accessor=dict(bufferView=len(doc['bufferViews'])-1,componentType=5125 if integer else 5126,
                      count=len(values),type=kind)
        if kind=='VEC3':
            accessor.update(min=list(fmt.unpack(fmt.pack(*map(min,zip(*values))))),
                            max=list(fmt.unpack(fmt.pack(*map(max,zip(*values))))))
        doc['accessors'].append(accessor)
        return len(doc['accessors'])-1

    chipped=slot['id'] in ('cab','core','wings','boost')
    edges=wear_edges(vertices,triangles) if chipped else None
    occlusion={}
    for (role,original),records in sorted(batches.items()):
        mat=bpy.data.materials[role]
        role=mat['role']
        mat_id=len(doc['materials'])
        material=dict(name=role,pbrMetallicRoughness=dict(baseColorFactor=list(mat.diffuse_color),
                      metallicFactor=mat.metallic,roughnessFactor=mat.roughness))
        if role in ('hot','green','red') or (role=='paint' and item['brand']=='Arcus'):
            material['emissiveFactor']=list(mat.diffuse_color)[:3]
        if original: material['extras']={'forge':True}
        doc['materials'].append(material)
        worn=chipped and role in ('shell','trim','dark','paint')
        if worn:records=wear_corners(records,vertices,edges)
        table={}
        indices=[(table.setdefault(r,len(table)),) for r in records]
        pos,norm,uv,color=[],[],[],[]
        for i,n,coords,*extra in table:
            p=vertices[i]
            pos.append(gltf(p))
            norm.append(gltf(n))
            uv.append(coords)
            if (i,n) not in occlusion:
                occlusion[i,n]=bake_ao(local,p,n)
            color.append((occlusion[i,n],)*3)
        attrs=dict(POSITION=stream(pos,'VEC3'),NORMAL=stream(norm,'VEC3'),
                   TEXCOORD_0=stream(uv,'VEC2'),COLOR_0=stream(color,'VEC3'))
        if worn:attrs['_EDGE']=stream([r[3] for r in table],'VEC3')
        doc['meshes'][0]['primitives'].append(dict(attributes=attrs,
            indices=stream(indices,'SCALAR',True),material=mat_id))
    doc['buffers']=[dict(byteLength=len(data))]
    header=json.dumps(doc,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    binary=struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(data),len(header),b'JSON')
    binary+=header+struct.pack('<I4s',len(data),b'BIN\x00')+data
    if stage is not None:
        stage.parent.mkdir(exist_ok=True)
        stage.write_bytes(binary)
        return
    path=OUT/(item['id']+'.glb')
    path.write_bytes(binary)
    world=[p+Vector(slot['mount']) for p in vertices]
    if slot.get('paired'):
        assert min(p.y for p in world)>0
        count=len(world)
        world.extend(Vector((v.x,-v.y,v.z)) for v in world[:count])
        triangles.extend(tuple(i+count for i in reversed(t)) for t in triangles[:])
    tree=BVHTree.FromPolygons(world,triangles,all_triangles=True,epsilon=.0001)
    record=dict(id=item['id'],slot=slot['id'],asset=path.relative_to(ROOT).as_posix(),
                triangles=len(triangles),materials=sorted({bpy.data.materials[r]['role'] for r,_ in batches}),
                boundsUnity=dict(min=list(map(min,zip(*map(unity,world)))),max=list(map(max,zip(*map(unity,world))))))
    if 'wheelCount' in item:
        record['wheelCount']=item['wheelCount']
    return record,tree,world,triangles


def import_kit(source,catalog,old,adapt=None):
    """Rebuild audit meshes from the exact V8 packed GLB streams, including paired halves."""
    import shutil
    def read(record):
        target=ROOT/record['asset']
        shutil.copyfile(source/record['asset'],target)
        if adapt: adapt(target,record)
        raw=target.read_bytes()
        size=struct.unpack_from('<I',raw,12)[0]
        doc=json.loads(raw[20:20+size])
        s=next(s for s in catalog['slots'] if s['id']==record['slot'])
        if record['slot']=='gear' and not record.get('type'):
            record['type']='skids' if record['id'] in ('reeds','trestle') else 'wheels'
        def values(idx):
            a=doc['accessors'][idx]
            v=doc['bufferViews'][a['bufferView']]
            assert not v.get('byteStride')
            start=28+size+v.get('byteOffset',0)+a.get('byteOffset',0)
            fmt={(5126,'VEC3'):'<fff',(5125,'SCALAR'):'<I'}[a['componentType'],a['type']]
            return struct.iter_unpack(fmt,raw[start:start+a['count']*struct.calcsize(fmt)])
        points,faces=[],[]
        for primitive in doc['meshes'][0]['primitives']:
            offset=len(points)
            points.extend(Vector((x,-z,y))+Vector(s['mount']) for x,y,z in values(primitive['attributes']['POSITION']))
            indices=[offset+i for i, in values(primitive['indices'])]
            faces.extend(zip(indices[::3],indices[1::3],indices[2::3]))
        if s.get('paired'):
            n=len(points)
            points.extend(Vector((x,-y,z)) for x,y,z in points[:])
            faces.extend(tuple(i+n for i in reversed(f)) for f in faces[:])
        if adapt:
            record['boundsUnity']={k:list(map(fn,zip(*map(unity,points)))) for k,fn in [('min',min),('max',max)]}
        assert len(faces)==record['triangles']
        return record,BVHTree.FromPolygons(points,faces,all_triangles=True,epsilon=.0001),points,faces
    return [{r['id']:read(r) for r in group} for group in old]


def audit(catalog,built,trims):
    import itertools
    slots=catalog['slots']
    counts={'contacts':0,'fairingContacts':0,'configurations':0}
    issues=[]
    for a,b in itertools.combinations(slots,2):
        for left,right in itertools.product(a['parts'],b['parts']):
            x,y=left['id'],right['id']
            required=(a['id'] in built[y][0]['parents'] or b['id'] in built[x][0]['parents'])
            overlap=built[x][1].overlap(built[y][1])
            if required:
                if not overlap: issues.append(('Detached',x,y))
                counts['contacts']+=1
            elif overlap and 'armour' in (x,y):
                # Switchyard shoulders wrap the cab sides and support both engine beds.
                assert 'armour' in (x,y), ('Unexpected contact',x,y)
                mate = y if x=='armour' else x
                if built[mate][0]['slot']=='cab':
                    lo,hi=(-2.55,-.84,-.60),(-.50,.84,.68)
                else:
                    assert built[mate][0]['slot']=='boost', ('Unexpected contact',x,y)
                    lo,hi=(-1.12,-1.4,-.05),(2.35,1.4,.6)
                for i,_ in overlap:
                    center=sum((built[x][2][v] for v in built[x][3][i]),Vector())/3
                    assert all(a<=v<=b for a,v,b in zip(lo,center,hi)), (x,y,center)
                counts['fairingContacts']+=1
            elif overlap:
                center=sum((built[x][2][v] for v in built[x][3][overlap[0][0]]),Vector())/3
                issues.append(('Unexpected contact',x,y,unity(center)))
    assert not issues,issues
    for key,(record,tree,points,faces) in built.items():
        if record['slot']!='gear': continue
        if record.get('type')=='wheels':
            # Each wheel must sit on the same plane, independent of aircraft mix.
            bottom=min(v.z for v in points)
            feet=[v for v in points if v.z<bottom+.003]
            for sign in (-1,1):
                pair=[v for v in feet if sign*v.x>0]
                assert pair,(key,sign,'missing ground contact')
                if max(abs(v.y) for v in pair)>.4:
                    assert min(v.y for v in pair)<-.4 and max(v.y for v in pair)>.4
            if 'wheelCount' in record:
                # Count individual contact patches, including both tyres of every bogie.
                contacts=0
                for front,parent in ((True,'cab'),(False,record['parents'][1])):
                    positions=sorted(v.y for v in feet if (v.x<0)==front)
                    tracks=[[positions[0]]]
                    for value in positions[1:]:
                        if value-tracks[-1][-1]>.135: tracks.append([])
                        tracks[-1].append(value)
                    contacts+=len(tracks)
                    assert all(abs(a+b)<.005 for a,b in zip(positions,reversed(positions))),key
                    # A centred leg seats in the middle. Every outboard leg must
                    # intersect the right host on its own side, on either brand.
                    for host,(other,skin,_,_) in built.items():
                        if other['slot']!=parent: continue
                        ys=[sum(points[i].y for i in faces[t])/3 for t,_ in tree.overlap(skin)]
                        if len(tracks)==1 or (front and key=='liftergear'):
                            # Two tyres on the Corvid nose truck share a single centre fork.
                            assert any(abs(y)<.18 for y in ys),(key,host,'missing central mount')
                        else:
                            assert min(ys)<-.22 and max(ys)>.22,(key,host,'missing side mount')
                assert contacts==record['wheelCount'],(key,contacts,'tyres touching ground')
                counts['groundedTyres']=counts.get('groundedTyres',0)+contacts
            counts['wheelFits']=counts.get('wheelFits',0)+1
            continue
        # Check that both feet meet the floor fore and aft, and both pairs of
        # struts enter all compatible shells. Blender axes here are -Z, X, Y.
        bottom=min(p.z for p in points)
        for side in (-1,1):
            patch=[v.x for v in points if v.z<=bottom+.002 and side*v.y>.59]
            assert min(patch)<-1 and max(patch)>1,(key,side,'unstable footprint')
            for host,(other,skin,_,_) in built.items():
                if other['slot'] not in record['parents']: continue
                assert any(all(side*points[i].y>0 for i in faces[t])
                           for t,_ in tree.overlap(skin)),(key,side,host)
        counts['skidFits']=counts.get('skidFits',0)+1
    for ids in itertools.product(*[[p['id'] for p in s['parts']] for s in slots]):
        parts={s['id']:built[key][0] for s,key in zip(slots,ids)}
        floor=parts['gear']['boundsUnity']['min'][1]
        assert all(v['boundsUnity']['min'][1]-floor>=.15 for k,v in parts.items() if k!='gear')
        counts['configurations']+=1
    for key,(rec,_,points,_) in built.items():
        if rec['slot']!='rotor': continue
        discs=rec.get('sweptDiscsUnity')
        if not discs:
            # Legacy single-axis / coaxial kits. Use the lower swept plane.
            radius=max(math.hypot(v.x,v.y) for v in points)
            low=min(v.z for v in points if math.hypot(v.x,v.y)>.93)
            discs=[dict(x=0,z=0,radius=radius,low=low)]
        for a,b in itertools.combinations(discs,2):
            assert math.hypot(a['x']-b['x'],a['z']-b['z'])>a['radius']+b['radius']+.05,key
        for d in discs:
            for other,(piece,_,vs,_) in {**built,**trims}.items():
                if piece['slot']=='rotor':continue
                assert all(v.z<d['low']-.05 or math.hypot(v.x+d['z'],v.y-d['x'])>d['radius']+.05
                           for v in vs),(other,key,d)
            counts['rotorEnvelopes']=counts.get('rotorEnvelopes',0)+1
    print('Validated',counts)
    return counts
