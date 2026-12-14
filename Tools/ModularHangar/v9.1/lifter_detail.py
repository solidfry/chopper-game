"""M4 detail assemblies. Coordinates are assembled metres in the Forge convention.
Only the positive wing and engine are built here. The viewer mirrors their sockets.
"""
from forms.materials import C
from mathutils.bvhtree import BVHTree
from panels import flank
from assault_detail import cover,trace

def plate(b,d,rows,face='hull',lift=.046):
    flank(b,d,rows,face,lift,edge=min(lift*.32,.018),embed=.026)

def fastener(b,d,z,y,r=.029):
    x=b.hull_x(d,y,z)
    b.lathe((d*(x-.016),y,z),(d,0,0),[(0,r),(.024,r),(.031,r*.75)],
            C('trim'),segments=6,cap_end=C('metal'))

def handle(b,d,z,y,length,reach=.124):
    # A folded steel grab iron in two socket pads.
    points=[]
    for i in (-1,1):
        t=z+i*length/2
        x=b.hull_x(d,y,t)
        b.cylinder((d*(x-.025),y,t),(d*(x+.045),y,t),.047,C('trim'),segments=8)
        points.append([(d*(x+.021),y,t),(d*(x+reach-.029),y,t),
                       (d*(x+reach),y,t-i*.048)])
    b.tube(points[0]+points[1][::-1],.022,C('metal'),segments=7)

def frame(b,d,z,y,w,h,t,role='trim'):
    # Clipped corners leave glazing visible. Project each side onto the skin.
    a,c=z-w/2,z+w/2
    lo,hi=y-h/2,y+h/2
    k=min(w,h)*.112
    trace(b,d,[(a,lo+k),(a+k,lo),(c-k,lo),(c,lo+k),(c,hi-k),
               (c-k,hi),(a+k,hi),(a,hi-k),(a,lo+k)],t,role)

def corvid(b,d,slot):
    if slot=='cab':
        # Kit02's blunt visor sits over a separate service nose. Keep its
        # smoky glazing and climbing rungs clear of the steel impact frame.
        trace(b,d,[(4.461,.143),(4.185,.286),(3.751,.463),(3.256,.635),
                   (3.183,.657),(3.067,.896),(3.059,1.046)],.046,'carbon')
        trace(b,d,[(4.392,.208),(4.096,.353),(3.681,.507),(3.254,.661)],.021,'metal')
        plate(b,d,[(3.934,.023,.158),(3.612,-.111,.267),(3.034,-.123,.287),
                   (2.932,-.058,.212)],'dark',.035)
        with cover(b):
            for i in range(6):
                z=3.644-i*.098
                plate(b,d,[(z,-.036,.138),(z-.044,-.029,.168)],'trim',.033)
            for z in (3.752,3.008):fastener(b,d,z,.083)
        frame(b,d,2.118,.407,.406,.479,.034,'dark')
        # External plunge ladder on the seam-side access strip.
        for z in (2.544,2.748):
            trace(b,d,[(z,-.826),(z,-.245),(z,.464),(z,.886)],.028,'trim')
        for h in (-.716,-.483,-.25,-.017,.686):
            handle(b,d,2.65,h,.246,.105)
        plate(b,d,[(3.99,.643,.695),(3.709,.698,.838),(3.293,.753,.879),
                   (3.23,.791,.849)],'trim',.038)
        with cover(b):
            for j in range(3):
                t=3.708-j*.104
                plate(b,d,[(t,.752,.795),(t-.056,.757,.802)],'hot',.018)
    elif slot=='core':
        # Structural stations between the original rectangular portlights.
        # A raised waist rail runs below every window. Short ribs end in shoes.
        for z in (.825,-.025,-.875,-1.725):
            plate(b,d,[(z+.059,-.416,.582),(z+.051,-.493,.643),
                       (z-.049,-.493,.643),(z-.079,-.413,.584)],'trim',.055)
            with cover(b):
                plate(b,d,[(z+.034,-.357,.515),(z-.034,-.357,.515)],'steel',.021)
                for h in (.529,-.211):fastener(b,d,z,h)
        plate(b,d,[(1.446,-.171,-.068),(.833,-.178,-.052),(-.276,-.168,-.05),
                   (-1.498,-.174,-.047),(-2.349,-.156,-.077)],'dark',.044)
        for z in (.4,-.45,-1.30,-2.15):
            frame(b,d,z,.363,.408,.402,.022,'trim')
        for z in (.4,-1.30):
            handle(b,d,z,.033,.381,.088)
        plate(b,d,[(-2.49,-.131,.572),(-2.63,-.238,.586),(-2.819,-.177,.476)],
              'trim',.046)
    elif slot=='wings':
        # Outside of the Kit02 freight pontoon. Recess the lids behind a
        # rubbing strip, clear of the red lamp, the two bags and the stencil.
        for z in (1.179,.313,-1.134,-2.322):
            plate(b,d,[(z+.067,-1.063,-.491),(z+.044,-1.137,-.405),
                       (z-.043,-1.137,-.405),(z-.073,-1.049,-.488)],'trim',.057)
            with cover(b):
                for h in (-.993,-.558):fastener(b,d,z,h)
        for z,w in ((-.044,.511),(-1.751,.852)):
            frame(b,d,z,-.748,w,.446,.023)
            handle(b,d,z,-.859,w*.51,.101)
        plate(b,d,[(1.184,-.48,-.424),(.241,-.442,-.365),(-1.563,-.442,-.365),
                   (-2.401,-.463,-.406)],'metal',.028)
    elif slot=='boost':
        for z in (.92,-1.451):
            plate(b,d,[(z+.056,.913,1.282),(z-.056,.913,1.282)],'trim',.053)
            with cover(b):
                for h in (.976,1.206):fastener(b,d,z,h,.025)

