"""Arcus flush cooling ports and Switchyard armoured sponsons (local glTF metres)."""
from collections import defaultdict
from mathutils import Vector
from corvid import Skin, clipped
from glazing import cut
from seams import conform

# First centre, spacing, height above datum, width, length, outboard cutoff.
PORTS = {
    'wispboost': (.395,.087,.514,.044,.115,.89),
    'cowling': (.796,.109,.657,.054,.136,.79),
    'aegisboost': (.563,.129,.877,.065,.171,1.49),
    'haloboost': (.975,.160,1.13,.077,.209,1.40),
}
# Switchyard uses broad horizontal air intakes with a single centre web.
DUCTS = {
    'turnstileboost': (.206,.325,.513,.269,.106,.94),
    'lockgateboost': (.257,.479,.877,.399,.154,1.56),
    'nightfreightboost': (-.392,.657,1.093,.565,.186,1.77)
}
REVISED = set(PORTS) | set(DUCTS) | {
    'halo','halocab','wisp','lance','aegis','aegiscab','nightfreight','nightfreightcab',
    'nightfreightwings','turnstilewings','lockgatewings','armour','lockgate',
    'turnstile','turnstilecab','lockgatecab'
}


def inlet(key,streams,body):
    """Open the nose of the Switchyard duct and seat guide vanes inside it."""
    from math import atan2
    x=min(p[0] for p in body)
    rim={p for p in body if p[0]==x}
    assert len(rim)==8,key
    result=[(r,v,n,u,[t for t in faces if not all(v[i] in rim for i in t)])
            for r,v,n,u,faces in streams]
    assert sum(len(a[-1])-len(b[-1]) for a,b in zip(streams,result))==6,key
    y,z=[(max(a)+min(a))/2 for a in list(zip(*rim))[1:]]
    half=max(p[1] for p in rim)-y
    width=max(p[2] for p in rim)-z
    # Follow the taper of the original casting. The rolled, projecting
    # edge leads into a straight throat clear of the inboard pylon.
    outer=[Vector(p) for p in sorted(rim,key=lambda p:atan2(z-p[2],p[1]-y))]
    mesh=Skin()
    prev=outer
    # Lockgate's pylon begins 108 mm behind the face. Leave 6 mm clear.
    back=min(.49,.102/half) if key=='lockgateboost' else .49
    for depth,scale,role in [(0,.93,'shell'),(-.044,.88,'trim'),(-.044,.835,'trim'),
                             (-.018,.80,'metal'),(.052,.765,'trim'),(back-.045,.765,'dark'),
                             (back,.72,'dark')]:
        ring=[Vector((x+depth*half,y+(p.y-y)*scale,z+(p.z-z)*scale)) for p in outer]
        for i in range(8):
            mesh.face(role,prev[i-1],prev[i],ring[i],ring[i-1])
        prev=ring
    mesh.face('joint',*prev)
    # Pitched stators. A narrow bright nose folds into a cambered,
    # shadowed pressure face. Roots extend into the upper and lower wall.
    count=6 if key=='nightfreightboost' else 4
    profile=[(.14,-.042),(.123,-.029),(.12,.006),(.135,.029),
             (.22,.034),(.39,-.058),(.39,-.081),(.22,-.026)]
    for i in range(count):
        span=z+width*1.48*((i+1)/(count+1)-.5)
        a,b=[[Vector((x+u*half,y+sign*half*.80,span+v*half)) for u,v in profile]
             for sign in (-1,1)]
        mesh.face('dark',*reversed(a))
        mesh.face('dark',*b)
        for j,role in enumerate(('trim','trim','metal','trim','trim','dark','dark','trim')):
            mesh.face(role,a[j-1],a[j],b[j],b[j-1])
    return result+mesh.batches()


