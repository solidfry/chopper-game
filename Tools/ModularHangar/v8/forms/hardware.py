"""Corvid field hardware and Vanta Blackline flight decks. One positive side for paired slots."""
from mathutils import Vector
import math
from . import mechanical,blackline,arcus
from .bodies import hull,NAMES,stations
from .materials import C
from .geo import Builder,chamfer_ring,rot_y

def head(b,x,y,z,r,n,angle):
    blade=mechanical.rotor('',[],n,r-.22,min(.34,.081*r),'paint')
    radii=[(math.hypot(v.co.x,v.co.z),v.co.y) for v in blade.bm.verts]
    b.discs.append(dict(x=x,z=z,radius=max(r for r,h in radii),low=y+min(h for r,h in radii if r>.54)))
    remap={v:b.bm.verts.new(rot_y(angle)@v.co+Vector((x,y,z))) for v in blade.bm.verts}
    for f in blade.bm.faces:b._face([remap[v] for v in f.verts],f[blade.swatch])
    blade.bm.free()

def rotor(cfg,vanta):
    b=Builder()
    i=cfg['index']
    b.discs=[]
    deck,low,r=cfg['deck']
    multi=vanta and i>0
    top=low+.07
    if multi or i==3:
        # A tapered load-bearing saddle encloses the pedestal without extending
        # into the removable engine bays. A single mount carries the whole deck.
        mid=low-.092
        b.raw_loft([chamfer_ring(z,w,mid-deck+.267,.63,y=(mid+deck-.12)*.5,top_scale=.84)
             for z,w in ((.338,.318),(.153,.583),(-.31,.634),(-.65,.363))],C('hull'),
             swatches=[C('hull_dark'),None,C('gunmetal')])
        if i==3:
            b.raw_loft([chamfer_ring(z,w,.313,.63,y=mid) for z,w in
                   [(2.78,.261),(2.18,.518),(.064,.655),(-2.22,.486),(-2.78,.271)]],C('hull'))
            if not vanta:
                for sign in [-1,1]:
                    z=sign*2.557
                    b.lathe((0,mid-.115,z),(0,1,0),[(0,.253),(.146,.331),(.202,.297,C('paint')),
                            (.227,.213,C('steel')),(.393,.156,C('gunmetal'))],C('hull_dark'),segments=10)
                    head(b,0,mid+.268,z,2.439,3,21*sign)
                return b
        for x,z,scale in blackline.ROTOR_MOUNTS[NAMES[i]]:
            base=z if i==3 else 0
            arcus._surface(b,(0,mid,base+.627),(x,mid,z+.441),1.529,.919,.238,C('hull'),
                           rows=12,bands=[None]*3+[C('hull_dark')]+[None]*7+[C('hull_dark')])
            b.lathe((x,mid-.133,z),(0,1,0),[(0,.14),(.084,.268),(.166,.261,C('hull')),
                    (.201,.242,C('steel')),(.316,.184,C('gunmetal'))],C('hull_dark'),segments=16)
            head(b,x,mid+.174,z,r*scale*.86,4,19 if x>0 else 55)
        return b
    b.lathe((0,deck-.19,0),(0,1,0),[(0,.263),(.206,.273),(.254,.245,C('steel')),
        (.317,.184,C('hull')),(.37,.168,C('paint')),(.391,.155,C('steel')),(top-deck+.192,.137,C('gunmetal'))],
        C('hull_dark'),segments=14 if vanta else 8)
    for side in [-1,1]:
        b.cylinder((side*.212,deck-.086,0),(side*.127,top+.045,0),.033,C('steel'),segments=8)
    head(b,0,top,0,r,5 if vanta else [2,4,4][i],29)
    return b