def switchyard(b,d,slot):
    if slot=='cab':
        # Three deeply set bridge panes, a continuous brow and cast corner guards.
        trace(b,d,[(4.762,.239),(3.774,.124),(2.322,.184),(2.455,.762)],.053,'trim')
        for z0,z1 in [(4.466,4.278),(3.666,3.467)]:
            trace(b,d,[(z0,.151),(z1,.687)],.054,'hull')
        plate(b,d,[(4.662,.627,.722),(4.189,.673,.836),(3.692,.69,.869),
                   (2.519,.742,.916),(2.288,.73,.812)],'dark',.074)
        with cover(b):
            plate(b,d,[(4.441,.704,.741),(3.813,.764,.813),(2.606,.798,.857)],'hull',.041)
            for z,y in ((4.519,.692),(3.631,.763),(2.482,.791)):
                fastener(b,d,z,y,.032)
        plate(b,d,[(2.316,.164,.641),(2.214,.041,.825),(1.831,.073,.879),
                   (1.712,.208,.681)],'trim',.063)
        with cover(b):
            plate(b,d,[(2.231,.217,.641),(2.118,.132,.729),
                       (1.893,.163,.764),(1.792,.226,.631)],'hull',.043)
            for i in range(3):
                y=.302+i*.103
                plate(b,d,[(2.181,y,y+.047),(1.882,y+.064,y+.111)],'carbon',.064)
        # Offset inspection hatch on the slope above the windshield.
        plate(b,d,[(3.062,.925,1.012),(2.865,.898,1.143),
                   (2.388,.934,1.157),(2.302,1.01,1.102)],'hull',.039)
        for z in (4.148,2.018):
            plate(b,d,[(z+.074,-.386,-.046),(z-.073,-.421,-.056)],'trim',.056)
            with cover(b):
                for h in (-.312,-.121):fastener(b,d,z,h,.031)
    elif slot=='core':
        # Clipped plates hang off the container, set back behind the wing boxes.
        for z in (.472,-.744,-1.94):
            plate(b,d,[(z+.52,-.891,-.551),(z+.402,-1.047,-.417),
                       (z-.418,-1.047,-.417),(z-.513,-.917,-.533)],'hull',.059 if z>0 else .082)
            with cover(b):
                plate(b,d,[(z+.305,-.908,-.668),(z+.175,-.943,-.55),
                           (z-.305,-.923,-.571)],'dark',.019 if z>0 else .031)
                for i in range(3):
                    a=z+.163-i*.13
                    plate(b,d,[(a,-.845,-.623),(a-.066,-.828,-.604)],
                          'paint' if z==-.744 else 'trim',.038 if z>0 else .052)
        plate(b,d,[(-2.099,.043,.441),(-2.311,-.119,.461),
                   (-2.731,-.076,.367),(-2.863,.083,.273)],'dark',.042)
    elif slot=='wings':
        # Reinforced corners and an exposed tie-down on each end box.
        for z in (.992,-1.467):
            for h in (-.233,.461):
                plate(b,d,[(z+.309,h-.043,h+.036),(z-.317,h-.043,h+.036)],'trim',.064)
            handle(b,d,z,-.235,.432,.169)
        for z in (.326,-.783):
            plate(b,d,[(z+.056,-.267,.536),(z-.052,-.267,.536)],'trim',.055)
            with cover(b):
                for h in (.451,-.184):fastener(b,d,z,h,.041)
    elif slot=='boost':
        plate(b,d,[(1.383,.954,1.219),(1.253,.886,1.296),
                   (1.128,.916,1.274)],'trim',.052)
        for y in (1.238,.946):
            b.box((1.451,y,1.51),(.529,.034,.051),C('steel'))
        for z in (-1.283,-1.803):
            fastener(b,d,z,1.134,.042)