def vents(key, streams, body):
    oblique = key in PORTS
    start,pitch,y,w,h,limit = (PORTS if oblique else DUCTS)[key]
    slope = .27 if oblique else -.35
    bevel = min(w,h)*(.18 if oblique else .14)
    depth = bevel*1.75
    banks = []
    for i in range(4 if oblique else 2):
        cx=start+i*pitch-slope*y
        banks.append([(1,-slope,0,w/2-cx),(-1,slope,0,w/2+cx),
                      (0,1,0,h/2-y),(0,-1,0,h/2+y)])
    return recess(key,streams,body,banks,limit,bevel,depth)


def recess(key,streams,body,banks,limit,bevel,depth,*,paired=False,fill='joint',lip='trim'):
    # Clip the original curved shell. Match split edges before pushing the
    # floors inward so even the narrow ends share vertices with the bevel.
    out=defaultdict(lambda:([],[],[],[]))
    def emit(role,p):
        v,n,u,t=out[role]
        j=len(v)
        for pt in p:
            v.append(tuple(pt[:3]))
            n.append(tuple(pt[3:6]))
            u.append(tuple(pt[6:]))
        t.extend((j,j+i-1,j+i) for i in range(2,len(p)))

    floors=[0]*len(banks)
    for role,pts,normals,uv,faces in streams:
        for face in faces:
            p=[Vector((*pts[i],*normals[i],*uv[i])) for i in face]
            pieces=[p]
            if pts[face[0]] in body and (min(v.z for v in p)<-limit or (paired and max(v.z for v in p)>limit)):
                for i,planes in enumerate(banks):
                    rest=[]
                    for poly in pieces:
                        if any(max(a*v.x+b*v.y+d for v in poly)<=1e-7 for a,b,_,d in planes):
                            rest.append(poly)
                            continue
                        inside,outer=cut(poly,planes)
                        if not inside:
                            rest.append(poly)
                            continue
                        rest.extend(outer)
                        floor,rim=cut(inside,[(a,b,c,d-bevel) for a,b,c,d in planes])
                        for patch in rim:
                            emit('wall',patch)
                        if floor:
                            floors[i]+=1
                            emit('floor',floor)
                    pieces=rest
            for poly in pieces:
                emit(role,poly)
    assert all(floors),(key,floors)
    cut_mesh=conform([(role,*data) for role,data in out.items()],.000004)
    # Only vertices belonging to a cut can move, never a nearby trim ring.
    offset={}
    for role,v,_,_,faces in cut_mesh:
        if role in ('wall','floor'):
            for p in set(v[j] for t in faces for j in t):
                x,y0,z=p
                dist=max(min(a*x+b*y0+d for a,b,_,d in planes) for planes in banks)
                if dist>1e-6:
                    offset[p]=(x,y0,z+(-depth if z>0 else depth)*min(1,dist/bevel))
    mesh=Skin()
    result=[]
    for role,v,n,u,faces in cut_mesh:
        pts=[offset.get(p,p) for p in v]
        if role=='wall':
            for tri in faces:
                mesh.face(lip,*(Vector(pts[j]) for j in tri))
        else:
            result.append((fill if role=='floor' else role,pts,n,u,faces))
    return result+mesh.batches()


