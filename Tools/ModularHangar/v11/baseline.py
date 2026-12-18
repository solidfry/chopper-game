"""Compare V11 with the immutable V10.4 kit from HEAD before packaging."""
import hashlib
import io
import json
import struct
import subprocess
import tarfile
from collections import Counter
from pathlib import Path
from refit import batches, islands

ROOT=Path(__file__).resolve().parent


def triangles(raw):
    size=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+size])
    def stream(index,fmt):
        a=doc['accessors'][index]
        view=doc['bufferViews'][a['bufferView']]
        start=28+size+view.get('byteOffset',0)+a.get('byteOffset',0)
        return struct.iter_unpack(fmt,raw[start:start+struct.calcsize(fmt)*a['count']])
    for primitive in doc['meshes'][0]['primitives']:
        role=doc['materials'][primitive['material']]['name']
        xyz=list(stream(primitive['attributes']['POSITION'],'<fff'))
        corners=(xyz[i] for i, in stream(primitive['indices'],'<I'))
        for a,b,c in zip(corners,corners,corners):
            yield role,a,b,c


def fingerprint(raw):
    faces=[]
    for role,a,b,c in triangles(raw):
        faces.append((role,min((a,b,c),(b,c,a),(c,a,b))))
    return hashlib.sha256(str(sorted(faces)).encode()).hexdigest()


# Extra (open, multiply shared) edges allowed per part, with the reason.
# liftertail: joints.densify splits the root ring to take the socket shape;
# the hidden root cap is two faces back to back, so each new cap edge counts
# as shared by four faces. The outside stays closed.
EDGE_ALLOWANCE={}   # e.g. 'liftertail':(0,2) if a part may keep open root ring edges


def irregular_edges(raw):
    # Compare shared positions across material, normal and UV splits.
    counts=Counter()
    for _,a,b,c in triangles(raw):
        for i,j in ((a,b),(b,c),(c,a)):
            counts[(i,j) if i<j else (j,i)]+=1
    return sum(n==1 for n in counts.values()),sum(n>2 for n in counts.values())


def check_lifter_hardware(folder):
    from math import hypot
    pod=folder/'lifterwings.glb'
    check_skin(pod)
    batches_pod=list(batches(pod))
    body=max(islands(batches_pod),key=len)
    # Both covers and catches must be part of the *same* watertight
    # housing. Sampling across the roof also catches a surviving flat lid.
    for center in [-.682,1.63]:
        for offset,span,depth in ((.11,-1.65,.009),(.01,-1.741,.031)):
            x=center+offset
            hits=[]
            for role,v,n,uv,tris in batches_pod:
                for t in tris:
                    (a,b,c),(d,e,f),(g,h,i)=(v[j] for j in t)
                    det=(d-a)*(i-c)-(g-a)*(f-c)
                    if abs(det)<1e-10:
                        continue
                    u=((x-a)*(i-c)-(span-c)*(g-a))/det
                    w=((span-c)*(d-a)-(x-a)*(f-c))/det
                    y=b+u*(e-b)+w*(h-b)
                    if min(u,w,1-u-w)>=-1e-7 and y>-.35:
                        hits.append((y,v[t[0]] in body))
            assert len(hits)==1 and hits[0][1],hits
            assert abs(-.266151-abs(x-.66665)*.005142-depth-hits[0][0])<.00001
    engine=list(batches(folder/'lifterboost.glb'))
    blades=[g for g in islands(engine) if len(g)==35 and max(x for x,h,z in g)<-1.31]
    assert len(blades)==15
    for blade in blades:
        assert .064<min(x for x,h,z in blade)+1.465<.066
        assert .0059<.258-max(hypot(h-1.10494,z+1.24065) for x,h,z in blade)<.0061
    print('Lifter doors, recessed pulls, compressor setback and tip clearance passed.')


