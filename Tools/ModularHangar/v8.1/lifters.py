"""M4 skins and hardware. Same absolute sockets as V8, +Z forward and +Y up."""
from mathutils import Vector
import math
import numpy as np
from forms import skin, seams, detail, mechanical, arcus, blackline, hardware
from forms.materials import C
from forms.geo import Builder, chamfer_ring, rot_x
import legacy

A,S,CV,V='Arcus','Switchyard','Corvid','Vanta'
REBUILD={A:{'tail'},S:{'cab','core','tail','wings','rotor','boost'},
         CV:{'cab','core','tail','wings','rotor','gear','boost'},V:{'cab','core','tail','wings','rotor','gear','boost'}}
TRIM={A:(-4.083,.326),S:(-4.083,.393),V:(-3.78,.313),CV:(-3.689,.271)}
def describe(catalog):
    changes={
        'cargo':('Cargo','A sealed Blackline freighter with a low four-rotor deck and short twin fins.'),
        'cargotail':('Twin fins','Short tapered stern with two small canted fins.'),
        'cargowings':('Side rails','Low-profile flank fairings with recessed service strips.'),
        'cargorotor':('Quad deck','Two integrated crosswings and a flush three-fan service deck.'),
        'nightfreight':('Nightfreight','A high bridge carries an underslung ribbed freight container.'),
        'nightfreightrotor':('Yard mast','A braced single mast with a three-blade industrial head.'),
        'lifter':('Lifter','Ribbed cargo cabin with reinforced doors and a squared rear ramp.'),
        'liftertail':('Load ramp','A short armoured rear ramp with reinforced side posts.'),
        'lifterwings':('Sponsons','Long lower cargo pods with protective side rails.'),
        'lifterrotor':('Tandem lift','Two separate tapered housings carry staggered three-blade heads.'),
        'liftergear':('Twin truck','A central nose fork and two rear legs carry twin tyres.')}
    for slot in catalog['slots']:
        for p in slot['parts']:
            if p['id'] in changes:p['name'],p['description']=changes[p['id']]
            if p['id']=='liftergear':p['wheelCount']=6
            if p['id'] in ('lifterrotor','cargorotor'):p['parents']=['core','cab']

# Derived from the Kit02 freight body, Mk III stations and the Blackline Cargo
# table. Keep the two mating rings exact, then return to the maker profile.
ROWS={
 S:[(4.95,.748,-.433,.239),(4.73,.923,-.627,.797),(4.18,1.116,-.794,1.148),(3.22,1.21,-.812,1.274),
    (2.28,1.118,-.66,1.296),(1.22,.95,-.18,1.13),(.65,.905,.04,1.265),(.041,.884,.067,1.123),
    (-1.69,.926,.014,1.083),(-2.6,.829,-.008,.97),(-3.42,.62,-.008,.77),(-4.14,.36,.105,.613),
    (-4.8,.229,.191,.532),(-5.121,.166,.481,.866),(-5.35,.142,.699,1.083)],
 CV:[(4.25,.621,-.812,.21),(4.06,.817,-1.03,.691),(3.739,.948,-1.113,1.069),(3.006,1.032,-1.12,1.22),
     (2.187,1.067,-1.122,1.252),(1.17,1.121,-1.142,1.285),(.21,1.139,-1.163,1.334),
     (-1.771,1.119,-1.163,1.326),(-2.55,.984,-1.039,1.127),(-3.27,.691,-.162,.831),
     (-3.668,.653,-.029,.793),(-3.991,.54,.099,.696),(-4.058,.511,.138,.659)],
 V:[(z,w*.853,lo-.11,hi*.898) for z,w,lo,hi in blackline.STATIONS['cargo'] if z> -2.41]
     +[(-3.13,.762,-.162,.946),(-3.782,.627,-.019,.718),(-4.2,.437,.118,.569),(-4.493,.268,.181,.471)]}
