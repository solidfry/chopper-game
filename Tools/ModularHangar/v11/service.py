"""Recess wing service hatches into the upper airfoil, in glTF metres."""
from collections import defaultdict
from mathutils import Vector
from corvid import Skin
from glazing import cut
from seams import conform

# Centre (aft, span), half chord/length, sweep, seal depth.
HATCHES={
    'wispwings':(.164,1.115,.126,.083,.34,.009),
    'needlewings':(.244,1.074,.118,.080,.48,.009),
    'foil':(.553,1.205,.192,.122,.22,.012),
    'kite':(.685,1.441,.221,.154,.33,.014),
    'cleat':(.871,1.391,.251,.139,.12,.016),
    'harrowwings':(.641,1.308,.178,.117,.32,.013),
    'aegiswings':(.526,2.128,.244,.162,.23,.016),
    'citadelwings':(.562,1.576,.217,.132,.28,.014),
    'halowings':(1.421,1.753,.375,.141,.48,.020)
}


def service(key,streams):
    from refit import islands
    groups=list(islands(streams))
    wing=max(groups,key=lambda g:max(p[2] for p in g)-min(p[2] for p in g))
    # Retain the root struts, airfoil, winglet and navigation optics.
    # Remove folded metal boxes and the overlapping straps across the skin.
    optics={v[i] for r,v,_,_,t in streams if r in ('green','red','hot') for tri in t for i in tri}
    def structural(g):
        if key=='foil':
            return g is wing or len(g) in (168,24)
        if key=='cleat':
            return len(g)>8
        return len(g)>8 or not optics.isdisjoint(g)
    discard=set().union(*(g for g in groups if not structural(g)))
    x,span,a,b,sweep,depth=HATCHES[key]
    # A swept rectangle with four mitred corners. Clip only the upper skin,
    # carrying original split normals all the way to the cut edge.
    planes=[]
    for i in (-1,1):
        planes.extend([(i,0,i*sweep,a-i*(x-sweep*span)),(0,0,-i,b-i*span)])
        for j in (-1,1):
            planes.append((i,0,i*sweep-j,a+b-.36*b-i*(x-sweep*span)-j*span))
    def dist(p):
        return min(A*p[0]+C*p[2]+D for A,_,C,D in planes)
    out=defaultdict(lambda:([],[],[],[]))
    edge={}
    def emit(role,poly):
        v,n,u,f=out[role]
        first=len(v)
        for p in poly:
            v.append(tuple(p[:3]))
            n.append(tuple(p[3:6]))
            u.append(tuple(p[6:]))
        f.extend((first,first+j-1,first+j) for j in range(2,len(poly)))
    for role,v,n,u,t in streams:
        for tri in t:
            if v[tri[0]] in discard:
                continue
            poly=[Vector((*v[i],*n[i],*u[i])) for i in tri]
            p,q,r=(Vector(pt[:3]) for pt in poly)
            if v[tri[0]] not in wing or (q-p).cross(r-p).normalized().y<.5:
                emit(role,poly)
                continue
            inside,rest=cut(poly,planes)
            if not inside:
                emit(role,poly)
                continue
            for piece in rest:
                emit(role,piece)
            for pt in inside:
                if abs(dist(pt))<.000002:
                    edge.setdefault(tuple(round(c,5) for c in pt[:3]),Vector(pt[:3]))
    assert len(edge)>=8,(key,len(edge))
    from math import atan2
    rim=sorted(edge.values(),key=lambda p:atan2(-p.z-span,p.x-x))
    assert all((p-rim[j-1]).length<2.01*max(a,b) for j,p in enumerate(rim)),key
    # Extrude inwards, return up a narrow machined bevel and close with a
    # gently crowned inset lid. Shared loop positions keep the seal continuous.
    skin=Skin()
    centre=sum(rim,Vector())/len(rim)
    def loop(scale,down):
        return [centre.lerp(p,scale)-Vector((0,depth*down,0)) for p in rim]
    prev=rim
    for scale,down,role in [(.975,.52,'shell'),(.951,1,'joint'),(.916,1,'joint'),(.894,.39,'trim')]:
        ring=loop(scale,down)
        for j in range(len(rim)):
            skin.face(role,prev[j-1],prev[j],ring[j],ring[j-1])
        prev=ring
    # A small inset key socket sits on the lid's aft edge. Reuse the same
    # perimeter topology, keeping the entire face a single closed surface.
    normal=sum(((p-centre).cross(rim[i-1]-centre) for i,p in enumerate(rim)),Vector())
    def tangent(dx,dz):
        return Vector((dx,-(dx*normal.x+dz*normal.z)/normal.y,dz))
    keycentre=centre+tangent(a*.49,0)-Vector((0,depth*.39,0))
    for scale,down,role in [(1,0,'shell'),(.82,.51,'trim')]:
        ring=[keycentre+tangent((p.x-centre.x)*.079*scale,(p.z-centre.z)*.21*scale)
              -Vector((0,depth*down,0)) for p in rim]
        for j in range(len(rim)):
            skin.face(role,prev[j-1],prev[j],ring[j],ring[j-1])
        prev=ring
    for j in range(len(rim)):
        skin.face('joint',prev[j-1],prev[j],keycentre-Vector((0,.51*depth,0)))
    return conform([(role,*data) for role,data in out.items()]+skin.batches(),.000008)