def check_cargo(folder):
    """Check the seal in exported glTF coordinates, including mixed M4 tails."""
    from math import atan2, hypot
    path=folder/'cargo.glb'
    check_skin(path)
    hull=max(islands(list(batches(path))),key=len)
    rows={}
    for x,h,z in hull:
        if x>=1.60999:
            rows.setdefault(x,[]).append((h,z))
    assert len(rows)>=12
    end=rows.pop(max(rows))
    cap=[p for p in end if hypot(p[0]-.247,p[1])>.001]
    assert len(cap)==72 and len(end)==73
    def perimeter(points):
        ring=sorted(points,key=lambda p:atan2(p[1],p[0]-.247))
        return list(zip(ring,ring[1:]+ring[:1]))
    def distance(p,a,b):
        h,z=b[0]-a[0],b[1]-a[1]
        u,v=p[0]-a[0],p[1]-a[1]
        t=min(1,max(0,(u*h+v*z)/(h*h+z*z)))
        return hypot(u-t*h,v-t*z)
    for name in ('cargo','lifter','halo','nightfreight'):
        other={(h,z) for _,v,*_ in batches(folder/(name+'tail.glb'))
               for x,h,z in v if abs(x)<1e-6}
        for points,target in ((cap,other),(other,cap)):
            segments=perimeter(target)
            error=max(min(distance(p,a,b) for a,b in segments) for p in points)
            assert error<.00001,(name,error)
    # Sample each section horizontally. A folded shoulder widens again
    # toward the roof or expands along the taper.
    widths=[]
    for row in [rows[x] for x in sorted(rows)]+[cap]:
        assert min(h for h,z in row if abs(z)<1e-6)<-.56
        section=[]
        for height in (.55,.67,.79,.91,1.01):
            hits=[a[1]+(b[1]-a[1])*(height-a[0])/(b[0]-a[0])
                  for a,b in perimeter(row) if min(a[0],b[0])<=height<max(a[0],b[0])]
            assert len(hits)==2 and abs(sum(hits))<1e-5
            section.append(max(hits))
        assert all(a>b for a,b in zip(section,section[1:])),section
        if widths:
            assert all(a>b for a,b in zip(widths,section)),(widths,section)
        widths=section
    print('Cargo shoulders, keel and all four M4 tail perimeters passed.')


def enclosed(streams,point,cache={}):
    """True if point lies inside the closed visor island (glass, not the hull)."""
    key=id(streams)
    if key not in cache:
        glass={v[i] for role,v,_,_,f in streams if role=='glass' for t in f for i in t}
        # The hull (largest island) also has glass faces. Take the visor.
        groups=list(islands(streams))
        hull=max(groups,key=len)
        shell=next(g for g in groups if g is not hull and not g.isdisjoint(glass))
        cache.clear()
        cache[key]=[[v[i] for i in t] for _,v,_,_,f in streams for t in f if v[t[0]] in shell]
    # Count crossings of a skewed ray. An odd count is inside.
    d=(.0123,1.,.0371)
    hits=0
    for a,b,c in cache[key]:
        e1=[b[i]-a[i] for i in range(3)]; e2=[c[i]-a[i] for i in range(3)]
        h=[d[1]*e2[2]-d[2]*e2[1],d[2]*e2[0]-d[0]*e2[2],d[0]*e2[1]-d[1]*e2[0]]
        det=sum(e1[i]*h[i] for i in range(3))
        if abs(det)<1e-12:
            continue
        s=[point[i]-a[i] for i in range(3)]
        u=sum(s[i]*h[i] for i in range(3))/det
        q=[s[1]*e1[2]-s[2]*e1[1],s[2]*e1[0]-s[0]*e1[2],s[0]*e1[1]-s[1]*e1[0]]
        w=sum(d[i]*q[i] for i in range(3))/det
        t=sum(e2[i]*q[i] for i in range(3))/det
        hits+=0<=u<=1 and w>=0 and u+w<=1 and t>0
    return hits%2==1