def shell(brand):
    rows=ROWS[brand]
    tracks=[skin.Track(*[(r[0],r[k]) for r in rows]) for k in (1,2,3)]
    def outline(z):
        w,lo,hi=(t(z) for t in tracks)
        # Keep the shoulder inboard of the shared exhaust outlet.
        relief=max(0,1-((z+2.67)/.69)**2)**2
        h=hi-lo
        if brand==S:
            pts=[(0,hi),(.651*w,hi),(w,lo+.593*h),(.765*w,lo),(0,lo)]
        elif brand==CV:
            pts=[(0,hi),(.714*w,hi),(.935*w,hi-.119*h),(w,lo+.19*h),(.793*w,lo),(0,lo)]
        else:
            pts=[(0,hi),(.72*w,hi),(.898*w,hi-.068*h),(.991*w,lo+.694*h),
                 (w,lo+.479*h),(.841*w,lo+.106*h),(.611*w,lo),(0,lo)]
            pts=skin.rounded(pts,[0,.095,.061,.044,.072,.069,.065,0],arc=5)
        half=skin.resample(np.array(pts),32,.138)
        for pt in half:
            pt[0]*=1-.28*relief*max(0,min(1,(pt[1]-.39)/.42))
        half=seams.blend_section(half,z,.13)
        return np.concatenate((half,half[-2:0:-1]*np.array((-1.,1.))))
    s=skin.Skin(C('hull'))
    s.build(None,rows[0][0],rows[-1][0],outline_at=outline,step=.058,tolerance=.0034)
    return s

def seam(s,points,w=.016,role='carbon',closed=False):
    s.band('side',points,w,C(role),closed=closed,facing=.35)

def plate(s,z,y,w,h,swatch='hull_dark'):
    panel=skin.round_rect(z,y,w*.5,h*.5,.034)
    s.paint('side',panel,C(swatch),facing=.41)
    seam(s,panel,.019,'carbon',True)

def window(s,shape):
    s.paint('side',skin.offset(shape,.029),C('carbon'),facing=.264)
    s.paint('side',shape,C('glass'),facing=.264)

def cargo_skin(s):
    # Blackline's continuous visor, top wedge, broken equipment-bay lines
    # and short hazard block on the taper are all cut into the actual skin.
    s.paint('side',[(4.6,-1.51),(4.6,.123),(3.78,.227),(1.382,.047),(-4.6,.108),(-4.6,-1.5)],C('hull_dark'))
    window(s,[(4.23,.418),(3.938,.318),(2.09,.299),(1.942,.548),(2.012,1.162),(4.151,1.339)])
    s.paint('top',[(0,4.127),(.39,3.387),(.644,2.211),(0,1.946)],C('glass'),facing=.36)
    seam(s,[(4.17,.387),(3.881,.294),(2.072,.276)],.027,'green')
    seam(s,[(1.889,.444),(1.889,1.12)],.03,'paint')
    for h in [.128,.596]:
        seam(s,[(1.565,h),(1.012,h),(.894,h+.126),(-.268,h+.126),(-.36,h),(-3.197,h)])
    for z in (1.156,.104,-1.21,-2.116):
        seam(s,[(z,-.816),(z,-.28),(z+.19,-.087),(z+.19,.748),(z,.932),(z,1.55)])
        plate(s,z-.193,-.259,.522,.212)
    for z,y in ((3.37,-.112),(1.052,.884),(-.782,.825),(-2.576,.462)):
        shape=[(z-.38,y-.115),(z+.2,y-.115),(z+.377,y+.116),(z-.19,y+.116)]
        seam(s,shape,.022,'carbon',True)
        s.vents('side',(z,y),(.429,.14),5,C('carbon'),angle=.48,facing=.39)
    for k in range(6):
        y=.084+k*.076
        seam(s,[(-4.077,y),(-3.849,y+.105)],.055,'paint')
    seam(s,[(-3.378,.032),(-3.378,.795)],.027,'gunmetal')

def freight_skin(s):
    s.paint('side',[(5.08,-1.1),(5.08,-.106),(3.698,.102),(2.437,.14),(1.53,-.046),(1.53,-1.1)],C('hull_dark'))
    window(s,[(2.318,.203),(3.769,.143),(4.824,.248),(4.784,.621),(3.76,.673),(2.459,.742)])
    seam(s,[(3.666,.157),(3.467,.691)],.078,'carbon')
    seam(s,[(4.466,.177),(4.278,.691)],.071,'carbon')
    seam(s,[(2.348,.79),(3.901,.708),(4.753,.647)],.084,'gunmetal')
    plate(s,2.118,.339,.306,.628,'hull_dark')
    plate(s,2.118,.33,.181,.454,'gunmetal')
    seam(s,[(2.458,.088),(3.843,.035),(4.223,-.157)],.028)
    for z in (2.38,4.153,-2.818):
        seam(s,[(z,-.591),(z,.057),(z-.12,.241),(z-.12,1.321)])
    for z in (-3.999,-4.115):seam(s,[(z,.175),(z-.122,.701)],.054,'paint')
    s.paint('side',[(-3.26,-.197),(-3.26,.145),(-4.912,.299),(-5.34,.847),(-5.34,-.197)],C('hull_dark'))

