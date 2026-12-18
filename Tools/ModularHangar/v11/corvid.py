"""Corvid removable wings. Reuse the authored chord sections and end-plate outlines."""
from collections import defaultdict
from math import atan2, cos, sin, tau
from mathutils import Vector
from mathutils.bvhtree import BVHTree


class Skin:
    def __init__(self):
        self.roles = defaultdict(lambda:([],[],[],[]))

    def face(self,role,*points):
        v,n,uv,faces = self.roles[role]
        for i in range(2,len(points)):
            a,b,c = points[0],points[i-1],points[i]
            normal = (b-a).cross(c-a)
            assert normal.length > 1.e-10, (role,a,b,c)
            start = len(v)
            v.extend(map(tuple,(a,b,c)))
            n.extend([tuple(normal.normalized())]*3)
            uv.extend([(0.,0.)]*3) # exporter projects metric UVs from the face
            faces.append((start,start+1,start+2))

    def loft(self,rings,roles,cap):
        self.face(roles[0],*reversed(rings[0]))
        for a,b,role in zip(rings,rings[1:],roles):
            for i in range(len(a)):
                self.face(role,a[i-1],a[i],b[i],b[i-1])
        self.face(cap,*rings[-1])

    def fitting(self,origin,right,up,path,steps,cap):
        # Clockwise path in the face plane seen from inside.
        normal = up.cross(right).normalized()
        rings = [[origin+right*(x*s)+up*(y*s)+normal*d for x,y in path]
                 for s,d,_ in steps]
        self.loft(rings,[r for _,_,r in steps[:-1]],cap)

    def lock(self,center,right,up,r):
        path=[(r*cos(i*tau/8),-r*sin(i*tau/8)) for i in range(8)]
        self.fitting(center,right,up,path,[(1,-.013,'joint'),(1,.002,'trim'),
                     (.73,.005,'metal'),(.51,.005,'metal'),(.31,.002,None)],'joint')

    def batches(self):
        return [(r,*s) for r,s in self.roles.items()]


def clipped(w,h,c):
    return [(-w,h-c),(-w+c,h),(w-c,h),(w,h-c),(w,-h+c),(w-c,-h),(-w+c,-h),(-w,-h+c)]


