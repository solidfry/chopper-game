"""Arcus side treatment. The original shell carries the colour break.
Use one short slotted panel aft of the shoulder and keep the forward skin clear.
"""
from panels import flank
from fittings import check_mounts
from assault_detail import cover

def core(b,d):
    # Recess defined by a single shadow line. The top runs almost parallel
    # to the drive. Each separate louvre leans back toward the tail.
    z,y,span,h=(-.623,.216,.529,.132)
    def row(t,lo=0,hi=1):
        mid=y+.018*t
        return z-t*span,mid+(lo-.5)*h,mid+(hi-.5)*h
    flank(b,d,[row(0,0,.32),row(.105),row(.943),row(1,.43,1)],
          'joint',.013,edge=.004,embed=.016)
    with cover(b):
        for i in range(3):
            t=.134+.246*i
            flank(b,d,[row(t,.045,.175),row(t+.094,.045,.957),row(t+.165,.832,.957)],
                  'trim',.013,rim='trim',edge=.004,embed=.014)

def housing(b,points,tree):
    # Each paired housing is modelled on its outside face only.
    # Keep a clean run of uninterrupted paint forward of the outlet.
    z0=max(z for x,y,z in points)
    span=z0-min(z for x,y,z in points)
    hi=max(y for x,y,z in points)
    lo=min(y for x,y,z in points)
    def row(t,a,c):
        return z0-t*span,(lo+hi)*.5+a*(hi-lo),(lo+hi)*.5+c*(hi-lo)
    # The original shells already carry their own gills at the rear.
    flank(b,1,[row(.129,-.067,-.012),row(.277,-.067,-.012)],
          'paint',.009,rim='trim',edge=.002,embed=.014)
    check_mounts(b.bm,tree,'Arcus','boost')