def tail(cfg,vanta):
    b=Builder()
    i=cfg['index']
    end=stations(i,vanta)[-1][0]
    z=end+[1.04,1.27,1.32,1.12][i]
    if vanta:
        # Canted paired fins on the freighter. Others use a swept dorsal blade.
        for sign in ([-1,1] if i==3 else [0]):
            arcus._surface(b,(0,.184,z+.957),(sign*.931,[1.08,1.23,1.34,1.18][i],end+.62),
                           2.05,.564,.17,C('hull'),rows=13,bands=[None]*8+[C('gunmetal'),None,None,None,C('hull_dark')])
        if i!=3:
            # Stripe in projection, seated on both sides of the swept fin.
            b.snapshot_surface()
            for side in [-1,1]:
                for k in range(3):
                    b.lay((side*3,.731,end+.351+k*.139),(-side,0,0),(.038,.411,.066),
                          C('paint'),forward=(0,.41,1),embed=.023)
    else:
        arcus._surface(b,(0,.213,z+.078),(0,[1.14,1.34,1.51,1.52][i],end+.63),
                       .813,.538,.213,C('hull'),rows=6,bands=[None]*4+[C('paint'),C('hull_dark')])
        b.cylinder((-.193,.614,end+.545),(.271,.614,end+.545),.114,C('steel'))
        for j in range(4):
            from .geo import rot_x
            rotation=rot_x(21+j*90)
            p=Vector((.238,.614,end+.545))
            b.box(p+rotation@Vector((0,.327,0)),(.049,.65,.129),C('hull_dark'),rotation=rotation)
            b.box(p+rotation@Vector((0,.625,0)),(.055,.072,.135),C('hazard'),rotation=rotation)
        for sign in (-1,1):
            arcus._surface(b,(0,.24,z+.45),(sign*.819,.306,z+.369),.41,.32,.175,C('hull'),tip_swatch=C('paint'))
    return b

def wings(cfg,vanta):
    b=Builder()
    i=cfg['index']
    root,y,le,chord,span=[(.47,-.093,.214,.618,1.48),(.415,-.104,.18,1.151,2.42),
                         (.688,.047,.472,1.39,2.69),(.537,.185,1.078,2.33,2.35)][i]
    if vanta:
        arcus._surface(b,(root,y,le),(span,y-.132,le-.84*chord),chord,.316*chord,.174,C('hull'),
                       rows=7,bands=[None,None,C('hull_dark'),None,None,C('paint'),None])
        arcus._surface(b,(span-.05,y-.132,le-.83*chord),(span+.196,y+.189,le-1.09*chord),
                       .31*chord,.11*chord,.18,C('hull_dark'),tip_swatch=C('paint'))
    else:
        span*=.886
        arcus._surface(b,(root,y,le),(span,y,le-.161),chord,chord*.648,.204,C('hull'),
                       rows=6,bands=[C('gunmetal'),None,None,None,C('hull_dark'),C('paint')])
        b.raw_loft([chamfer_ring(le-d*chord,w,.21*w/.175,.24,x=span-.068,y=y-.04)
                    for d,w in ((.221,.119),(.326,.186),(.795,.183),(.914,.104))],C('hull_dark'),
                   swatches=[C('steel'),None,C('gunmetal')])
        for k in range(3):
            b.box((span+.023,y-.04,le-(.424+.112*k)*chord),(.026,.122,.039),C('steel'))
    return b

