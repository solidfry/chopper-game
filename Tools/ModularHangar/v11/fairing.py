"""Vanta M4. Round the forward saddle into the underside of the rotor carrier."""
from math import cos, sin, pi
from collections import defaultdict
from mathutils import Vector
from corvid import Skin


def saddle(streams,groups,mount):
    spine=next(g for g in groups if len(g)==180 and min(p[0] for p in g)<-2.77)
    # Retain the original aft six sections with their fan seats. Start the
    # new saddle at the intact ring immediately behind the cab joint.
    ring=sorted((Vector(p) for p in spine if abs(p[0]+1.552)<.002 and p[2]>0),
                key=lambda p:p.y)
    assert len(ring)==10
    kept=[]
    for role,v,n,uv,faces in streams:
        kept.append((role,v,n,uv,[f for f in faces if v[f[0]] not in spine or
                                   min(v[i][0] for i in f)>-1.56]))
    # Horizontal sections curve around the post. A concave leading edge
    # opens out towards the carrier at the top and the roof at the foot.
    profile=[(.78,2.89,.323),(.875,2.84,.422),(.994,2.731,.460),
             (1.089,2.631,.446),(1.175,2.585,.420),(1.244,2.589,.398),
             (1.305,2.632,.393),(1.358,2.719,.407),(1.415,2.84,.438),
             (1.505,2.882,.38)]
    rows=[]
    for p,(h,f,w) in zip(ring,profile):
        y=h-mount[1]
        bend=f-.325
        side=[p]
        for t in (.26,.55,.79):
            side.append(Vector((p.x*(1-t)-bend*t,p.y*(1-t)+y*t,p.z*(1-t)+w*t)))
        row=side+[Vector((-bend-.325*cos(i*pi/20),y,w*sin(i*pi/20))) for i in range(10,-11,-1)]
        row.extend(Vector((p.x,p.y,-p.z)) for p in reversed(side))
        rows.append(row)
    mesh=Skin()
    for a,b in zip(rows,rows[1:]):
        for j in range(1,len(a)):
            mesh.face('shell',a[j-1],b[j-1],b[j],a[j])
    for row in (rows[0],rows[-1][::-1]):
        center=sum(row,Vector())/len(row)
        for j in range(len(row)):
            mesh.face('shell',center,row[j-1],row[j])
    v,n,_,tris=mesh.roles['shell']
    smooth=defaultdict(Vector)
    for tri in tris:
        for j,i in enumerate(tri):
            a,b,c=[Vector(v[tri[k]]) for k in (j,j-1,j-2)]
            smooth[v[i]]+=Vector(n[i])*(b-a).angle(c-a)
    n[:]=[tuple(smooth[p].normalized()) for p in v]
    return kept+mesh.batches()
