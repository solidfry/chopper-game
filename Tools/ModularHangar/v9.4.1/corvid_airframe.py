"""Corvid stepped canopies. Work in local metres, +Z forward, +Y vertical.
The aft ring is fixed by the class. The roof, sill and cheeks are art controls.
"""
from forms.geo import Builder, chamfer_ring
from forms.materials import C
from assault_detail import cover
from fittings import plate, fastener, check_mounts

# Each half-section runs from the centre of the crown to the centre of the keel.
# The seam follows the same contour as the existing core, including the bevels.
SEAMS={
 'gunship':(.54,[(0,1.015),(.2192,1.015),(.2969,.9791),(.3633,.9304),
                 (.4133,.8276),(.5607,.5108),(.708,.194),(.7444,.0951),
                 (.766,.0031),(.7266,-.2117),(.6743,-.3141),(.4278,-.7031),
                 (.3555,-.7336),(.2417,-.738),(0,-.738)]),
 'assault':(.69,[(0,1.183),(.6577,1.183),(.8362,1.1667),(1.006,1.0868),
                 (1.1114,.9216),(1.1597,.726),(1.1815,.5404),(1.195,.2353),
                 (1.183,.0818),(1.13,-.251),(1.0491,-.5698),(.8682,-.8339),
                 (.7713,-.9476),(.6581,-1.0146),(0,-1.028)])
}

# z, half beam, keel, side deck, sill, roof, roof half-width, sill half-width,
# pane type on the interval towards the nose. Short solid bands split the glass.
GUNSHIP=[
 (.72,.767,-.738,.041,.322,1.015,.329,.542,'body'),
 (.943,.766,-.734,.05,.282,1.022,.376,.544,'body'),
 (1.08,.761,-.732,.052,.351,1.068,.386,.546,'rear'),
 (1.789,.728,-.726,.044,.283,1.039,.379,.519,'body'),
 (1.877,.725,-.725,.042,.277,1.021,.374,.517,'screen'),
 (2.314,.695,-.718,.026,.204,.796,.356,.492,'body'),
 (2.405,.687,-.716,.02,.198,.779,.359,.483,'front'),
 (2.512,.668,-.712,.014,.189,.764,.352,.473,'front'),
 (2.974,.589,-.696,-.012,.126,.679,.321,.431,'body'),
 (3.048,.572,-.688,-.018,.117,.663,.316,.427,'screen'),
 (3.709,.432,-.546,-.067,.033,.148,.273,.346,'body'),
 (3.835,.417,-.519,-.07,.021,.111,.269,.341,'body'),
 (4.193,.33,-.448,-.077,.011,.074,.223,.284,'body')
]
ASSAULT=[
 (.87,1.205,-1.026,.276,.45,1.183,.666,.892,'body'),
 (1.074,1.207,-1.024,.271,.376,1.183,.586,.764,'body'),
 (1.174,1.214,-1.022,.266,.496,1.216,.588,.764,'rear'),
 (1.821,1.175,-1.016,.24,.403,1.225,.553,.716,'body'),
 (1.919,1.169,-1.012,.23,.38,1.204,.539,.708,'screen'),
 (2.312,1.108,-.992,.146,.308,.853,.504,.676,'body'),
 (2.418,1.087,-.989,.134,.296,.842,.499,.66,'front'),
 (2.966,.961,-.962,.058,.189,.735,.474,.605,'body'),
 (3.047,.927,-.95,.035,.172,.712,.471,.602,'screen'),
 (3.737,.704,-.83,-.04,.059,.298,.431,.534,'body'),
 (3.845,.663,-.814,-.047,.036,.271,.417,.517,'body'),
 (4.112,.541,-.743,-.083,.024,.209,.368,.435,'body')
]

def ring(z,w,low,deck,sill,roof,top,base,kind):
    lip=min((roof-sill)*.23,.059)
    h=deck-low
    return [(0,roof),(top-.039,roof),(top,roof-.012),(top+.029,roof-lip),
            (base-.013,sill+lip),(base,sill),(min(w-.055,base+.023),sill-.039),
            (w-.049,deck),(w,deck-.058),(w-.014,low+h*.44),
            (w-.025,low+h*.247),(w-.076,low+h*.152),
            (w*.705,low+.039),(w*.594,low),(0,low)]