def check_skin(path, saddle=False, optics=False, visor=False):
    """Detect slivers or reversed skin triangles after GLB quantisation."""
    streams=list(batches(path))
    components=list(islands(streams))
    if optics:
        hull=max(components,key=len)
        components=[g for g in components if len(g)==128]
        assert len(components)==2,path
        assert {min(p[2] for p in g)>0 for g in components}=={False,True},path
        check_lens_depth(path,streams,hull,components)
    if saddle:
        # The carrier also contains fan hardware. Check just the central
        # spine that spans both ends and joins the new curved support.
        components=[g for g in components if min(p[0] for p in g)<-2.8
                    and max(p[0] for p in g)>2.8 and max(abs(p[2]) for p in g)<.6]
        assert len(components)==1,path
    groups={p:i for i,g in enumerate(components) for p in g}
    volumes=Counter()
    directed=Counter()
    for role,v,n,_,faces in streams:
        for tri in faces:
            a,b,c=(v[i] for i in tri)
            if a not in groups:
                continue
            directed.update(((a,b),(b,c),(c,a)))
            ab=[x-y for x,y in zip(b,a)]
            ac=[x-y for x,y in zip(c,a)]
            normal=[ab[i-2]*ac[i-1]-ab[i-1]*ac[i-2] for i in range(3)]
            assert sum(x*x for x in normal)>1e-20,(path,role,a)
            assert sum(normal[d]*n[i][d] for i in tri for d in range(3))>0,(path,role,a)
            volumes[groups[a]]+=sum(q*x for q,x in zip(a,normal))/6
    opening=set()
    if visor:
        # V13.4: the glazed Lifter hull is open behind the panes. Allow the
        # opening only where the closed visor skin encloses every edge of it.
        opening={(a,b) for a,b in directed if directed[b,a]==0}
        assert opening,path
        assert all(enclosed(streams,p) for edge in opening for p in edge),path
    assert all(directed[a,b]==1 and (directed[b,a]==1 or (a,b) in opening) for a,b in directed),path
    assert len(volumes)==len(components) and all(v>0 for v in volumes.values()),path


LENS_DEPTH={'needlecab':.015,'harrowcab':.015,'citadelcab':.021}


def check_lens_depth(path,streams,hull,lenses):
    """Measure the finished optic against the triangulated floor on its side."""
    floor=[tuple(pts[i] for i in t) for role,pts,_,_,faces in streams if role=='joint'
           for t in faces if pts[t[0]] in hull]
    def height(x,y,z):
        for (a,b,c),(d,e,f),(g,h,i) in floor:
            if c*z<=0:
                continue
            det=(d-a)*(h-b)-(g-a)*(e-b)
            if abs(det)<1e-12:
                continue
            u=((x-a)*(h-b)-(y-b)*(g-a))/det
            v=((y-b)*(d-a)-(x-a)*(e-b))/det
            if min(u,v,1-u-v)>=-1e-5:
                return abs(z)-abs(c+u*(f-c)+v*(i-c))
        raise AssertionError((path,'camera misses pocket',x,y,z))
    for lens in lenses:
        heights=[height(*p) for p in lens]
        depth=LENS_DEPTH[path.stem]
        assert min(heights)<-.002 and .002<max(heights)<depth-.002,(path,min(heights),max(heights))
        print(path.stem,'camera clearance',round(1000*(depth-max(heights)),2),'mm')


PORT_COUNTS = {'wispboost':4,'cowling':4,'aegisboost':4,'haloboost':4,
               'turnstileboost':2,'lockgateboost':2,'nightfreightboost':2}
SERVICE_WINGS={'wispwings','needlewings','foil','kite','cleat','harrowwings',
               'aegiswings','citadelwings','halowings'}


def check_hatch(path):
    streams=list(batches(path))
    foil=max(islands(streams),key=lambda g:max(p[2] for p in g)-min(p[2] for p in g))
    seals=[g for g in islands([s for s in streams if s[0]=='joint']) if g & foil]
    # Both the perimeter seal and the recessed release are part of the skin.
    assert len(seals)==2 and all(g<=foil for g in seals),path
    socket,rim=sorted(seals,key=len)
    for axis in (0,2):
        lo,hi=min(p[axis] for p in rim),max(p[axis] for p in rim)
        assert all(lo<p[axis]<hi for p in socket),path


