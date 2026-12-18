"""Split the existing cockpit skin along glazing and seal boundaries.
Positions stay on their source triangles. Interpolate split normals and UVs at the cuts.
"""
from collections import defaultdict
from mathutils import Vector


def planes(side, inset):
    # Coordinates are lateral distance, height, forward station in metres.
    # The two bridge panes have clipped corners and a centre post.
    return [
        (0, 0, 1, -4.65),
        (side, 0, 0, -.018-inset),
        (0, 1, 0, -.202-inset),
        (0, -1, 0, .621-inset),
        (-side, -.29, 0, .799-inset),
        (-side, 1, 0, .462-1.4*inset),
        (-side, -1, 0, 1.188-1.4*inset)
    ]


def cut(poly, boundaries):
    """Convex clipping with the rejected fragments kept for the surrounding paint."""
    outside = []
    for a,b,c,d in boundaries:
        distance = [a*v[0]+b*v[1]+c*v[2]+d for v in poly]
        if min(distance)>=-1e-7:
            continue
        if max(distance)<=1e-7:
            outside.append(poly)
            return [],outside
        keep, reject = [], []
        for i,v in enumerate(poly):
            x,y = distance[i-1],distance[i]
            if (x < -1e-7 and y > 1e-7) or (x > 1e-7 and y < -1e-7):
                cross = poly[i-1].lerp(v,x/(x-y))
                keep.append(cross)
                reject.append(cross)
            if y>=-1e-7:
                keep.append(v)
            if y<=1e-7:
                reject.append(v)
        outside.append(reject)
        poly = keep
    return poly,outside


def continuous(streams,hull,key,mount,islands,bounds):
    # Merge islands of the old trim into their neighbouring glass. The
    # Lockgate centre pillar and outer seal are part of the original skin.
    joined=defaultdict(lambda:([],[],[],[]))
    for batch in streams:
        role,v,n,u,faces=batch
        fill=set()
        if role in ('dark','joint','trim'):
            for g in islands([batch]):
                if g.isdisjoint(hull):
                    continue
                a,b,lo,hi,s,t=bounds(g,mount)
                if key=='lockgatecab':
                    if (role=='dark' and a>2.5 and hi>.7) or (role=='joint' and a>2.85 and b<3.2 and lo>.38):
                        fill.update(g)
                elif role=='trim' and a>1.45 and b<2.31 and lo>.19 and hi<.64:
                    fill.update(g)
        for tri in faces:
            target='glass' if v[tri[0]] in fill else role
            points,normals,uv,tris=joined[target]
            first=len(points)
            for i in tri:
                points.append(v[i])
                normals.append(n[i])
                uv.append(u[i])
            tris.append((first,first+1,first+2))
    if key=='lockgatecab':
        # The original divider stopped short of the roof. Carry its 60 mm
        # width right up to the seal, giving the glass two complete borders.
        v,n,u,tris=joined.pop('glass')
        for tri in tris:
            polygon=[Vector((*v[i],*n[i],*u[i])) for i in tri]
            post,sides=cut(polygon,[(0,0,1,.03),(0,0,-1,.03)])
            for target,poly in [('joint',post),*(('glass',p) for p in sides)]:
                if len(poly)<3:
                    continue
                pts,ns,uv,faces=joined[target]
                start=len(pts)
                for p in poly:
                    pts.append(tuple(p[:3]))
                    ns.append(tuple(Vector(p[3:6]).normalized()))
                    uv.append(tuple(p[6:]))
                faces.extend((start,start+i-1,start+i) for i in range(2,len(poly)))
    return [(r,*b) for r,b in joined.items()]


def side_normals(points,normals):
    # The Nightfreight cab has a hard chine through the side windows.
    # Fair the reflected horizon across that crease, preserving the rake
    # of the forward windshield and the original seal and hull normals.
    result=[]
    for (x,h,z),raw in zip(points,normals):
        n=Vector(raw)
        if abs(z)>.86 and x>-2.96:
            t=min(1.,(x+2.96)/.24)
            rake=max(-.22,min(.41,(h-.21)*1.04))
            direction=Vector((n.x,0,n.z)).normalized()
            direction*=max(0.,1-rake*rake)**.5
            direction.y=rake
            n=n.lerp(direction,t*t*(3-2*t)).normalized()
        result.append(tuple(n))
    return result


def windscreen(streams,hull,mount):
    profiles = [(planes(s,0),planes(s,.025)) for s in [-1,1]]
    painted = defaultdict(lambda: ([],[],[],[]))
    def emit(role, polygon):
        if len(polygon)<3:
            return
        coords, normals, uv, faces = painted[role]
        start = len(coords)
        for v in polygon:
            coords.append((-v[2]-mount[0],v[1],-v[0]))
            normals.append(tuple(Vector(v[3:6]).normalized()))
            uv.append(tuple(v[6:]))
        for k in range(2,len(polygon)):
            a,b,c = (Vector(coords[i]) for i in (start,start+k-1,start+k))
            if (b-a).cross(c-a).length>1e-10:
                faces.append((start,start+k-1,start+k))
    for role,points,normals,uv,faces in streams:
        kept = []
        for tri in faces:
            skip = points[tri[0]] not in hull or max(-points[j][0]-mount[0] for j in tri)<4.64
            if skip:
                kept.append(tri)
                continue
            polys = [[Vector((-points[j][2],points[j][1],-points[j][0]-mount[0],*normals[j],*uv[j]))
                      for j in tri]]
            for outer,inner in profiles:
                remaining = []
                for poly in polys:
                    frame, outside = cut(poly,outer)
                    remaining.extend(outside)
                    if frame:
                        pane, seal = cut(frame,inner)
                        emit('glass',pane)
                        for patch in seal:
                            emit('trim',patch)
                polys = remaining
            for poly in polys:
                emit(role,poly)
        if role=='glass':
            normals=side_normals(points,normals)
        yield role,points,normals,uv,kept
    assert len(painted['glass'][3])>10
    for role,streams in painted.items():
        yield role,*streams