def vanta(b,d,slot):
    if slot=='cab':
        # A continuous dark gasket traces the compound canopy. Keep the sight
        # line clear and the cheek channels parallel to the freight deck.
        trace(b,d,[(3.95,.798),(3.65,.94),(3.15,1.073),(2.6,1.167),
                   (2.09,1.215),(1.964,.996),(1.925,.578)],.036,'trim')
        plate(b,d,[(3.483,.284,.304),(3.199,.318,.382),
                   (2.427,.372,.432),(2.151,.398,.427)],'dark',.026)
        with cover(b):
            plate(b,d,[(3.282,.335,.348),(3.078,.348,.369),
                       (2.518,.382,.396)],'green',.012)
        plate(b,d,[(3.277,-.647,-.52),(3.025,-.778,-.427),
                   (2.486,-.737,-.388),(2.348,-.601,-.412)],'joint',.029)
        with cover(b):
            for i in range(4):
                z=3.031-.134*i
                plate(b,d,[(z,-.619,-.514),(z-.076,-.644,-.492)],'carbon',.024)
    elif slot=='core':
        # Two sealed sliding leaves on a single lower guide, with paired locks.
        for z in (.486,-1.011):
            plate(b,d,[(z+.717,-.684,-.316),(z+.601,-.782,-.212),
                       (z,-.782,-.212),(z-.61,-.782,-.212),
                       (z-.718,-.681,-.315)],'joint',.007)
            with cover(b):
                plate(b,d,[(z+.651,-.652,-.35),(z+.539,-.729,-.274),
                           (z,-.729,-.274),(z-.536,-.729,-.274),
                           (z-.652,-.635,-.353)],'hull',.006)
            with cover(b):
                q=z+(-.476 if z>0 else .476)
                plate(b,d,[(q+.071,-.612,-.394),(q-.071,-.612,-.394)],'dark',.021)
                plate(b,d,[(q+.036,-.558,-.431),(q-.036,-.558,-.431)],'metal',.036)
                plate(b,d,[(z+.258,-.667,-.64),(z-.265,-.667,-.64)],'trim',.018)
        plate(b,d,[(1.245,-.862,-.833),(.637,-.894,-.808),
                   (-.708,-.894,-.808),(-1.85,-.886,-.816),(-2.081,-.867,-.841)],'trim',.033)
        with cover(b):
            for z in (.821,-1.409):
                plate(b,d,[(z+.217,-.857,-.835),(z-.217,-.857,-.835)],'green',.014)
    elif slot=='wings':
        for z,w in ((.603,.217),(-.524,.402)):
            plate(b,d,[(z+w,.151,.281),(z+w-.053,.092,.336),
                       (z-w+.053,.092,.336),(z-w,.151,.281)],'joint',.022)
            with cover(b):
                for y in (.156,.237):
                    plate(b,d,[(z+w-.073,y,y+.032),(z-w+.073,y,y+.032)],'carbon',.02)