def check_ports(path):
    # A floor must be connected to the casing through a continuous metal
    # bevel. In the authored half the outer surface faces negative glTF Z.
    streams=list(batches(path))
    case=max(islands(streams),key=len)
    floors=[g for g in islands([s for s in streams if s[0]=='joint']) if g & case]
    walls=list(islands([s for s in streams if s[0]=='trim']))
    if path.stem in ('nightfreightboost','turnstileboost','lockgateboost'):
        # One continuous return from the nose lip to the duct backing.
        back,=[g for g in floors if len({p[0] for p in g})==1]
        floors.remove(back)
        x=min(p[0] for p in case)
        end=next(iter(back))[0]
        assert len(back)==8 and .08<end-x<.14,(path,end-x)
        parts=[g for g in islands(streams) if g!=case]
        blades=[g for g in parts if len(g)==16]
        assert len(blades)==(6 if path.stem=='nightfreightboost' else 4)
        for g in parts:
            lo=min(p[0] for p in g)
            if g in blades:
                assert x+.02<lo and max(p[0] for p in g)<end-.01,path
            else:
                # No plate, external rails or pylon intruding into the bore.
                assert lo>end+.005,(path,lo,end)
        print(path.stem,len(blades),'vanes, inlet depth',round(1000*(end-x),1),'mm')
    assert len(floors)==PORT_COUNTS[path.stem],path
    for floor in floors:
        wall,=[g for g in walls if g & floor]
        depth=min(p[2] for p in floor)-min(p[2] for p in wall)
        assert .010<depth<.055,(path,depth)


def compare():
    raw=subprocess.check_output(['git','-C',str(ROOT.parent),'archive','HEAD','v10.4/kits'])
    unchanged=changed=0
    with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
        for cls in ['scout','gunship','assault','lifter']:
            folder=ROOT/'kits'/cls
            if cls=='lifter':
                check_cargo(folder/'parts')
                check_lifter_hardware(folder/'parts')
            def old(path):
                return archive.extractfile('v10.4/kits/'+cls+'/'+path).read()
            before=json.loads(old('manifest.json'))
            after=json.loads((folder/'manifest.json').read_text())
            delta=json.loads((ROOT/'parts'/(cls+'.json')).read_text())['parts']
            for key in ('classId','interface','units','stats','mirrorGltfAxis','meshToUnity','trims'):
                assert before[key]==after[key],(cls,key)
            for orig,slot in zip(before['slots'],after['slots'],strict=True):
                assert dict(orig,parts=[])==dict(slot,parts=[]),slot['id']
                by_id={p['id']:p for p in slot['parts']}
                for item in orig['parts']:
                    current=by_id[item['id']]
                    if slot['id']=='cab':
                        current=dict(current,name=item['name'],description=item['description'])
                    assert current==item,item['id']
            sources={p['id']:p['asset'] for p in before['parts']+before['trims']}
            for part in after['parts']+after['trims']:
                path=part['asset']
                if part['id'] in delta:
                    source=sources[part.get('sourceId',part['id'])]
                    previous=irregular_edges(old(source))
                    current=irregular_edges((folder/path).read_bytes())
                    allow=EDGE_ALLOWANCE.get(part['id'],(0,0))
                    assert all(a<=b+c for a,b,c in zip(current,previous,allow)),(path,previous,current)
                    if part['id'] in PORT_COUNTS:
                        check_ports(folder/path)
                    if part['id'] in SERVICE_WINGS:
                        check_hatch(folder/path)
                    if part['id'] in LENS_DEPTH:
                        check_skin(folder/path,optics=True)
                    if part['id'] in set(PORT_COUNTS) | SERVICE_WINGS | {cls,cls+'boost',cls+'cab','scoutwings','gunshipwings',
                                     'turnstilewings','armour','lockgatewings','nightfreightwings',
                                     'assaultwings','scoutclosed','gunshipclosed','assaultclosed','lifterglass'}:
                        check_skin(folder/path,visor=part['id']=='lifterglass')
                    if part['id']=='cargorotor':
                        check_skin(folder/path,saddle=True)
                    changed+=1
                    continue
                a,b=old(path),(folder/path).read_bytes()
                assert fingerprint(a)==fingerprint(b),path
                assert a==b,path
                unchanged+=1
    print(unchanged,'unchanged GLBs match HEAD by sorted faces, material and bytes. All original sockets and stats preserved.')
    print(changed,'changed or new GLBs checked for increases in open and multiply shared edges.')


if __name__=='__main__':
    compare()
    # Coplanar overlap (z-fighting) and mirror checks over the whole fleet.
    import fleet_checks
    fleet_checks.main()
