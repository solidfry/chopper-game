"""Cargo cockpit. Loft a continuous swept windscreen and a low, flat keel."""
from collections import defaultdict
from functools import lru_cache
from mathutils import Vector


@lru_cache(None)
def section(f):
    # Start at the shared M4 collar. Match its crown, chamfers and lower chine.
    t = (f-1.57)/3.25
    width = 1.22-.33*t-.16*t*t-.27*t**7
    bottom = -1.17
    height = 2.474-2.14*t**1.70
    sill = .54-.147*t
    gasket = min(.065,.022/height)
    # Crown to keel on one side. Rational curves round the canopy shoulders
    # without rounding the break between the lower body panels.
    half = []
    def point(x,y):
        half.append(Vector((width*x,bottom+height*y)))
    def bend(a,b,c,n):
        for i in range(1,n+1):
            s = i/n
            point(*(u*(1-s)**2+2*v*s*(1-s)+w*s*s for u,v,w in zip(a,b,c)))
    point(0,1)
    point(.25,1)
    point(.52,1)
    bend((.52,1),(.68,.992),(.725,.957),6)
    bend((.725,.957),(.88,.82),(.918,.74),8)
    bend((.918,.74),(.956,.66),(.986,sill),6)
    point(.988,sill-gasket)
    point(.991,sill-gasket-.018)
    point(.993,sill-gasket-.029)
    point(1,.245)
    point(.962,.203)
    point(.830,.05)
    point(.724,.018)
    point(.59,0)
    point(0,0)
    return half


def canopy(mount):
    # Use real seams in one closed surface. No floating side bars or layers.
    stations = [1.57,1.6,1.64,1.68,1.72,1.76,1.8,1.84,1.866,1.89,1.97,2.09,2.2,2.31,2.34]
    stations += [2.4+.08*i for i in range(24)]
    stations += [4.32,4.35,4.41,4.46,4.53,4.61,4.68,4.74,4.79,4.82]
    half = len(section(1.57))-1
    count = 2*half
    def point(f,j):
        x,h = section(f)[min(j,count-j)]
        return Vector((-f-mount[0],h,-x if j<=half else x))

    # The two tandem carriers sit on the central crown. Sweep the back
    # edge of the glass around their footprint and into the side windows.
    def station(f,j):
        k = min(j,count-j)
        u = min(1,max(0,(k-2)/14))
        shift = 1.23*(1-u*u*(3-2*u))
        return f+shift*max(0,min(1,(f-1.60)/.266,(4.32-f)/2.43))

    rings = [[point(station(f,j),j) for j in range(count)] for f in stations]

    def role(f,k):
        if f<1.6:
            return 'joint'
        if k>=26:
            return 'dark' if k>=28 else 'shell'
        if f>4.35:
            if f>4.74:
                return 'dark'
            return 'shell'
        if f<1.866:
            return 'shell'
        if f<1.89 or f>=4.32:
            return 'joint'
        if k<22:
            return 'glass'
        if k==22:
            return 'joint'
        if k==24 and 2.09<=f<2.8:
            return 'green'
        return 'shell'

    batches = defaultdict(lambda: ([],[],[],[]))
    def emit(material,points,normals):
        xyz,ns,uv,faces = batches[material]
        first = len(xyz)
        xyz.extend(map(tuple,points))
        ns.extend(map(tuple,normals))
        uv.extend([(0,0)]*len(points))
        faces.append((first,first+1,first+2))
        if len(points)==4:
            faces.append((first,first+2,first+3))

    def normal(i,j,edge,k):
        # Centre differences across the polished upper shell. Separate the
        # normals at the underside chines and at both solid end caps.
        p,q = j-1,(j+1)%count
        if k>=25:
            p,q = edge,(edge+1)%count
        f = station(stations[i],j)
        across = (point(f,j)-point(f,p)).normalized()+(point(f,q)-point(f,j)).normalized()
        along = point(min(f+.001,4.82),j)-point(max(f-.001,1.57),j)
        return across.cross(along).normalized()

    for i,f in enumerate(stations[:-1]):
        for edge in range(count):
            k = min(edge,count-edge-1)
            nxt = (edge+1)%count
            corners = [(i,edge),(i,nxt),(i+1,nxt),(i+1,edge)]
            emit(role(f,k),[rings[a][b] for a,b in corners],[normal(a,b,edge,k) for a,b in corners])
    for ring,sign in [(rings[0],1),(rings[-1],-1)]:
        center = (ring[0]+ring[half])*.5
        for p,q in zip(ring,ring[1:]+ring[:1]):
            emit('dark',[center,q,p] if sign>0 else [center,p,q],[(sign,0,0)]*3)
    return [(key,*data) for key,data in batches.items()]

