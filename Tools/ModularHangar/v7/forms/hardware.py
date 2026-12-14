"""Independent class-specific fittings, each in skin coordinates (right/up/forward)."""
from mathutils import Vector
from . import airframes, arcus, switchyard, modules, mechanical, variants, landing
from .materials import C
from .geo import Builder, chamfer_ring

def hull(cfg,arc):
    b=Builder()
    if arc:
        getattr(airframes,cfg['arc'])(b)
    else:
        body=cfg['yard']+'_mk3'
        switchyard._shell(b,body)
        if cfg['yard']!='nightfreight':
            switchyard._belly_armour(b,body)
        else:
            # Open freight bridge with exposed box stringers at each lower edge.
            for side in (-1,1):
                b.raw_loft([chamfer_ring(z,.158,.196,.32,x=side*x,y=y)
                        for z,x,y in ((1.24,.649,-.084),(.35,.65,.122),(-1.9,.667,.04),(-2.84,.735,-.022))],
                        C('hull_dark'),swatches=[None,C('gunmetal'),None])
                for z in (.24,-.61,-1.46,-2.31):
                    b.box((side*.7,.18,z),(.157,.37,.114),C('gunmetal'))
            b.box((0,.104,-.92),(1.27,.238,1.54),C('hull_dark'))
            for z in (-.43,-.72,-1.01,-1.30):
                b.box((0,-.017,z),(1.01,.04,.103),C('steel'))
    b.snapshot_surface()
    return b

def tail(cfg,arc):
    b=Builder()
    if arc:
        getattr(airframes,cfg['arc']+'_tail')(b,dict(lights=dict(right='neon_green',left='warning')))
    else:
        switchyard._tail_duct(b,cfg['yard']+'_mk3')
    return b

def rotor(cfg,arc):
    b=Builder()
    deck,low,r=cfg['deck']
    small=cfg['arc']=='wisp'
    if arc:
        high=low+(.62 if small else .91)
        arcus._mast(b,deck,high,radius=.105 if small else .156)
        if cfg['arc']=='halo':
            b.lathe((0,1.35,0),(0,1,0),[(0,.318),(.22,.36),(.4,.29),(.52,.172)],
                    C('hull_dark'),segments=18)
            b.cylinder((0,1.624,0),(0,1.705,0),.343,C('steel'),segments=18)
        b.lathe((0,low+.23,0),(0,1,0),[(0,.136),(.118,.191),(.24,.2),(high-low-.24,.122)],C('hull'),segments=18)
        n=3 if small else 4
        return modules.add_heads(b,arc,[(low,0,n,r,.067*r,11),(high,0,n,r,.067*r,11+165/n)])
    # The same bearing footprint supports a single broad industrial rotor.
    y=low+.16
    b.lathe((0,deck-.226,0),(0,1,0),[(0,.297),(.237,.315,C('hull_dark')),
        (.29,.272),(.319,.25,C('steel')),(.42,.212),(.476,.22,C('hazard')),
        (.514,.184,C('steel')),(y-deck+.272,.136)],C('gunmetal'),segments=12)
    for side in (-1,1):
        b.cylinder((side*.236,deck-.12,0),(side*.148,y-.052,0),.047,C('hull_dark'),segments=8)
    return modules.add_heads(b,arc,[(y,0,3 if small else 6 if cfg['arc']=='halo' else 5,r*1.045,.077*r,26)])

def drive(cfg,arc,outlet=False):
    b=Builder()
    x,y,z,k=cfg['drive']
    def pos(d):return (x,y,z+d*k)
    def ring(d,w,h):return chamfer_ring(z+d*k,w*k,h*k,.92 if arc else .29,x=x,y=y,top_scale=.94)
    if outlet:
        if arc:
            b.lathe(pos(.026),(0,0,-1),[(v*k,r*k) for v,r in
                [(0,.162),(.107,.183),(.178,.159),(.284,.143),(.284,.107),(.151,.094)]],
                C('gunmetal'),segments=18,cap_end=C('exhaust'))
            b.cylinder(pos(-.012),pos(-.092),.187*k,C('hull'),segments=20)
        else:
            b.raw_loft([ring(.027,.345,.302),ring(-.119,.52,.35),ring(-.36,.493,.295)],
                       C('hull_dark'),cap_back=C('carbon'))
            for h in (-.077,0,.077):
                b.box((x,y+h*k,z-.374*k),(.416*k,.033*k,.07*k),C('steel'))
            b.box((x,y+.166*k,z-.173*k),(.269*k,.031*k,.093*k),C('hazard'))
        return b
    front=cfg['planes'][0]-.228
    length=(front-z)/k
    # Saddle is sunk into the side of both roof sections. The outlet face stays outboard.
    inner=.396 if cfg['arc']=='wisp' else .536
    b.raw_loft([chamfer_ring(d,x-inner+.138,.248*k,.31,x=(inner+x)/2,y=y-.044*k)
            for d in [front-.108,front-.35,z+.51*k]],C('hull_dark'))
    widths=[(length,.556,.408),(length-.123,.626,.54),(.62,.688,.561),(.24,.542,.456),(0,.342,.33)]
    if arc:
        b.loft([ring(*v) for v in widths],C('hull'))
        b.lathe(pos(length-.04),(0,0,1),[(a*k,r*k) for a,r in
                 [(0,.202),(.08,.223),(.143,.195),(.15,.155),(.083,.152)]],C('hull_dark'),segments=22,cap_end=C('carbon'))
        b.lathe(pos(length+.037),(0,0,1),[(0,.078*k),(.091*k,.03*k)],C('steel'),segments=12)
        for d,w,h in widths[1:3]:
            b.raw_loft([ring(d+off,w+.012,h+.012) for off in (-.013,.013)],C('hull_dark'))
    else:
        b.raw_loft([ring(*v) for v in widths],C('hull'),swatches=[C('gunmetal'),None,C('hull_dark'),C('gunmetal')])
        b.raw_loft([ring(length-.023,.491,.343),ring(length+.036,.509,.331)],C('carbon'))
        for i in range(-2,3):
            b.box((x+i*.079*k,y,front+.048*k),(.032*k,.273*k,.058*k),C('steel'))
        b.box((x,y+.258*k,front-.346*k),(.428*k,.051*k,.169*k),C('hazard'))
    b.snapshot_surface()
    for i in range(5):
        b.lay((3,y,z+(.59+.119*i)*k),(-1,0,0),(.022,.186*k,.058*k),C('carbon'),forward=(0,.35,1),embed=.009)
    # Recessed upper vents and service strip break up the longer castings.
    if cfg['arc']!='wisp':
        center=z+(front-z)*.531
        for i in range(4):
            b.lay((x,3,center-i*.092),(0,-1,0),(.023,k*.329,.047),C('gunmetal'),embed=.011)
        b.lay((x,3,center+.115),(0,-1,0),(.022,k*.319,.034),C('paint'),embed=.012)
        if not arc:
            for delta in (.158,.289):
                b.lay((4,y,front-delta*k-.253),(-1,0,0),(.019,k*.325,.057),
                    C('hull_dark'),forward=(0,.25,1),embed=.012)
    b.cylinder(pos(.09),pos(-.045),.164*k,C('gunmetal'),segments=16)
    return b

