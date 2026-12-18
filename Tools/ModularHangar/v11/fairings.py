"""Contour-fitted side fairings for crew sensors and protected equipment bays."""
from math import cos, sin, tau
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from corvid import Skin

# Fore stations (rear to front), centre heights, half heights, depth and role.
# Narrow apertures are stand-alone optics. Large panels have a recessed bay
# with a protected sensor at the leading end, behind the armour's outer lip.
LAYOUT={
    'wispcab':[(1.98,2.44,-.29,-.263,.034,.026,.013,'optic')],
    'needlecab':[(1.41,1.84,-.191,-.19,.069,.046,.015,'stealth')],
    'harrowcab':[(1.19,1.79,-.165,-.146,.089,.045,.015,'stealth')],
    'citadelcab':[(1.34,1.98,-.124,-.14,.108,.061,.021,'stealth')],
    'turnstilecab':[(1.02,2.79,-.208,-.218,.182,.117,.095,'utility')],
    'visor':[(2.643,3.87,-.28,-.269,.128,.092,.072,'utility')],
    'lockgatecab':[(1.07,2.98,-.239,-.241,.173,.112,.112,'utility')],
    'nightfreightcab':[(1.82,3.98,-.309,-.26,.308,.217,.146,'utility')],
    'gunshipcab':[(1.09,2.285,-.223,-.242,.209,.18,.061,'guard'),
                  (2.339,3.619,-.242,-.271,.177,.124,.098,'forward')],
    'assaultcab':[(1.13,2.204,-.238,-.254,.30,.278,.166,'guard'),
                  (2.262,3.598,-.262,-.29,.268,.162,.141,'forward')]
}
CABS=set(LAYOUT)|{'gunshipclosed','assaultclosed'}


def port(key,streams,hull,mount,spec):
    """Crop a swept optical window into the side skin or armour face."""
    from coachwork import recess
    aft,fore,ha,hf,ra,rf,d,kind=spec
    length=fore-aft
    if kind in ('optic','stealth'):
        a,b=0.,1.
        depth=d
        bevel=.012 if kind=='stealth' else .009
    else:
        a,b=(.55,.775) if kind=='guard' else (.187,.44)
        ra=rf=min(.052,.235*rf)
        depth=min(.024,d*.225)
        bevel=min(.014,ra*.32)
    # Local t runs nose to tail. The two long edges taper at different
    # rates, with a swept leading bevel for the outer optical window.
    x0=-fore-mount[0]
    h=(ha-hf)/length
    m=(ra-rf)/length
    skew=.69 if kind=='stealth' else .23
    planes=[(m-h,1,0,rf-hf-(m-h)*x0),
            (m+h,-1,0,rf+hf-(m+h)*x0),
            (1+skew*h,-skew,0,-x0*(1+skew*h)+skew*hf-a*length),
            (-1,0,0,x0+b*length)]
    for i in (0,1):
        for j in (2,3):
            p,q,_,r=[k+l for k,l in zip(planes[i],planes[j])]
            planes.append((p,q,0,r-.49*(rf if j==2 else ra)))
    fill={'utility':'hot','optic':'green','stealth':'joint','guard':'joint','forward':'dark'}[kind]
    return recess(key,streams,hull,[planes],.21,bevel,depth,paired=True,fill=fill,
                  lip='trim' if kind=='stealth' else 'joint')


def camera_pair(tree,mount,spec):
    """Seat a fixed low-light camera behind each swept window's outer lip."""
    aft,fore,ha,hf,ra,rf,depth,_=spec
    t=.71
    x=-fore+(fore-aft)*t-mount[0]
    y=hf+(ha-hf)*t
    radius=.67*(rf+(ra-rf)*t)
    mesh=Skin()
    # The base intersects the pocket floor. A machined retaining ring
    # surrounds a dark aperture with a small convex centre optic.
    profile=[(1,1.45,'joint'),(1,.72,'trim'),(.92,.48,'metal'),
             (.84,.48,'trim'),(.76,.79,'dark'),(.52,.79,'trim'),
             (.40,.63,'dark'),(.20,.54,None)]
    for side in (-1,1):
        rings=[]
        for scale,drop,_ in profile:
            ring=[]
            for i in range(16):
                a=side*i*tau/16
                px=x+radius*scale*cos(a)
                py=y-radius*scale*sin(a)
                p,normal,_,_=tree.ray_cast((px,py,-3*side),(0,0,side))
                assert p is not None and -normal.z*side>.5,(px,py)
                ring.append(Vector((px,py,p.z+side*depth*drop)))
            rings.append(ring)
        mesh.loft(rings,[r for _,_,r in profile[:-1]],'joint')
    return mesh.batches()


