"""Corvid M4. Integrated pod doors and recessed compressor inlets."""
from math import sin, cos, tau
from mathutils import Vector
from corvid import Skin, clipped


def pod(streams,groups):
    hull=max(groups,key=len)
    remove=set()
    for g in groups:
        if len(g)!=8:
            continue
        # Leave the raised tie-down rail and transverse anchor blocks.
        if min(h for x,h,z in g)>-.33 and all(1.51<-z<1.84 for x,h,z in g):
            remove.update(g)
    assert len(remove)==64
    # Four old rail bolts land alongside the actual strap fasteners.
    # Keep the matched upper and lower pairs attached to each strap.
    for g in groups:
        if len(g)==18 and abs(max(p[0] for p in g)-min(p[0] for p in g)-.064)<.001:
            remove.update(g)
        if len(g)==24 and max(p[0] for p in g)-min(p[0] for p in g)>3.5:
            remove.update(g)
        if len(g)==8 and max(p[1] for p in g)>-.3:
            remove.update(g)
    assert len(remove)==64+4*18+24+7*8,len(remove)
    roof={p for p in hull if p[1]>-.276}
    assert len(roof)==6
    result=[]
    for role,v,n,uv,f in streams:
        keep=[t for t in f if v[t[0]] not in remove and not all(v[i] in roof for i in t)]
        result.append((role,v,n,uv,keep))
    mesh=Skin()
    def bridge(a,b,role):
        for i in range(8):
            mesh.face(role,a[i-1],a[i],b[i],b[i-1])
    stations=sorted({p[0] for p in roof})
    for x0,x1,center in zip(stations,stations[1:],[-.682,1.63]):
        corners=[Vector(p) for x in (x0,x1) for p in sorted(roof) if p[0]==x]
        a,b,d,c=corners
        def ring(x,z,w,h,clip,depth):
            pts=[]
            for dx,dz in clipped(w,h,clip):
                u=x+dx
                height=a.y+(u-x0)*(d.y-a.y)/(x1-x0)
                pts.append(Vector((u,height-depth,z+dz)))
            return pts
        lip=ring(center,-1.675,.295,.141,.035,0)
        # Outer corners correspond to pairs of vertices on the clipped rim.
        for i,p in enumerate([b,c,d,a]):
            q=[c,d,a,b][i]
            mesh.face('shell',p,q,lip[(2*i+2)%8],lip[2*i+1])
            mesh.face('shell',p,lip[2*i+1],lip[2*i])
        last=lip
        for inset,depth,finish in [(.007,.007,'trim'),(.011,.019,'joint'),
                                   (.017,.019,'joint'),(.023,.009,'trim')]:
            inner=ring(center,-1.675,.295-inset,.141-inset,.035-inset*.42,depth)
            bridge(last,inner,finish)
            last=inner
        # One recessed finger pull on the outboard edge.
        for w,h,c,depth,role in [(.076,.023,.012,.009,'shell'),(.071,.018,.009,.014,'trim'),
                                 (.069,.016,.008,.031,'joint')]:
            inner=ring(center,-1.741,w,h,c,depth)
            bridge(last,inner,role)
            last=inner
        mesh.face('joint',*last)
    # Low, chamfered tie-downs across the top. Short longitudinal guards
    # sit outside the hatch cutouts so their edges never meet the seals.
    for x,w in [(-1.119,.035),(-.287,.035),(1.13,.035),(2.093,.035),
                (-.699,.331),(.408,.596),(1.604,.364)]:
        slope=.005142 if x<.66665 else -.005142
        h=-.266151-abs(x-.66665)*.005142
        strap=w<.04
        if x< -1.034:
            slope=.106
            h=-.284
        origin=Vector((x,h,-1.747 if strap else -1.886))
        rings=[]
        for bevel,depth in [(0,-.048),(0,.008),(.005,.013)]:
            rings.append([origin+Vector((u,slope*u+depth,v))
                          for u,v in clipped(w-bevel,(.179 if strap else .027)-bevel,.012-bevel*.5)])
        mesh.loft(rings,['joint','metal'],'trim')
    # One continuous protective rail, seated along the outside shoulder.
    rail=[]
    for x,h,z in [(-1.19,-.444,-2.006),(-1.034,-.421,-2.039),(.667,-.415,-2.051),
                  (2.367,-.421,-2.039),(2.40,-.424,-2.034)]:
        rail.append([Vector((x,h+a,z+b)) for a,b in
                    [(-.033,.055),(-.033,.007),(-.026,0),(.026,0),(.033,.007),(.033,.055)]])
    mesh.loft(rail,['trim']*4,'joint')
    return result+mesh.batches()