def shield(mesh,x,y,z,width,height,reach,side=1,sill=False):
    # One cast shoulder rolls into a protected face. The shadow line and
    # recessed inspection panel are rings of the same watertight shell.
    right,up=Vector((side,0,0)),Vector((0,1,0))
    center=Vector((x,y,-z*side))
    w,h=width/2,height/2
    heavy = width>3 and not sill
    def contour(inset,d):
        a,b=w-h*inset,h*(1-inset)
        path=[(-a,b*.42),(-a+b*.52,b),(a-b*.76,b),(a,b*.33),
              (a,-b*.51),(a-b*.43,-b),(-a+b*.82,-b),(-a,-b*.28)]
        if heavy:
            # Raised leading shoulder and a swept, shallow rear return.
            path=[(-a,b*.26),(-a+.83*b,b),(-.28,b),(a-.64*b,.73*b),
                  (a,.24*b),(a,-.53*b),(a-.58*b,-b),(-a+.96*b,-b),(-a,-.25*b)]
        if sill:
            path=clipped(a,b,b*.56)
        if side<0:
            path.reverse()
        return [center+right*(side*u)+up*v+Vector((0,0,-side*d)) for u,v in path]
    layers=[(.17,-reach,'dark'),(0,-reach*.65,'shell'),(0,-h*.32,'shell'),
            (.19,-h*.07,'shell'),(.27,0,'trim'),(.305,0,'joint'),
            (.33,-h*.05,'joint'),(.375,-h*.05,'shell'),(.40,-h*.026,None)]
    cast=Skin()
    cast.loft([contour(i,d) for i,d,_ in layers],[r for _,_,r in layers[:-1]],'dark' if sill else 'shell')
    # Paint is split into the cast surface, including the top and bevel.
    # Nothing floats over the coating, even on the angled return.
    band = (-.57,-.39) if heavy else (.78,.865)
    for role,v,n,u,faces in cast.batches():
        for tri in faces:
            poly=[Vector(v[j]) for j in tri]
            if role!='shell' or sill:
                mesh.face(role,*poly)
                continue
            fill,rest=cut(poly,[(1,0,0,-x-w*band[0]),(-1,0,0,x+w*band[1])])
            for p in rest:
                mesh.face(role,*p)
            if fill:
                mesh.face('paint',*fill)
    face=center+Vector((0,0,side*h*.026))
    for sign in (-1,1):
        mesh.lock(face+right*(side*sign*(w-h*1.03)),right,up,min(.036,h*.109))
    # A recessed release in the leading third, with a narrow safety key.
    if not sill:
        origin=face+right*(side*w*(.29 if heavy else -.24))
        path=clipped(.72*h,.158*h,.079*h)
        mesh.fitting(origin,right,up,path,[(1,-.018,'trim'),(1,.003,'trim'),
                     (.89,.009,'trim'),(.78,.009,'joint'),(.73,.002,None)],'joint')
        mesh.fitting(origin,right,up,clipped(.405*h,.041*h,.02*h),
                     [(1,-.003,'dark'),(1,.005,None)],'metal')
    if heavy:
        # Forward marker on the flat section between the two bevels.
        nose=center+Vector((-w,0,.39*reach))
        across=Vector((0,0,-1))
        mesh.fitting(nose,across,up,clipped(.221,.067,.037),
                     [(1,-.012,'dark'),(1,.004,'trim'),(.88,.012,'joint'),
                      (.71,.012,'joint'),(.63,.006,None)],'hot')


def coachlines(key,streams):
    """Keep the livery below the glass and remove redundant door outlines."""
    from refit import islands,bounds
    result=[]
    for role,pts,n,u,faces in streams:
        replace=set()
        if role in ('dark','glass','rubber'):
            for g in islands([(role,pts,n,u,faces)]):
                a,b,lo,hi,*_=bounds(g,[0,0,0])
                if ((key=='halocab' and ((b<.12 and lo>.2) or (role=='rubber' and b<.44 and hi<0))) or
                    (key=='halo' and a>1.53 and lo>.14 and hi<.54) or
                    (key=='halo' and role in ('rubber','dark') and .39<lo<hi<.54) or
                    (key=='aegiscab' and role=='rubber' and hi<-.22 and lo>-.40)):
                    replace.update(g)
        mats=defaultdict(list)
        for face in faces:
            r='shell' if pts[face[0]] in replace else role
            if key=='halocab' and role=='paint':
                # The original pinstripe divided both panes. These limits
                # follow existing cuts at the front, post and rear seal.
                f=-sum(pts[j][0] for j in face)/3
                r='glass' if .604<f<1.379 or 1.453<f<1.933 else 'dark' if f>.558 else 'shell'
            mats[r].append(face)
        result.extend((r,pts,n,u,t) for r,t in mats.items())
    return result


