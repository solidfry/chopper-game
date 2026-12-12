"""Manufacture removable M2 assemblies in the same space as the continuous shell."""
import math
from mathutils import Vector
from .materials import C
from .geo import Builder, chamfer_ring, rot_y
from . import mechanical, arcus, switchyard

BODY='thirdrail_mk3'
LIGHTS=dict(lights={'right':'neon_green','left':'warning'})


def hull(arc):
    b=Builder()
    if arc:
        arcus._lance(b,dict(front=4.2),LIGHTS,[])
    else:
        switchyard._shell(b,BODY)
        switchyard._belly_armour(b,BODY)
        # Cab cheek castings belong with the face rather than with the shoulder.
        for side in (-1,1):
            jaw=[chamfer_ring(4.95-d,.23*w,h,.18,y=-.30+r,x=side*.23,top_scale=.76)
                 for d,w,h,r in ((.10,.63,.21,-.05),(.29,.99,.40,-.05),(.80,1,.39,0))]
            b.raw_loft(jaw,C("hull_dark"),cap_front=C("gunmetal"))
    return b


def tail(arc):
    b=Builder()
    if arc:
        arcus.tail(b,LIGHTS)
    else:
        switchyard._tail_duct(b,BODY)
        # A shared landing shoe links the high duct to either aft strut.
        b.raw_loft([chamfer_ring(z,w,h,.28,y=y) for z,w,h,y in
                    ((-4.82,.16,.102,.265),(-5.10,.24,.32,.229),
                     (-5.28,.23,.347,.21),(-5.39,.165,.207,.21))],C("hull_dark"))
    return b


def wings(arc):
    b=Builder()
    if arc:
        arcus.wing(b)
    else:
        switchyard._shoulder_armour(b,BODY)
        # Shorter aft shoulder fence leaves the nozzle clear.
        for v in b.bm.verts:
            v.co.y=.87*v.co.y-.075
            v.co.x+=.054
        # A recessed louvre bank and circular service fan follow the sloped skin.
        b.snapshot_surface()
        def panel(z,level,w,h,depth,role,slant=0):
            b.lay((3,level,z),(-1,0,0),(.03,h,w),C(role),forward=(0,slant,1),lift=depth,embed=.018)
        for z,w in ((-.24,.71),(-1.295,.645)):
            panel(z,.133,w,.3,.0,'gunmetal')
            panel(z,.133,w-.045,.253,.014,'carbon')
        for i in range(6):
            panel(-.475+i*.094,.129,.048,.225,.036,'bare',-.33)
        centre,normal=b.hit((3,.133,-1.295),(-1,0,0))
        for i in range(7):
            a=i*math.tau/7
            v=Vector((0,math.sin(a),math.cos(a)))
            start=centre+normal*.037
            b.cylinder(start,start+v*.114,.02,C('bare'),segments=5,end_radius=.011)
        b.cylinder(centre,centre+normal*.065,.043,C('steel'),segments=10)
        for z in (.304,-.765,-1.82):
            panel(z,.129,.018,.506,.0,'rubber')
    return b


def turbine(arc):
    b=Builder()
    if arc:
        # Lance's nacelle is a faired pod with an independent return at its root.
        profile=[(.33,.67,.45,.71,.40),(.235,.65,.53,.70,.45),
                 (-.45,.65,.57,.696,.482),(-1.44,.64,.54,.66,.461),
                 (-1.91,.65,.46,.621,.393),(-2.21,.67,.337,.602,.321)]
        b.loft([chamfer_ring(z,w,h,.87,x=x,y=y,top_scale=.94)
                for z,x,w,y,h in profile],C("hull"))
        b.lathe((.67,.71,.305),(0,0,1),[(0,.2),(.08,.218),(.12,.212),(.135,.185),
                 (.11,.165),(.07,.158)],C("hull_dark"),segments=24,cap_end=C("rubber"))
        b.lathe((.67,.71,.375),(0,0,1),[(0,.075),(.04,.055),(.085,0)],C("steel"),segments=16)
        b.snapshot_surface()
        for i in range(5):
            b.lay((2,.656,-.82-.086*i),(-1,0,0),(.022,.124,.042),C("carbon"),
                  forward=(0,.28,1),embed=.012)
        # Thin cowling joints follow the cast section.
        for z,x,w,y,h in profile[2:4]:
            b.loft([chamfer_ring(z+dz,w+.006,h+.006,.87,x=x,y=y,top_scale=.94)
                    for dz in (-.008,.008)],C("rubber"))
    else:
        switchyard._intake(b,BODY,1,reach=1.29,y=.29,length=3.37,z=-.665)
        b.raw_loft([chamfer_ring(z,w,h,.27,x=x,y=y,top_scale=.84)
             for z,x,w,y,h in ((.45,.83,.93,.54,.33),(.21,.82,.99,.54,.4),
                                (-1.18,.8,.94,.51,.43),(-1.83,.732,.72,.54,.41),
                                (-2.21,.67,.39,.602,.35))], C("hull_dark"))
        for i in range(5):
            b.lay((2,.55,-1.04-i*.124),(-1,0,0),(.025,.188,.066),C("carbon"),
                  embed=.01,everything=True)
    from .detail import nacelle
    nacelle(b,arc)
    return saddle(b,arc)


