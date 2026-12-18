"""Strip redundant fittings by connected component, leaving skin seams intact."""
from collections import defaultdict
from mathutils import Vector
from glazing import cut


def redundant(key, size, box, roles):
    a,b,lo,hi,x,y = box
    out = max(abs(x),abs(y))
    if key=='scoutboost':
        # Preserve the intake lip and paired clamps. Drop the second
        # surface-mounted vent grille, underlying slats and the two roof pads.
        return (a>=-.82 and b<.19 and not (size==12 and hi-lo>.24)
                and not (size==18 and lo>=.50)) or (a>=.33 and size==24)
    if key=='scoutcab':
        # Keep the front lamps. Recess the hatch and paint the ID in the skin.
        return not ('hot' in roles and a>3.25)
    if key in ('wispcab','needlecab'):
        if key=='wispcab' and lo<-.31 and 2.37<a<2.66:
            return True
        return hi>0 and ('paint' not in roles or size>40) or (lo<-.15 and hi-lo>.09 and b-a<.1)
    if key=='turnstilecab':
        return ((hi>.05 and b>1.30 and lo<.78) or (.16<lo<.35 and b<1.3)
                or (size==12 and b-a<.05 and lo<-.14))
    if key in ('gunshipcab','assaultcab'):
        if size==12 and b-a<.08 and 'paint' not in roles and (
                (key=='gunshipcab' and 3.19<a<3.56 and lo<-.3) or
                (key=='assaultcab' and (1.44<a<1.93 and lo>.11 or 3.27<a<3.63 and lo<-.5))):
            return True
        if a>3.7 or out>1.16 or size==40:
            return False
        # The Corvid tandem hull already has built-in structural dividers,
        # carbon sills and angular surrounds on both levels.
        return hi>.10 and lo>=.01 or (size==12 and roles=={'joint'} and hi>.1)
    if key=='tandem':
        # The service latch is already cut into the skin. Keep the forward
        # hatch and its two fasteners, retire both stacked cheek fairings.
        return not (a>4 or (2.69<a<3.01 and hi<-.20))
    if key=='visor':
        return a>2.36 and hi>-.08 and lo>-.16
    if key=='harrowcab':
        return (a>1.08 and hi>.08 and lo>.025) or (3.03<a<3.61 and lo<-.08 and hi-lo>.1)
    if key=='citadelcab':
        return ((a>=1.25 and hi>.09 and lo>.07) or
                (.85<a<1.12 and .37<lo<.42) or (3.15<a<3.65 and lo<-.1 and hi-lo>.1))
    if key=='aegiscab':
        return not (3.16<a<3.5 and -.13<lo<0 and hi<.05)
    if key=='lockgatecab':
        if (size==28 and a>2.57) or (size==35 and a>3.5):
            return True
        if .88<a<2.08 and .12<lo and size in (12,18,36,48,56,75):
            return True
        return (a>2.24 and hi>.7 and size>=60) or (size==34 and .30<lo<.32) or (size==8 and lo>.83)
    if key=='nightfreightcab':
        return ((a>=2.25 and hi>.06 and lo>=.06 and hi<.94)
                or (size==8 and lo>.87 and a>2.95) or (size==8 and 2.4<a<2.7 and lo<-.3))
    if key=='liftercab':
        # The straight dark seam strip 8 cm in front of the body joint
        # (one side only) cuts in and out of the curved skin and shows as
        # a long slanted sliver. The joint seam beside it already reads.
        if size==24 and 1.6<a<1.7 and hi-lo>1.2:
            return True
        return size==12 and 3.1<a<3.61 and -.05<lo<0
    if key=='halocab':
        return size==126 and roles=={'metal'}
    return False