def drive(cfg,vanta,outlet=False):
    b=Builder()
    x,y,z,k=cfg['drive']
    i=cfg['index']
    def point(d):return (x,y,z+d*k)
    def ring(d,w,h):return chamfer_ring(z+d*k,w*k,h*k,.51 if vanta else .22,x=x,y=y,top_scale=.833)
    if outlet:
        if vanta:
            b.raw_loft([ring(.031,.316,.30),ring(-.108,.435,.278),ring(-.339,.477,.158)],
                       C('hull_dark'),cap_back=C('carbon'),swatches=[C('metal'),None])
            for h in [-.046,.046]:
                b.box((x,y+h*k,z-.34*k),(.356*k,.019*k,.018*k),C('hot'))
        else:
            for side in ([-1,1] if i>=2 else [0]):
                scale=.64 if side else 1
                b.lathe((x+side*.106*k,y,z+.017*k),(0,0,-1),
                 [(d*k,r*k*scale) for d,r in [(0,.174),(.087,.196),(.134,.183),(.299,.144),(.3,.11),(.142,.095)]],
                 C('metal'),segments=10,cap_end=C('black'))
                b.cylinder((x+side*.106*k,y,z-.142*k),(x+side*.106*k,y,z-.177*k),.172*k*scale,C('hull_dark'))
        return b
    length=(cfg['planes'][0]-.217-z)/k
    inner=[.372,.376,.536,.536][i]
    b.raw_loft([chamfer_ring(d,x-inner+.099,.181*k,.24,x=(inner+x)/2,y=y-.04*k)
              for d in (z+(length-.148)*k,z+.549*k)],C('gunmetal'))
    widths=[(length,.451,.352),(length-.18,.572,.471),(.632,.591,.442),(.16,.461,.364),(0,.327,.32)]
    b.raw_loft([ring(*a) for a in widths],C('hull'),swatches=[C('hull_dark'),None,C('hull_dark'),C('steel')])
    b.cylinder(point(.112),point(-.045),.154*k,C('gunmetal'))
    if vanta:
        b.raw_loft([ring(length-.05,.417,.313),ring(length+.115,.47,.162)],C('hull_dark'),cap_back=C('carbon'))
        b.box((x,y-.067*k,z+(length+.106)*k),(.367*k,.023*k,.041*k),C('paint'))
    else:
        b.lathe(point(length-.048),(0,0,1),[(v*k,r*k) for v,r in
            [(0,.178),(.087,.219),(.122,.21),(.146,.155),(.062,.15)]],C('gunmetal'),segments=12,cap_end=C('carbon'))
        for h in [-.081,0,.081]:
            b.box((x,y+h*k,z+(length+.084)*k),(.272*k,.026*k,.038*k),C('steel'))
    b.snapshot_surface()
    for n in range(5):
        b.lay((4,y,z+(.637+.108*n)*k),(-1,0,0),(.032,.213*k,.049*k),C('carbon'),forward=(0,.47,1),embed=.019)
    for d in (.326,.39):
        b.lay((x,3,z+(length-d)*k),(0,-1,0),(.025,.383*k,.04*k),C('paint'),embed=.014)
    return b

def gear(cfg,vanta):
    b=Builder()
    i=cfg['index']
    front,rear,floor,width=cfg['legs']
    skids=not vanta and i<2
    if vanta: width*=.882
    if skids:
        for s in [-1,1]:
            b.tube([(s*width,floor+h,z) for z,h in [(front+.751,.294),(front+.486,.079),
                     (front+.302,.068),(rear-.464,.068),(rear-.747,.167)]],.064,C('hull_dark'),segments=10)
            for z in (front+.26,rear-.389):
                b.cylinder((s*width,floor+.069,z),(s*width,floor+.069,z+.135),.071,C('paint'),segments=10)
    for fore,z in [(True,front),(False,rear)]:
        center=fore and vanta and i!=3
        for sign in ([0] if center else [-1,1]):
            r=[.185,.218,.261,.295][i]*(.87 if center else 1)
            top=Vector((sign*[.31,.265,.468,.413][i],.151 if i==3 and not fore else [-.231,-.236,-.386,-.437][i],z))
            foot=Vector((sign*width,floor+(.068 if skids else r),z-.126))
            mechanical._strut(b,top,foot,.065+.009*i)
            side=top+Vector((0,0,.25 if fore else .221))
            b.cylinder(side,foot.lerp(top,.174),.043+.006*i,C('hull_dark'),segments=8)
            if skids:
                b.cylinder(foot,foot+Vector((0,0,.132)),.086,C('steel'),segments=10)
            else:
                mechanical._wheel(b,foot,r,r*.69)
                b.cylinder(top,top.lerp(foot,.569),r*.498,C('hull'),segments=10,end_radius=r*.356)
                if vanta:
                    b.raw_loft([chamfer_ring(foot.z+r*d,r*.854,r*h,.63,x=foot.x,y=foot.y+r*u)
                        for d,h,u in [(1.1,.16,.46),(.463,.39,.907),(-.417,.351,.918),(-1,.168,.553)]],C('hull_dark'))
    return b

BUILDERS=dict(rotor=rotor,tail=tail,wings=wings,gear=gear,boost=drive,vent=lambda c,v:drive(c,v,True))
