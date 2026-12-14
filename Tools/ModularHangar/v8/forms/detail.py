"""Secondary shapes for Arcus and Switchyard. Coordinates are in assembled Unity metres."""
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
    if not arc:
        z=next(iter(joints))+.625
        s.groove('side',skin.round_rect(z,-.04,.38,.123,.03),closed=True,
                 swatch=C('gunmetal'),facing=.52)
        s.vents('side',(z,-.04),(.41,.12),5,C('carbon'),angle=.22,facing=.45)
        s.band('side',[(z-.36,-.02),(z-.25,-.02)],.04,C('hazard'),facing=.48)
        aft=min(joints)
        s.band('side',[(aft-.16,-.38),(aft-.389,1.2)],.076,C('hazard'),facing=.37)
        s.band('side',[(aft-.28,-.38),(aft-.509,1.2)],.034,C('hazard'),facing=.37)


def tail_kit(body,arc,kind,trim):
    # All trims share the parent tail's pivot. Sample its skin to seat each fitting.
    from .arcus import _surface
    b=Builder()
    station,height=trim
    body.snapshot_surface()
    for side in (-1,1):
        def surface(z):
            p,n=body.hit((3*side,height,z),(-side,0,0))
            assert p is not None
            return p,n
        if kind=='sport':
            point,n=surface(station)
            tip=point+Vector((side*.86,.46,-.58))
            _surface(b,point-n*.125,tip,.54,.23,.16,C('hull'),
                     rows=7,tip_swatch=C('paint'))
            _surface(b,tip-Vector((side*.015,.01,0)),tip+Vector((side*.07,.205,-.11)),
                     .23,.14,.14,C('paint'),rows=3)
        else:
            # Faceted runners with recessed grips, tied into both sides of the boom.
            points=[]
            for z in (station+.15,station-.22):
                p,n=surface(z)
                outer=p+Vector((side*.175,.035,0))
                b.cylinder(p-n*.05,outer,.078,C('gunmetal'),segments=8,end_radius=.059)
                points.append(outer)
            b.tube(points,.055,C('hull_dark'),segments=8)
            for t in (.10,.78):
                b.cylinder(points[0].lerp(points[1],t),points[0].lerp(points[1],t+.12),
                           .061,C('hazard'),segments=8)
    return b

