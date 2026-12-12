"""Alternate M2 hardware. Author in the skin's right/up/forward coordinates."""
from .geo import Builder, chamfer_ring
from .materials import C
from . import arcus, switchyard, modules


def runners(arc):
    b=Builder()
    for side in (-1,1):
        x=side*(.91 if arc else 1.14)
        level=-1.34 if arc else -1.51
        if arc:
            # The continuous toe curves up, then the contact patch stays flat.
            path=[(2.69,.285),(2.51,.15),(2.30,.048),(2.07,0),
                  (-1.92,0),(-2.22,.03),(-2.42,.107)]
            b.tube([(x,level+dy,z) for z,dy in path],
                   [.038,.062,.069,.072,.072,.061,.046],C('gunmetal'),segments=12)
            b.tube([(x,level+dy,z) for z,dy in path[:3]],
                   [.046,.069,.076],C('hull'),segments=12,cap=C('neon_cyan'))
        else:
            # Replaceable runner sole, clipped corners and contrasting toe plate.
            rail=[(2.94,.26,.16,.10),(2.66,.093,.25,.16),(2.4,0,.26,.17),
                  (-2.17,0,.26,.17),(-2.51,.092,.22,.16),(-2.64,.21,.18,.13)]
            b.raw_loft([chamfer_ring(z,w,h,.36,x=x,y=level+dy,top_scale=.78)
                        for z,dy,w,h in rail],C('hull_dark'),
                       swatches=[C('hazard'),None,None,None,C('gunmetal')])
            b.box((x,level-.093,.1),(.22,.049,4.35),C('rubber'))
        for front in (True,False):
            z=1.72 if front else -1.03
            foot=z-(.32 if front else .54)
            # Inboard roots stay within both bellies, clear of the shoulder panels.
            a=(side*.205,-.39 if front else -.285,z)
            knee=(side*.43,-.817,z-.086)
            toe=(x,level,foot)
            b.tube([a,knee,toe], [.064,.05,.028] if arc else [.115,.111,.093],
                   C('gunmetal'),segments=10 if arc else 8)
            if arc:
                arcus._surface(b,(side*.345,-.654,z+.093),(x,level+.026,foot+.078),
                               .307,.165,.42,C('hull'),rows=6,
                               bands=[None,None,None,None,C('neon_cyan'),C('hull_dark')])
                b.cylinder((x,level,foot-.128),(x,level,foot+.128),.092,C('hull_dark'))
            else:
                b.cylinder(knee,toe,.152,C('hull'),segments=8,end_radius=.117)
                b.cylinder((side*.42,-.82,z+.36),(x,level,foot+.04),.047,C('steel'),segments=8)
                b.box((side*.4,-.809,z+.10),(.247,.222,.655),C('hull_dark'))
                b.box((x,level+.07,foot),(.292,.23,.51),C('hull'))
                for dz in (-.155,.155):
                    b.cylinder((x,level+.072,foot+dz),(x+side*.154,level+.072,foot+dz),
                               .047,C('steel'),segments=8)
    return b


def rotor(arc):
    b=Builder()
    if arc:
        arcus._mast(b,1.08,1.49,radius=.115)
        b.lathe((0,1.755,0),(0,1,0),[(0,.136),(.04,.245),(.075,.25),
                (.125,.18),(.155,.072),(.158,0)],C('hull'),segments=24)
        decks=[(1.49,0,3,4.66,.248,12)]
    else:
        switchyard._rotor_mast(b,modules.BODY)
        b.lathe((0,1.55,-.21),(0,1,0),[(0,.17),(.14,.17),(.15,.208,C('hazard')),
                (.22,.208),(.24,.155,C('steel')),(.41,.155)],C('gunmetal'),segments=12)
        b.lathe((0,2.17,-.21),(0,1,0),[(0,.14),(.085,.16),(.12,.37),
                (.19,.41,C('hull')),(.28,.41),(.315,.32)],C('hull_dark'),segments=12)
        decks=[(1.91,-.21,6,4.43,.355,17)]
    return modules.add_heads(b,arc,decks)


