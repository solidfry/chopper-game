"""Interchangeable tail assemblies. All dimensions in the original M1-M4 axes."""
import math
from forms import arcus,seams
from forms.geo import Builder,chamfer_ring
from forms.materials import C
from panels import flank
from legacy import duct,halo_tail
import corvid,legacy

SPECS={
 **corvid.SPECS,
 'pusher':((-3.444,.203),'Tapered composite beam carrying a swept fin and inline pusher.'),
 'wisptail':((-2.363,.137),'Tapered composite boom with a shrouded fan and a swept fin.'),
 'aegistail':((-3.118,.211),'Wide shoulder with canted fins and a ducted pusher.'),
 'needletail':((-2.31,.144),'Flat upper spine with a flush swept fin and recessed running lights.'),
 'harrowtail':((-3.359,.183),'A raked blade over a long straight keel and a narrow recessed light.'),
 'citadeltail':((-3.084,.194),'Reinforced angular boom and broad swept blade.'),
 'cargotail':((-3.988,.381),'Deep freight deck with raised twin fin roots and a level spine.'),
 'duct':((-3.381,.221),'Angular boom with a low central wheel mount and an enclosed fan.'),
 'lockgatetail':((-3.021,.226),'Armoured fin around a recessed duct with broad stabilisers.'),
 'turnstiletail':((-2.312,.157),'An angular light boom with a swept fin, enclosed fan and short stabilisers.'),
 'nightfreighttail':((-4.113,.338),'Deep box girder, tall swept endplate and inset transverse fan.'),
 'halotail':((-4.156,.335),'A broad tapered spine carries a forked stabiliser and a shrouded pusher.')}