def fairing(mesh,tree,side,mount,spec):
    aft,fore,ha,hf,ra,rf,depth,kind=spec
    length=fore-aft
    body='shell'
    # Work in the surface's longitudinal and vertical directions. Each rail
    # follows the hull, including the change in beam across a tapered nose.
    def skin(t,v,d):
        f=fore-length*t
        x=-f-mount[0]
        y=hf+(ha-hf)*t+v*(rf+(ra-rf)*t)
        hit,normal,_,_=tree.ray_cast((x,y,-3*side),(0,0,side))
        assert hit is not None and -side*normal.z>.24,(spec,f,y,normal)
        return Vector((x,y,hit.z-side*d*depth))
    # Matched stations let quad strips follow the curvature at both ends.
    def ring(start,end,height,d):
        cut=min((end-start)*.14,ra*height*.54/length)
        a,b=start+cut,end-cut
        stops=[start]+[a+(b-a)*i/10 for i in range(11)]+[end]
        def rail(sign):
            return [skin(t,height*sign*(.45 if t in (start,end) else 1),d) for t in stops]
        return rail(1)+rail(-1)[::-1]
    def face(role,*pts):
        mesh.face(role,*(pts if side==1 else pts[::-1]))
    def cap(role,row,back=False):
        for i in range(len(row)//2-1):
            pts=[row[i],row[i+1],row[-2-i],row[-1-i]]
            face(role,*(pts[::-1] if back else pts))

    # Buried foot, gasket, outward extrusion, machined bevel and return.
    e=ra/length
    if kind=='utility':
        # Heavier sacrificial bumper with one continuous machined face.
        chain=[(.14*e,1-.14*e,.8,-.75,'joint'),(.07*e,1-.07*e,.90,.19,'joint'),
               (0,1,1,.29,body),(.07*e,1-.07*e,.90,.71,body),
               (.31*e,1-.31*e,.63,1.,'trim'),(.35*e,1-.35*e,.59,1.,'joint'),
               (.42*e,1-.42*e,.51,.89,body)]
    else:
        # Corvid ceramic plates have broad flat fields and shallow bevels.
        chain=[(.10*e,1-.10*e,.88,-.69,'dark'),(0,1,1,.23,'dark'),
               (.025*e,1-.025*e,.965,.48,body),
               (.21*e,1-.21*e,.76,1.,body),(.24*e,1-.24*e,.73,1.,'joint'),
               (.27*e,1-.27*e,.69,.945,body)]
    last=None
    for start,end,width,d,role in chain:
        row=ring(start,end,width,d)
        if last is None:
            cap('joint',row,True)
        else:
            for i in range(len(row)):
                face(previous,last[i-1],last[i],row[i],row[i-1])
        previous,last=role,row
    cap(body,last)


def dress(key,streams,mount):
    from refit import islands,bounds
    source=key.replace('closed','cab')
    groups=list(islands(streams))
    hull=max(groups,key=lambda g:max(p[2] for p in g)-min(p[2] for p in g))
    def keep(g):
        if g is hull:
            return True
        a,b,lo,hi,z,w=bounds(g,mount)
        span=max(abs(z),abs(w))
        if source in ('wispcab','needlecab','turnstilecab'):
            return a>3.5 or lo>.75
        if source=='visor':
            return a>4.8 or (span<.5 and len(g)!=21) or len(g)==203
        if source in ('harrowcab','citadelcab'):
            return False
        if source=='lockgatecab':
            # Keep the nose lights and intake. The old bent bumper and
            # its four exposed mounting feet leave together.
            return (a>3.4 and hi>-.4 and len(g) not in (35,42)) or hi<-.7
        if source=='nightfreightcab':
            return lo>.58 or span<.73 or len(g)==32
        if source=='gunshipcab':
            return a>4.06 or lo>.16 or len(g)==402
        if source=='assaultcab':
            return a>3.7 or lo>.21 or len(g)==402
        raise KeyError(key)
    discard=set().union(*(g for g in groups if not keep(g)))
    retained=[]
    coords=[]
    faces=[]
    for role,v,n,u,tris in streams:
        select=[tri for tri in tris if v[tri[0]] not in discard]
        if not select:
            continue
        # The utility bodies also have a painted grille cut into the base
        # topology. Recover its paint before fitting the sealed equipment bay.
        restore=set()
        if source in ('visor','lockgatecab') and role in ('trim','joint','paint','rubber'):
            for g in islands([(role,v,n,u,select)]):
                a,b,lo,hi,*_=bounds(g,mount)
                if (source=='visor' and 2.50<a<b<3.81 and -.34<lo<hi<0 or
                    source=='lockgatecab' and .92<a<b<1.71 and -.18<lo<hi<.11):
                    restore.update(g)
        if restore:
            retained.append(('shell',v,n,u,[t for t in select if v[t[0]] in restore]))
        rest=[t for t in select if v[t[0]] not in restore]
        if rest:
            retained.append((role,v,n,u,rest))
        offset=len(coords)
        coords.extend(v)
        faces.extend(tuple(i+offset for i in tri) for tri in select if v[tri[0]] in hull)
    tree=BVHTree.FromPolygons(coords,faces,all_triangles=True)
    for spec in LAYOUT[source]:
        if spec[-1] in ('optic','stealth'):
            skin=port(key,retained,hull,mount,spec)
            if spec[-1]=='stealth':
                skin.extend(camera_pair(tree,mount,spec))
            return skin
        mesh=Skin()
        for side in (-1,1):
            fairing(mesh,tree,side,mount,spec)
        housing=mesh.batches()
        # The only shell faces at full depth are the outboard panel.
        # Cut the opening into the face, leaving the enclosed back intact.
        exterior=[(r,v,n,u,f) for r,v,n,u,f in housing if r=='shell']
        back=[batch for batch in housing if batch[0]!='shell']
        field={p for _,v,*_ in exterior for p in v}
        retained.extend(back+port(key,exterior,field,mount,spec))
    return retained