def corvid_skin(s):
    s.paint('side',[(4.35,-1.4),(4.35,-.803),(2.4,-.876),(-3.017,-.94),(-3.017,-1.4)],C('hull_dark'))
    # Kit02's solid brow sits over a recessed, sharply raked windscreen.
    s.paint('side',[(4.337,.036),(3.901,.094),(2.517,.514),(2.496,1.318),(4.337,1.318)],C('gunmetal'))
    s.paint('side',[(4.337,.114),(3.938,.201),(2.648,.556),(2.69,1.061),(4.271,1.149)],C('glass'))
    s.band('top',[(0,4.173),(0,2.544)],.101,C('gunmetal'),facing=.31)
    for z in (3.879,3.314,2.893,2.14):
        seam(s,[(z,-.891),(z,-.096),(z+.058,.236)])
    plate(s,2.207,-.121,.454,1.27,'hull')
    plate(s,2.22,.215,.281,.373,'glass')
    for z in (1.284,.493,-.298,-1.091,-1.883,-2.549):
        seam(s,[(z,-1.166),(z,.026),(z-.059,.136),(z-.059,1.208)],.028)
    for y in (-.798,-.273,.653):
        seam(s,[(1.449,y),(-2.586,y)],.023)
    for n,z in enumerate((.914,.137,-.686,-1.458,-2.18)):
        plate(s,z,.418,.237,.281,'hot' if n in (0,3) else 'glass')
        plate(s,z,-.028,.527,.276,'hull' if n%2 else 'hull_dark')
    for z in (-2.736,-3.804):
        seam(s,[(z,-.813),(z-.181,.877)],.08,'paint')
    plate(s,-3.845,.421,.225,.311)
    for k in range(4):
        seam(s,[(-3.801,.082+k*.116),(-3.702,.164+k*.116)],.054,'paint')

def hull(brand):
    b=Builder()
    if brand==A:
        legacy.halo(b)
        for v in b.bm.verts:
            if v.co.z< -3.23:
                t=min(1,(-v.co.z-3.23)/.877)
                v.co.x*=1-.19*t
                v.co.y=.337+(v.co.y-.337)*(1-.175*t)
        return b
    s=shell(brand)
    {V:cargo_skin,S:freight_skin,CV:corvid_skin}[brand](s)
    detail.panel_lines(s,True)
    s.into(b)
    b.snapshot_surface()
    if brand==S:
        freight_armour(b)
        # The rail container hangs from two longitudinal frames, as on Mk III.
        b.raw_loft([chamfer_ring(z,w,h,.099,y=-.492) for z,w,h in
                   ((1.032,1.364,1.229),(.924,1.559,1.363),(-2.504,1.559,1.363),(-2.698,1.368,1.186))],
                   C('hull_dark'),cap_back=C('gunmetal'))
        for side in [-1,1]:
            for y in (-1.107,.074):
                b.box((side*.762,y,-.792),(.102,.122,3.537),C('gunmetal'))
            for n in range(9):
                z=.843-n*.408
                b.box((side*.79,-.527,z),(.049,1.12,.076),C('hull'))
            for z in (-2.339,.743):
                b.box((side*.813,-.526,z),(.069,1.087,.102),C('metal'))
            b.box((side*.812,-.801,-.426),(.079,.265,1.257),C('gunmetal'))
            for k in range(4):b.box((side*.856,-.798,-.816+k*.138),(.013,.086,.068),C('paint'))
            b.lay((side*.37,4,3.187),(0,-1,0),(.097,.521,.433),C('gunmetal'),embed=.037)
    if brand==V:
        for side in (-1,1):
            for z in (3.362,2.669,2.097,-.164):
                b.lay((side*3,-.148,z),(-side,0,0),(.031,.052,.33),C('gunmetal'),embed=.016)
            b.lay((side*3,.231,2.624),(-side,0,0),(.073,.203,1.601),C('hull_dark'),embed=.036)
            b.lay((side*3,.179,2.469),(-side,0,0),(.102,.025,1.227),C('green'),embed=.046)
    if brand==CV:
        transport_plates(b)
        for side in (-1,1):
            for z in (1.284,-2.324):
                b.lay((side*3,.162,z),(-side,0,0),(.097,1.11,.077),C('gunmetal'),embed=.043)
            for z in (.914,-.686,-1.458):
                b.lay((side*3,-.015,z),(-side,0,0),(.046,.046,.233),C('steel'),embed=.021)
        b.box((0,.419,-4.045),(.935,.43,.073),C('hull_dark'))
        for y in (.293,.412,.531):b.box((0,y,-4.083),(.793,.044,.052),C('metal'))
    for side in [-1,1]:
        dims={CV:[(.163,-.578),(.412,-.578)],S:[(.453,-.105)],V:[(.173,.226)]}
        for x,y in dims[brand]:
            b.lay((side*x,y,6),(0,0,-1),(.071,.119,.116),C('carbon'),forward=(0,1,0),embed=.033)
            b.lay((side*x,y,6),(0,0,-1),(.065,.046,.087),C('green' if brand==V else 'hot'),
                  forward=(0,1,0),embed=.017,lift=.003)
    return b

