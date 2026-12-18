"""Local V11 corrections to the shared chassis. All dimensions are in metres."""
from collections import defaultdict
from math import copysign
from mathutils import Vector
from mathutils.kdtree import KDTree
from glazing import cut
from seams import conform


def redundant(key,size,box):
    a,b,lo,hi,*_=box
    if key=='turnstile':
        # Replace both cupboards behind the wing with one flush receiver.
        # Leave the air inlet and the aft access door above the waist.
        return (a>=-.74 and hi<.25) or (size==21 and hi<0)
    if key=='nightfreight':
        # Retain the three covers and their colour codes. Remove the two
        # extra crossing straps and the grab bars bridging adjacent doors.
        return ((size==12 and lo==-.79) or (size==21 and -.76<=lo<-.46) or
                (size in (18,48) and -.80<lo<-.72 and hi<-.69))
    if key=='lance':
        return (size==12 and .16<lo<.2 and a<-1) or (lo<-.24 and a>-.91 and size==12)
    if key=='aegis':
        return ((-1.5<a<-1.1 and -.22<lo<-.04) or
                (a>=-1.04 and (lo>.13 or size in (56,78))))
    return False


def wrap_tail(streams,key):
    # Continue the secondary paint at the factory collar. The swept cut
    # meets the keel before the fin and does not change the mating ring.
    height,slope={'pusher':(.120,.083),'aegistail':(-.253,.028),'halotail':(-.108,.065)}[key]
    result=defaultdict(lambda:([],[],[],[]))
    def add(role,poly):
        v,n,u,t=result[role]
        first=len(v)
        for p in poly:
            v.append(tuple(p[:3]))
            n.append(tuple(Vector(p[3:6]).normalized()))
            u.append(tuple(p[6:]))
        for i in range(2,len(poly)):
            t.append((first,first+i-1,first+i))
    for role,v,n,u,faces in streams:
        for tri in faces:
            poly=[Vector((*v[i],*n[i],*u[i])) for i in tri]
            if role=='shell' and min(p[0] for p in poly)<2:
                lower,upper=cut(poly,[(-slope,-1,0,height)])
                if lower:
                    add('dark',lower)
                for q in upper:
                    add(role,q)
            else:
                add(role,poly)
    return conform([(role,*data) for role,data in result.items()])


def lance_sill(streams):
    # Stop the painted door cut at the seal. The old cut continued up into
    # the pane and left a triangular dent in its normal-map perimeter.
    out=defaultdict(lambda:([],[],[],[]))
    def emit(role,poly):
        v,n,u,t=out[role]
        first=len(v)
        for p in poly:
            v.append(tuple(p[:3]))
            n.append(tuple(Vector(p[3:6]).normalized()))
            u.append(tuple(p[6:]))
        for j in range(2,len(poly)):
            t.append((first,first+j-1,first+j))
    for role,v,n,uv,faces in streams:
        for tri in faces:
            poly=[Vector((*v[i],*n[i],*uv[i])) for i in tri]
            if role=='rubber' and all(1.61<-p[0]<1.63 for p in poly):
                top,low=cut(poly,[(0,1,0,-.361)])
                for piece in low:
                    emit(role,piece)
                if top:
                    pane,seal=cut(top,[(-.033,1,0,-.3492)])
                    if pane:
                        emit('glass',pane)
                    for piece in seal:
                        emit('dark',piece)
            elif role=='dark' and all(1.68<-p[0]<1.84 and p[1]>.18 for p in poly):
                excess,post=cut(poly,[(.28,-1,0,.823)])
                if excess:
                    emit('shell',excess)
                for piece in post:
                    emit(role,piece)
            else:
                emit(role,poly)
    return conform([(role,*data) for role,data in out.items()])


def ease(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)


