"""M4 skins and hardware. Same absolute sockets as V8, +Z forward and +Y up."""
from mathutils import Vector
import numpy as np
from forms import skin, seams, detail, mechanical, arcus, hardware
from forms.materials import C
from forms.geo import Builder, chamfer_ring, rot_x
import legacy, forge_parts
from panels import flank

A,S,CV,V='Arcus','Switchyard','Corvid','Vanta'
REBUILD={A:{'cab','core','tail'},S:{'cab','core','tail','wings','rotor','boost'},
         CV:{'cab','core','tail','wings','rotor','gear','boost'},V:{'cab','core','tail','wings','rotor','gear','boost'}}
TRIM={A:(-4.083,.326),S:(-4.083,.393),V:(-4.021,.286),CV:(-3.968,.225)}
COLOURS=dict(Switchyard=['404c42','23292a','d29b4b','0d181b'],
             Corvid=['535e55','252e30','d7ab55','101c22'],
             Vanta=['212834','10161c','ddb457','0a141a'])

def configure():
    from families import FAMILIES
    seams.configure(dict(FAMILIES['lifter'],sections=[(1.22,-1.17,1.304),(.948,-.569,1.063)]))
    # The common section follows the cargo box. Continue the shoulder and
    # the two lower longerons through the join without a rounded neck.
    seams.joints[1.57]=[(0,1.304),(.638,1.304),(.852,1.245),(1.114,.699),
                        (1.205,.133),(1.22,-.563),(.987,-1.083),(.723,-1.17),(0,-1.17)]
    seams.spans[1.57]=1.42

def describe(catalog):
    changes={
        'cargo':('Cargo','A sealed Blackline freighter with a low four-rotor deck and swept twin fins.'),
        'cargotail':('Twin fins','Extended tapered stern with two swept, canted fins.'),
        'cargowings':('Side rails','Low-profile flank fairings with recessed service strips.'),
        'cargorotor':('Quad deck','Two integrated crosswings and a flush three-fan service deck.'),
        'nightfreight':('Nightfreight','A high bridge carries an underslung ribbed freight container.'),
        'nightfreightrotor':('Yard mast','A braced single mast with a three-blade industrial head.'),
        'lifter':('Lifter','Ribbed cargo cabin with reinforced doors and a squared rear ramp.'),
        'liftertail':('Load ramp','A deep armoured rear ramp with reinforced side posts.'),
        'lifterwings':('Sponsons','Long lower cargo pods with protective side rails.'),
        'lifterrotor':('Tandem lift','Two separate tapered housings carry staggered three-blade heads.'),
        'liftergear':('Twin truck','A central nose fork and two rear legs carry twin tyres.')}
    for slot in catalog['slots']:
        for p in slot['parts']:
            if p['id'] in changes:p['name'],p['description']=changes[p['id']]
            if p['id']=='liftergear':p['wheelCount']=6
            if p['id'] in ('lifterrotor','cargorotor'):p['parents']=['core','cab']

# Switchyard Mk III longitudinal stations, with a tapered cargo adapter.
FREIGHT=[(4.95,.748,-.433,.239),(4.73,.923,-.627,.797),(4.18,1.048,-.811,1.148),(3.22,1.113,-.985,1.25),
    (2.28,1.172,-1.115,1.284),(1.22,1.223,-1.165,1.309),(.65,1.23,-.83,1.321),(.041,1.244,.014,1.33),
    (-1.69,1.172,.014,1.232),(-2.39,.997,-.203,1.164),(-2.78,.97,-.552,1.125),(-3.23,.948,-.569,1.063),(-3.61,.754,-.325,.894),(-4.21,.379,.081,.641),
    (-4.8,.229,.191,.532),(-5.121,.166,.481,.866),(-5.35,.142,.699,1.083)]

