"""Class-specific mating sections in authoring space (metres, +Z forward)."""
import numpy as np
from .skin import resample

# The section at each bulkhead is identical across manufacturers.
joints={}
spans={}

def configure(cfg):
    joints.clear()
    spans.clear()
    if cfg["id"]=="gunship":
        joints.update({
            .54: [(0,1.015),(.23,1.015),(.34,.928),(.68,.14),(.711,.006),(.67,-.21),(.411,-.624),(.32,-.661),(0,-.661)],
            -2.64: [(0,.485),(.21,.47),(.44,.24),(.49,.133),(.43,-.067),(.302,-.244),(.20,-.268),(0,-.268)]})
        spans.update({k:.53 for k in joints})
        return
    for plane,(w,base,roof) in zip(cfg['planes'],cfg['sections']):
        spans[plane]=1.22 if plane>1 else .62 if w>1 else .53
        h=roof-base
        joints[plane]=[(0,roof),(.42*w,roof),(.63*w,roof-.072*h),
            (.985*w,base+.637*h),(w,base+.54*h),(.91*w,base+.23*h),
            (.67*w,base+.044*h),(.53*w,base),(0,base)]


def blend_section(half,z,corner):
    for plane,outline in joints.items():
        distance=abs(z-plane)
        if distance>spans[plane]: continue
        t=min(1,distance/spans[plane])
        weight=1-t*t*(3-2*t)
        ring=resample(np.array(outline),len(half)-1,.13)
        return half*(1-weight)+ring*weight
    return half