# A continuous upper longeron and one rising lower line. No swan necks.
STATIONS={
 'pusher':[(-3.057,.38,-.184,.461),(-3.896,.266,-.083,.437),
           (-5.429,.181,.016,.416),(-6.953,.141,.078,.386),(-7.556,.106,.128,.294)],
 'wisptail':[(-2.116,.275,-.159,.383),(-2.889,.197,-.031,.369),
             (-4.278,.128,.099,.373),(-5.126,.106,.169,.384)],
 'aegistail':[(-2.689,.552,-.359,.658),(-3.412,.409,-.177,.623),
              (-5.319,.273,.012,.567),(-6.544,.225,.074,.548),(-6.939,.198,.09,.515)],
 'needletail':[(-2.123,.281,-.171,.387),(-2.892,.224,-.096,.377),
               (-4.514,.177,-.013,.369),(-5.892,.123,.045,.364),(-6.253,.094,.078,.361)],
 'harrowtail':[(-3.069,.387,-.198,.478),(-3.831,.317,-.142,.488),
               (-5.192,.267,-.091,.504),(-6.384,.185,-.036,.516),(-6.839,.125,.045,.517)],
 'citadeltail':[(-2.746,.534,-.361,.655),(-3.421,.413,-.203,.618),
                (-5.241,.241,-.004,.564),(-6.312,.147,.095,.532),(-6.546,.109,.164,.519)],
 'cargotail':[(-3.694,.836,-.413,1.062),(-4.485,.681,-.167,1.061),
              (-5.409,.516,.133,1.059),(-6.074,.416,.37,1.053),(-6.203,.366,.493,1.047)],
 'duct':[(-2.858,.429,-.231,.49),(-3.492,.326,-.144,.509),(-4.753,.218,-.042,.524),
         (-5.657,.169,.004,.532),(-5.815,.149,.065,.53)],
 'lockgatetail':[(-2.61,.581,-.39,.686),(-3.331,.404,-.216,.689),
                 (-4.913,.245,-.034,.711),(-5.354,.211,.048,.724),(-5.445,.181,.087,.72)],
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

def fins(b,key):
    # The leading edge of each stabiliser remains ahead of the fan opening.
    y,z,r,lead,span={
        'turnstiletail':(.464,-4.737,.518,-3.365,.948),
        'nightfreighttail':(.692,-6.885,.748,-5.141,1.487),
        'duct':(.482,-6.286,.561,-4.571,1.034),
        'lockgatetail':(.593,-6.018,.702,-4.264,1.296)
    }[key]
    large=key in ('nightfreighttail','lockgatetail')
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
        arcus._surface(b,(d*.065,y-.159,lead),(d*span,y-.047,lead-.426),
                       .779 if large else .445,.411 if large else .244,.148,C('hull'),
                       rows=6,bands=[None,None,None,None,C('dark'),C('paint')])

def build(key):
    if key in corvid.SPECS:return corvid.build(key)
    b=Builder()
    girder(b,key)
    if key in ('needletail','harrowtail','citadeltail','cargotail','wisptail','aegistail','pusher'):
        streamline(b,key)
        return b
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
        elif key in ('duct','lockgatetail'):
            heavy=key=='lockgatetail'
            rows=STATIONS[key]
            # Bed, rail and slanted access ribs share one datum across the taper.
            def strip(lo,hi):
                return [(z,l+(h-l)*lo,l+(h-l)*hi) for z,w,l,h in rows[:-1]]
            flank(b,d,strip(.183,.433),'carbon',.037,edge=.012)
            flank(b,d,strip(.247,.332),'gunmetal',.058,edge=.007)
            flank(b,d,strip(.742,.855),'dark',.032,edge=.009)
            for i in range(3):
                z=(-3.665 if heavy else -3.871)-.115*i
                flank(b,d,[(z,.201,.436 if heavy else .361),
                           (z-.06,.208,.439 if heavy else .363)],'paint',.042,edge=.005)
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
    else:fins(b,key)
    return b

def streamline(b,key):
    # The sill follows the uppermost third of the spar into the swept fin.
    cargo=key=='cargotail'
    arc=key in ('wisptail','aegistail','pusher')
    rows=STATIONS[key]
    # Reserve a clear serial field ahead of the light strip and trim.
    if cargo:
        rows=[corvid.sample(rows,-4.101)]+rows[1:]
    elif key in ('needletail','harrowtail','citadeltail','wisptail','aegistail'):
        rows=[corvid.sample(rows,min(seams.joints)-.699)]+rows[1:]
    elif key=='pusher':
        rows=[corvid.sample(rows,-3.858)]+rows[1:]
    for d in (-1,1):
        def belt(a,c):
            return [(z,l+(h-l)*a,l+(h-l)*c) for z,w,l,h in rows]
        if key in ('needletail','harrowtail','aegistail'):
            # Feather the forward edge of the stripe into the shoulder.
            # Keep the outer surface within the width of the previous station.
            flank(b,d,belt(.25,.50),'hull_dark',.023,edge=.009,start_lift=.003)
            flank(b,d,belt(.413,.464),'paint' if arc else 'green',.029,edge=.002,start_lift=.009)
        else:
            flank(b,d,belt(.25,.50),'hull_dark',.023 if not cargo else .046,edge=.009)
            flank(b,d,belt(.413,.464),'paint' if arc else 'green',.029 if not cargo else .061,edge=.002)
    if arc:
        tip={'wisptail':legacy.wisp_tail,'aegistail':legacy.aegis_tail,'pusher':legacy.lance_tail}
        tip[key](b,dict(lights=dict(right='green',left='red')))
        return
    if cargo:
        for d in (-1,1):
            # Repeat the Blackline freight warning stripes on the new collar.
            flank(b,d,[(-3.276,-.173,.775),(-3.941,.017,.796)],'dark',.024,edge=.014)
            for i in range(6):
                lo=-.124+i*.106
                flank(b,d,[(-3.306,lo,lo+.054),(-3.682,lo+.191,lo+.245),
                           (-3.914,lo+.284,lo+.338)],'paint',.047,edge=.004)
            freight_fin(b,d)
        return
    if key in ('needletail','harrowtail'):
        vanta_blade(b,key=='harrowtail')
        return
    lead,top,high,chord,tip=(-4.34,-5.964,1.511,2.148,.644)
    y=rows[-1][-1]-.139
    arcus._surface(b,(0,y,lead),(0,high,top),chord,tip,.151,C('hull'),rows=9,
                   bands=[None]*7+[C('gunmetal'),C('dark')])
    b.snapshot_surface()
    for d in (-1,1):
        for j in range(3):
            z=top-.185+.128*j
            flank(b,d,[(z,high-.211,high-.149),(z+.132,high-.482,high-.414)],'paint',.014,edge=.002,embed=.006)
    b.box((0,high,top-tip*.635),(.045,.028,.238),C('green'))

def blade(b,rows,bands):
    # Height, signed span, leading edge, trailing edge, half-thickness.
    # Separate broad faces from the thin metal edge for flat shading at distance.
    def ring(row):
        y,x,lead,trail,r=row
        return [(x+u*r,y,lead+(trail-lead)*v) for u,v in
                [(0,0),(.63,.043),(1,.187),(.94,.735),(.33,1),
                 (-.33,1),(-.94,.735),(-1,.187),(-.63,.043)]]
    b.raw_loft([ring(row) for row in rows],C('hull'),cap_back=C('trim'),
               swatches=[C(name) if name else None for name in bands])

def vanta_blade(b,heavy):
    # Quill has a shallow clipped point. Spine has a high shoulder, swept
    # leading edge and a separate pair of low horizontal surfaces.
    if heavy:
        rows=[(.272,0,-4.256,-6.71,.203),(.52,0,-4.594,-6.868,.138),
              (.723,0,-5.224,-6.969,.139),(1.32,0,-5.81,-6.902,.111),
              (1.552,0,-5.964,-6.838,.089),(1.619,0,-6.04,-6.817,.075)]
        for d in (-1,1):
            arcus._surface(b,(d*.064,.176,-5.078),(d*1.031,.228,-5.906),
                           1.163,.416,.125,C('dark'),rows=7,
                           bands=[C('trim'),None,None,None,None,C('hull'),C('hull')],
                           tip_swatch=C('paint'))
    else:
        rows=[(.219,0,-4.132,-6.101,.13),(.374,0,-4.289,-6.29,.092),
              (.515,0,-4.66,-6.364,.095),(.997,0,-5.604,-6.375,.079),
              (1.162,0,-5.929,-6.327,.055),(1.19,0,-6.005,-6.321,.049)]
    blade(b,rows,['dark',None,None,'dark','trim'])
    b.snapshot_surface()
    for d in (-1,1):
        if heavy:
            # Narrow slots in the stepped base. Keep the top third quiet.
            for i in range(4):
                z=-5.497-.15*i
                flank(b,d,[(z,.64,.715),(z-.157,.928,1.012)],'dark',.014,edge=.004,embed=.014)
            flank(b,d,[(-6.285,.651,.716),(-6.527,1.181,1.237)],'paint',.015,edge=.003)
        else:
            flank(b,d,[(-4.892,.459,.503),(-5.626,.816,.856),(-5.985,.969,1.017)],
                  'paint',.012,edge=.003,embed=.012)
    y,x,lead,trail,r=rows[-1]
    b.box((0,y+.004,(lead+trail)*.5),(.048,.028,(lead-trail)*.63),C('green'))

def freight_fin(b,d):
    # Level load deck. The fins sit on separate side beams rather than
    # converging into the roof, so the fork stays visible from behind.
    b.raw_loft([chamfer_ring(z,w,h,.31,x=x*d,y=y) for z,x,y,w,h in
                [(-4.127,.539,.832,.261,.221),(-4.761,.691,.806,.437,.483),
                 (-5.733,.774,.864,.545,.516),(-6.257,.788,.935,.392,.419),
                 (-6.491,.816,.986,.207,.283)]],
               C('dark'),swatches=[None,C('hull'),C('hull'),C('trim')])
    blade(b,[(.821,d*.726,-4.626,-6.232,.137),
             (1.079,d*.816,-4.893,-6.506,.146),
             (1.271,d*.933,-5.182,-6.585,.131),
             (1.874,d*1.212,-5.666,-6.637,.083),
             (2.009,d*1.263,-5.814,-6.638,.076),
             (2.053,d*1.279,-5.888,-6.595,.054)],
          ['dark','trim',None,'dark','trim'])
    b.box((d*1.274,2.053,-6.379),(.066,.045,.236),C('green'))
    for i in range(3):
        z=-5.139-.134*i
        b.box((d*.783,1.092,z),(.244,.078,.066),C('paint'))
