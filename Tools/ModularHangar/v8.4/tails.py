"""Three independent empennages. All dimensions in the original M1/M4 axes."""
import math
from forms import arcus,seams
from forms.geo import Builder,chamfer_ring
from forms.materials import C
from panels import flank
from legacy import duct,halo_tail

SPECS={
 'turnstiletail':((-2.312,.157),'An angular light boom with a swept fin, enclosed fan and short stabilisers.'),
 'nightfreighttail':((-4.113,.338),'Deep box girder, tall swept endplate and inset transverse fan.'),
 'halotail':((-4.156,.335),'A broad tapered spine carries a forked stabiliser and a shrouded pusher.')}
# A continuous upper longeron and one rising lower line. No swan necks.
STATIONS={
 'turnstiletail':[(-1.921,.354,-.206,.406),(-2.364,.282,-.09,.422),
                  (-3.64,.152,.147,.484),(-4.246,.138,.239,.506),(-4.297,.117,.269,.491)],
 'nightfreighttail':[(-3.581,.864,-.414,1.045),(-4.213,.588,-.171,.997),
                    (-5.819,.308,.146,.946),(-6.206,.272,.221,.933),(-6.228,.233,.282,.899)],
 'halotail':[(-3.662,.871,-.401,1.032),(-4.39,.736,-.245,.976),
             (-5.41,.544,-.083,.886),(-6.114,.476,-.049,.824),
             (-6.565,.476,-.078,.824),(-6.798,.454,-.068,.799)]}

def girder(b,key):
    sections=[]
    def add(z,half):
        sections.append([(x,y,z) for x,y in half]+[(-x,y,z) for x,y in half[-2:0:-1]])
    plane=min(seams.joints)
    add(plane,seams.joints[plane])
    for z,w,lo,hi in STATIONS[key]:
        h=hi-lo
        add(z,[(0,hi),(.593*w,hi),(.814*w,hi-.082*h),(.982*w,lo+.68*h),
               (w,lo+.521*h),(.928*w,lo+.171*h),(.733*w,lo+.041*h),(.511*w,lo),(0,lo)])
    b.raw_loft(sections,C('hull'),cap_front=C('gunmetal'),cap_back=C('dark'))
    b.box((0,.102,plane),(.447,.331,.087),C('gunmetal'))
    b.snapshot_surface()

def fins(b,large):
    y,z,r=(.692,-6.885,.748) if large else (.464,-4.737,.518)
    duct(b,y,z,r,16 if large else 12)
    # Continuous fin with a circular cut-out. Each corner gets a radial
    # spoke, so the planar sides stay sharp and the bore stays circular.
    shape=([(1.42,-.374),(1.42,.624),(.934,1.07),(-.025,1.879),
            (-1.243,1.879),(-1.094,.951),(-1.122,-.57),
            (-1.45,-1.455),(-.736,-1.455),(.58,-.863)]
           if large else
           [(1.43,-.34),(1.39,.515),(.757,1.089),(-.308,1.828),
            (-1.136,1.828),(-1.072,.944),(-1.062,-.399),
            (-1.369,-1.37),(-.83,-1.37),(.541,-.881)])
    angles=[math.atan2(h,u) for u,h in shape]
    samples=[]
    for i,(u,h) in enumerate(shape):
        v,k=shape[(i+1)%len(shape)]
        start=angles[i]
        arc=(angles[(i+1)%len(shape)]-start)%math.tau
        n=math.ceil(arc*11)
        for j in range(n):
            a=start+j*arc/n
            co,si=math.cos(a),math.sin(a)
            far=(u*k-h*v)/(co*(k-h)-si*(v-u))
            samples.append((co,si,far))
    rings=[]
    for t,w in [(0,-.234),(.91,-.163),(1,-.114),(1,.114),(.91,.163),(0,.234)]:
        rings.append(b._verts([(w*r,y+si*r*(.779+t*(far-.779)),z+co*r*(.779+t*(far-.779)))
                               for co,si,far in samples]))
    for j,lo in enumerate(rings):
        hi=rings[(j+1)%len(rings)]
        for i,(co,si,far) in enumerate(samples):
            role=('hull','gunmetal','dark','gunmetal','hull','carbon')[j]
            if si<-.48:role='dark'
            b._face([lo[i-1],lo[i],hi[i],hi[i-1]],C(role))
    cap=1.879 if large else 1.828
    chord=1.159 if large else .783
    b.box((0,y+(cap-.07)*r,z+(-.628 if large else -.723)*r),
          (.279*r,.114*r,chord*r),C('paint'))
    # Join both side plates to the spar, clear of the fan aperture.
    for d in (-1,1):
        b.box((d*.14*r,y+(cap-.079)*r,z-1.018*r),(.038,.039,.17*r),C('red'))
        for j in range(3 if large else 2):
            b.box((d*.168*r,y+(1.272+.118*j)*r,z-.582*r),(.058*r,.055*r,.494*r),C('gunmetal'))
        lead=-5.141 if large else -3.365
        span=1.487 if large else .948
        arcus._surface(b,(d*.065,y-.159,lead),(d*span,y-.047,lead-.426),
                       .779 if large else .445,.411 if large else .244,.148,C('hull'),
                       rows=6,bands=[None,None,None,None,C('dark'),C('paint')])

def build(key):
    b=Builder()
    girder(b,key)
    for d in (-1,1):
        if key=='halotail':
            flank(b,d,[(-3.496,-.048,.525),(-4.394,.011,.528),(-5.413,.09,.529),
                       (-6.166,.159,.557),(-6.596,.213,.527)],'dark',.051,edge=.036)
            flank(b,d,[(-3.557,.292,.45),(-4.379,.332,.449),(-5.411,.367,.458),
                       (-6.267,.402,.457)],'paint',.074,edge=.01)
            # Forked braces spread the fan support over the stabiliser roots.
            for h in (.023,.693):
                b.raw_loft([chamfer_ring(z,w,t,.63,x=d*x,y=h) for z,x,w,t in
                  [(-5.331,.333,.218,.119),(-5.989,.439,.263,.206),
                   (-6.61,.561,.208,.185),(-6.879,.614,.115,.121)]],C('hull'))
        elif key=='nightfreighttail':
            flank(b,d,[(-3.535,-.111,.101),(-4.235,.047,.236),(-5.76,.286,.439),
                       (-6.131,.358,.481)],'dark',.05,edge=.021)
            flank(b,d,[(-3.703,.69,.798),(-4.224,.716,.858),(-5.731,.711,.833),
                       (-6.017,.718,.785)],'gunmetal',.048,edge=.019)
            for j in range(3):
                at=-4.646-j*.131
                flank(b,d,[(at,.324,.68),(at-.069,.331,.687)],'paint',.033)
        else:
            flank(b,d,[(-2.046,-.071,.021),(-2.418,-.018,.116),(-3.696,.224,.301),
                       (-4.16,.317,.354)],'dark',.03,edge=.009)
            for j in range(3):
                at=-2.759-.096*j
                flank(b,d,[(at,.158,.364),(at-.051,.172,.369)],'paint',.034)
    if key=='halotail':halo_tail(b,None)
    else:fins(b,key=='nightfreighttail')
    return b