def tail(brand):
    b=Builder()
    if brand==S:legacy._tail_duct(b,'nightfreight_mk3')
    elif brand==A:legacy.halo_tail(b,None)
    elif brand==V:
        for side in (-1,1):
            arcus._surface(b,(side*.325,.411,-3.842),(side*.837,1.386,-4.265),.494,.329,.151,C('hull_dark'),
                           rows=5,bands=[C('gunmetal'),None,None,None,C('hull')])
    elif brand==CV:
        for side in (-1,1):
            b.box((side*.468,.428,-4.015),(.079,.483,.105),C('gunmetal'))
            for y in (.321,.526):b.box((side*.469,y,-4.073),(.045,.055,.021),C('hot'))
    return b

def casing(b,rows,role='hull',corner=.28,top=.91,bands=None):
    b.raw_loft([chamfer_ring(z,w,h,corner,x=x,y=y,top_scale=top) for z,x,y,w,h in rows],
               C(role),swatches=[C(c) if c else None for c in bands] if bands else None)

def bolt(b,x,y,z,r=.034):
    b.cylinder((x-.025,y,z),(x+.016,y,z),r,C('metal'),segments=6,cap_end=C('gunmetal'))

def pedestal(b,z,rows):
    # Cross sections in horizontal planes, ordered from the roof up.
    b.raw_loft([[(x,h,z+dz) for x,dz,_ in chamfer_ring(0,w,d,.36)]
                for h,w,d in rows],C('hull'),swatches=[C('hull_dark'),None,C('gunmetal')])