def wing(key,groups):
    small = key=='scoutwings'
    heavy = key=='assaultwings'
    base = next(g for g in groups if len(g)==(32 if small else 40) and
                max(p[2] for p in g)-min(p[2] for p in g)>.8)
    stations = sorted({-v[2] for v in base})
    def profile(span):
        pts = sorted((Vector(v) for v in base if -v[2]==span),key=lambda v:(v.x,-v.y))
        assert len(pts)==8
        # Original leading edge, shoulder, lid, trailing edge and belly.
        center=sum(pts,Vector())/len(pts)
        ring=sorted(pts,key=lambda p:-atan2(p.y-center.y,p.x-center.x))
        start=ring.index(pts[0])
        return ring[start:]+ring[:start]
    sections=[profile(z) for z in stations]
    for a in sections:
        assert a[4].y>a[5].y and a[2].y>a[-1].y and a[3].y>a[-2].y, a
    mesh=Skin()
    _,root,mid,*_,tip = stations
    end = stations[-2] if not small else 1.352
    # The flared root tapers into the original wing. These are stations on
    # a single closed skin, including the elastomer joint and the tip stripe.
    joint = root+.069
    stripe = tip-(.125 if small else .287)
    cuts = {joint-.026,joint-.012,joint,joint+.011,mid,stripe,stripe+.014,
            tip-(.069 if small else .146),tip-.055}
    start = mid+.026 if not small else 1.105
    stop = end-.036 if not small else 1.335
    cuts.update([start,start+.012,stop-.012,stop])
    def cross(z):
        j = next(i for i in range(1,len(stations)) if z<=stations[i])
        t=(z-stations[j-1])/(stations[j]-stations[j-1])
        a = [u.lerp(v,t) for u,v in zip(sections[j-1],sections[j])]
        amount = min(1,max(0,(joint-z)/(.144 if small else .195)))
        center = (a[0]+a[5])*.5
        for p in a:
            p.x += (p.x-center.x)*amount*.16
            p.y += (p.y-center.y)*amount*.48
        # Across-chord panel breaks on the broad top and bottom faces.
        s = .063 if small else .051
        def seam(i,j):
            return [a[i].lerp(a[j],u) for u in (s,s+.035,1-s-.035,1-s)]
        ring=a[:3]+seam(2,3)+a[3:7]+seam(6,7)+a[7:]
        if start+.011<=z<=stop-.011:
            for i in (4,5,12,13):
                ring[i].y+=(.006 if small else .009)*(1 if i<6 else -1)
        return ring
    spans=sorted(cuts|set(stations))
    rings=[cross(s) for s in spans]
    for cap in (rings[0][::-1], rings[-1]):
        center=sum(cap,Vector())/len(cap)
        for i in range(len(cap)):
            mesh.face('dark',center,cap[i-1],cap[i])
    for z0,z1,a,b in zip(spans,spans[1:],rings,rings[1:]):
        z=(z0+z1)*.5
        for i in range(16):
            j=(i+1)%16
            role='shell'
            if i in (8,9,10,15): role='dark'
            if i in (0,14): role='trim'
            if i in (2,6,10,14) and joint<z<stripe: role='dark'
            if i in (3,4,5,11,12,13) and start<z<stop:
                if i not in (4,12) or z<start+.012 or z>stop-.012: role='joint'
                elif i==12: role='dark'
            if joint-.026<z<joint-.012: role='trim'
            if joint-.012<z<joint: role='joint'
            if joint<z<joint+.011: role='metal'
            if stripe<z<stripe+.014: role='joint'
            if stripe+.014<z<tip-(.069 if small else .146): role='paint'
            if z>tip-.055: role='trim'
            mesh.face(role,a[i],a[j],b[j],b[i])
    for z in (start+.037,stop-.037):
        ring=cross(z)
        x=(ring[5]-ring[4]).normalized()
        axis=Vector((0,0,1))
        for t in (.13,.87):
            mesh.lock(ring[4].lerp(ring[5],t),x,axis,.012 if small else .019)

    # Keep the distinctive upswept fence, return its rim all the way around,
    # and recess the central panel. One flush position light replaces the bars.
    if small:
        path = clipped(.227,.086,.033)
        center = Vector((.154,-.094,-1.558))
        light = (-.029,.012)
    else:
        fence = next(g for g in groups if len(g)==21)
        z=max(p[2] for p in fence)
        p=sorted((Vector(t) for t in fence if t[2]==z),key=lambda t:t.x)
        left=sorted(p[1:3],key=lambda v:v.y)
        # Find the two raised corners and the bottom trailing corner by height.
        high=sorted(sorted(p,key=lambda v:v.y)[-2:],key=lambda v:v.x)
        low=sorted(sorted(p,key=lambda v:v.y)[:2],key=lambda v:v.x)
        outline=[p[0],left[1],*high,p[-1],low[1],low[0]]
        center = sum(outline,Vector())/7
        center.z = min(t[2] for t in fence)
        path=[(v.x-center.x,v.y-center.y) for v in outline]
        light=(sum(v.x for v in high)*.5-center.x-.041,high[0].y-center.y-(.128 if heavy else .098))
    x,y=Vector((1,0,0)),Vector((0,1,0))
    mesh.fitting(center,x,y,path,[(.93,-.089,'trim'),(1,-.072,'dark'),
        (1,-.017,'trim'),(.94,0,'dark'),(.86,0,'joint'),(.82,-.007,None)],'shell')
    mesh.fitting(center+x*light[0]+y*light[1],x,y,clipped(.083,.024,.011),
                 [(1,-.022,'joint'),(1,-.002,'trim'),(.8,.003,None)],'hot')
    for px,py in ((-.164,-.029),(.164,-.029)) if small else (
            (path[1][0]+.056,path[1][1]-.065),(path[5][0]-.044,path[5][1]+.065)):
        mesh.lock(center+x*px+y*py+Vector((0,0,.007)),x,y,.014 if small else .019)
    return mesh.batches()


# All boxes in longitudinal metres (positive forward), then height and chamfer.
# The cover aft of the wing opens clear of its root. Keep the upper edge
# below the intake on every core. No projecting brackets in the wing path.
SEATS = {
    'scout':   ((-.600,.336,-.316,.106,.080),(-1.169,-.679,-.230,.053,.055)),
    'gunship': ((-1.128,.243,-.385,.188,.118),(-1.926,-1.202,-.250,.164,.081)),
    'assault': ((-1.052,.566,-.303,.370,.139),(-1.593,-1.116,-.232,.274,.077)),
}


