"""Corvid M4 service rails, socket ends and enclosed / glass crew visor."""
from collections import Counter
from math import atan2, cos, sin, tau
from mathutils import Vector
from corvid import Skin, cast, clipped, skin_only


def close_ends(skin,cab):
    # Remove the old planar cap triangulations. A roof vertex also appeared
    # in the bottom strip at the mating face. Restore its keel counterpart.
    ends=(0.,) if cab else (-1.57,3.23)
    walls=[]
    edges=Counter()
    def on_plane(p,x):
        return abs(p[0]-x)<.00001
    for role,v,n,uv,tris in skin:
        for tri in tris:
            pts=[v[i] for i in tri]
            if any(all(on_plane(p,x) for p in pts) for x in ends):
                continue
            if min(p[1] for p in pts)<-1.16 and max(p[1] for p in pts)>1.30:
                pts=[(p[0],-1.17,0.) if p[1]>1.30 else p for p in pts]
            walls.append((role,pts,[n[i] for i in tri]))
            for i in range(3):
                edges[pts[i-1],pts[i]]+=1
    mesh=Skin()
    reorder={}
    for x in ends:
        rim={p:q for p,q in edges if on_plane(p,x) and on_plane(q,x) and (q,p) not in edges}
        # The rear rim is the socket ring that joints.rebuild_zone() builds;
        # its point count follows the frame ring. The loop is checked below.
        assert x>3 or len(rim)==62
        ring=[next(p for p in rim if p[1]>1 and abs(p[2])<.01)]
        while len(ring)<len(rim):
            ring.append(rim[ring[-1]])
        assert len(set(ring))==len(rim) and rim[ring[-1]]==ring[0]
        # The source collar folds back over itself at a few short segments.
        # Keep every outline coordinate but traverse the perimeter in order.
        direction=1 if x<0 else -1
        ordered=sorted(ring,key=lambda p:atan2(direction*p[2],p[1])%tau)
        reorder.update(zip(ring,ordered))
        for i,p in enumerate(ordered):
            mesh.face('trim',Vector(p),Vector(ordered[i-1]),Vector((x,0.,0.)))
    for role,pts,normals in walls:
        a,b,c=[Vector(reorder.get(p,p)) for p in pts]
        direction=(b-a).cross(c-a).normalized()
        if direction.dot(sum(map(Vector,normals),Vector()))<=0:
            normals=[direction]*3
        v,n,u,t=mesh.roles[role]
        t.append((len(v),len(v)+1,len(v)+2))
        v.extend(map(tuple,(a,b,c)))
        n.extend(map(tuple,normals))
        u.extend([(0.,0.)]*3)
    return mesh.batches()


def rails(cab):
    # Each half terminates independently at the socket. The elbow turns
    # inward and seats beneath the roof skin, with a machined end collar.
    mesh=Skin()
    direction=-1 if cab else 1
    start=0 if cab else -1.57
    stop=-1.03 if cab else 1.50
    for sign in (1,-1):
        for height,span,radius,role in [(.967,.879,.020,'rubber'),(.787,.922,.026,'trim')]:
            along=Vector((direction,0,0))
            inward=Vector((0,0,-sign))
            up=Vector((0,1,0))
            elbow=.075
            rings=[]
            def tube(center,axis,r):
                radial=axis.cross(up)
                rings.append([center+r*(up*cos(tau*i/10)+radial*sin(tau*i/10)) for i in range(10)])
            p=Vector((stop-direction*elbow,height,sign*(span+(-.035 if cab else .06))))
            q=Vector((start,height,sign*span))
            for t,r in [(0,.9),(.013,1.14),(.032,1.14),(.035,1),(1,1)]:
                tube(q.lerp(p,t),along,r*radius)
            for i in range(1,6):
                angle=tau*i/20
                center=p+elbow*(along*sin(angle)+inward*(1-cos(angle)))
                tube(center,along*cos(angle)+inward*sin(angle),radius)
            tube(center+inward*.14,inward,radius)
            mesh.loft(rings,['trim','metal','trim']+[role]*(len(rings)-4),'trim')
    return mesh.batches()


