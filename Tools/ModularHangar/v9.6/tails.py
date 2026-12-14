"""Switchyard M1-M4. Assembled coordinates, +Z forward and +Y up."""
import math
from forms import seams,arcus
from forms.geo import Builder
from forms.materials import C
from panels import flank
from switchyard_duct import duct

# Sport and Utility trim positions on the class-specific boom.
SPECS={
 'duct':((-3.381,.221),'Angular boom with a low central wheel mount and an enclosed fan.'),
 'lockgatetail':((-3.021,.226),'Armoured fin around a recessed duct with broad stabilisers.'),
 'turnstiletail':((-2.312,.157),'An angular light boom with a swept fin, enclosed fan and short stabilisers.'),
 'nightfreighttail':((-4.113,.338),'Deep box girder, tall swept endplate and inset transverse fan.')
}
# z, half beam, keel, upper rail. The root is the exact class contour.
STATIONS={
 'turnstiletail':[(-1.957,.342,-.211,.412),(-2.398,.281,-.106,.421),
                  (-3.412,.195,.049,.449),(-4.006,.149,.135,.467),
                  (-4.474,.116,.196,.481)],
 'duct':[(-2.858,.429,-.231,.49),(-3.492,.326,-.156,.508),
         (-4.775,.228,-.061,.537),(-5.629,.175,.002,.555),(-5.998,.132,.03,.562)],
 'lockgatetail':[(-2.62,.575,-.404,.689),(-3.318,.421,-.245,.692),
                 (-4.532,.31,-.156,.71),(-5.12,.249,-.112,.717),(-5.673,.196,-.081,.724)],
 'nightfreighttail':[(-3.581,.864,-.414,1.058),(-4.213,.646,-.208,1.05),
                    (-5.447,.412,-.018,1.034),(-6.13,.324,.085,1.026),(-6.477,.265,.138,1.021)]
}

def girder(b,key):
    sections=[]
    def add(z,half):
        sections.append([(x,y,z) for x,y in half]+[(-x,y,z) for x,y in half[-2:0:-1]])
    plane=min(seams.joints)
    outline=seams.joints[plane]
    if len(outline)==8:
        outline=outline[:3]+[tuple((x+y)/2 for x,y in zip(outline[2],outline[3]))]+outline[3:]
    add(plane,outline)
    for z,w,lo,hi in STATIONS[key]:
        h=hi-lo
        add(z,[(0,hi),(.593*w,hi),(.814*w,hi-.082*h),(.982*w,lo+.68*h),
               (w,lo+.521*h),(.928*w,lo+.171*h),(.733*w,lo+.041*h),(.511*w,lo),(0,lo)])
    b.raw_loft(sections,C('hull'),cap_front=C('gunmetal'),cap_back=C('dark'))
    b.box((0,.102,plane),(.447,.331,.087),C('gunmetal'))
    b.snapshot_surface()


# Each perimeter starts on the forward lower edge. Points are positive
# distance aft and absolute height, in metres. The first and last edges
# merge into the beam ahead of the enclosed fan.
PROFILES={
 'turnstiletail':[(3.824,.296),(3.824,.421),(4.198,.592),(4.944,1.383),
                  (5.328,1.383),(5.393,1.309),(5.296,.755),(5.38,.367),
                  (5.512,-.103),(5.241,-.103),(4.545,.076)],
 'duct':[(5.006,.294),(5.006,.504),(5.682,.738),(6.706,1.614),
         (7.121,1.614),(7.182,1.518),(6.967,.849),(6.976,.282),
         (7.217,-.238),(6.862,-.238),(5.983,-.002)],
 'lockgatetail':[(4.834,.078),(4.834,.698),(5.312,.904),(5.956,1.782),
                 (6.723,1.782),(6.928,1.535),(6.928,.223),(6.715,-.077),
                 (6.377,-.079),(5.601,-.087)],
 'nightfreighttail':[(5.319,.303),(5.319,1.012),(5.939,1.31),(6.168,1.821),
                     (6.43,2.121),(7.475,2.121),(7.731,1.839),(7.731,.429),
                     (7.573,-.119),(6.826,-.119),(5.982,.104)]
}
# Fan height, station, radius, rim facets and endplate thickness scale.
HUBS={'turnstiletail':(.469,4.852,.444,12,1),
      'duct':(.484,6.384,.519,12,.96),
      'lockgatetail':(.62,6.133,.617,16,1.17),
      'nightfreighttail':(.747,6.893,.711,16,1.35)}