# Sweep the roof corners back from the sill. The lower front pane of the
# Gunship is visibly longer, while the Assault carries a high rear seat.
RAKE={1.08:.046,1.789:.267,1.877:.258,2.314:.068,2.405:.072,2.512:.093,
      2.974:.303,3.048:.301,1.174:.018,1.821:.161,1.919:.163,
      2.312:.055,2.418:.064,2.966:.216,3.047:.21}

def station(z,i):
    return z-RAKE.get(z,0) if i<=3 else z

def hull(b,cls,rows):
    z,half=SEAMS[cls]
    sections=[(z,half,'joint')]+[(r[0],ring(*r),r[-1]) for r in rows]
    bands=[]
    for z,half,kind in sections:
        full=half+[(-x,y) for x,y in half[-2:0:-1]]
        bands.append((b._verts([(x,y,station(z,min(i,len(full)-i))) for i,(x,y) in enumerate(full)]),kind))
    for (a,kind),(q,_) in zip(bands,bands[1:]):
        for i in range(len(a)):
            k=min(i,len(a)-1-i)
            role='hull' if k<9 else 'dark'
            if kind in ('front','rear','screen'):
                if k==3 or (kind=='screen' and k<=1):role='glass'
                elif k in (2,4,5):role='carbon'
                elif k<2:role='dark'
            if cls=='assault' and k<=5 and kind!='joint':
                if role!='glass':role='joint' if k>=2 else 'dark'
            j=(i+1)%len(a)
            b._face([a[i],a[j],q[j],q[i]],C(role))
    b._face(bands[0][0][::-1],C('joint'))
    b._face(bands[-1][0],C('dark'))
    b.snapshot_surface()

def edge(b,pts,r,face='trim'):
    b.tube(pts,r,C(face),segments=6)

def canopy(b,d,rows,heavy):
    # Low straight eaves and a separate visor over each occupant. End the
    # windscreen rails on the same corners as the planar side glazing.
    for row,nextrow in zip(rows,rows[1:]):
        kind=row[-1]
        if kind not in ('front','rear','screen'):continue
        def point(row,k):
            x,y=ring(*row)[k]
            return (d*x,y,station(row[0],k))
        edge(b,[point(row,5),point(nextrow,5)],.025 if heavy else .019,'dark')
        edge(b,[point(row,2),point(nextrow,2)],.037 if heavy else .031,'carbon')
        if kind=='screen':
            edge(b,[point(row,5),point(row,2)],.032 if heavy else .024,'carbon')
            edge(b,[point(row,2),(0,row[5],station(row[0],0))],.036 if heavy else .029,'carbon')
            edge(b,[point(nextrow,2),(0,nextrow[5],station(nextrow[0],0))],.024,'carbon')
            if d==1 and heavy:
                edge(b,[(0,row[5],station(row[0],0)),(0,nextrow[5],station(nextrow[0],0))],.023,'trim')
        elif row[0]!=2.512:
            edge(b,[point(row,5),point(row,2)],.029 if heavy else .024,'carbon')
            # Raised brow over the frame with a thin drip edge.
            edge(b,[point(row,3),point(nextrow,3)],.035 if heavy else .027,'dark')

def box_beam(b,z,w,lo,hi,length,bevel,role,end=None):
    def section(t,x,y0,y1):
        r=bevel
        return [(a,h,t) for a,h in [(-x+r,y1),(x-r,y1),(x,y1-r),(x,y0+r),
                                      (x-r,y0),(-x+r,y0),(-x,y0+r),(-x,y1-r)]]
    c=bevel*.32
    b.raw_loft([section(z,w,lo,hi),section(z+length-c,w,lo,hi),
                section(z+length,w-c,lo+c,hi-c)],C(role),cap_back=C(end or role))

def armour(b,rows,material,face,x=0,swatches=None):
    # Longitudinal sections are depth, beam, lower edge and upper edge.
    rings=[chamfer_ring(z,w,hi-lo,.31,x=x,y=(hi+lo)*.5,top_scale=.918)
           for z,w,lo,hi in rows]
    b.raw_loft(rings,C(material),cap_back=C(face),swatches=swatches)