def hollow(skin,shell,margin=.012):
    """V13.4. Open the glazed Lifter visor to its cabin.

    The original cab hull ran on inside the visor, so the panes showed a grey
    wall instead of the seats. Drop each hull triangle that lies wholly inside
    the closed visor skin. The viewer lines the remaining walls from inside.
    """
    from mathutils.bvhtree import BVHTree
    verts,polys=[],[]
    for _,v,_,_,tris in shell:
        start=len(verts)
        verts.extend(v)
        polys.extend(tuple(start+i for i in t) for t in tris)
    bvh=BVHTree.FromPolygons(verts,polys,all_triangles=True)
    def inside(p):
        co,normal,_,distance=bvh.find_nearest(Vector(p))
        return co is not None and distance>margin and (Vector(p)-co).dot(normal)<0
    result,dropped,total=[],0,0
    for role,v,n,u,tris in skin:
        keep=[t for t in tris if not all(inside(v[i]) for i in t)]
        dropped+=len(tris)-len(keep)
        total+=len(tris)
        if keep:
            result.append((role,v,n,u,keep))
    # Guard against an inverted visor winding, which would empty the hull.
    assert 0<dropped<total*.4,(dropped,total)
    print('lifterglass hull inside visor',dropped,'of',total)
    return result


def visor(glass):
    # Original squared brow and short raked nose. Fold the lower sill into the
    # same surface as the glass and roof, so the framing meets at every corner.
    guides=[
        (3.19,1.19,.41,.795),(3.29,1.214,.398,.927),
        (3.43,1.186,.368,.957),(3.72,1.103,.245,.941),
        (3.96,1.024,.137,.913),(4.12,.934,.069,.863),
        (4.37,.661,-.013,.714),(4.575,.429,-.066,.576),(4.62,.369,-.065,.533)]
    def guide(f):
        for a,b in zip(guides,guides[1:]):
            if a[0]<=f<=b[0]:
                t=(f-a[0])/(b[0]-a[0])
                return [x+(y-x)*t for x,y in zip(a[1:],b[1:])]
        raise ValueError(f)
    def section(f):
        top,base,w=guide(f)
        def pt(y,z):
            return Vector((1.57-f,base+y*(top-base),z))
        half=[pt(1,0)]
        if glass:
            half.extend([pt(1,.034),pt(1,.050)])
        half.extend([pt(1,w*.43),pt(.979,w*.576),pt(.919,w*.683),pt(.864,w*.778)])
        # Keep a single broad face on the sealed cheek. Only the panoramic
        # option needs edges for the seals, panes and centre post.
        if glass:
            low,high=.197,.811
            for y in (high+.028,high,low,low-.028):
                half.append(pt(y,w*(1.064-.33*y)))
        half.extend([pt(.108,w),pt(.036,w*.922),pt(0,w*.712),pt(0,0)])
        return half+[Vector((p.x,p.y,-p.z)) for p in half[-2:0:-1]]
    # +Y to +Z travels counterclockwise about +X. Reverse quads for the nose.
    front=(3.875,4.548)
    side=(3.38,4.48)
    cuts={f for f,*_ in guides}|{3.258,4.594}
    if glass:
        for a,b in (front,side):
            cuts.update([a-.027,a,b,b+.022])
        cuts.update([3.995,4.029])
    sections=[(f,section(f)) for f in sorted(cuts)]
    mesh=Skin()
    count=len(sections[0][1])
    for i in range(1,len(sections)):
        f,a=sections[i-1]
        _,b=sections[i]
        for j in range(count):
            k=min(j,count-1-j)
            role='shell'
            if not glass:
                if k>=7: role='joint'
                elif k>=5 or f<3.258 or f>=4.575: role='dark'
            elif k>=11 or f<3.258 or f>=4.575:
                role='dark' if k<13 else 'joint'
            elif k<=5 and front[0]-.027<=f<front[1]+.022:
                role='glass' if front[0]<=f<front[1] and k>=2 else 'trim'
                if k==0: role='dark'
            elif 7<=k<=9 and side[0]-.027<=f<side[1]+.022:
                role='glass' if side[0]<=f<side[1] and k==8 else 'trim'
                if 3.995<=f<4.029: role='dark'
            elif 6<=k<=10:
                role='dark'
            if f>=4.594: role='trim'
            m=(j+1)%count
            mesh.face(role,a[j],b[j],b[m],a[m])
    for i in (0,-1):
        ring=sections[i][1]
        if i<0: ring=ring[::-1]
        center=sum(ring,Vector())/len(ring)
        for j in range(count):
            mesh.face('dark',center,ring[j-1],ring[j])
    if not glass:
        return mesh.batches()
    # Average the adjacent glass normals, preserving the sharp frame breaks.
    # Angle weights keep short seal segments from biasing a whole pane.
    v,n,_,tris=mesh.roles['glass']
    normals={}
    for tri in tris:
        for j,i in enumerate(tri):
            a,b,c=[Vector(v[tri[l]]) for l in (j,j-1,j-2)]
            normals.setdefault(v[i],Vector())
            normals[v[i]]+=Vector(n[i])*(b-a).angle(c-a)
    n[:]=[tuple(normals[p].normalized()) for p in v]
    return mesh.batches()