def saddle(b,arc):
    # Common faired inboard saddle and outlet.
    b.loft([chamfer_ring(z,w,h,.45,x=x,y=y)
            for z,x,w,h,y in ((.29,.42,.22,.19,.58),(.16,.43,.49,.35,.584),
                               (-1.52,.41,.55,.32,.542),(-2.08,.479,.47,.24,.491))],
           C("hull" if arc else "hull_dark"))
    b.cylinder((.67,.602,-2.124),(.67,.602,-2.259),.167,C("gunmetal"),segments=20)
    return b


def outlet(arc):
    b=Builder()
    if arc:
        b.lathe((.67,.602,-2.223),(.12,.04,-1),[(0,.136),(.11,.15),(.227,.14),
            (.28,.115),(.28,.085),(.14,.075)],C("gunmetal"),segments=20,cap_end=C("exhaust"))
        b.lathe((.67,.602,-2.245),(.12,.04,-1),[(0,.158),(.043,.158)],C("hull"),segments=20)
    else:
        b.raw_loft([chamfer_ring(z,w,h,.25,x=x,y=y)
            for z,x,w,h,y in ((-2.21,.67,.344,.309,.6),(-2.33,.685,.477,.348,.601),
                               (-2.65,.754,.458,.289,.582))],C('hull'),cap_back=C('carbon'))
        for y in (.51,.579,.648):
            b.box((.754,y,-2.661),(.371,.029,.101),C('gunmetal'))
        b.box((.743,.747,-2.524),(.348,.052,.171),C('hazard'))
    return b


def rotor(arc):
    b=Builder()
    if arc:
        arcus._mast(b,1.08,2.4)
        b.lathe((0,1.75,0),(0,1,0),[(0,.12),(.12,.24),(.38,.24),(.50,.12)],C('hull'),segments=20)
        decks=[(1.60,0,4,4.25,.262,14),(2.4,0,4,4.25,.262,53)]
    else:
        switchyard._rotor_mast(b,BODY)
        b.cylinder((0,1.55,-.21),(0,1.823,-.21),.142,C('steel'),segments=16)
        decks=[(1.78,-.21,4,4.5,.322,31)]
    return add_heads(b,arc,decks)


def add_heads(b,arc,decks):
    for y,z,count,radius,chord,angle in decks:
        head=mechanical.rotor('',[],count,radius,chord,'neon_cyan' if arc else 'hazard')
        remap={v:b.bm.verts.new(rot_y(angle)@v.co + Vector((0,y,z))) for v in head.bm.verts}
        for f in head.bm.faces:b._face([remap[v] for v in f.verts],f[head.swatch])
        head.bm.free()
    return b


def gear(arc):
    b=Builder()
    ground=-1.495 if arc else -1.66
    for side in (-1,1):
        top=(side*(.28 if arc else .502),-.415,1.90 if arc else 2.35)
        axle=(side*(.40 if arc else 1.075),ground+.27,1.75 if arc else 2.11)
        mechanical._strut(b,top,axle,.05 if arc else .1)
        mechanical._wheel(b,axle,.27,.16 if arc else .23)
        if arc:
            b.box((side*.39,-.86,1.821),(.039,.516,.321),C('hull_dark'))
        else:
            b.cylinder(top,Vector(top).lerp(Vector(axle),.72),.17,C('hull_dark'),segments=8,end_radius=.115)
            b.cylinder((top[0]-.17,top[1],top[2]),(top[0]+.17,top[1],top[2]),.135,C('gunmetal'),segments=10)
            b.cylinder((side*.41,-.49,2.39),(side*1.007,-1.2,2.01),.049,C('carbon'),segments=8)
    if arc:
        mechanical._strut(b,(0,.135,-5.16),(0,ground+.16,-5.31),.05)
        mechanical._wheel(b,(0,ground+.16,-5.31),.16,.11)
    else:
        # The aft leg carries its own swept fairing. It fits either tail.
        arcus._surface(b,(0,.124,-4.82),(0,-1.14,-5.7),.80,.62,.11,C('hull'),rows=4,tip_swatch=C('hull_dark'))
        b.cylinder((-.12,-1.124,-5.97),(.12,-1.124,-5.97),.067,C('gunmetal'),segments=10)
        for sign in (-1,1):
            b.cylinder((sign*.108,-1.124,-5.97),(sign*.108,-1.45,-6.02),.035,C('gunmetal'),segments=8)
        mechanical._wheel(b,(0,-1.45,-6.02),.21,.151)
    return b