def refine(key,streams,mount):
    from refit import islands,bounds
    groups=list(islands(streams))
    hull=max(groups,key=len)
    roles=defaultdict(set)
    for r,v,n,u,faces in streams:
        for t in faces:
            for j in t:
                roles[v[j]].add(r)
    def keep(g):
        size=len(g)
        a,b,lo,hi,left,right=bounds(g,mount)
        span=max(abs(left),abs(right))
        mats=set().union(*(roles[p] for p in g))
        if key in PORTS:
            return not (size==24 and mats=={'joint'} and lo<PORTS[key][2])
        if key in ('turnstileboost','lockgateboost'):
            return size in (96,72,52)
        if key=='nightfreightboost':
            return size in (80,72,40,44)
        if key=='nightfreightwings':
            return size==80 and mats=={'dark'}
        if key=='turnstilewings':
            return size==32
        if key=='lockgatewings':
            return size in (72,96) or a>.48
        if key=='armour':
            return size in (112,96,88,80,64)
        if g is hull:
            return True
        if key in ('halo','halocab','aegiscab'):
            return False
        if key=='wisp':
            return not (a>-.75 and (lo<-.2 or size==18))
        if key=='lance':
            return not (a>-1.30 and hi<.36 and size in (18,24,84))
        if key=='aegis':
            return size not in (102,60,78,18)
        if key=='turnstile':
            return not (a<-.75 and -.26<lo<.18 and span>.62)
        if key in ('turnstilecab','lockgatecab'):
            return not ('paint' in mats and size in (12,34,36))
        if key=='lockgate':
            return span<.86 or size==78
        if key=='nightfreight':
            return size in (32,56) or (size==8 and mats in ({'metal'},{'shell'}))
        if key=='nightfreightcab':
            return not (a<2.25 and lo>.03 and hi<.9)
        raise KeyError(key)
    discard=set().union(*(g for g in groups if not keep(g)))
    streams=[(r,v,n,u,[t for t in faces if v[t[0]] not in discard]) for r,v,n,u,faces in streams]
    streams=[batch for batch in streams if batch[-1]]
    if key in PORTS or key in DUCTS:
        body=next(g for g in groups if len(g)==80) if key=='nightfreightboost' else hull
        if key in DUCTS:
            streams=inlet(key,streams,body)
        return vents(key,streams,body)
    if key in ('halo','halocab','aegiscab'):
        streams=coachlines(key,streams)
    if key=='aegiscab':
        from cleanup import inlays
        return conform(inlays(streams,mount,True,layout=[
            ((1.197,1.526,-.102,-.017,.026),[(0,'joint'),(.016,'trim'),(.024,'shell')])
        ]))
    if key=='halo':
        from cleanup import inlays
        return conform(inlays(streams,mount,False,layout=[
            ((.905,1.245,-.292,-.195,.029),[(0,'joint'),(.013,'trim'),(.024,'dark')]),
            ((.978,1.172,-.256,-.232,.006),[(0,'metal')])
        ]))
    mesh=Skin()
    if key=='nightfreightwings':
        # Tuck the end caps of the load spar inside the sloping casting.
        def spar(p):
            x,y,z=p
            return (.266+.79*(x-.266),.14+.84*(y-.14),z)
        streams=[(r,[spar(p) for p in v],[(nx/.79,ny/.84,nz) for nx,ny,nz in n],u,t)
                 for r,v,n,u,t in streams]
        shield(mesh,.266,.14,2.66,3.46,1.057,1.37)
    if key=='nightfreight':
        for side in (-1,1):
            shield(mesh,.78,-.778,1.137,2.86,.536,.48,side,True)
    if key=='turnstilewings':
        shield(mesh,.20,-.055,1.38,1.072,.399,.34)
    if key=='lockgatewings':
        shield(mesh,.43,.09,2.15,1.76,.555,.46)
    if key=='armour':
        shield(mesh,.868,.102,1.69,2.13,.63,.47)
    return streams+conform(mesh.batches()) if mesh.roles else streams