def rotor(brand):
    b=Builder()
    b.discs=[]
    if brand==V:
        casing(b,[(-1.49,0,1.562,.715,.217),(-2.376,0,1.562,.788,.453),(-2.755,0,1.435,.73,.344)],'hull',.45)
        # Flush fairing occupies the centre of the roof. A shallow notch in each
        # crosswing clears the paired outlet beds at their common upper bound.
        casing(b,[(2.778,0,1.234,.75,.609),(1.552,0,1.378,.836,.462),(1.193,0,1.349,.828,.539),
                  (.328,0,1.305,.848,.677),(-1.611,0,1.298,.842,.631),
                  (-2.394,0,1.257,.831,.592),(-2.882,0,1.202,.805,.423)],
               'hull',.62,.9)
        for z in (.768,-.152,-1.072):
            b.lathe((0,1.533,z),(0,1,0),[(0,.294),(.101,.306),(.124,.273),(.124,.225),(.092,.216)],
                    C('hull_dark'),segments=28,cap_end=C('carbon'))
            first=len(b.bm.verts)
            arcus._fan(b,(0,1.648,z),(0,1,0),.214,9,C('gunmetal'),hub=.051,chord=.048)
            for v in list(b.bm.verts)[first:]:
                if v.co.y>1.655:v.co.y=1.655+(v.co.y-1.655)*.112
            b.box((.266,1.654,z),(.029,.018,.102),C('green'))
        for side in [-1,1]:
            for z in (2.18,-2.22):
                aft=z<0
                sections=[]
                # Thick continuous shoulder profiles flowing out to the bearings.
                for x,y,d,h,dz in [(0,1.519,1.538,.398,.097),(.584,1.532,1.561,.393,.074),
                    (.808,1.57,1.552,.355,.029),(1.53,1.627,1.476,.317,0),
                    (2.43,1.674,1.284,.277,0),(2.856,1.671,1.029,.237,0),(3.174,1.66,.558,.149,-.108)]:
                    if aft:y+=.18
                    elif x<1.52:y+=.068
                    sections.append([(side*x,y+dy,z+dz+u) for u,dy,_ in chamfer_ring(0,d,h,.69)])
                b.raw_loft(sections,C('hull'),swatches=[None,None,None,None,C('hull_dark'),None])
                y=1.66+(.18 if aft else 0)
                x=side*2.78
                b.lathe((x,y-.095,z),(0,1,0),[(0,.176),(.168,.233),(.22,.172),(.259,.099)],
                         C('gunmetal'),segments=18)
                for k in range(3):
                    b.box((side*(2.019+.084*k),y+.127,z+.019),(.033,.021,.384),C('carbon'))
        b.snapshot_surface()
        for side in (-1,1):
            for f in (2.18,-2.22):
                for x in (1.763,2.388):
                    b.lay((side*x,4,f),(0,-1,0),(.024,.018,1.121),C('gunmetal'),embed=.013)
                for j in range(4):
                    b.lay((side*1.253,4,f-.209+j*.125),(0,-1,0),(.029,.058,.378),C('carbon'),
                          forward=(side,0,.23),embed=.021)
        for side in [-1,1]:
            for z in (2.18,-2.22):
                hardware.head(b,side*2.78,1.786+(.18 if z<0 else 0),z,2.031,3,26*side)
        return b
    if brand==CV:
        # Two cheek-sided tapered towers, tied to the roof by a low spine.
        casing(b,[(2.984,0,1.177,.728,.682),(1.583,0,1.257,.842,.541),
                  (1.414,0,1.302,.828,.524),(.317,0,1.297,.828,.605),
                  (-2.432,0,1.205,.823,.566),(-2.965,0,1.106,.828,.468)],'hull_dark')
        for side in [-1,1]:
            b.cylinder((side*.409,1.551,1.941),(side*.409,1.496,-2.1),.04,C('steel'),segments=8)
        for z,t in [(2.425,1.977),(-2.457,2.507)]:
            base=1.363 if z>0 else 1.097
            pedestal(b,z,[(base,.821,1.12),(base+.102,.826,1.223),(t-.079,.759,.839),(t,.683,.781)])
            for side in [-1,1]:
                b.cylinder((side*.472,base+.062,z+.344),(side*.318,t-.084,z+.283),.041,C('gunmetal'),segments=8)
            b.cylinder((0,t-.072,z),(0,t+.317,z),.151,C('metal'),segments=14)
            b.cylinder((0,t+.171,z),(0,t+.245,z),.187,C('gunmetal'),segments=14)
            hardware.head(b,0,t+.231,z,2.339 if z>0 else 2.394,3,14 if z>0 else 69)
        b.snapshot_surface()
        for side in [-1,1]:
            for k in range(6):
                b.lay((side*3,1.551+k*.099,-2.494),(-side,0,0),(.029,.056,.325),C('paint'),
                      forward=(0,.37,1),embed=.018)
        return b
    # Braced Switchyard column with a broad cast footing and recessed bearing.
    z=.568
    pedestal(b,z,[(.874,.822,1.305),(1.294,.84,1.445),(1.531,.781,1.208),(1.63,.645,.893)])
    b.lathe((0,1.467,z),(0,1,0),[(0,.342),(.203,.348),(.246,.261,C('steel')),
            (.582,.245),(.625,.299,C('metal')),(.681,.298),(.728,.199,C('carbon'))],
            C('gunmetal'),segments=14)
    for side in (-1,1):
        for end in (-1,1):
            b.cylinder((side*.422,1.329,z+end*.555),(side*.159,2.058,z+end*.153),.052,C('steel'),segments=8)
    hardware.head(b,0,2.147,z,5.361,3,17)
    return b