def endplate(b,key):
    y,aft,r,facets,depth=HUBS[key]
    duct(b,y,-aft,r,facets)
    # Rays through every corner preserve each straight perimeter segment.
    # A planar web and bevel surround the separate circular rim.
    shape=[((aft-a)/r,(h-y)/r) for a,h in PROFILES[key]]
    samples=[]
    for (u,h),(v,k) in zip(shape,shape[1:]+shape[:1]):
        start=math.atan2(h,u)
        arc=(math.atan2(k,v)-start)%math.tau
        assert 0<arc<math.pi,(key,u,h)
        n=math.ceil(arc*10)
        for j in range(n):
            angle=start+j*arc/n
            co,si=math.cos(angle),math.sin(angle)
            far=(u*k-h*v)/(co*(k-h)-si*(v-u))
            assert far>.922,(key,far)
            samples.append((co,si,far))
    rings=[]
    for t,w in [(0,-.172),(.935,-.172),(1,-.111),(1,.111),(.935,.172),(0,.172)]:
        rings.append(b._verts([(w*r*depth,y+si*r*(.807+t*(far-.807)),
                      -aft+co*r*(.807+t*(far-.807))) for co,si,far in samples]))
    for j,lo in enumerate(rings):
        hi=rings[(j+1)%len(rings)]
        for i,(co,si,far) in enumerate(samples):
            role=('hull','trim','dark','trim','hull','carbon')[j]
            if si<-.72 and j in (0,4):role='dark'
            b._face([lo[i-1],lo[i],hi[i],hi[i-1]],C(role))
    # One straight cap seated across the full flat crown.
    peak=max(h for a,h in PROFILES[key])
    front,back=[a for a,h in PROFILES[key] if h==peak]
    width=r*depth*.289
    b.box((0,peak-.018,-(front+back)*.5),(width,.056,back-front-.038),C('dark'))
    b.box((0,peak+.007,-back+.098),(width+.017,.035,.103),C('red'))
    b.box((0,peak+.009,-front-.052),(width+.017,.032,.052),C('paint'))
    for d in (-1,1):
        x=d*r*depth*.172
        if key=='nightfreighttail':
            # Squared cooling grille inset between two vertical guard rails.
            b.box((x,1.771,-6.938),(.057,.362,.878),C('joint'))
            for i in range(5):
                b.box((x+d*.038,1.639+i*.067,-6.946),(.048,.03,.683),C('trim'))
            for u in (6.489,7.392):
                b.box((x+d*.024,1.774,-u),(.103,.463,.082),C('dark'))
            b.box((x+d*.016,1.498,-7.034),(.058,.046,.513),C('paint'))
        elif key=='lockgatetail':
            for i in range(3):
                b.box((x+d*.009,1.422+i*.085,-6.332),(.052,.047,.55-i*.032),C('dark'))
            b.box((x,1.51,-6.737),(.047,.23,.062),C('paint'))
        else:
            for j in range(2):
                b.box((x,peak-.14-.061*j,-(front+back)*.5+.016),
                      (.043,.036,back-front-.091),C('trim'))

# Tuned independently in plan view. Keep the stabilisers ahead of the bore.
PLAN={
 'turnstiletail':(3.523,.293,1.03,.398,.48,.24,.076),
 'duct':(4.788,.294,1.257,.631,.681,.286,.044),
 'lockgatetail':(4.403,.368,1.544,.241,.857,.527,.039),
 'nightfreighttail':(5.147,.637,1.624,.31,.921,.592,.022)
}

def planes(b,key):
    a,y,span,sweep,chord,tip,rise=PLAN[key]
    for d in (-1,1):
        arcus._surface(b,(d*.059,y,-a),(d*span,y+rise,-a-sweep),
                       chord,tip,.166,C('hull'),rows=7,
                       bands=[None]*4+[C('dark'),C('hull'),C('paint')])
        if key in ('nightfreighttail','lockgatetail'):
            # A broad root and an angular end fence on the heavy types.
            x=span-.019
            z=-a-sweep
            h=y+rise
            lift=.151 if key=='lockgatetail' else .224
            b.raw_loft([[(d*u,h+v,z-t*tip) for v,t in
                        [(-.066,.093),(.018,.013),(lift,.493),(lift,.922),
                         (-.024,1.026),(-.102,.844)]] for u in (x-.049,x,x+.036)],
                       C('dark'),swatches=[C('trim'),C('dark')])
            b.box((d*(x+.035),h+lift-.055,z-.718*tip),(.029,.039,.168),C('paint'))

def fittings(b,key,d):
    # Preserve the serial field forward of each stripe group.
    rows=STATIONS[key]
    def bed(lo,hi,role,lift,edge=.007):
        flank(b,d,[(z,l+(h-l)*lo,l+(h-l)*hi) for z,w,l,h in rows[1:]],
              role,lift,edge=edge,start_lift=.006)
    if key=='turnstiletail':
        bed(.175,.362,'dark',.023)
        bed(.26,.318,'trim',.031,.003)
        for i in range(2):
            z=-2.785-.114*i
            flank(b,d,[(z,.181,.342),(z-.06,.189,.348)],'paint',.017,edge=.003)
    elif key=='duct':
        bed(.173,.396,'dark',.028)
        bed(.245,.312,'trim',.039,.004)
        bed(.817,.912,'trim',.018)
        for i in range(3):
            z=-3.907-.111*i
            flank(b,d,[(z,.193,.378),(z-.052,.206,.385)],'paint',.025,edge=.003)
    elif key=='lockgatetail':
        bed(.154,.356,'joint',.034)
        bed(.197,.289,'trim',.048)
        bed(.805,.9,'dark',.024)
        # A flush ID flash and a short set of slots ahead of the stabiliser.
        for i in range(3):
            z=-3.507-.103*i
            flank(b,d,[(z,.22,.447),(z-.057,.226,.453)],'paint',.019,edge=.004)
        for i in range(4):
            z=-3.972-.084*i
            flank(b,d,[(z,.244,.366),(z-.043,.256,.403)],'joint',.017,edge=.003)
    else:
        bed(.165,.378,'dark',.049)
        bed(.213,.304,'trim',.067)
        bed(.76,.93,'dark',.042)
        # Exposed braces on the cargo girder stop short of the trim sockets.
        for i in range(3):
            z=-4.595-.132*i
            flank(b,d,[(z,.389,.717),(z-.061,.405,.731)],'paint',.029,edge=.006)
        for z in (-4.419,-5.071):
            flank(b,d,[(z,.104,.933),(z-.098,.116,.936)],'trim',.08)
        for i in range(3):
            z=-5.491-.112*i
            flank(b,d,[(z,.415,.505),(z-.062,.425,.516)],'joint',.041,edge=.008)

def build(key):
    b=Builder()
    girder(b,key)
    for d in (-1,1):fittings(b,key,d)
    endplate(b,key)
    planes(b,key)
    return b
