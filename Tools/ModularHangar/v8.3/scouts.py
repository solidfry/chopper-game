"""Four planar Scout shells from a common shoulder section. +Z nose, +Y up."""
import numpy as np
from forms import skin,seams
from forms.geo import Builder,chamfer_ring
from forms.materials import C
from panels import flank

A,S,CV,V='Arcus','Switchyard','Corvid','Vanta'
REBUILD={brand:{'core','cab'} for brand in (A,S,CV,V)}
BUILDERS={}
COLOURS={S:['495750','21292c','df974a','0c1c22'],CV:['626e5c','253033','ffad44','10242d'],
         V:['2a3340','10161e','dfaf60','081417']}
# Nose to shoulder. The cab reaches its maximum section at the firewall.
# Z, half beam, keel, roof, height of outer shoulder, flat roof fraction.
CABS={
    A:[(3.74,.108,-.303,-.191,-.231,.22),(3.26,.409,-.464,.124,-.181,.27),
       (2.12,.708,-.637,.612,-.083,.364),(1.24,.776,-.708,.791,.035,.432)],
    S:[(3.59,.344,-.322,.008,-.085,.59),(3.28,.541,-.528,.117,-.061,.622),
       (2.844,.647,-.65,.198,-.013,.658),(1.99,.728,-.715,.781,.094,.681),
       (1.151,.779,-.739,.827,.16,.609)],
    CV:[(3.31,.362,-.361,.077,-.076,.651),(3.072,.546,-.536,.281,-.023,.62),
        (2.384,.691,-.69,.744,.083,.672),(1.724,.754,-.715,.826,.136,.624)],
    V:[(3.97,.166,-.211,-.119,-.151,.34),(3.313,.46,-.426,.185,-.11,.375),
       (2.21,.689,-.598,.508,.026,.44),(1.083,.783,-.717,.825,.159,.478)]}
JOINT=(.50,.884,-.742,.856,.186,.531)
CORES={
    A:[(.02,.951,-.751,.898,.241,.524),(-.486,.921,-.678,.865,.212,.478)],
    S:[(.106,.987,-.757,.902,.222,.56),(-.583,.963,-.714,.9,.199,.566)],
    CV:[(-.12,.969,-.755,.925,.238,.554),(-.525,.937,-.738,.9,.214,.536)],
    V:[(-.162,.949,-.758,.914,.24,.483),(-.561,.916,-.657,.877,.202,.449)]}

def profile(row):
    z,w,lo,hi,ch,r=row
    h=hi-lo
    return [(0,hi),(r*w,hi),((r+.113)*w,hi-.055*h),(.918*w,ch+.089*h),
            (w,ch),(.986*w,ch-.151*h),(.741*w,lo+.078*h),(.522*w,lo),(0,lo)]

def configure():
    seams.joints[.50]=profile(JOINT)

def describe(catalog):
    for p in catalog['slots'][0]['parts']:
        if p['id']=='wisp':p['description']='A lightweight swept shell with a panoramic canopy and quick handling.'

def surface(brand):
    rows=CABS[brand]+[JOINT]+CORES[brand]+[(-1.112,.68,-.532,.687,.126,.474),
                                         (-1.416,.496,-.354,.47,.071,.422)]
    # Preserve each chine vertex along the complete length of the cabin.
    rings=[(row[0],np.array(profile(row))) for row in rows]
    rings.append((-1.78,np.array(seams.joints[-1.78])))
    def outline(z):
        for (a,front),(d,back) in zip(rings,rings[1:]):
            if z>=d-.000001:
                half=front+(back-front)*((a-z)/(a-d))
                return np.concatenate((half,half[-2:0:-1]*[-1,1]))
        raise ValueError(z)
    s=skin.Skin(C('hull'))
    s.build(None,rows[0][0],-1.78,outline_at=outline,step=.027,tolerance=.0018)
    return s