def wings(brand):
    b=Builder()
    if brand==S:
        # Tapered side armour over a continuous black spar with recessed grilles.
        casing(b,[(1.473,1.278,.168,1.29,.752),(1.206,1.347,.151,1.496,.974),
                  (-1.669,1.354,.163,1.535,.981),(-2.006,1.375,.142,1.192,.69)],'hull_dark')
        for z0,z1,reach in [(1.475,.533,2.384),(.501,-.94,2.601),(-.975,-2.003,2.339)]:
            casing(b,[(z0,1.772,.162,.763,.822),(z0-.129,1.821,.147,2*(reach-1.821),1.058),
                      (z1+.132,1.821,.147,2*(reach-1.821),1.058),(z1,1.761,.172,.868,.765)],
                   'hull',.32,.869,['gunmetal',None,'hull_dark'])
            mid=(z0+z1)/2
            if z0==.501:
                shoulder_plate(b,reach,mid)
                continue
            b.box((reach-.021,.126,mid),(.096,.503,z0-z1-.34),C('gunmetal'))
            b.box((reach+.029,.12,mid),(.026,.417,z0-z1-.401),C('carbon'))
            for k in range(5):
                b.box((reach+.041,.12,mid+(k-2)*(z0-z1-.494)/5),(.052,.322,.056),C('hull_dark'),rotation=rot_x(-19))
            for level in (-.132,.369):
                for d in (-1,1):bolt(b,reach+.028,level,mid+d*(z0-z1-.409)/2)
        for y in (.484,-.189):
            b.box((1.779,y,1.476),(.562,.075,.054),C('gunmetal'))
        b.box((1.784,.137,1.479),(.672,.522,.073),C('carbon'))
        for n in range(4):b.box((1.784,.324-.122*n,1.521),(.576,.039,.066),C('gunmetal'))
        for k in range(3):
            b.box((1.793,.05+k*.087,1.564),(.041,.054,.014),C('hot'))
        return b
    if brand==CV:
        casing(b,[(1.449,1.014,-.425,.905,.296),(1.258,1.153,-.487,1.27,.652),
                  (-1.789,1.153,-.487,1.27,.652),(-2.002,1.133,-.426,1.061,.385)],'hull_dark')
        casing(b,[(1.451,1.511,-.495,.517,.416),(1.297,1.525,-.479,.808,.809),
                 (-1.739,1.525,-.479,.808,.809),(-2.037,1.469,-.435,.525,.541)],'hull',.411,1,
                 ['gunmetal',None,'hull_dark'])
        for z in (-1.504,.867):
            b.box((1.931,-.494,z),(.06,.498,.398),C('hull_dark'))
            b.box((1.968,-.491,z),(.035,.344,.268),C('gunmetal'))
        for z in (.237,-.716):
            b.box((1.935,-.667,z),(.047,.103,.798),C('carbon'))
            b.box((1.964,-.665,z),(.028,.028,.678),C('red'))
        b.cylinder((1.515,-.425,1.311),(1.515,-.425,1.478),.213,C('gunmetal'),segments=14,cap_end=C('hot'))
        for k in range(4):
            b.box((1.67,-.1,.941-k*.758),(.213,.068,.586),C('gunmetal'))
        return b
    casing(b,[(1.526,.989,.212,.613,.237),(1.205,1.052,.151,1.01,.496),
              (-1.49,1.01,.182,1.04,.482),(-2.01,.917,.197,.779,.322)],'hull_dark',.57,.817)
    casing(b,[(1.52,1.19,.175,.304,.286),(.968,1.279,.212,.687,.549),(-1.455,1.279,.238,.673,.48),
              (-1.985,1.116,.302,.473,.298)],'hull',.51,.826)
    for z in (1.027,.149,-1.202):
        b.box((1.597,.202,z),(.063,.153,.368),C('carbon'))
        b.box((1.635,.184,z),(.034,.057,.211),C('paint'))
        b.box((1.636,.236,z+.043),(.029,.019,.117),C('green'))
    return b