def shoulder(x,h,z):
    # The Aegis has a narrow return under the wing abruptly widening
    # at x=1.56. Ease the body back into the tail independently of the wing.
    stations=[(1.23,0),(1.385,.006),(1.49,.007),(1.525,-.012),
              (1.56,-.105),(1.68,-.075),(1.82,-.038),(2.02,-.006),(2.18,0)]
    if x<=1.23 or x>=2.18:
        return 0
    for (a,s),(b,t) in zip(stations,stations[1:]):
        if x<=b:
            weight=ease((abs(z)-.48)/.36)*ease((.61-h)/.32)
            width=abs(z)
            offset=(s+(t-s)*(x-a)/(b-a))*weight
            # The original shoulder folds over in a 35 mm strip. Blend the
            # last lip into the flank before the topology turns downwards.
            if x<1.561:
                seat=.879-.15*(x-1.525)+.076*h
                feather=ease((x-1.335)/.19)*ease((.4-h)/.12)*ease((h+.463)/.07)
                offset+=feather*(seat-width-offset)*ease((width-.74)/.085)*.988
            return offset*copysign(1,z)


def fair(streams,key,mount):
    # The old belly came to a point at the cab socket. Match both tangents
    # there without changing any point on the common interface.
    keel={'tandem':(-.738,.136,1.05),'lance':(-.738,.141,1.12),
          'aegiscab':(-1.028,.219,1.10),'aegis':(-1.028,.209,1.18)}
    def move(p):
        x,h,z=p
        if key in keel:
            bottom,slope,length=keel[key]
            distance=abs(x+mount[0]+(.69 if key.startswith('aegis') else .54))
            if distance<length:
                weight=ease((bottom+.40-h)/.32)
                h-=slope*distance*(1-distance/length)**2*weight
            if key=='aegis':
                z+=shoulder(x,h,z)
        return x,h,z

    # Tiny trailing fragments of the factory pinstripe crossed the collar.
    if key in ('lance','aegis'):
        from refit import islands,bounds
        for role,v,n,u,tris in list(streams):
            if role!='rubber':
                continue
            remove=set()
            for g in islands([(role,v,n,u,tris)]):
                a,b,lo,hi,*_=bounds(g,mount)
                if (key=='lance' and a<-2.38 and b< -2.36) or (key=='aegis' and b< -1.4 and hi<.45):
                    remove.update(g)
            repainted=[tri for tri in tris if v[tri[0]] in remove]
            if repainted:
                tris[:]=[tri for tri in tris if v[tri[0]] not in remove]
                streams.append(('shell',list(v),list(n),u,repainted))
    for role,v,n,u,tris in streams:
        if not tris:
            continue
        if key in keel:
            v[:]=[move(p) for p in v]
        if role=='glass':
            # Average the split normals over a small physical neighbourhood.
            # The normal of a sliver beside a door cut must not dominate a pane.
            pts=sorted({v[i] for tri in tris for i in tri})
            index=KDTree(len(pts))
            for i,p in enumerate(pts):
                index.insert(p,i)
            index.balance()
            total=defaultdict(Vector)
            for tri in tris:
                for j,i in enumerate(tri):
                    a,b,c=(Vector(v[tri[k]]) for k in (j,j-1,j-2))
                    total[v[i]]+=Vector(n[i])*(b-a).angle(c-a,0.)
            unit=[total[p].normalized() for p in pts]
            smooth={}
            radius=.155
            for i,p in enumerate(pts):
                avg=Vector()
                for _,j,d in index.find_range(p,radius):
                    if unit[j].dot(unit[i])>.74:
                        avg+=unit[j]*(1-(d/radius)**2)**2
                smooth[p]=avg.normalized()
            for i,p in enumerate(v):
                if p in smooth:
                    n[i]=tuple(smooth[p])
        elif key in keel:
            # Recompute the normals for faces adjacent to the altered strips,
            # sharing only corners that already shared a smooth normal.
            sums=defaultdict(Vector)
            for tri in tris:
                a,b,c=[Vector(v[i]) for i in tri]
                face=(b-a).cross(c-a).normalized()
                for j,i in enumerate(tri):
                    p=Vector(v[i])
                    if p.y<keel[key][0]+.42 or key=='aegis' and 1.23<=p.x<2.18:
                        angle=(Vector(v[tri[j-1]])-p).angle(Vector(v[tri[j-2]])-p,0.)
                        sums[v[i],n[i]]+=face*angle
            for i,p in enumerate(v):
                normal=sums.get((p,n[i]))
                if normal and normal.length>.00001:
                    n[i]=tuple(normal.normalized())
    return streams