def compressor(streams,groups):
    # Keep the original body cap at 1.312 m as the shadowed duct backing.
    remove=set()
    for g in groups:
        if max(p[0] for p in g)<-1.26 and len(g) in (80,56,24):
            remove.update(g)
    assert len(remove)==80+56+6*24
    result=[(r,v,n,u,[t for t in f if v[t[0]] not in remove]) for r,v,n,u,f in streams]
    mesh=Skin()
    def point(depth,r,angle,width=None):
        return Vector((-depth,1.10494+r*cos(angle),-1.24065+(width or r)*sin(angle)))
    def lathe(profile,count):
        rings=[[point(d,r,j*tau/count,w) for j in range(count)] for d,r,w,_ in profile]
        for i,(_,_,_,material) in enumerate(profile):
            a,b=rings[i],rings[(i+1)%len(rings)]
            for j in range(count):
                mesh.face(material,a[j-1],b[j-1],b[j],a[j])
    # Roll the oval nacelle lip into a circular bore. The rotor sits behind
    # the throat with clearance at the blade tips.
    lathe([(1.277,.286,.362,'trim'),(1.302,.308,.386,'trim'),
           (1.432,.308,.386,'trim'),(1.456,.300,.375,'metal'),
           (1.465,.287,.360,'trim'),(1.465,.273,.321,'trim'),
           (1.456,.264,.286,'metal'),(1.436,.258,.258,'joint'),
           (1.319,.258,.258,'joint'),(1.277,.259,.259,'joint')],48)
    # Cap the spinner with a small machined tip. The root penetrates the
    # backing by 8 mm so the compressor remains part of the mounted unit.
    profile=[(1.304,.079,'joint'),(1.343,.082,'trim'),(1.389,.080,'metal'),
             (1.405,.073,'trim'),(1.441,.042,'metal'),(1.450,.022,'trim')]
    hub=[[point(d,r,j*tau/28) for j in range(28)] for d,r,_ in profile]
    for i in range(len(hub)-1):
        a,b=hub[i:i+2]
        for j in range(len(a)):
            mesh.face(profile[i][2],a[j-1],b[j-1],b[j],a[j])
    mesh.face('joint',*hub[0])
    mesh.face('trim',*reversed(hub[-1]))
    # Swept airfoils with a pitched chord, thin trailing edge and a bevel
    # catching the light on the leading edge.
    for j in range(15):
        rows=[]
        for t in (0,.25,.5,.75,1):
            angle=tau*j/15+.23*t*t
            r=.074+.178*t
            width=.36-.051*t
            rows.append([point(1.38-x-.017*t,r,angle+u*width)
                         for x,u in [(-.016,-.5),(-.020,-.42),(-.009,.03),(.018,.5),
                                     (.023,.5),(-.001,.03),(-.010,-.42)]])
        mesh.loft(rows,['metal']*4,'metal')
    # Area-weighted split normals keep the rolled rim and pressure faces
    # continuous under specular light. Preserve the hard blade edges.
    from collections import defaultdict
    for vertices,normals,_,tris in mesh.roles.values():
        adjacent=defaultdict(list)
        for tri in tris:
            a,b,c=(Vector(vertices[i]) for i in tri)
            face=(b-a).cross(c-a)
            for i in tri:
                adjacent[vertices[i]].append(face)
        for i,p in enumerate(vertices):
            ref=Vector(normals[i])
            smooth=sum((f for f in adjacent[p] if ref.dot(f.normalized())>.8),Vector())
            normals[i]=tuple(smooth.normalized())
    return result+mesh.batches()