def freight_body():
    rows=FREIGHT
    tracks=[skin.Track(*[(r[0],r[k]) for r in rows]) for k in (1,2,3)]
    def outline(z):
        w,lo,hi=(t(z) for t in tracks)
        # Keep the shoulder inboard of the shared exhaust outlet.
        relief=max(0,1-((z+2.67)/.69)**2)**2
        pts=[(0,hi),(.651*w,hi),(w,lo+.593*(hi-lo)),(.765*w,lo),(0,lo)]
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
    if brand in (CV,V):
        b=forge_parts.shell(brand)
        b.snapshot_surface()
        for d in (-1,1):
            if brand==V:
                flank(b,d,[(4.147,-.255,-.159),(3.776,-.438,-.098),(3.177,-.476,.018),
                          (2.274,-.433,.046),(1.664,-.297,.038)],'hull_dark',.067,edge=.031)
                flank(b,d,[(3.921,-.257,-.193),(3.611,-.308,-.17),(2.653,-.211,-.081),
                           (2.335,-.139,-.065)],'carbon',.079,edge=.012)
                flank(b,d,[(3.827,-.241,-.203),(3.571,-.236,-.188),(2.968,-.177,-.138)],
                      'green',.094,edge=.005)
                for i in range(3):
                    z=1.818+.096*i
                    flank(b,d,[(z,-.207,-.059),(z+.05,-.214,-.06)],'gunmetal',.083,edge=.009)
            else:
                # Keep the armoured visor and the original climbing rungs exposed.
                flank(b,d,[(4.243,-.622,-.484),(3.902,-.821,-.306),
                           (3.27,-.864,-.225),(2.855,-.661,-.242)],'hull',.067,edge=.022)
                flank(b,d,[(3.972,-.659,-.483),(3.683,-.692,-.407),(3.19,-.606,-.381)],
                       'gunmetal',.091,edge=.014)
                for i in range(5):
                    z=3.279+i*.106
                    flank(b,d,[(z,-.574,-.442),(z+.057,-.589,-.448)],'carbon',.113,edge=.009)
                for i in range(2):
                    z=2.952+.087*i
                    flank(b,d,[(z,-.568,-.34),(z+.05,-.58,-.34)],'paint',.085,edge=.007)
        return b
    s=freight_body()
    freight_skin(s)
    detail.panel_lines(s,True)
    s.into(b)
    b.snapshot_surface()
    freight_armour(b)
    # The rail container hangs from two longitudinal frames, as on Mk III.
    b.raw_loft([chamfer_ring(z,w,h,.099,y=-.492) for z,w,h in
               ((1.549,1.364,1.344),(1.341,1.559,1.363),(-2.504,1.559,1.363),(-2.698,1.368,1.186))],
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

    for side in (-1,1):
        x,y=.453,-.105
        b.lay((side*x,y,6),(0,0,-1),(.071,.119,.116),C('carbon'),forward=(0,1,0),embed=.033)
        b.lay((side*x,y,6),(0,0,-1),(.065,.046,.087),C('hot'),
              forward=(0,1,0),embed=.017,lift=.003)
    return b

def tail(brand):
    b=Builder()
    if brand in (CV,V):
        # A recessed tongue crosses the otherwise coplanar cargo bulkheads.
        b.box((0,.26,-3.23),(1.41,.81,.128),C('gunmetal'))
    if brand==S:legacy._tail_duct(b,'nightfreight_mk3')
    elif brand==A:legacy.halo_tail(b,None)
    elif brand==V:
        for side in (-1,1):
            arcus._surface(b,(side*.419,.432,-4.371),(side*.93,1.661,-5.123),1.144,.619,.143,C('hull'),
                           rows=8,bands=[C('gunmetal'),C('hull_dark'),None,None,None,None,None,C('dark')])
            casing(b,[(-4.146,side*.448,.57,.216,.172),(-4.887,side*.513,.558,.298,.352),
                      (-5.409,side*.521,.516,.154,.201)],'hull_dark',.51)
            b.box((side*.933,1.665,-5.427),(.062,.033,.469),C('gunmetal'))
            b.box((side*.932,1.672,-5.617),(.065,.041,.088),C('green'))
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
    if brand==CV:return forge_parts.tandem(b)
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
    if brand==CV:return forge_parts.sponson(b)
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
    elif brand==CV:return forge_parts.nacelle(b)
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
            r=.286 if brand==CV else .189
            floor=-1.884 if brand==CV else -1.61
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
                  (3.371,side*1.127,-.248,.418,.644),(2.336,side*1.126,-.237,.397,.563),
                  (1.677,side*1.118,-.249,.228,.439)],'hull',.308,.87,['gunmetal',None,None,'hull_dark'])
        flank(b,side,[(3.972,-.629,-.503),(3.504,-.774,-.566),
                      (2.432,-.874,-.546),(1.625,-.796,-.474)],'gunmetal',.065,edge=.023)
        flank(b,side,[(3.281,-.69,-.633),(2.257,-.763,-.622),(1.756,-.698,-.577)],
              'carbon',.081,edge=.009)
        flank(b,side,[(2.145,-.691,-.646),(1.849,-.665,-.621)],'hot',.099,edge=.005)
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

