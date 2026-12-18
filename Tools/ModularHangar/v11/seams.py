"""Conform clipped triangles without smoothing across UV or normal splits."""
from collections import Counter
from mathutils import Vector
from mathutils.kdtree import KDTree


def conform(streams,epsilon=.000002):
    # A clipping plane may terminate inside a neighbouring triangle's edge.
    # Match coincident cut positions before resolving those T junctions.
    points = sorted({v[i] for _,v,_,_,faces in streams for t in faces for i in t})
    tree = KDTree(len(points))
    for i,p in enumerate(points):
        tree.insert(p,i)
    tree.balance()
    snap = {}
    for p in points:
        if p not in snap:
            for _,idx,_ in tree.find_range(p,epsilon):
                snap.setdefault(points[idx],p)
    def edges(t):
        return zip(t,t[1:]+t[:1])
    counts = Counter()
    clean = []
    for role,v,n,u,faces in streams:
        pts = [snap.get(p,p) for p in v]
        valid = [t for t in faces if len({pts[i] for i in t})==3]
        for tri in valid:
            for i,j in edges(tri):
                counts[tuple(sorted((pts[i],pts[j])))] += 1
        clean.append((role,pts,list(n),list(u),valid))
    boundary = [key for key,count in counts.items() if count==1]
    verts = sorted({p for e in boundary for p in e})
    tree = KDTree(len(verts))
    for i,p in enumerate(verts):
        tree.insert(p,i)
    tree.balance()
    splits = {}
    for a,b in boundary:
        axis = Vector(b)-Vector(a)
        length = axis.length
        axis.normalize()
        cuts = []
        for p,index,_ in tree.find_range((Vector(a)+Vector(b))*.5,length*.501+epsilon):
            if verts[index] in (a,b):
                continue
            delta=p-Vector(a)
            along=delta.dot(axis)
            if epsilon<along<length-epsilon and (delta-axis*along).length<epsilon:
                cuts.append((along/length,verts[index]))
        if cuts:
            splits[a,b]=sorted(cuts)
            splits[b,a]=[(1-t,p) for t,p in reversed(sorted(cuts))]
    result = []
    for role,pts,n,u,faces in clean:
        out=[]
        for tri in faces:
            fragments=[tri]
            for i,j in edges(tri):
                cuts=splits.get((pts[i],pts[j]))
                if not cuts:
                    continue
                owner=next(t for t in fragments if i in t and j in t)
                fragments.remove(owner)
                other=next(k for k in owner if k not in (i,j))
                chain=[i]
                for t,p in cuts:
                    chain.append(len(pts))
                    pts.append(p)
                    n.append(tuple(Vector(n[i]).lerp(Vector(n[j]),t).normalized()))
                    u.append(tuple(Vector(u[i]).lerp(Vector(u[j]),t)))
                chain.append(j)
                fragments.extend((start,end,other) for start,end in zip(chain,chain[1:]))
            out.extend(fragments)
        result.append((role,pts,n,u,out))
    return result
