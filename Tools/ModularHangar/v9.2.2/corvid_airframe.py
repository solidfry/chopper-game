"""Corvid stepped canopies. Work in local metres, +Z forward, +Y vertical.
The aft ring is fixed by the class. The roof, sill and cheeks are art controls.
"""
from forms.geo import Builder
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
 (1.174,1.201,-1.021,.266,.509,1.216,.566,.731,'rear'),
 (1.821,1.148,-1.001,.226,.485,1.19,.535,.686,'body'),
 (1.919,1.136,-.998,.219,.47,1.182,.528,.681,'screen'),
 (2.312,1.061,-.977,.172,.341,.785,.487,.644,'body'),
 (2.418,1.038,-.97,.153,.333,.778,.484,.637,'front'),
 (2.966,.887,-.9,.101,.278,.741,.451,.592,'body'),
 (3.047,.856,-.88,.093,.268,.723,.445,.581,'screen'),
 (3.536,.674,-.794,.049,.132,.311,.393,.501,'body'),
 (3.627,.623,-.777,.041,.125,.276,.381,.494,'body'),
 (3.936,.527,-.726,.037,.113,.246,.36,.442,'body')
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
      2.974:.303,3.048:.301,1.174:.018,1.821:.198,1.919:.192,
      2.312:.065,2.418:.086,2.966:.138,3.047:.131}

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

def nose(b,heavy):
    if heavy:
        # Kit02's clipped chin, tall cooling grille and paired marker lamps.
        box_beam(b,3.843,.504,-.706,.242,.278,.104,'trim','carbon')
        box_beam(b,3.965,.463,.098,.306,.227,.057,'hull')
        for i in range(6):
            b.box((0,-.584+i*.106,4.132),(.564,.04,.059),C('trim'))
        for d in (-1,1):
            b.box((d*.353,-.313,4.108),(.096,.661,.087),C('hull'))
            b.box((d*.237,.123,4.174),(.186,.126,.059),C('joint'))
            b.box((d*.237,.124,4.205),(.123,.063,.025),C('red'))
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
    if heavy:
        # Clipped armoured overhangs. Keep the underside charcoal and the cap
        # in the owner's primary paint so it reads as part of the airframe.
        box_beam(kit,1.124,.633,1.137,1.255,.711,.055,'hull','dark')
        box_beam(kit,2.343,.512,.719,.817,.674,.044,'hull','dark')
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
    # Deep side sponsons and flat service lids flank the narrower glasshouse.
    plate(b,d,[(.69,-.338,-.056),(.95,-.349,-.033),(1.494,-.394,-.011),
               (2.424,-.441,-.055),(3.196,-.393,-.081),(3.319,-.278,-.154)],'hull',.075)
    plate(b,d,[(1.127,-.48,.071),(1.324,-.596,.156),(1.947,-.589,.149),
               (2.704,-.52,.091),(3.108,-.433,.021),(3.244,-.29,-.105)],'dark',.124)
    with cover(b):
        plate(b,d,[(1.176,-.444,.039),(1.37,-.541,.113),
                   (1.965,-.52,.112),(2.589,-.45,.055),(3.126,-.324,-.068)],'hull',.049)
    with cover(b):
        plate(b,d,[(1.375,-.396,-.024),(2.059,-.369,-.025)],'trim',.029)
        for z in (1.285,2.127,2.887):
            fastener(b,d,z,-.211,.037)
        for z in (2.267,2.394,2.521,2.648):
            plate(b,d,[(z,-.307,-.081),(z+.066,-.285,-.076)],'joint',.026)
        for z in (1.445,1.906,2.292):
            plate(b,d,[(z,-.503,.036),(z+.064,-.491,.033)],'trim',.033)
    with cover(b):
        plate(b,d,[(1.522,-.336,-.083),(1.858,-.328,-.089)],'carbon',.022)
        for z in (1.579,1.682,1.785):
            plate(b,d,[(z,-.277,-.147),(z+.043,-.27,-.141)],'paint',.034)
    # Long chamfered shoulder boxes run below the raised rear seat.
    # Follow the side deck without obscuring the canopy or the sill strip.
    ledges=[]
    for z,x,low,high,width in [(1.148,1.178,.157,.364,.292),
                               (1.326,1.229,.11,.414,.351),
                               (2.139,1.157,.079,.352,.365),
                               (2.766,1.004,.031,.286,.333),
                               (3.082,.883,-.021,.182,.301)]:
        ledges.append([(d*(x-u),y,z) for u,y in [
            (width,low),(width,high-.044),(width-.041,high),(.075,high),
            (0,high-.072),(0,low+.046),(.048,low)]])
    b.raw_loft(ledges,C('hull'),cap_back=C('joint'),
               swatches=[C('trim'),C('hull'),C('hull'),C('trim')])
    with cover(b):
        plate(b,d,[(1.431,.168,.302),(1.912,.148,.274)],'joint',.019)
        for i in range(5):
            z=1.476+.085*i
            plate(b,d,[(z,.18,.281),(z+.043,.174,.278)],'trim',.034)
        for z in (2.165,2.538):
            plate(b,d,[(z,.085,.247),(z+.045,.08,.238)],'dark',.029)
        fastener(b,d,2.363,.162,.029)
    for i in range(4):
        z=3.422+.105*i
        plate(b,d,[(z,-.44,-.036),(z+.055,-.409,-.056)],'trim',.044)