def afterbody(streams,hull):
    """Loft both Cargo shoulders from the intact frame to the M4 tail."""
    from math import atan2
    boundary=1.61
    ring=sorted((p for p in hull if abs(p[0]-boundary)<1e-5),
                key=lambda p:atan2(p[2],p[1])%(2*3.141592653589793))
    assert len(ring)==72 and abs(ring[0][2])<1e-6
    # (section index, height, half breadth) in metres. Carry a continuous
    # diagonal shoulder under the exhausts, with no recessed engine pocket.
    shoulder=[(0,1.133,0),(4,1.126,.41),(6,1.106,.554),
              (8,1.066,.665),(10,.981,.762),(12,.866,.851),
              (15,.634,1.014),(17,.483,1.10),(19,.339,1.142),
              (20,.245,1.138),(24,-.209,1.043),(26,-.782,.965),
              (27,-.882,.925),(30,-1.116,.704),(31,-1.126,.586),(36,-1.126,0)]
    # The eight straight segments on each side coincide with the tails.
    socket=[(0,1.063,0),(4,1.063,.39816),(7,.945496,.59724),
            (17,.470584,.93378),(19,.31228,.948),(24,-.19364,.86268),
            (28,-.497192,.63516),(30,-.569,.50244),(36,-.569,0)]
    def sample(profile,j):
        for (a,h,z),(b,k,w) in zip(profile,profile[1:]):
            if j<=b:
                u=(j-a)/(b-a)
                return Vector((h+(k-h)*u,z+(w-z)*u))
    def loft(j,x):
        if x==boundary:
            return Vector(ring[j])
        k=min(j,72-j)
        start=Vector((ring[k][1],abs(ring[k][2])))
        mid=sample(shoulder,k)
        end=sample(socket,k)
        # Monotone cubic interpolation. A short blend into the flat keel
        # keeps the lower fairing seated as the body rises to the boom.
        a,b=2.53-boundary,3.23-2.53
        d,e=(mid-start)/a,(end-mid)/b
        m=Vector((2*p*q/(p+q) if p*q>0 else 0 for p,q in zip(d,e)))
        if x<=2.53:
            u=(x-boundary)/a
            h,z=start+(mid-start)*(u*u*(3-2*u))+a*u*(1-u)*(.23*d*(1-u)-m*u)
        else:
            u=(x-2.53)/b
            h,z=mid+(end-mid)*(u*u*(3-2*u))+b*u*(1-u)*(m*(1-u)-e*u)
        return Vector((x,h,z if j<=36 else -z))
    stations=[boundary+.092*i for i in range(10)]+[2.53+.07*i for i in range(10)]+[3.195,3.23]
    rings=[[loft(j,x) for j in range(72)] for x in stations]
    def direction(i,j):
        r=rings[i]
        along=rings[min(i+1,len(rings)-1)][j]-rings[max(i-1,0)][j]
        across=(r[j]-r[j-1]).normalized()+(r[(j+1)%72]-r[j]).normalized()
        return across.cross(along).normalized()
    result=[]
    for role,v,n,uv,tris in streams:
        keep=[t for t in tris if v[t[0]] not in hull or max(v[j][0] for j in t)<boundary+.00001]
        if len(keep)==len(tris):
            result.append((role,v,n,uv,tris))
            continue
        assert role in ('shell','trim')
        def add(p,normal):
            v.append(tuple(p))
            n.append(tuple(normal))
            uv.append((0.,0.))
            return len(v)-1
        if role=='shell':
            # Preserve custom shading at the forward join.
            normals={p:normal for p,normal in zip(v,n) if abs(p[0]-boundary)<1e-5}
            rows=[[add(p,direction(i,j) if i else normals[ring[j]]) for j,p in enumerate(row)]
                  for i,row in enumerate(rings)]
            for a,b in zip(rows,rows[1:]):
                for j in range(72):
                    k=(j+1)%72
                    keep.extend([(a[j],a[k],b[k]),(a[j],b[k],b[j])])
        else:
            # Flat split normals over a closed, single-plane socket.
            end=[add(p,(1,0,0)) for p in rings[-1]]
            center=add((3.23,.247,0),(1,0,0))
            keep.extend((center,end[j-1],end[j]) for j in range(72))
        result.append((role,v,n,uv,keep))
    return result