def inlays(streams,mount,cab,freight=False,layout=None):
    # A small chamfered socket surround on each side. It is part of the skin
    # so the wing passes through exactly one surface even when mirrored.
    def outline(a,b,lo,hi,corner,r):
        bevel = corner+1.414*r
        return [(0,0,1,-a-r),(0,0,-1,b-r),(0,1,0,-lo-r),(0,-1,0,hi-r),
                (0,1,1,-a-lo-bevel),(0,-1,-1,b+hi-bevel),
                (0,-1,1,hi-a-bevel),(0,1,-1,b-lo-bevel)]
    if layout is not None:
        panels = layout
    elif freight:
        panels = []
        for f in ([2.01] if cab else [1.22,.39,-.455,-1.30,-2.08]):
            panels.append(((f-.192,f+.192,.185,.583,.058),
                           [(0,'joint'),(.019,'trim'),(.034,'glass')]))
    elif cab:
        panels = [
            ((1.16,1.86,-.415,-.09,.078),[(0,'joint'),(.018,'trim'),(.033,'shell')]),
            ((1.37,1.65,-.256,-.188,.014),[(0,'joint'),(.015,'metal')]),
            ((.834,1.007,-.11,.031,.025),[(0,'paint')])
        ]
    else:
        raise ValueError("A custom body needs an inlay layout")
    out = defaultdict(lambda: ([],[],[],[]))
    def emit(role,poly):
        coords,normals,uv,faces = out[role]
        n = len(coords)
        for v in poly:
            coords.append((-v[2]-mount[0],v[1],-v[0]))
            normals.append(tuple(Vector(v[3:6]).normalized()))
            uv.append(tuple(v[6:]))
        for i in range(2,len(poly)):
            faces.append((n,n+i-1,n+i))
    for role,points,normals,uv,faces in streams:
        for tri in faces:
            p = [Vector((-points[j][2],points[j][1],-points[j][0]-mount[0],*normals[j],*uv[j]))
                 for j in tri]
            pieces = [(role,p)]
            for box,layers in panels:
                a,b,lo,hi,_ = box
                if (max(abs(v[0]) for v in p)<.6 or min(v[1] for v in p)>hi or max(v[1] for v in p)<lo
                        or min(v[2] for v in p)>b or max(v[2] for v in p)<a):
                    continue
                before,pieces = pieces,[]
                for mat,poly in before:
                    for inset,fill in layers:
                        poly,rest = cut(poly,outline(*box,inset))
                        pieces.extend((mat,q) for q in rest)
                        if not poly:
                            break
                        mat = fill
                    if poly:
                        pieces.append((mat,poly))
            for mat,poly in pieces:
                emit(mat,poly)
    return [(role,*data) for role,data in out.items()]


def freight_windows(streams,groups,mount,cab,visor_glass,bounds):
    from freight import close_ends,fittings,hollow,obsolete,rails,visor
    hull = max(groups,key=len)
    remove = set()
    for g in groups:
        a,b,lo,hi,x,y = bounds(g,mount)
        if g is not hull and obsolete(len(g),(a,b,lo,hi,x,y),cab):
            remove.update(g)
        # Remove the old passenger glass, frames and grille behind the panel.
        if g is hull or lo<.12 or hi>.70 or max(abs(x),abs(y))<.8:
            continue
        if (cab and a>1.85 and b<2.37 or not cab) and (
                len(g)==24 and .31<b-a<.33 and hi-lo>.28
                or len(g)==126 and .40<b-a<.50
                or len(g)==24 and a==-.7 and b==-.1):
            remove.update(g)
    assert remove
    skin,extras = [],[]
    for role,v,n,u,faces in streams:
        keep,other = [],[]
        for tri in faces:
            pos=v[tri[0]]
            if pos in remove:
                continue
            if pos in hull:
                keep.append(tri)
            else:
                other.append(tri)
        if keep:
            skin.append((role,v,n,u,keep))
        if other:
            extras.append((role,v,n,u,other))
    if cab:
        if visor_glass:
            skin = hollow(skin,visor(True))
        extras.extend(visor(visor_glass))
        extras.extend(fittings(streams,groups,bounds,mount))
    hull = close_ends(skin,cab)
    if not cab or visor_glass:
        hull = inlays(hull,mount,cab,True)
    return hull+extras+rails(cab)