def boost(brand):
    b=Builder()
    # Cartridge outlet remains in the exact M4 socket, independent of nacelle.
    x,y,z=1.191,1.131,-2.527
    b.cylinder((x,y,z+.24),(x,y,z-.059),.215,C('gunmetal'),segments=16)
    casing(b,[(1.275,.91,1.01,.803,.267),(-1.877,.91,1.03,.795,.285)],'hull_dark')
    if brand==S:
        casing(b,[(1.416,1.346,1.066,.96,.533),(1.206,1.363,1.093,1.176,.681),
                (-1.954,1.349,1.09,1.142,.648),(z,1.191,y,.517,.446)],'hull',.262,.897,
                ['hull_dark',None,'gunmetal'])
        b.box((1.346,1.067,1.42),(.763,.393,.056),C('carbon'))
        for i in range(7):b.box((1.078+.09*i,1.079,1.462),(.043,.317,.074),C('gunmetal'))
        for d in (1.025,-1.131):
            b.box((1.93,1.083,d),(.052,.286,.125),C('paint'))
        for j in range(6):
            b.box((1.39,1.437,.417-.149*j),(.515,.035,.074),C('carbon'))
        b.tube([(1.86,1.054,-1.232),(2.023,1.013,-1.352),(2.02,.962,-1.766),(1.819,.926,-2.002)],.052,C('metal'),segments=8)
        for d in (.917,-.892,-1.656):
            casing(b,[(d,1.362,1.089,1.213,.723),(d-.133,1.362,1.09,1.217,.723)],'gunmetal',.235)
        for k in range(4):
            b.box((1.937,1.056,-.497-.079*k),(.04,.253,.043),C('paint'),rotation=rot_x(-17))
        b.box((1.927,1.069,.216),(.048,.342,1.023),C('hull_dark'))
        for k in range(7):b.box((1.951,1.062,.566-.115*k),(.067,.206,.059),C('steel'),rotation=rot_x(-26))
    elif brand==CV:
        casing(b,[(1.283,1.24,1.115,.69,.629),(.982,1.238,1.093,.809,.776),
                (-1.506,1.212,1.077,.844,.743),(-2.214,x,y,.666,.579),(z,x,y,.412,.407)],
               'hull',.588,.977,['gunmetal',None,'hull_dark','metal'])
        b.lathe((1.24,1.115,1.146),(0,0,1),[(0,.312),(.169,.334),(.266,.293),(.287,.245),(.151,.229)],
                 C('gunmetal'),segments=18,cap_end=C('carbon'))
        arcus._fan(b,(1.24,1.115,1.392),(0,0,1),.242,11,C('metal'),hub=.082,chord=.057)
        b.cylinder((1.24,1.115,1.356),(1.24,1.115,1.451),.064,C('hot'))
        b.snapshot_surface()
        for row in (-.086,.068):
            for n in range(7):
                b.lay((4,1.078+row,.552-.124*n),(-1,0,0),(.033,.079,.062),C('carbon'),embed=.019)
        for s in [-1,1]:
            b.lay((4,1.09+s*.071,-.891),(-1,0,0),(.043,.057,.216),C('paint'),forward=(0,s*.647,1),embed=.026)
    else:
        casing(b,[(1.379,1.069,1.081,.504,.246),(.822,1.065,1.051,.846,.431),
                (-1.493,1.077,1.037,.814,.498),(-2.18,1.124,1.093,.631,.387),(z,x,y,.408,.321)],
               'hull',.641,.84,['hull_dark',None,None,'gunmetal'])
        b.snapshot_surface()
        for d in (.563,-.808):
            for n in range(5):
                b.lay((3,1.018,d-n*.082),(-1,0,0),(.033,.154,.047),C('carbon'),forward=(0,.694,1),embed=.023)
    return b

def gear(brand):
    b=Builder()
    for front,z in [(True,2.967),(False,-2.456)]:
        for side in ([0] if brand==CV and front else [-1,1]):
            r=.236 if brand==CV else .189
            floor=-1.763 if brand==CV else -1.61
            top=Vector((side*(.397 if front else .38),-.423 if front else .178,z))
            foot=Vector((side*(.683 if brand==V else 1.032),floor+r,z-.116))
            mechanical._strut(b,top,foot,.086 if brand==CV else .065)
            b.cylinder(top+Vector((0,0,.199)),foot.lerp(top,.141),.038,C('steel'),segments=8)
            for d in ([-.13,.13] if brand==CV else [0]):
                mechanical._wheel(b,foot+Vector((d,0,0)),r,.147 if brand==CV else .125)
            if brand==CV:b.cylinder(foot-Vector((.164,0,0)),foot+Vector((.164,0,0)),.061,C('gunmetal'))
    return b

BUILDERS=dict(tail=tail,rotor=rotor,wings=wings,gear=gear,boost=boost)