def arcus(b,d,slot):
    if slot=='cab':
        # A narrow bright reveal follows the glass into a painted cheek fairing.
        trace(b,d,[(3.986,-.234),(3.801,-.166),(3.41,-.055),(3.2,-.013),
                   (2.8,.045),(2.4,.103),(2.2,.123)],.021,'metal')
        plate(b,d,[(3.866,-.354,-.319),(3.479,-.456,-.204),
                   (3.032,-.506,-.118),(2.49,-.496,-.064),(2.189,-.352,-.093)],'shell',.024)
        with cover(b):
            plate(b,d,[(3.656,-.361,-.342),(3.153,-.374,-.284),
                       (2.689,-.317,-.259),(2.41,-.281,-.257)],'trim',.019)
            plate(b,d,[(3.342,-.342,-.329),(3.158,-.327,-.303),
                       (2.709,-.295,-.277)],'green',.028)
    elif slot=='core':
        # Flush-pocket door hardware and a polished recessed boarding step.
        plate(b,d,[(1.372,.014,.041),(.694,.006,.046),(-.28,.006,.046),
                   (-1.201,.013,.041)],'trim',.011)
        plate(b,d,[(1.292,-.447,-.186),(1.214,-.507,-.114),
                   (.672,-.507,-.114),(.078,-.471,-.127),(-.155,-.337,-.169)],'shell',.008)
        with cover(b):
            plate(b,d,[(1.178,-.288,-.234),(1.123,-.313,-.205),
                       (.85,-.313,-.205),(.794,-.286,-.232)],'dark',.008)
            plate(b,d,[(1.111,-.263,-.224),(.859,-.263,-.224)],'metal',.013)
        plate(b,d,[(1.296,-.664,-.628),(1.17,-.702,-.599),
                   (.547,-.702,-.599),(.363,-.661,-.629)],'trim',.021)
        with cover(b):
            plate(b,d,[(1.141,-.661,-.641),(.594,-.661,-.641)],'green',.013)
        for z in (-1.802,-1.935,-2.068):
            plate(b,d,[(z,-.226,.008),(z-.075,-.197,.039)],'trim',.018)
    elif slot=='wings':
        # Small swept inspection vanes on the upper wing skin.
        for i in range(4):
            x=1.466+i*.136
            pos=b.lay((x,2,-.638-i*.076),(0,-1,0),(.024,.053,.278),
                      C('trim'),forward=(-.285,0,1),embed=.012)
            if pos is None:raise ValueError(('wing vane missed skin',x))

def check_mounts(bm,tree,brand,slot):
    # Each detail must intersect its own host, directly or via another fitting.
    if not len(bm.faces):return
    bm.faces.index_update()
    bm.faces.ensure_lookup_table()
    parents=list(range(len(bm.faces)))
    def root(i):
        while parents[i]!=i:
            parents[i]=parents[parents[i]]
            i=parents[i]
        return i
    def join(i,j):
        parents[root(i)]=root(j)
    for edge in bm.edges:
        for f in edge.link_faces[1:]:
            join(edge.link_faces[0].index,f.index)
    surface=BVHTree.FromBMesh(bm,epsilon=.0001)
    for i,j in surface.overlap(surface):join(i,j)
    seated={root(i) for i,_ in surface.overlap(tree)}
    missing={root(i) for i in range(len(parents))}-seated
    if missing:
        locations=[tuple(round(x,3) for x in bm.faces[i].calc_center_median()) for i in missing]
        raise ValueError(('Detached fitting',brand,slot,locations))

def fit(b,brand,slot,tree):
    recipes={'Corvid':corvid,'Switchyard':switchyard,'Vanta':vanta,'Arcus':arcus}
    for d in ((1,) if slot in ('wings','boost') else (-1,1)):
        recipes[brand](b,d,slot)
    check_mounts(b.bm,tree,brand,slot)

