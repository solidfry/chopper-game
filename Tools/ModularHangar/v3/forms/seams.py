"""M2 mating sections in authoring space (metres, +Z forward)."""
import numpy as np
from .skin import resample

# The section at each bulkhead is identical across manufacturers.
joints = {
    .54: [(0,1.015),(.23,1.015),(.34,.928),(.68,.14),(.711,.006),(.67,-.21),(.411,-.624),(.32,-.661),(0,-.661)],
    -2.64: [(0,.485),(.21,.47),(.44,.24),(.49,.133),(.43,-.067),(.302,-.244),(.20,-.268),(0,-.268)]
}


def blend_section(half,z,corner):
    for plane,outline in joints.items():
        distance=abs(z-plane)
        if distance>.53: continue
        t=min(1,distance/.53)
        weight=1-t*t*(3-2*t)
        ring=resample(np.array(outline),len(half)-1,.13)
        return half*(1-weight)+ring*weight
    return half