def brows(b):
    # Visors with a dark underside. The cut back at the leading edge leaves
    # the centre screen visible from above as well as in profile.
    for rows in [
        [(1.106,1.22,1.123,1.247),(1.243,1.448,1.124,1.357),
         (1.561,1.41,1.102,1.356),(1.931,1.289,1.067,1.247),
         (2.012,1.238,1.064,1.138)],
        [(2.277,1.082,.772,.881),(2.414,1.235,.756,.945),
         (2.665,1.206,.72,.927),(3.035,1.159,.632,.785),
         (3.102,1.137,.631,.707)]]:
        armour(b,rows,'dark','joint',swatches=[C('trim'),None,None,C('carbon')])
        z,w,lo,hi=rows[-1]
        edge(b,[(-w*.397,lo+.024,z),(w*.397,lo+.024,z)],.018,'trim')
        z,w,lo,hi=rows[1]
        for d in (-1,1):
            b.box((d*.276,hi-.015,z+.06),(.061,.06,.174),C('carbon'))

def nose(b,heavy):
    if heavy:
        # Blunt cast surround below a long wedge-shaped sill. Keep the
        # bright markers separated from the louvres by a black recess.
        armour(b,[(3.821,1.127,-.79,.219),(4.177,1.097,-.788,.253),
                  (4.332,1.038,-.731,.231),(4.371,.934,-.685,.209)],'dark','joint')
        armour(b,[(3.713,.873,.196,.324),(3.845,1.036,.167,.392),
                  (4.284,1.068,.194,.334),(4.462,.959,.216,.268)],'hull','trim')
        for j in range(5):
            v=-.559+j*.119
            armour(b,[(4.34,.659,v-.045,v+.064),(4.429,.681,v-.036,v+.033)],
                   'trim','dark')
        for d in (-1,1):
            armour(b,[(4.217,.193,-.709,.152),(4.427,.122,-.769,.095),
                      (4.462,.098,-.727,.023)],'trim','metal',x=d*.391)
            for v in (-.634,-.067):
                b.lathe((d*.391,v,4.448),(0,0,1),[(0,.029),(.026,.029)],
                        C('trim'),segments=6,cap_end=C('carbon'))
            b.lathe((d*.244,.132,4.329),(0,0,1),[(0,.128),(.068,.128),
                     (.088,.106),(.108,.106),(.116,.079),(.108,.061)],
                    C('carbon'),segments=12,cap_end=C('red'))
        b.box((0,-.653,4.377),(.328,.035,.039),C('paint'))
    else:
        # A narrow squared optical fairing at the tip of the Gunship.
        box_beam(b,4.076,.349,-.451,.099,.209,.072,'hull','trim')
        box_beam(b,4.249,.286,-.385,.054,.167,.062,'dark','joint')
        for x,r,role in [(-.112,.09,'green'),(.121,.055,'hot')]:
            b.lathe((x,-.161,4.402),(0,0,1),[(0,r+.025),(.037,r+.025),
                    (.051,r+.011),(.052,r)],C('trim'),segments=12,cap_end=C(role))

def build(cls):
    heavy=cls=='assault'
    rows=ASSAULT if heavy else GUNSHIP
    skin=Builder()
    hull(skin,cls,rows)
    kit=Builder()
    kit.hit=skin.hit
    for d in (-1,1):
        canopy(kit,d,rows,heavy)
        if heavy:assault_cheek(kit,d)
        else:gunship_cheek(kit,d)
    if heavy:brows(kit)
    nose(kit,heavy)
    check_mounts(kit.bm,skin._surface,'Corvid',cls+'cab')
    return skin,kit

def gunship_cheek(b,d):
    # Individual access panels sitting below the cockpit coaming.
    plate(b,d,[(3.937,-.358,-.151),(3.768,-.46,-.134),
               (3.073,-.509,-.088),(2.611,-.474,-.06),(2.592,-.301,-.119)],'trim',.038)
    with cover(b):
        plate(b,d,[(3.83,-.329,-.184),(3.632,-.403,-.17),
                   (3.102,-.437,-.14),(2.695,-.412,-.139)],'hull',.028)
    with cover(b):
        for i in range(4):
            z=3.558-i*.098
            plate(b,d,[(z,-.347,-.201),(z-.048,-.351,-.193)],'dark',.023)
        fastener(b,d,2.811,-.301)
    plate(b,d,[(2.481,-.326,-.114),(2.333,-.446,-.053),
               (1.612,-.484,-.032),(1.161,-.466,-.028),(1.033,-.326,-.092)],'dark',.024)
    with cover(b):
        for a,c in [(2.382,1.93),(1.897,1.187)]:
            plate(b,d,[(a,-.316,-.115),(a-.067,-.392,-.079),
                       (c+.068,-.394,-.073),(c,-.328,-.125)],'hull',.018)
    with cover(b):
        plate(b,d,[(1.806,-.298,-.148),(1.319,-.295,-.149)],'joint',.015)
        plate(b,d,[(1.741,-.229,-.182),(1.39,-.229,-.182)],'metal',.027)
        for i in range(3):
            z=2.271-i*.096
            plate(b,d,[(z,-.301,-.156),(z-.043,-.309,-.166)],'paint',.016)
    # Narrow rescue rail and recessed service latches below the windows.
    for a,c,h in [(1.168,1.763,.118),(1.898,2.28,.082)]:
        plate(b,d,[(a,h-.027,h+.029),(c,h-.048,h+.006)],'trim',.032)
    # Machined hinges along the canopy sill.
    for z,y in [(1.244,.224),(1.685,.197),(2.534,.098),(2.862,.061)]:
        plate(b,d,[(z+.061,y-.032,y+.027),(z-.062,y-.032,y+.027)],'trim',.039)