def wings(cfg,arc):
    b=Builder()
    key=cfg['arc']
    root,y,le,chord,span={'wisp':(.44,-.091,.22,.69,1.49),
        'aegis':(.788,.089,.51,1.58,3.04),'halo':(.618,.019,1.204,3.25,2.42)}[key]
    if arc:
        # Delta fairing starts on the lower flank. Its inboard spar seats in both cargo keels.
        if key=='halo':
            for z in (.53,-.39,-1.55):
                b.cylinder((.553,.286,z),(.981,-.502,z),.096,C('gunmetal'),segments=8)
            y=-.479
        tip_y=y+(.12 if key=='wisp' else -.192)
        tip_z=le-chord*(.722 if key=='halo' else .579)
        tip_chord=chord*.34
        arcus._surface(b,(root,y,le),(span,tip_y,tip_z),chord,tip_chord,.149,C('hull'),
                       rows=8,bands=[None]*6+[C('neon_cyan'),C('hull_dark')])
        tip=(span-.017,tip_y,tip_z)
        arcus._surface(b,tip,(span+.139,tip_y+(.18 if key=='wisp' else -.286),tip_z-.23),
                       tip_chord,.159,.152,C('hull_dark'),bands=[None,None,C('paint'),None])
    else:
        if key=='halo': y=.278
        reach={'wisp':1.168,'aegis':2.048,'halo':2.146}[key]
        t=.342 if key=='wisp' else .563 if key=='aegis' else .653
        width=chord*(.917 if key=="halo" else 1.19)
        sections=[(le,reach-.243,.6),(le-.196,reach,1),(le-.72*width,reach,1),
                  (le-width,reach-.271,.65)]
        b.raw_loft([chamfer_ring(z,w-root,t*h,.29,x=(root+w)/2,y=y,top_scale=.81)
                      for z,w,h in sections],C('hull'),swatches=[C('hull_dark'),None,C('hull_dark')])
        b.snapshot_surface()
        for i in range(6):
            b.lay((4,y,le-width*(.3+i*.068)),(-1,0,0),(.048,t*.67,.042*width),
                  C('gunmetal'),forward=(0,.24,1),embed=.022)
        b.lay((4,y,le-width*.219),(-1,0,0),(.039,t*.72,.062),C('hazard'),embed=.021)
        if key!='wisp':
            b.box((reach-.27,y-.49*t,le-.49*width),(.33,.151,.75*width),C('hull_dark'))
    return b

def gear(cfg,arc):
    if cfg['arc']!='wisp':
        return landing.build(cfg,arc)
    front,rear,floor,width=cfg['legs']
    if arc:
        b=variants.runners()
        for v in b.bm.verts:
            v.co.x*=.88
            v.co.y*=.855
            v.co.z*=.861
        return b
    b=Builder()
    for fwd,z in ((True,front),(False,rear)):
        for side in ([-1,1] if fwd else [0]):
            top=(side*.351,-.189,z)
            foot=(side*width,floor+.183,z-.16)
            mechanical._strut(b,top,foot,.061)
            mechanical._wheel(b,foot,.183,.183*.71)
            b.cylinder(top,Vector(top).lerp(Vector(foot),.81),.183*.489,C('hull_dark'),segments=8,end_radius=.183*.34)
            b.cylinder((top[0],top[1],z+.276),Vector(foot).lerp(Vector(top),.18),.183*.19,C('steel'),segments=8)
    return b

BUILDERS=dict(tail=tail,rotor=rotor,gear=gear,boost=drive,wings=wings,vent=lambda c,a:drive(c,a,True))

