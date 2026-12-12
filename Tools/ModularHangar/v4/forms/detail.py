"""Secondary shapes for the two M2 lines. Coordinates are in assembled Unity metres."""
from mathutils import Vector
from .materials import C
from .geo import Builder, chamfer_ring
from . import skin
from .seams import joints


def panel_lines(s,arc):
    # Keep the cuts flush at both common sections. Each half owns its edge reveal.
    for z in joints:
        for view,span in (('side',1.35),('top',1.1)):
            def cross(at):
                return [(at,-span),(at,span)] if view=='side' else [(-span,at),(span,at)]
            s.band(view,cross(z),.026 if arc else .044,C('carbon'),facing=.42,ends=False)
            s.band(view,cross(z+(.046 if z<0 else -.046)),.013,C('steel'),facing=.5,ends=False)
    groove=dict(swatch=C('rubber'),facing=.35)
    if arc:
        # Radiused flush latches below the stepped sill.
        for z,y in ((1.17,.24),(2.62,.145)):
            s.paint('side',skin.round_rect(z,y,.19,.046,.018),C('gunmetal'),facing=.5)
            s.band('side',[(z-.058,y),(z+.058,y)],.013,C('bare'),facing=.5)
        s.band('side',[(-2.83,.027),(-4.64,.134),(-5.38,.166)],.023,C('paint'),facing=.48)
        s.groove('side',skin.round_rect(-2.035,-.057,.52,.216,.06),closed=True,**groove)
    else:
        # Stepped inspection doors and a narrow return along the chine.
        door=[(2.52,-.24),(2.62,-.012),(3.73,-.12),(3.79,-.26),(3.66,-.32),(2.63,-.32)]
        s.groove('side',door,closed=True,width=.018,**groove)
        s.vents('side',(3.07,-.158),(.49,.118),5,C('carbon'),angle=.22,facing=.45)
        s.band('side',[(3.43,-.217),(3.63,-.235)],.047,C('hazard'),facing=.56)
        s.groove('side',[(-2.9,-.23),(-3.08,-.072),(-4.41,-.011),(-4.73,.23)],**groove)
        s.band('side',[(-4.31,.01),(-4.48,.36)],.117,C('hull_dark'),facing=.4)
        s.band('side',[(-4.19,.00),(-4.36,.37)],.054,C('hazard'),facing=.4)


def fastener(b,p,n,r):
    b.lathe(p,n,[(-.008,r),( .009,r),(.014,r*.78),(.014,r*.42),(.011,r*.42)],
            C('steel'),segments=8,cap_end=C('rubber'))


def nacelle(b,arc):
    # A flat inset with a raised lip on the top of each engine cover.
    b.snapshot_surface()
    x=.69 if arc else .96
    def plate(z,w,d,h,role,up=0):
        assert b.lay((x,3,z),(0,-1,0),(h,w,d),C(role),lift=up,embed=.011) is not None
    z=-.42
    width=.218 if arc else .35
    plate(z,width,.62,.026,'hull_dark')
    plate(z,width-.035,.564,.029,'carbon',.006)
    for i in range(5):
        plate(z-.21+.105*i,width-.054,.053,.039,'bare' if arc else 'gunmetal',.012)
    for dz in (-.367,.367):
        for dx in (-1,1):
            p,n=b.hit((x+dx*width*.32,3,z+dz),(0,-1,0))
            fastener(b,p,n,.02 if arc else .028)
    if not arc:
        for dz in (-1.19,-1.42):
            plate(dz,.286,.125,.058,'hull')
            plate(dz,.194,.064,.045,'hazard',.027)


def tail_kit(body,arc,kind):
    # All trims share the parent tail's pivot. Sample its skin to seat each fitting.
    from .arcus import _surface
    b=Builder()
    body.snapshot_surface()
    for side in (-1,1):
        def surface(z):
            p,n=body.hit((3*side,.148,z),(-side,0,0))
            assert p is not None
            return p,n
        if kind=='sport':
            point,n=surface(-4.08)
            tip=point+Vector((side*.86,.46,-.58))
            _surface(b,point-n*.125,tip,.54,.23,.16,C('hull'),
                     rows=7,tip_swatch=C('paint'))
            _surface(b,tip-Vector((side*.015,.01,0)),tip+Vector((side*.07,.205,-.11)),
                     .23,.14,.14,C('paint'),rows=3)
        else:
            # Faceted runners with recessed grips, tied into both sides of the boom.
            points=[]
            for z in (-3.91,-4.62):
                p,n=surface(z)
                outer=p+Vector((side*.175,.035,0))
                b.cylinder(p-n*.05,outer,.078,C('gunmetal'),segments=8,end_radius=.059)
                points.append(outer)
            b.tube(points,.055,C('hull_dark'),segments=8)
            for t in (.10,.78):
                b.cylinder(points[0].lerp(points[1],t),points[0].lerp(points[1],t+.12),
                           .061,C('hazard'),segments=8)
    return b