def fittings(streams,groups,bounds,mount):
    # Tangent frames come from the actual pressed covers on both sides.
    # The hatch handle is centred on its cover. Keep the lamp wiring clear
    # of the window seal by seating all four lenses on the lower nose.
    mesh=Skin()
    surface=cast(skin_only(streams,max(groups,key=len)))
    for side in (-1,1):
        # A single line of steps follows the cheek. Use the same longitudinal
        # rails for the top grip so it cannot land across the windscreen.
        levels=[-.724+.258*i for i in range(7)]
        def seat(x,h):
            p,_,_=surface(x,h,side)
            return p+Vector((0,0,-.077*side))
        legs=[.86,1.184]
        for x in legs:
            rings=[]
            for h in [levels[0]-.057,*levels,levels[-1]+.057]:
                p=seat(x,h)
                rings.append([p+Vector((a,0,-b)) for a,b in reversed(clipped(.024,.023,.008))])
            mesh.loft(rings,['trim']*(len(rings)-1),'trim')
        for i,h in enumerate(levels):
            a,b=[seat(x,h) for x in legs]
            along=(b-a).normalized()
            vertical=Vector((0,1,0))
            width=along.cross(vertical)
            rings=[]
            for p in (a,b):
                rings.append([p+vertical*t+width*s for t,s in reversed(clipped(.016,.032,.007))])
                if i in (0,3,6):
                    mesh.fitting(p,Vector((side,0,0)),vertical,clipped(.044,.043,.015),
                                 [(1,-.13,'trim'),(1,.027,'trim'),(.81,.037,None)],'dark')
                    mesh.lock(p+Vector((0,0,-.037*side)),Vector((side,0,0)),vertical,.016)
            mesh.loft(rings,['metal'],'trim')
        def cover(station):
            return next(g for g in groups if len(g)==24 and
                        bounds(g,mount)[0]==station and all(-p[2]*side>0 for p in g))
        handle=cast(skin_only(streams,cover(2.932)))(1.84,.070,side)
        mesh.fitting(*handle,clipped(.110,.037,.015),
                     [(1,-.018,'joint'),(1,.004,'trim'),(.87,.009,None)],'joint')
        mesh.fitting(*handle,clipped(.067,.010,.005),
                     [(1,.002,'trim'),(1,.015,None)],'metal')
        plate=cast(skin_only(streams,cover(2.855)))
        # A single inspection plate and a recessed quarter-turn lock.
        base,axis,up=plate(2.02,-.55,side)
        mesh.fitting(base,axis,up,clipped(.220,.099,.042),
                     [(1,-.048,'joint'),(1,.012,'trim'),(.93,.021,'dark'),(.87,.017,None)],'dark')
        mesh.lock(base+up.cross(axis)*.019,axis,up,.045)
        for sign in (-1,1):
            mesh.lock(base+axis*(sign*.146)+up.cross(axis)*.019,axis,up,.016)
        # A pair of inset landing light bezels follows the original lamp spacing.
        center=Vector((-3.030,-.72,.266*side))
        right,up=Vector((0,0,-1)),Vector((0,1,0))
        mesh.fitting(center,right,up,clipped(.208,.075,.035),
                     [(1,-.034,'joint'),(1,.016,'trim'),(.89,.027,'trim'),(.78,.018,None)],'joint')
        for sign in (-1,1):
            mesh.fitting(center+right*(sign*.087),right,up,clipped(.054,.024,.011),
                         [(1,.012,'metal'),(1,.029,'trim'),(.83,.036,None)],'hot')
    return mesh.batches()


def obsolete(size,box,cab):
    a,b,lo,hi,w,t=box
    if size==56 and .73<lo<1 and hi<1.02:
        return True
    if not cab:
        # The redundant waist strap ran directly across the middle porthole.
        return size==64 and (a,b)==(-.58,-.42)
    if size==96 and (a,b)==(3.35,4.62):
        return True
    if (size==48 and a==2.734) or (size==16 and a==2.782):
        return True
    if 2.05<a<b<2.83 and size in (12,16,18,24,42,126) and hi<.92:
        return True
    if 2.70<a<b<3.81 and size==12 and -.34<lo<-.29:
        return True
    # Retire surface rails, lamp brackets, the forward slats and their pads.
    if a>2.77 and hi>.525:
        return True
    if 2.93<a<3.01 and hi<.12 and lo>.04:
        return True
    if 3.71<a<3.73 and hi<.12 and lo>.04:
        return True
    if a>4.05 and b>4.3 and -.9<lo<-.49 and size==24:
        return True
    if size==18 and (a,b)==(3.19,3.972):
        return True
    if a>3.18 and -.70<lo<-.38 and (size in (12,18) or a>4):
        return True
    return False
