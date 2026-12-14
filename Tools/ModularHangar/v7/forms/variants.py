"""A compact runner assembly scaled for the Wisp and Turnstile interchange."""
from .geo import Builder
from .materials import C
from . import arcus



def runners():
    b=Builder()
    for side in (-1,1):
        x=side*.91
        level=-1.34
        # The continuous toe curves up, then the contact patch stays flat.
        path=[(2.69,.285),(2.51,.15),(2.30,.048),(2.07,0),
              (-1.92,0),(-2.22,.03),(-2.42,.107)]
        b.tube([(x,level+dy,z) for z,dy in path],
               [.038,.062,.069,.072,.072,.061,.046],C('gunmetal'),segments=12)
        b.tube([(x,level+dy,z) for z,dy in path[:3]],
               [.046,.069,.076],C('hull'),segments=12,cap=C('neon_cyan'))
        for front in (True,False):
            z=1.72 if front else -1.03
            foot=z-(.32 if front else .54)
            # Inboard roots stay within both bellies, clear of the shoulder panels.
            a=(side*.205,-.39 if front else -.285,z)
            knee=(side*.43,-.817,z-.086)
            toe=(x,level,foot)
            b.tube([a,knee,toe], [.064,.05,.028],
                   C('gunmetal'),segments=10)
            arcus._surface(b,(side*.345,-.654,z+.093),(x,level+.026,foot+.078),
                           .307,.165,.42,C('hull'),rows=6,
                           bands=[None,None,None,None,C('neon_cyan'),C('hull_dark')])
            b.cylinder((x,level,foot-.128),(x,level,foot+.128),.092,C('hull_dark'))
    return b