# Each polygon is drawn across the actual surface. Roof frames wrap around
# the brow. Pillars separate the raked windshield from the side panes.
CANOPY={
    A:[(.968,.381),(1.196,.186),(2.255,.032),(3.397,-.099),(3.397,.998),
       (1.078,.965),(.844,.606)],
    S:[(1.287,.239),(1.518,.151),(2.368,.093),(2.848,.151),(2.898,.329),
       (2.062,.916),(1.596,.69)],
    CV:[(1.171,.316),(1.313,.212),(2.57,.13),(3.094,.146),(3.072,.443),
        (2.392,.863),(1.277,.68),(1.162,.615)],
    V:[(.914,.39),(1.133,.256),(2.468,.071),(3.427,.003),(3.395,.487),
       (2.01,.541),(1.294,.548),(.893,.472)]}
PILLARS={A:[(2.094,.008),(1.664,.797)],S:[(2.344,.071),(1.912,.816)],
         CV:[(2.584,.107),(2.322,.814)],V:[(2.867,.027),(2.636,.642)]}

def glazing(s,brand):
    shape=CANOPY[brand]
    s.paint('side',skin.offset(shape,.047),C('carbon'))
    s.paint('side',shape,C('glass'))
    s.band('side',PILLARS[brand],{A:.033,S:.087,CV:.067,V:.03}[brand],C('gunmetal'))
    if brand in (CV,S):
        s.band('top',[(0,3.417),(0,1.381)],.074 if brand==CV else .108,C('gunmetal'),facing=.24)
    if brand==A:
        s.band('top',[(0,3.6),(0,.65)],.081,C('hull'),facing=.24)
    if brand==V:
        s.band('side',[(1.108,.232),(2.431,.043),(3.379,-.026)],.014,C('green'),facing=.21)
    # Continuous lower break and sill. The joint cuts through the flat end.
    bottom=[(4,-.85),(4,-.296),(3.06,-.254),(1.14,-.132),(.5,-.088),(-.52,-.031),
            (-1.674,-.134),(-1.674,-.85)]
    s.paint('side',bottom,C('hull_dark'))
    s.band('side',bottom[2:7],.033,C('carbon'),facing=.32)
    for z in (.498,-1.76):
        s.band('side',[(z,-1),(z,1)],.024,C('carbon'),ends=False)
    if brand==A:
        s.band('side',[(3.426,-.221),(2.144,-.124),(.55,.005),(-1.035,.184)],.061,C('paint'),facing=.35)
    if brand==S:
        s.paint('side',[(3.66,-.52),(3.66,-.123),(2.93,-.05),(2.573,-.204),(2.573,-.56)],C('gunmetal'),facing=.18)
    if brand==CV:
        s.band('side',[(1.671,.151),(1.808,.788)],.065,C('gunmetal'),facing=.26)
        s.band('side',[(1.518,-.47),(1.493,.115)],.026,C('carbon'),facing=.43)


def rail(b,side,rows,role):
    b.raw_loft([chamfer_ring(z,w,h,.32,x=side*x,y=y) for z,x,y,w,h in rows],C(role))