def freight_armour(b):
    # A hard brow, a recessed bridge and an armoured chin create distinct steps
    # in the cab silhouette even without the paint and the position lamps.
    casing(b,[(4.882,0,.666,1.452,.112),(4.641,0,.829,1.907,.213),
              (4.222,0,1.068,1.961,.191),(3.71,0,1.134,1.788,.218)],
           'hull',.21,.88,['gunmetal',None,'hull_dark'])
    casing(b,[(5.117,0,-.156,1.329,.506),(4.943,0,-.19,1.849,.734),
              (4.374,0,-.243,2.201,.767),(4.009,0,-.317,1.971,.625)],
           'hull_dark',.313,.91,['gunmetal',None,'hull'])
    b.box((0,-.182,5.106),(.681,.372,.078),C('carbon'))
    for k in range(6):
        b.box((-.264+.105*k,-.182,5.151),(.042,.309,.041),C('metal'))
    for side in (-1,1):
        b.box((side*.496,-.161,5.114),(.214,.152,.056),C('carbon'))
        b.box((side*.496,-.157,5.151),(.164,.062,.031),C('hot'))
        casing(b,[(4.681,side*.804,-.197,.444,.371),(4.017,side*.996,-.251,.534,.541),
                  (3.371,side*1.127,-.248,.418,.644),(2.336,side*1.111,-.237,.397,.563),
                  (2.043,side*.973,-.248,.343,.4)],'hull',.308,.87,['gunmetal',None,None,'hull_dark'])
        for j in range(4):
            b.lay((side*3,.995,4.261-j*.105),(-side,0,0),(.032,.16,.048),C('paint'),
                  forward=(0,.29,1),embed=.022)
        for dz in (2.586,3.336):
            b.box((side*1.305,-.248,dz),(.068,.31,.443),C('gunmetal'))
            for j in range(4):
                b.box((side*1.344,-.248,dz+.127-j*.086),(.037,.187,.048),C('carbon'),rotation=rot_x(-18))
        for dz in (2.269,2.931,3.763):
            b.cylinder((side*1.093,-.234,dz),(side*1.341,-.234,dz),.053,C('steel'),segments=6,cap_end=C('carbon'))
        for n in range(4):
            b.lay((side*4,1.022,3.404-.134*n),(-side,0,0),(.045,.251,.066),C('gunmetal'),embed=.026)
        b.lay((side*4,.827,3.204),(-side,0,0),(.084,.094,1.841),C('hull_dark'),embed=.067)
        b.lay((side*4,.852,3.18),(-side,0,0),(.093,.082,1.616),C('hull'),embed=.046)
        b.tube([(side*.682,.841,4.338),(side*.715,1.083,4.225),(side*.713,1.182,3.802),
                (side*.68,1.031,3.718)],.033,C('metal'),segments=8)
        for j in range(5):
            b.lay((side*4,.309,-4.128+j*.091),(-side,0,0),(.036,.062,.032),C('metal'),embed=.021)
    b.box((0,-.512,4.718),(1.283,.213,.554),C('gunmetal'))

def shoulder_plate(b,x,z):
    # Inset rail insignia on a bevelled outer shield. Flanking vents stay recessed.
    b.box((x-.016,.124,z),(.169,.746,1.076),C('hull_dark'))
    b.box((x+.067,.131,z),(.057,.651,.982),C('hull'))
    for d in [-.414,.414]:
        for y in (-.112,.364):bolt(b,x+.099,y,z+d)
    b.box((x+.097,.145,z),(.033,.474,.578),C('gunmetal'))
    for d in (-.146,0,.146):
        b.box((x+.118,.144,z+d),(.02,.302 if d else .393,.073),C('paint'),rotation=rot_x(-21))
    for i in range(6):
        b.box((x+.037,-.177,z-.297+i*.112),(.035,.062,.066),C('metal'),rotation=rot_x(-31))
    for u in [-.517,.517]:
        b.cylinder((x-.121,-.183,z+u),(x-.121,.443,z+u),.064,C('gunmetal'),segments=8)
        b.cylinder((x-.121,.043,z+u),(x-.121,.132,z+u),.068,C('paint'),segments=8)

def transport_plates(b):
    for side in (-1,1):
        for n in range(5):
            b.lay((side*3,.861,.872-n*.652),(-side,0,0),(.092,.138,.374),C('carbon'),embed=.043)
        for level in (-.887,.758):
            b.lay((side*3,level,-.347),(-side,0,0),(.067,.066,3.076),C('gunmetal'),embed=.041)
        for z in (1.318,-1.845,-2.264):
            for y in (.279,.51,.691):
                b.lay((side*3,y,z),(-side,0,0),(.083,.04,.048),C('steel'),embed=.019)
        b.lay((side*3,-.257,3.307),(-side,0,0),(.081,.433,.426),C('gunmetal'),embed=.048)
        for n in range(4):
            b.lay((side*3,-.236,3.139+.102*n),(-side,0,0),(.091,.289,.037),C('carbon'),embed=.046)
        b.lay((side*3,-.108,2.214),(-side,0,0),(.054,.051,.181),C('steel'),embed=.026)
        b.lay((side*3,-.111,3.722),(-side,0,0),(.047,.057,.217),C('paint'),embed=.021)

