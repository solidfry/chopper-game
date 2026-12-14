"""Rehydrate exported V8/V8.3 surfaces in Blender and add fitted assemblies."""
import json,struct
import bpy
import numpy as np
from sections import section
import gunship_detail, scout_detail
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from forms.geo import Builder
from forms.materials import C
import arcus_panels

def aft_profile(base,record,cls):
    # Preserve each socket and taper into it from the body. The source meshes
    # include curved sections and UV seams, so work in actual longitudinal cuts.
    ends={'scout':1.78,'gunship':2.64,'assault':2.29}
    end=ends[cls]
    start=end-{'scout':1.092,'gunship':1.135,'assault':1.123}[cls]
    xs=np.linspace(start,end-.001,59)
    old=np.array(section(base/record['asset'],xs))
    u=((xs-start)/(end-start))[:,None]
    # Elliptic shoulders ease out into straight flanks. Do not pull the
    # Switchyard cargo rail or lower armour up into the primary skin.
    toward=(1-u)**np.array([1.25,1.11,1.6])
    target=old[-1]+(old[0]-old[-1])*toward
    if record['id']=='thirdrail':
        target[:,1]=old[:,1]
    if record['id']=='harrow':
        # Lift the low saddle before the tail and carry more width rearward.
        target[:,0]+=.026*np.sin(np.pi*u[:,0])
        target[:,1]-=.027*np.sin(np.pi*u[:,0])
    target[-1]=old[-1]
    values=target/old
    slope=np.gradient(values,xs,axis=0)
    def apply(v,n):
        if start<v.x<end-.001:
            iy=1 if v.z<0 else 2
            sy,sz=(np.interp(v.x,xs,values[:,j]) for j in (0,iy))
            dy,dz=(np.interp(v.x,xs,slope[:,j]) for j in (0,iy))
            n.y/=sy
            n.z/=sz
            n.x-=n.y*v.y*dy+n.z*v.z*dz
            v.y*=sy
            v.z*=sz
    return apply

def restore(cls,base,record,slot,group,root,mats):
    raw=(base/record['asset']).read_bytes()
    n=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+n])
    def read(index,fmt):
        a=doc['accessors'][index]
        buf=doc['bufferViews'][a['bufferView']]
        start=28+n+buf.get('byteOffset',0)+a.get('byteOffset',0)
        return list(struct.iter_unpack(fmt,raw[start:start+struct.calcsize(fmt)*a['count']]))
    offset=Vector(slot['mount'])
    key=record['id']
    brand=record['brand']
    sid=slot['id']
    assert brand=='Arcus' and (sid=='boost' or key in ('wisp','lance'))
    reshape=aft_profile(base,record,cls) if key=='lance' else None
    front=gunship_detail.interface(base,record) if key=='lance' else None
    points,faces=[],[]
    for p in doc['meshes'][0]['primitives']:
        mat=doc['materials'][p['material']]
        attr=p['attributes']
        positions=read(attr['POSITION'],'<fff')
        normals=read(attr['NORMAL'],'<fff')
        uv=read(attr['TEXCOORD_0'],'<ff')
        idx=[i for i, in read(p['indices'],'<I')]
        tris=list(zip(idx[::3],idx[1::3],idx[2::3]))
        verts,norm=[],[]
        for (a,h,c),(na,nh,nc) in zip(positions,normals):
            v=Vector((a,-c,h))+offset
            normal=Vector((na,-nc,nh))
            if reshape:reshape(v,normal)
            if front:front(v,normal)
            verts.append(v-offset)
            norm.append(normal.normalized())
            points.append((v.y,v.z,-v.x))
        count=len(points)-len(verts)
        faces.extend((a+count,b+count,c+count) for a,b,c in tris)
        mesh=bpy.data.meshes.new(key+'_'+mat['name'])
        mesh.from_pydata(verts,[],tris,shade_flat=False)
        mesh.materials.append(mats[C(mat['name'])])
        tex=mesh.uv_layers.new(name='Packed')
        tex.data.foreach_set('uv',[v for i in idx for v in uv[i]])
        mesh.normals_split_custom_set_from_vertices(norm)
        mesh.update()
        obj=bpy.data.objects.new(mesh.name,mesh)
        obj['forge']=bool(mat.get('extras',{}).get('forge'))
        group.objects.link(obj)
        obj.parent=root
    b=Builder()
    tree=BVHTree.FromPolygons(points,faces,all_triangles=True)
    b.hit=lambda origin,direction,everything=False:tree.ray_cast(Vector(origin),Vector(direction))[:2]
    if sid=='boost':
        arcus_panels.housing(b,points,tree)
        return b
    if cls=='scout':
        b.fittings=Builder()
        b.fittings.hit=b.hit
        scout_detail.fit(b.fittings,brand,sid,tree)
        return b
    b.fittings=Builder()
    b.fittings.hit=b.hit
    gunship_detail.fit(b.fittings,brand,sid,key,tree)
    return b