def assault_cheek(b,d):
    # Continue the core sill at the universal joint. A single chine runs
    # the length of the cheek, with separately removable forward armour.
    plate(b,d,[(.69,-.338,-.056),(.95,-.369,-.031),(1.436,-.501,.019),
               (2.524,-.53,-.05),(3.334,-.441,-.11),(3.757,-.312,-.187)],'hull',.075)
    plate(b,d,[(1.099,-.433,.069),(1.349,-.637,.173),(2.117,-.645,.127),
               (3.042,-.56,.016),(3.649,-.436,-.08),(3.842,-.283,-.139)],'carbon',.131)
    with cover(b):
        plate(b,d,[(1.135,-.411,.042),(1.365,-.598,.137),(2.055,-.595,.091),
                   (2.233,-.411,.065)],'hull',.068)
        plate(b,d,[(2.277,-.405,.064),(2.411,-.581,.048),(3.009,-.522,-.021),
                   (3.593,-.401,-.102),(3.731,-.276,-.146)],'hull',.056)
    with cover(b):
        plate(b,d,[(1.386,-.403,-.053),(1.436,-.448,.018),
                   (1.961,-.44,-.012),(2.053,-.36,-.095)],'dark',.034)
        for z,v in [(1.285,-.178),(2.112,-.113),(2.429,-.391),(3.483,-.219)]:
            fastener(b,d,z,v,.033)
        for z in (2.485,2.6,2.715,2.83):
            plate(b,d,[(z,-.341,-.119),(z+.052,-.327,-.119)],'joint',.024)
        plate(b,d,[(3.024,-.458,-.065),(3.089,-.439,-.079)],'trim',.022)
        plate(b,d,[(3.308,-.381,-.12),(3.376,-.366,-.131)],'trim',.022)
    with cover(b):
        plate(b,d,[(1.492,-.346,-.068),(1.884,-.334,-.081)],'joint',.024)
        for z in (1.534,1.649,1.764):
            plate(b,d,[(z,-.303,-.115),(z+.059,-.298,-.111)],'paint',.036)
    # Continuous raised shoulder under the cockpit sill. The stepped rail
    # shadows the removable panels, even with the owner's lightest paint.
    rings=[]
    for z,x,low,high,width in [(1.111,1.199,.135,.319,.316),
                               (1.367,1.343,.041,.434,.427),
                               (2.177,1.23,.017,.341,.401),
                               (2.989,1.067,-.088,.217,.369),
                               (3.644,.832,-.139,.049,.269)]:
        rings.append([(d*(x-u),y,z) for u,y in [
            (width,low),(width,high-.04),(width-.051,high),(.12,high),
            (0,high-.109),(0,low+.052),(.069,low)]])
    b.raw_loft(rings,C('hull'),cap_back=C('joint'),
               swatches=[C('dark'),C('hull'),C('hull'),C('trim')])
    edge(b,[(d*1.107,.389,1.328),(d*1.117,.446,1.433),
            (d*.974,.361,2.161),(d*.931,.282,2.254)],.04,'carbon')
    with cover(b):
        plate(b,d,[(1.418,.133,.287),(2.012,.107,.233)],'joint',.024)
        for j in range(6):
            z=1.452+j*.092
            plate(b,d,[(z,.149-j*.005,.274-j*.01),
                       (z+.047,.145-j*.005,.26-j*.01)],'trim',.043)
        for z in (2.242,2.77):
            plate(b,d,[(z,.025,.153),(z+.072,.019,.144)],'dark',.032)
