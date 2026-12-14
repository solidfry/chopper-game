"""Heavy-class landing sets. Positions in Unity space, with +Z towards the nose.
The upper part of each shoe extends into the shallower of the two host skins.
All four assemblies are single interchangeable parts with no runtime leg scaling.
"""
from mathutils import Vector
from .geo import Builder, chamfer_ring
from .materials import C
from . import mechanical, arcus


def shoe(b, rows, arc, material='hull'):
    """Loft down the leg. Each station gives x, y, z, beam and chord."""
    sections = [[(u, h, v) for u,v,h in chamfer_ring(y, w, d, .89 if arc else .29, x=x, y=z)]
                for x,y,z,w,d in rows]
    if arc:
        b.loft(sections, C(material), cap_back=C('hull_dark'))
    else:
        b.raw_loft(sections, C(material), cap_back=C('gunmetal'))


def axle(b, center, half, radius, role):
    x,y,z = center
    b.cylinder((x-half,y,z),(x+half,y,z),radius,C(role),segments=12)


def tyre(b, center, radius, width, arc):
    # Use a multiple of four tyre segments after each maker's curve-detail multiplier.
    mechanical._wheel(b, center, radius, width, segments=24 if arc else 21)
    x,y,z = center
    for side in (-1,1):
        b.lathe((x+side*width*.5,y,z),(side,0,0),
                [(0,radius*.45),(.018,radius*.45),(.025,radius*.38),(.025,radius*.29),
                 (.011,radius*.27)],C('gunmetal'),segments=16,cap_end=C('carbon'))
        b.cylinder((x+side*width*.5,y,z),(x+side*(width*.5+.036),y,z),
                   radius*.19,C('steel'),segments=10,cap_end=C('paint' if arc else 'bare'))


def fork(b, center, radius, width, arc):
    """A short two-sided yoke clears the tread on a single wheel."""
    x,y,z = center
    gap = width*.5+.047
    crown = Vector((x,y+radius+.082,z+.065))
    axle(b, crown, gap+.023, .065, 'gunmetal')
    for side in (-1,1):
        a = crown+Vector((side*gap,0,0))
        end = Vector((x+side*gap,y,z))
        b.cylinder(a,end,.049,C('hull_dark' if arc else 'gunmetal'),segments=8,end_radius=.036)
        b.cylinder(a,a.lerp(end,.38),.053,C('steel'),segments=8)
    axle(b,center,gap+.012,.052,'gunmetal')
    tyre(b,center,radius,width,arc)
    return crown


def nose(b, cargo, floor):
    z = 3.047 if cargo else 2.586
    r = .278 if cargo else .227
    crown = fork(b,(0,floor+r,z-.126),r,.177 if cargo else .152,True)
    # Centre-line wheel bay with a tapered rear lip, shared by the two cabs.
    shoe(b,[(0,-.49 if cargo else -.62,z,.337,.64),
            (0,crown.y+.23,z,.364,.603),
            (0,crown.y+.115,z-.032,.228,.34)],True,'hull_dark')
    b.cylinder(crown,crown+Vector((0,.207,.044)),.081,C('steel'))
    b.cylinder(crown+Vector((0,.088,.019)),crown+Vector((0,.159,.032)),.106,C('gunmetal'))
    for side in (-1,1):
        b.tube([(side*.147,crown.y+.194,z+.17),(side*.118,crown.y+.128,z-.13)],
               .025,C('hull'),segments=8)


def arcus_main(b, side, cargo, floor):
    # On Halo the carrier bridges the full depth of the open Nightfreight spine.
    # It sits aft of both wing options and stays clear of the central cargo opening.
    r = .352 if cargo else .296
    w = .225 if cargo else .195
    z = -2.398 if cargo else -.731
    x = side*(1.143 if cargo else .984)
    end = Vector((x,floor+r,z+(.201 if cargo else -.168)))
    hinge = Vector((side*(.805 if cargo else .719),-1.056 if cargo else -.979,z))
    if cargo:
        shoe(b,[(side*.385,.188,z+.112,.347,.411),
                (side*.467,-.288,z+.076,.401,.493),
                (side*.642,-.81,z,.389,.54),
                (*hinge,.323,.412)],True,'hull_dark')
        shoe(b,[(side*.456,-.142,z+.091,.284,.372),
                (side*.711,-.821,z,.326,.487),
                (*hinge,.277,.394)],True)
    else:
        shoe(b,[(side*.502,-.47,z,.422,.697),
                (side*.595,-.873,z,.423,.63),
                (*hinge,.317,.446)],True,'hull_dark')
    # The wheel rides outboard of the leg. The fairing ends above the axle.
    socket = end-Vector((side*(w*.5+.059),0,0))
    axle(b,end-Vector((side*.039,0,0)),w*.5+.046,.065,'gunmetal')
    tyre(b,end,r,w,True)
    b.cylinder(hinge,socket,.067,C('steel'),segments=12)
    b.cylinder(hinge,hinge.lerp(socket,.68),.103,C('gunmetal'),end_radius=.091)
    mid = hinge.lerp(socket,.51)
    shoe(b,[(hinge.x,hinge.y+.094,hinge.z,.307,.472),
            (*mid,.225,.348),
            (socket.x,socket.y+.112,socket.z,.159,.262)],True)
    # Contoured spat follows the top of the tyre. Its ends taper along the chord.
    rings=[chamfer_ring(end.z+r*d,w*beam,r*h,.92,x=x,y=end.y+r*level)
           for d,level,beam,h in ((1.02,.45,.57,.092),(.774,.707,1.24,.25),
               (.214,.916,1.4,.334),(-.43,.87,1.37,.299),(-1.11,.481,.5,.144))]
    b.loft(rings,C('hull'),cap_back=C('hull_dark'))
    b.cylinder(mid,(x,end.y+r*.879,end.z),.081,C('hull_dark'),segments=10)
    b.cylinder(socket,socket+Vector((-side*.041,0,0)),.071,C('gunmetal'),cap_end=C('neon_cyan'))