def skin_only(streams,hull):
    return [(r,v,n,u,[t for t in faces if v[t[0]] in hull])
            for r,v,n,u,faces in streams]


def cast(streams):
    points,faces=[],[]
    for _,v,_,_,tris in streams:
        start=len(points)
        points.extend(v)
        faces.extend(tuple(start+i for i in t) for t in tris)
    tree=BVHTree.FromPolygons(points,faces,all_triangles=True)
    def surface(f,h,side):
        pos,normal,_,_=tree.ray_cast((-f,h,-3*side),(0,0,side))
        assert pos is not None and -normal.z*side>.53,(f,h,side,normal)
        along=normal.cross(Vector((0,1,0))).normalized()
        up=along.cross(normal).normalized()
        return pos,along,up
    return surface


def receiver(key,streams,hull):
    from cleanup import inlays
    from seams import conform
    skin=skin_only(streams,hull)
    surface=cast(skin)
    small=key=='scout'
    seat,hatch=SEATS[key]
    a,b,lo,hi,_=seat
    l,r,bottom,top,_=hatch
    rim=.012 if small else .016
    cx,cy=(l+r)/2,(bottom+top)/2
    # Outer seal, anodised lip, painted land and a darker wing socket.
    layout=[
        (seat,[(0,'joint'),(rim,'trim'),(rim+.014,'shell'),
               (.062 if small else .086,'dark')]),
        (hatch,[(0,'joint'),(.011,'trim'),(.022,'shell')]),
    ]
    # Matching paint witness across the aft hatch with a break at the latch.
    for offset in (-.049,.049):
        layout.append(((cx+offset-.027,cx+offset+.027,top-.084,top-.023,.004),[(0,'paint')]))
    mesh=Skin()
    for side in (-1,1):
        # Closed, bevelled compression latch with a metal tongue in a black well.
        origin,right,up=surface(cx,cy-.018,side)
        w=.093 if small else .116
        mesh.fitting(origin,right,up,clipped(w,.043,.016),
            [(1,-.022,'trim'),(1,.005,'trim'),(.88,.012,'joint'),(.74,.006,None)],'joint')
        mesh.fitting(origin,right,up,clipped(w*.58,.011,.005),
            [(1,.001,'trim'),(1,.011,'metal'),(.93,.015,None)],'metal')
        for f in (l+.071,r-.071):
            for h in (bottom+.062,top-.062):
                mesh.lock(*surface(f,h,side),.012 if small else .015)
        for f in (a+.155,b-.155):
            for h in (lo+.045,hi-.045):
                mesh.lock(*surface(f,h,side),.016 if small else .021)
        # Two hinge leaves share the lower cover cut. Leave clearance for the latch.
        for f in (cx-(r-l)*.205,cx+(r-l)*.205):
            mesh.fitting(*surface(f,bottom+.013,side),clipped(.047,.017,.008),
                         [(1,-.014,'joint'),(1,.007,'trim'),(.84,.014,None)],'trim')
    # Some of the original socket rims contain pairs just 14 microns apart.
    # Merge them before exporting to avoid reversed slivers after rounding.
    return conform(inlays(skin,(0,0,0),False,layout=layout),epsilon=.000020)+mesh.batches()


INTAKES={
    # Centre station, height, half length, half height of the engine side screen.
    'scoutboost':(-.345,.513,.322,.097),
    'gunshipboost':(-.786,.602,.625,.120),
    'assaultboost':(-.478,.877,.518,.178),
    'lifterboost':(.133,1.099,.394,.126)
}