def close_keel(streams,hull):
    """Separate the collapsed keel from the crown and close the cab end."""
    from collections import Counter
    floor={}
    for x,h,z in hull:
        if x<-.4 and .12<abs(z)<.15 and h<-1.15:
            floor[x]=h
    assert len(floor)==9
    result=[]
    boundary=Counter()
    for role,v,n,uv,faces in streams:
        if role=='shell' and len(faces)>100:
            for i,(x,h,z) in enumerate(v):
                if x in floor and abs(z)<.15:
                    if abs(z)<1e-6:
                        v[i]=(x,floor[x],z)
                    if v[i][1]<-1.15:
                        n[i]=(0,-1,0)

        if role=='green':
            # Six bevelled running lights have duplicate corners at the
            # bevel limit. Preserve their silhouettes and drop zero-area faces.
            faces=[t for t in faces if len({v[i] for i in t})==3]
        if role=='trim':
            faces=[t for t in faces if not all(v[i][0]<-1.56999 and v[i] in hull for i in t)]
        if role in ('shell','trim') and len(faces)>100:
            faces=retessellate(v,n,faces,hull)
        for tri in faces:
            for i,j in zip(tri,tri[1:]+tri[:1]):
                a,b=v[i],v[j]
                if a[0]<-1.56999 and b[0]<-1.56999:
                    boundary[a,b]+=1
        result.append((role,v,n,uv,faces))
    rim=[(a,b) for a,b in boundary if not boundary[b,a]]
    assert len(rim)==len(set(a for a,b in rim))==130
    vertices=[(rim[0][0][0],.067,0)]+[a for a,b in rim]
    index={p:i for i,p in enumerate(vertices)}
    role,v,n,uv,faces=result[-1]
    assert role=='trim'
    offset=len(v)
    v.extend(vertices)
    n.extend([(-1,0,0)]*len(vertices))
    uv.extend([(0,0)]*len(vertices))
    faces.extend((offset,offset+index[b],offset+index[a]) for a,b in rim)
    return result


def retessellate(v,n,faces,hull):
    """Flip long diagonals on near-collinear panel cuts without moving the skin."""
    points=[Vector(p) for p in v]
    def quality(t):
        a,b,c=(points[i] for i in t)
        return (b-a).cross(c-a).dot(Vector(n[t[0]]))/max((b-a).length_squared,(c-b).length_squared,(a-c).length_squared)
    faces=list(faces)
    for _ in range(6):
        edges={(v[a],v[b]):(i,c) for i,t in enumerate(faces)
               for a,b,c in (t,t[1:]+t[:1],t[2:]+t[:2])}
        touched=set()
        for i,t in enumerate(faces):
            if i in touched or v[t[0]] not in hull or quality(t)>.001:
                continue
            a,b,c=max((t,t[1:]+t[:1],t[2:]+t[:2]),key=lambda q:(points[q[0]]-points[q[1]]).length_squared)
            if (v[b],v[a]) not in edges:
                continue
            j,d=edges[v[b],v[a]]
            if j in touched or (v[c],v[d]) in edges:
                continue
            left,right=(a,d,c),(b,c,d)
            if min(quality(left),quality(right))<=quality(t):
                continue
            faces[i],faces[j]=left,right
            touched.update((i,j))
        if not touched:
            break
    return faces
