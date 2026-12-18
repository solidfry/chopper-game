"""Optional Harrow-to-Harrow loft. Keep the universal M2 pair for mixed builds."""
import json,sys,hashlib,struct
from pathlib import Path
import numpy as np
from mathutils import Vector,geometry

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'v11'))
sys.dont_write_bytecode=True
from refit import batches,islands
BASE=ROOT.parent/'v11/kits/gunship/parts'
OUT=ROOT/'joined'
OUT.mkdir(exist_ok=True)
keys={'harrowcab':0.,'harrow':.54}
hulls={k:max(islands(list(batches(BASE/(k+'.glb')))),key=len) for k in keys}
def perimeter(k):
    return sorted((h,z) for x,h,z in hulls[k] if abs(x+keys[k])<1e-5)
shared=dict(zip(perimeter('harrow'),perimeter('harrowcab'),strict=True))
assert len(shared)==52 and all(np.linalg.norm(np.subtract(p,q))<3e-6 for p,q in shared.items())

def guide(key,x):
    ring=sorted((h-.6*abs(z),abs(z)) for u,h,z in hulls[key]
                if abs(u+keys[key]-x)<.0001 and h>.015)
    assert len(ring)>18
    return np.array(ring).T

# Follow the existing upper sections on both sides of the socket. Oblique
# rays also sample the radius where the side rolls into the roof.
front=guide('harrowcab',-.498)
aft=guide('harrow',.488)
def move(p,key):
    u,h,z=p
    x=u+keys[key]
    if p not in hulls[key]:
        return p
    if abs(x)<1e-5:
        if key=='harrow':
            h,z=shared[h,z]
        x=0.
    if not -.498<x<.488 or h<=.065 or abs(z)<.12:
        return u,h,z
    s=h-.6*abs(z)
    if s>min(front[0,-1],aft[0,-1]) or s<max(front[0,0],aft[0,0]):
        return u,h,z
    t=(x+.498)/.986
    lateral=(1-t)*np.interp(s,*front)+t*np.interp(s,*aft)
    # Fade into the lower chine and stop before the flat roof. Preserve
    # the narrow mating band, and never move the lower universal frame.
    fade=lambda a: min(1.,max(0.,a))**2*(3-2*min(1.,max(0.,a)))
    w=fade((s+.38)/.17)*fade((.93-s)/.18)
    delta=(lateral-abs(z))*w
    return (u,h+.6*delta,z+np.copysign(1.,z)*delta)

def build(key):
    raw=bytearray((BASE/(key+'.glb')).read_bytes())
    size=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+size])
    def accessor(i):
        a=doc['accessors'][i]
        b=doc['bufferViews'][a['bufferView']]
        assert 'byteStride' not in b
        return np.frombuffer(raw,'<f4',a['count']*3,28+size+b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)
    moved=0
    for primitive,stream in zip(doc['meshes'][0]['primitives'],batches(BASE/(key+'.glb')),strict=True):
        role,original,n,_,tris=stream
        a=primitive['attributes']
        pos=accessor(a['POSITION'])
        normals=accessor(a['NORMAL'])
        old=pos.copy()
        pos[:]=[move(p,key) for p in original]
        changed=np.any(pos!=old,axis=1)
        if not changed.any():
            continue
        assert role!='glass',role
        moved+=int(changed.sum())
        bounds=doc['accessors'][a['POSITION']]
        bounds.update(min=pos.min(axis=0).tolist(),max=pos.max(axis=0).tolist())
        tri=np.array(tris)
        if role=='trim':
            # The cap uses diagonals chosen for the narrower universal
            # socket. Tessellate its new perimeter without changing any edge.
            cap=np.all(abs(pos[tri,0]+keys[key])<1e-5,axis=1)
            assert cap.sum()==50
            boundary=set()
            for a,b,c in tri[cap]:
                for i,j in ((a,b),(b,c),(c,a)):
                    edge=(original[i],original[j])
                    if edge[::-1] in boundary:
                        boundary.remove(edge[::-1])
                    else:
                        boundary.add(edge)
            ref={original[k]:k for k in tri[cap].flat}
            edges=dict(boundary)
            ring=[min(edges)]
            while edges:
                ring.append(edges.pop(ring[-1]))
            assert ring.pop()==ring[0] and len(ring)==52
            loop=[ref[p] for p in ring]
            triangles=geometry.tessellate_polygon([[Vector((pos[i,1],pos[i,2],0)) for i in loop]])
            captris=np.array(loop)[triangles]
            expected=-1 if key=='harrow' else 1
            pts=pos[captris]
            orient=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])[:,0]
            if orient[0]*expected<0:
                captris=captris[:,::-1]
            tri[cap]=captris
            a=doc['accessors'][primitive['indices']]
            view=doc['bufferViews'][a['bufferView']]
            dest=np.frombuffer(raw,'<u4',a['count'],28+size+view.get('byteOffset',0)+a.get('byteOffset',0))
            dest[:]=tri.ravel()
            normals[loop]=(expected,0,0)
        def faces(v):
            a,b,c=v[tri].transpose(1,0,2).astype('d')
            return np.cross(b-a,c-a)
        fn=faces(pos)
        active=np.any(changed[tri],axis=1)
        assert np.all(np.linalg.norm(fn[active],axis=1)>1e-12),role
        # Average new incident normals by corner angle across duplicated
        # positions, keeping hard splits and socket end caps independent.
        sums={}
        indices={}
        for i in np.flatnonzero(active):
            normal=fn[i]/np.linalg.norm(fn[i])
            for j,k in enumerate(tri[i]):
                if not changed[k]:
                    continue
                b,c=pos[tri[i,[j-1,j-2]]].astype('d')-pos[k]
                angle=np.arctan2(np.linalg.norm(np.cross(b,c)),b@c)
                group=(original[k],tuple(np.round(n[k],3)))
                sums[group]=sums.get(group,0)+angle*normal
                indices[k]=group
        for i,g in indices.items():
            vec=sums[g]
            normals[i]=vec/np.linalg.norm(vec)
            # Follow the continuous shoulder rather than the diagonal of
            # individual triangles through the rounded upper corners.
            u,h,z=pos[i]
            x=u+keys[key]
            s=h-.6*abs(z)
            if -.19<s<.72 and role!='trim' and abs(normals[i,0])<.62:
                t=(x+.498)/.986
                width=lambda q:(1-t)*np.interp(q,*front)+t*np.interp(q,*aft)
                dz=(width(s+.060)-width(s-.060))/.12
                dx=(np.interp(s,*aft)-np.interp(s,*front))/.986
                vec=np.array([-dx,-dz,np.sign(z)*(1+.6*dz)])
                vec/=np.linalg.norm(vec)
                if normals[i]@vec>.80:
                    normals[i]=vec
        assert np.isfinite(normals).all()
        facing=(fn*normals[tri].sum(axis=1)).sum(axis=1)
        assert (facing[active]>0).all(),(key,role,np.sum(facing[active]<=0))
        print(key,role,int(changed.sum()),round(float(abs(pos-old).max()),4))
    assert moved>100
    header=json.dumps(doc,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    result=raw[:12]+struct.pack('<I4s',len(header),b'JSON')+header+raw[20+size:]
    struct.pack_into('<I',result,8,len(result))
    (OUT/(key+'.glb')).write_bytes(result)
    return dict(sha256=hashlib.sha256(result).hexdigest(),source=hashlib.sha256((BASE/(key+'.glb')).read_bytes()).hexdigest())

if __name__=='__main__':
    meta={key:build(key) for key in keys}
    (OUT/'fit.json').write_text(json.dumps(meta,indent=2)+'\n')