def intake(key,streams,groups,bounds):
    f,h,w,d=INTAKES[key]
    small=key=='scoutboost'
    heavy=key=='assaultboost'
    freight=key=='lifterboost'
    body=next(g for g in groups if len(g)==(160 if freight else 96 if small else 80))
    origin,x,y=cast(skin_only(streams,body))(f,h,1)
    mesh=Skin()
    remove=set()
    if freight:
        # Replace the row of projecting slats and the field of 15 studs. The
        # forward recess sits below the grab handle between the two retainers.
        for g in groups:
            a,b,lo,hi,left,right=bounds(g,(0,0,0))
            if left>1.66 and (len(g)==24 and -.23<a<b<.42 or
                              len(g)==12 and -1.14<a<b<-.51):
                remove.update(g)
        assert len(remove)==24*15+12*7,len(remove)
        pos,right,up=cast(skin_only(streams,body))(-.827,1.117,1)
        # The original pod has a 21 mm step along the side of the cowl.
        # Seat the bezel on its high face and extend its back through both.
        origin+=y.cross(x)*.021
        mesh.fitting(pos,right,up,clipped(.322,.117,.047),
                     [(1,-.036,'joint'),(1,.011,'trim'),(.955,.017,'trim'),(.91,.014,None)],'shell')
        for i in (-1,1):
            mesh.lock(pos+right*(i*.235)+up.cross(right)*.014,right,up,.021)
    elif not small:
        # Remove old face, eight freestanding vanes and the projecting brow.
        # Keep both of the engine's original circumferential mounting bands.
        for g in groups:
            a,b,lo,hi,left,right=bounds(g,(0,0,0))
            if left<(1.69 if heavy else .95):
                continue
            if (len(g)==24 and b-a>1 or len(g)==12 and (
                    .038<b-a<.041 and f-w<a<b<f+w or
                    .89<b-a<1.15 and h+.08<lo<h+.16)):
                remove.update(g)
        assert len(remove)==132,(key,len(remove))
    else:
        # Former tag behind the aft clamp was a pair of intersecting slivers.
        for g in groups:
            a,b,*_=bounds(g,(0,0,0))
            if -.97<a<b<-.90:
                remove.update(g)
    shell=[(r,v,n,u,[t for t in tris if v[t[0]] not in remove]) for r,v,n,u,tris in streams]
    # A pressed, raked inlet lip. The cap is below its return, so the perforated
    # surface stays within the bezel from both forward and aft views.
    def opening(inset):
        hx,hy=w-inset,d-inset
        return [(-hx,.20*hy),(-hx+.84*hy,hy),(hx-.38*hy,hy),(hx,.62*hy),
                (hx,-.62*hy),(hx-.38*hy,-hy),(-hx+1.08*hy,-hy),(-hx,-.30*hy)]
    levels=[(0,-.053 if freight else -.024), (0,.009), (.012,.024), (.027,.024), (.039,.010)]
    normal=y.cross(x)
    rings=[[origin+x*u+y*v+normal*z for u,v in opening(i)] for i,z in levels]
    mesh.loft(rings,['joint','trim','shell','trim'],'black')
    if not small:
        # One diagonal stiffener set into the lip leaves an uninterrupted screen.
        tie=origin+x*(w*.30)+normal*.012
        slope=(y+x*.31).normalized()
        along=normal.cross(slope).normalized()
        mesh.fitting(tie,along,slope,clipped(.019,(d-.022)*1.045,.008),
                    [(1,-.014,'trim'),(1,.010,'metal'),(.76,.014,None)],'trim')
    return shell+mesh.batches()


def cheek(streams,hull):
    """Ease the abrupt underside flare just forward of the M2 socket.

    Keep the mating ring and external fittings fixed. Match vertices by their
    order around the lower chine and blend the first two interior sections.
    """
    new={}
    for sign in (-1,1):
        def rows(z):
            return sorted((v for v in hull if abs(-v[0]-z)<.0007
                           and v[2]*sign>.16 and v[1]<-.18),key=lambda v:v[1])
        interface,forward=rows(0),rows(.540)
        assert len(interface)==len(forward)==5
        for z in (.180,.403):
            t=z/.54
            # Ease into the flatter section beside the crew door.
            alpha=t*t*(3-2*t)
            for a,p,b in zip(interface,rows(z),forward,strict=True):
                new[p]=(p[0],*(u+(v-u)*alpha for u,v in zip(a[1:],b[1:])))
    revised=[]
    for role,v,n,uv,faces in streams:
        points=[new.get(p,p) for p in v]
        # Follow the new curvature with the split normals. Preserve the sharp
        # discontinuity at the mating face and the existing upper paint break.
        smooth=defaultdict(Vector)
        touched=set()
        for tri in faces:
            if not any(v[i] in new for i in tri):
                continue
            a,b,c=(Vector(points[i]) for i in tri)
            normal=(b-a).cross(c-a).normalized()
            for i in tri:
                if v[i] in new:
                    smooth[v[i]]+=normal
                    touched.add(i)
        normals=list(n)
        for i in touched:
            normals[i]=tuple(smooth[v[i]].normalized())
        revised.append((role,points,normals,uv,faces))
    return revised