def wings(arc):
    b=Builder()
    if arc:
        # Airfoil and surface bands use the same section generator as the Lance tail.
        tip=(2.81,.068,-1.03)
        arcus._surface(b,(.46,-.058,.235),tip,1.21,.495,.146,C('hull'),rows=10,
                       bands=[C('hull_dark')]+[None]*6+[C('hull_dark'),C('neon_cyan'),None])
        arcus._surface(b,(2.774,.053,-1.028),(3.03,.545,-1.41),.504,.191,.16,C('hull_dark'),
                       bands=[None,None,C('neon_cyan'),C('hull')])
        b.cylinder((2.8,.068,-.98),(2.8,.068,-1.58),.046,C('gunmetal'),
                   end_radius=.018,cap_start=C('neon_cyan'))
    else:
        # Transpose a longitudinal profile onto the span to make a short box spar.
        outline=[(.432,.29,-1.22,.25),(.892,.29,-1.26,.295),(1.34,.044,-1.37,.24),
                 (1.69,-.25,-1.41,.18),(1.8,-.35,-1.42,.17)]
        b.raw_loft([[(x,y,z) for z,y,x in chamfer_ring(span,le-te,h,.32,y=-.092,x=(le+te)/2)]
                    for span,le,te,h in outline],C('hull'),
                   swatches=[C('hull_dark'),None,None,C('hazard')])
        b.fin([(-.32,.059),(-1.26,.015),(-1.56,-.447),(-.781,-.447)],1.78,.119,C('hull_dark'))
        for z in (-.84,-1.02,-1.20):
            b.box((1.84,-.273,z),(.026,.196,.065),C('steel'))
        b.box((1.783,-.045,-.478),(.128,.047,.236),C('hazard'))
    return b


def booster(arc):
    b=Builder()
    if arc:
        # Return lip around a wide, recessed racetrack intake.
        sections=[(.47,.754,.76,.235,.734),(.41,.754,.802,.304,.734),
                  (-.31,.76,.806,.388,.732),(-.85,.751,.739,.41,.73),
                  (-1.75,.666,.478,.376,.63),(-2.21,.67,.34,.32,.602)]
        b.loft([chamfer_ring(z,w,h,.94,x=x,y=y) for z,x,w,h,y in sections],C('hull'))
        rings=[(.438,.762,.236),(.492,.738,.22),(.51,.675,.177),(.481,.652,.148)]
        b.raw_loft([chamfer_ring(z,w,h,.94,x=.754,y=.734) for z,w,h in rings],
                   C('hull_dark'),cap_back=C('carbon'),swatches=[None,C('neon_cyan'),None])
        for i in range(-3,4):
            b.box((.754+.078*i,.734,.49),(.018,.145,.032),C('steel'))
        b.snapshot_surface()
        for i in range(6):
            b.lay((.81,2,-.48-.103*i),(0,-1,0),(.023,.252,.052),C('gunmetal'),embed=.009)
        for z,x,w,h,y in sections[2:4]:
            b.raw_loft([chamfer_ring(z+d,w+.01,h+.012,.94,x=x,y=y)
                        for d in (-.012,.012)],C('hull_dark'))
    else:
        # Twin exposed drums merge into the shared M2 outlet.
        b.raw_loft([chamfer_ring(z,w,h,.33,x=x,y=y,top_scale=.8)
                    for z,x,w,h,y in ((.24,.654,.56,.402,.603),(-1.33,.835,.93,.514,.64),
                                      (-1.58,.85,.974,.561,.65),(-1.96,.747,.697,.425,.606),
                                      (-2.21,.67,.35,.331,.602))],C('hull_dark'))
        for x,y in ((.657,.86),(1.073,.712)):
            b.lathe((x,y,-1.59),(0,0,1),[(0,.18),(.19,.207),(.47,.207,C('hull_dark')),
                    (1.35,.207,C('hull')),(1.96,.207),(2.02,.189,C('gunmetal')),
                    (2.04,.155),(1.96,.144)],C('hull'),segments=14,cap_end=C('carbon'))
            b.lathe((x,y,.352),(0,0,1),[(0,.066),(.064,.054),(.099,.02)],C('steel'))
            for z in (-1.32,-.83,-.361,.17):
                b.cylinder((x,y,z),(x,y,z+.069),.219,C('hazard' if z==.17 else 'gunmetal'),segments=14)
            b.box((x,y+.194,-.724),(.112,.065,.786),C('steel'))
        b.box((.85,.89,-1.479),(.78,.121,.325),C('hull'))
    return modules.saddle(b,arc)


FORMS={'reeds':runners,'trestle':runners,'trio':rotor,'mill':rotor,
       'kite':wings,'cleat':wings,'ribbon':booster,'twin':booster}