def industrial_main(b, side, floor, cargo, front):
    # Two wide forward legs under Lockgate. Four twin-wheel bogies under Nightfreight.
    if cargo:
        z = 3.167 if front else -2.475
        collar = Vector((side*(.728 if front else .755),-1.068 if front else -.906,z))
        root = Vector((side*(.446 if front else .34),-.504 if front else .206,z if front else z+.127))
        r,width,track = .342,.205,1.219 if front else 1.29
    else:
        z = 2.057
        collar = Vector((side*.801,-.997,z))
        root = Vector((side*.452,-.52,z))
        r,width,track = .315,.221,1.26
    shoe(b,[(*root,.338,.43),
            (*root.lerp(collar,.67),.387,.537),
            (*collar,.366,.396)],False,'hull_dark')
    pivot=collar+Vector((0,.023,0))
    axle(b,pivot,.223,.139,'gunmetal')
    axle(b,pivot,.232,.085,'steel')
    if cargo and not front:
        # Rear cheek plate and stays bridge a high or low belly without a long exposed piston.
        shoe(b,[(side*.381,.08,z+.11,.211,.301),(side*.604,-.541,z+.035,.305,.397),
                (side*.753,-.809,z,.313,.335)],False)
        b.cylinder((side*.319,.147,z-.188),pivot,.073,C('gunmetal'),segments=8)
        for y in (-.56,-.66):
            b.box((side*(.758-.458*(y+.56)),y,z),(.035,.038,.242),C('gunmetal'))
    wheel_z = z+(.118 if not front else -.262)
    end=Vector((side*track,floor+r,wheel_z))
    if cargo:
        for offset in (-.164,.164):
            tyre(b,end+Vector((offset,0,0)),r,width,False)
        axle(b,end,.29,.078,'gunmetal')
        leg=end.copy()
    else:
        tyre(b,end,r,width,False)
        axle(b,end-Vector((side*.043,0,0)),.171,.076,'gunmetal')
        leg=end-Vector((side*.163,0,0))
    knee=pivot.lerp(leg,.606)
    b.cylinder(pivot,leg,.074,C('steel'),segments=10)
    b.cylinder(pivot,knee,.141,C('hull_dark'),segments=8,end_radius=.117)
    b.cylinder(pivot.lerp(leg,.418),pivot.lerp(leg,.537),.133,C('hazard'),segments=8)
    b.cylinder(knee,leg.lerp(knee,.775),.101,C('gunmetal'),segments=8)
    # Brace to a separate lug on the mounting box, tucked behind the wheel.
    lug=pivot+Vector((-side*.125,.157,-.199 if front else .189))
    b.cylinder(lug,leg.lerp(pivot,.338),.041,C('steel'),segments=8)
    b.cylinder(lug,lug.lerp(leg.lerp(pivot,.338),.52),.058,C('gunmetal'),segments=8)


def lockgate_tail(b,floor):
    # Root inside both the lower duct rim and the Aegis boom. The fin travels with the gear.
    crown=fork(b,(0,floor+.236,-5.064),.236,.163,False)
    arcus._surface(b,(0,.15,-4.19),(0,crown.y,-4.788),.839,.472,.198,C('hull'),
                   rows=8,bands=[None]*5+[C('hull_dark'),C('hazard'),C('hull_dark')])
    # A fine leading seam breaks up the length of the swept casing.
    b.tube([(0,.11,-4.234),(0,crown.y+.039,-4.789)],.023,C('gunmetal'),segments=8)
    axle(b,crown,.151,.085,'gunmetal')


def build(cfg,arc):
    b=Builder()
    cargo=cfg['arc']=='halo'
    floor=cfg['floors'][0 if arc else 1]
    if arc:
        nose(b,cargo,floor)
        for side in (-1,1): arcus_main(b,side,cargo,floor)
    else:
        for side in (-1,1):
            industrial_main(b,side,floor,cargo,True)
            if cargo: industrial_main(b,side,floor,True,False)
        if not cargo: lockgate_tail(b,floor)
    return b