def fittings(b,brand):
    b.snapshot_surface()
    for d in [-1,1]:
        def inset(y,z,w,length,role,t=.027,lift=0,angle=0):
            b.lay((d*3,y,z),(-d,0,0),(t,w,length),C(role),embed=.012,lift=lift,forward=(0,angle,1))
        # Distinct brow and cheek armour per manufacturer.
        if brand==S:
            flank(b,d,[(3.278,-.217,-.149),(2.84,-.321,-.096),(2.51,-.303,-.062),
                       (1.482,-.264,.026),(.551,-.207,.118)],'hull',.073)
            flank(b,d,[(2.674,-.231,-.137),(2.318,-.238,-.084),(1.299,-.152,-.009),
                       (1.115,-.066,.007)],'carbon',.083,edge=.009)
            flank(b,d,[(2.498,-.166,-.137),(2.154,-.143,-.112)],'hot',.094,edge=.003)
            for i in range(3):
                z=.72+i*.103
                flank(b,d,[(z,-.126,.054),(z+.052,-.134,.044)],'paint',.084,edge=.004)
            rail(b,d,[(1.874,.30,.771,.193,.069),(1.755,.338,.791,.265,.081),
                      (.721,.331,.798,.295,.052)],'gunmetal')
            for i in range(4):
                inset(.317,.745+.1*i,.058,.195,'carbon',.041,angle=1.522)
        elif brand==CV:
            flank(b,d,[(3.001,-.202,-.155),(2.668,-.283,-.089),(2.446,-.265,-.046),
                       (1.638,-.182,.011),(.542,-.149,.072)],'hull',.056)
            flank(b,d,[(2.743,-.203,-.15),(2.43,-.176,-.089),(1.608,-.113,-.045)],
                  'gunmetal',.07,edge=.008)
            for i in range(3):
                z=.847+i*.104
                flank(b,d,[(z,-.122,.036),(z+.051,-.125,.031)],'paint',.07,edge=.006)
            for i in range(2):
                inset(-.223,3.091-.076*i,.053,.043,'hot')
            for i in range(4):
                inset(.345+.061*i,.779,.028,.238,'carbon',.049,angle=.197)
        elif brand==V:
            flank(b,d,[(3.437,-.164,-.121),(2.601,-.181,-.034),(1.499,-.105,.091),
                       (.532,-.012,.202)],'gunmetal',.033,edge=.01)
            flank(b,d,[(2.795,-.119,-.084),(1.49,-.046,.053),(.667,.055,.152)],
                  'carbon',.042,edge=.007)
            flank(b,d,[(2.657,-.102,-.086),(1.51,-.008,.019),(.956,.061,.088)],
                  'green',.053,edge=.003)
            for j in range(3):
                inset(.49,.624+.079*j,.036,.169,'carbon',.05,angle=1.926)
        else:
            flank(b,d,[(3.215,-.192,-.132),(2.105,-.081,.016),(1.361,-.021,.097),
                       (.567,.038,.209)],'hull_dark',.03,edge=.008)
            flank(b,d,[(3.112,-.159,-.131),(2.114,-.061,-.017),(1.33,.016,.068),
                       (.595,.086,.159)],'paint',.041,edge=.003)
            inset(.492,.749,.022,.154,'gunmetal')
            inset(.437,.756,.022,.175,'gunmetal')
        # The continuation aft of the cut sits below every wing mount.
        flank(b,d,[(.46,-.293,-.207),(.287,-.462,-.239),(-.38,-.482,-.295),
                   (-.711,-.412,-.318)],'dark',.037,edge=.015)
        flank(b,d,[(.214,-.389,-.316),(-.152,-.442,-.343),(-.53,-.391,-.363)],
              'carbon',.055,edge=.009)
        flank(b,d,[(.127,-.37,-.342),(-.119,-.396,-.367)],
              'paint',.069,edge=.004)
        if brand==CV:
            # Divided side glass, a raised brow and metal roof runners.
            rail(b,d,[(2.597,.282,.603,.192,.068),(2.356,.341,.771,.224,.102),
                      (1.053,.352,.841,.214,.082),(.704,.363,.827,.194,.051)],'hull_dark')
            for i in range(3):
                b.lay((d*(.072+i*.103),-.141,4),(0,0,-1),(.052,.066,.039),C('hot'),forward=(0,1,0),embed=.02)
            continue
        # Landing lamps on the blunt tip, clear of all four gear types.
        tipx={S:.178,CV:.159,V:.089,A:.058}[brand]
        tipy={S:-.177,CV:-.179,V:-.191,A:-.248}[brand]
        for w,h,role,t in [(.119,.079,'carbon',.033),(.087,.031,'green' if brand in (A,V) else 'hot',.041)]:
            b.lay((d*tipx,tipy,4),(0,0,-1),(t,w,h),C(role),forward=(0,1,0),embed=.014)
        # The top service panels sit alongside the mast pad.
        for i in range(4):
            b.lay((d*.334,3,-.441-.092*i),(0,-1,0),(.031,.169,.05),C('carbon'),embed=.022,forward=(d*.31,0,1))

def hull(brand):
    s=surface(brand)
    glazing(s,brand)
    b=Builder()
    s.into(b)
    fittings(b,brand)
    # Let each cheek terminate inside the shoulder envelope. The strips
    # end flush with the wider common section, even with the smallest core.
    for v in b.bm.verts:
        x,y,z=v.co
        if .50<z<2.49:
            bound=.884-.06*(z-.5)
            if abs(x)>bound-.014:
                t=max(0,1-(z-.5)/1.99)
                excess=max(0,abs(x)-bound+.014)
                v.co.x-=np.sign(x)*t*excess*.81
    return b

