"""M1 Scout fittings. Dimensions in metres, +Z forward, X outboard.
The established cockpit, tail and gear sockets stay on the source surfaces.
"""
from forms.geo import Builder, chamfer_ring
from forms.materials import C
from fittings import plate, fastener, handle, check_mounts
from assault_detail import cover, trace

SLOTS=('cab','core','boost','wings')

def roof(b,x,z,w,length,thickness,role):
    point=b.lay((x,2,z),(0,-1,0),(thickness,w,length),C(role),embed=.012)
    if point is None:raise ValueError(('roof miss',x,z))

def corvid(b,d,slot):
    if slot=='cab':
        # A small observer's canopy in a folded metal frame. The back edge
        # terminates ahead of the original three amber identification bars.
        trace(b,d,[(3.005,.133),(2.443,.123),(1.62,.183),(1.252,.211),
                   (1.166,.317),(1.159,.611),(1.318,.716),(1.947,.785),
                   (2.324,.749)],.029,'trim')
        trace(b,d,[(2.566,.142),(2.392,.592),(2.339,.744)],.033,'dark')
        trace(b,d,[(1.676,.189),(1.805,.755)],.027,'trim')
        plate(b,d,[(2.956,-.224,-.149),(2.659,-.345,-.096),
                   (2.004,-.369,-.048),(1.914,-.297,-.087)],'hull',.034)
        with cover(b):
            for j in range(5):
                z=2.55-.097*j
                plate(b,d,[(z,-.269,-.157),(z-.052,-.263,-.141)],'joint',.021)
            fastener(b,d,2.754,-.202,.021)
        plate(b,d,[(1.878,-.406,-.074),(1.739,-.471,-.046),
                   (1.115,-.462,-.014),(.982,-.32,-.141)],'trim',.025)
        with cover(b):
            plate(b,d,[(1.799,-.367,-.107),(1.685,-.412,-.091),
                       (1.198,-.413,-.074),(1.065,-.309,-.161)],'hull',.018)
        with cover(b):
            handle(b,d,1.524,-.19,.314,.064)
            for z in (1.215,1.681):fastener(b,d,z,-.35,.023)
        if d==1:
            # Raised cover on the observation roof, with short cooling slots.
            roof(b,0,1.453,.548,.666,.043,'trim')
            roof(b,0,1.436,.463,.586,.064,'hull')
            for z in (1.253,1.346,1.439):roof(b,0,z,.294,.043,.076,'dark')
    elif slot=='core':
        plate(b,d,[(.331,-.318,.122),(.247,-.451,.216),(-.408,-.449,.222),
                   (-.725,-.335,.174),(-.891,-.216,.031)],'dark',.028)
        with cover(b):
            for z in (.175,-.204,-.587):
                plate(b,d,[(z+.048,-.309,.151),(z-.048,-.317,.167)],'hull',.051)
                for y in (.111,-.283):fastener(b,d,z,y,.022)
            plate(b,d,[(.204,-.448,-.36),(-.237,-.453,-.348),(-.586,-.401,-.343)],'trim',.036)
            plate(b,d,[(-.302,.057,.151),(-.485,.058,.15)],'paint',.018)
        plate(b,d,[(-.79,-.185,.168),(-.863,-.235,.21),(-.993,-.166,.126)],'trim',.028)
    elif slot=='boost':
        for z in (-.617,-.213):
            roof(b,.767,z,.303,.306,.033,'trim')
            roof(b,.767,z,.243,.243,.054,'hull')
        for z in (-.79,.045):
            plate(b,d,[(z+.04,.386,.644),(z-.036,.392,.642)],'dark',.037)
            with cover(b):fastener(b,d,z,.534,.028)

def switchyard(b,d,slot):
    if slot=='cab':
        # Strong continuous eyebrow and the split roof seen on the Mk III.
        trace(b,d,[(2.812,.124),(2.384,.076),(1.423,.139),
                   (1.315,.217),(1.712,.737)],.037,'dark')
        trace(b,d,[(2.32,.112),(2.019,.612),(1.943,.759)],.03,'hull')
        b.raw_loft([chamfer_ring(1.949,.314,.071,.28,y=.815,x=d*.192),
                    chamfer_ring(1.824,.361,.109,.24,y=.839,x=d*.192),
                    chamfer_ring(1.295,.361,.105,.24,y=.848,x=d*.192),
                    chamfer_ring(1.19,.335,.065,.33,y=.826,x=d*.192)],
                   C('hull'),cap_front=C('joint'),swatches=[C('trim'),None,C('dark')])
        plate(b,d,[(1.285,.29,.376),(1.201,.192,.572),
                   (.862,.208,.616),(.789,.255,.496)],'trim',.019)
        with cover(b):
            plate(b,d,[(1.229,.307,.388),(1.157,.246,.51),
                       (.925,.234,.544),(.854,.285,.458)],'hull',.011)
        with cover(b):
            for j in range(3):
                z=1.145-.089*j
                plate(b,d,[(z,.307,.449),(z-.042,.319,.461)],'carbon',.015)
        # Slab cheeks return below the visor, leaving the original lamp visible.
        plate(b,d,[(2.992,-.265,-.18),(2.707,-.387,-.183),
                   (1.646,-.413,-.17),(1.257,-.341,-.123),(1.147,-.229,-.152)],'hull',.014)
        with cover(b):
            plate(b,d,[(2.653,-.299,-.257),(2.452,-.345,-.228),
                       (1.842,-.343,-.217),(1.581,-.288,-.219)],'joint',.023)
            for z in (1.362,2.759):fastener(b,d,z,-.246,.024)
        with cover(b):
            for z in (2.015,1.921,1.827):
                plate(b,d,[(z,-.312,-.247),(z-.041,-.305,-.239)],'trim',.022)
    elif slot=='core':
        for z in (.02,-.5):
            plate(b,d,[(z+.238,-.321,.111),(z+.173,-.447,.201),
                       (z-.169,-.45,.199),(z-.235,-.323,.096)],'trim',.038)
            with cover(b):
                plate(b,d,[(z+.19,-.337,.063),(z+.117,-.384,.141),
                           (z-.115,-.39,.138),(z-.194,-.317,.047)],'hull',.039)
                for y in (-.284,.008):fastener(b,d,z-.145,y,.025)
        plate(b,d,[(-.76,-.219,.16),(-.868,-.247,.166),(-1.007,-.177,.098)],'dark',.031)
    elif slot=='boost':
        # Boxed inlet above the shoulder. A dark lip separates the blades.
        roof(b,.767,-.132,.432,.561,.065,'dark')
        roof(b,.767,-.164,.388,.478,.088,'hull')
        for z in (-.076,-.17,-.264):roof(b,.762,z,.247,.052,.105,'trim')

def vanta(b,d,slot):
    if slot=='cab':
        # Slim return in gold behind the glass. Keep the long cyan sill clear.
        trace(b,d,[(1.115,.235),(.984,.324),(.916,.467)],.018,'paint')
        plate(b,d,[(3.089,-.248,-.225),(2.501,-.34,-.197),
                   (1.824,-.367,-.149),(1.332,-.296,-.128),
                   (1.146,-.219,-.143)],'dark',.023)
        with cover(b):
            plate(b,d,[(2.638,-.264,-.247),(2.002,-.298,-.205),
                       (1.464,-.238,-.193)],'trim',.015)
            plate(b,d,[(2.322,-.261,-.242),(1.726,-.248,-.225)],'green',.023)
        # Concealed access port on the solid cheek aft of the sight line.
        plate(b,d,[(1.13,.031,.097),(1.046,-.012,.152),(.941,.009,.134)],'joint',.016)
    elif slot=='core':
        plate(b,d,[(.288,.041,.108),(.156,-.031,.19),(-.206,-.045,.209),
                  (-.727,.045,.194),(-.943,.09,.155)],'dark',.034)
        with cover(b):
            plate(b,d,[(.132,.079,.114),(-.124,.035,.154),
                       (-.572,.071,.136),(-.815,.096,.126)],'joint',.021)
            plate(b,d,[(.064,.072,.095),(-.267,.065,.092),(-.61,.098,.112)],'green',.028)
        plate(b,d,[(.099,-.362,-.307),(-.238,-.459,-.248),(-.743,-.308,-.229)],'trim',.014)
    elif slot=='boost':
        for z in (-.661,-.755,-.849):
            plate(b,d,[(z,.427,.591),(z-.046,.446,.592)],'joint',.017)

def arcus(b,d,slot):
    if slot=='cab':
        # Brightly edged wraparound door and two inset footwell lights.
        trace(b,d,[(2.069,.058),(1.773,.611),(1.716,.694)],.021,'shell')
        trace(b,d,[(3.326,-.103),(2.793,-.052),(2.208,.036),
                   (1.664,.11),(1.313,.176),(1.035,.327),(.891,.497)],.018,'trim')
        plate(b,d,[(3.052,-.293,-.243),(2.724,-.38,-.217),
                   (2.128,-.413,-.195),(1.469,-.346,-.167),
                   (1.213,-.242,-.193)],'dark',.022)
        with cover(b):
            plate(b,d,[(2.831,-.303,-.282),(2.396,-.341,-.27),
                       (1.767,-.268,-.24)],'trim',.019)
            for z in (2.658,2.482):
                plate(b,d,[(z,-.312,-.276),(z-.113,-.311,-.273)],'green',.031)
        plate(b,d,[(1.518,-.061,-.013),(1.411,-.099,.002),(1.122,-.056,.019)],'trim',.013)
    elif slot=='core':
        plate(b,d,[(.273,.127,.179),(.105,.046,.232),(-.227,.045,.241),
                   (-.674,.041,.206),(-.862,.079,.141)],'shell',.027)
        with cover(b):
            plate(b,d,[(.128,.137,.167),(-.065,.093,.193),(-.524,.092,.179),
                       (-.769,.112,.139)],'dark',.017)
            plate(b,d,[(.018,.129,.147),(-.532,.113,.144)],'paint',.025)
        plate(b,d,[(.115,-.313,-.27),(-.258,-.422,-.267),
                   (-.655,-.325,-.199)],'dark',.019)
    elif slot=='boost':
        for i in range(3):
            z=-.582-i*.109
            plate(b,d,[(z,.436,.576),(z-.056,.459,.604)],'trim',.023)

def fit(b,brand,slot,tree):
    recipe={'Corvid':corvid,'Switchyard':switchyard,'Arcus':arcus,'Vanta':vanta}[brand]
    for d in ((1,) if slot=='boost' else (-1,1)):recipe(b,d,slot)
    check_mounts(b.bm,tree,brand,slot)

# Each wing owns its complete shape, including the inboard foot. Columns
# are span, leading edge, trailing edge, top and depth at that station.
PLAN={
 'Corvid':[(.61,.201,-.422,-.016,.199),(.986,.178,-.427,-.021,.189),
           (1.151,.163,-.415,-.034,.135),(1.533,.074,-.378,-.049,.113)],
 'Switchyard':[(.63,.302,-.742,.091,.296),(.991,.368,-.766,.153,.414),
               (1.213,.272,-.706,.154,.418),(1.306,.121,-.602,.089,.296)],
 'Vanta':[(.61,.18,-.26,-.059,.124),(.991,.058,-.41,-.081,.11),
          (1.415,-.231,-.54,-.134,.084),(1.711,-.469,-.646,.03,.058)],
 'Arcus':[(.578,.163,-.328,-.038,.091),(.984,.139,-.424,-.014,.084),
          (1.404,-.049,-.505,.033,.068),(1.671,-.207,-.489,.153,.055),
          (1.768,-.321,-.436,.224,.042)]
}

def wing(brand):
    rows=PLAN[brand]
    b=Builder()
    def chord(row):
        x,f,a,y,h=row
        c=f-a
        if brand=='Switchyard':
            outline=[(.0,.258),(.129,0),(.784,0),(1,.173),(1,.769),
                     (.833,1),(.137,1),(0,.732)]
        else:
            outline=[(0,.461),(.067,.187),(.26,0),(.713,.062),
                     (1,.406),(1,.689),(.308,1),(.097,.893)]
        return [(x,y-h*v,f-c*u) for u,v in outline]
    bands={'Switchyard':['dark','shell','trim'],'Corvid':['trim','dark','hull'],
           'Arcus':['shell','shell','paint','dark'],'Vanta':['dark','shell','dark']}
    b.raw_loft([chord(r) for r in rows],C('shell'),swatches=list(map(C,bands[brand])))
    b.snapshot_surface()
    kit=Builder()
    kit.hit=b.hit
    if brand=='Switchyard':
        plate(kit,1,[(.042,-.133,.006),(-.026,-.184,.054),
                    (-.431,-.184,.054),(-.517,-.146,.011)],'dark',.037)
        with cover(kit):
            for i in range(6):
                z=-.052-i*.066
                plate(kit,1,[(z,-.138,.014),(z-.034,-.138,.014)],'trim',.022)
        for z in (.044,-.514):
            roof(kit,1.101,z,.213,.058,.041,'trim')
        roof(kit,1.125,-.085,.134,.076,.026,'paint')
    elif brand=='Corvid':
        for x in (1.08,1.399):
            roof(kit,x,-.128,.083,.441,.038,'trim')
            for z in (-.251,-.024):
                roof(kit,x,z,.039,.041,.048,'metal')
        roof(kit,1.474,-.134,.073,.327,.024,'paint')
        kit.box((1.517,-.093,-.154),(.061,.175,.451),C('dark'))
        kit.box((1.549,-.057,-.075),(.021,.037,.168),C('hot'))
    elif brand=='Vanta':
        for x,z in ((1.139,-.236),(1.233,-.286),(1.327,-.338)):
            roof(kit,x,z,.039,.178,.024,'trim')
        roof(kit,1.651,-.522,.094,.05,.026,'green')
    else:
        roof(kit,1.155,-.197,.192,.263,.024,'dark')
        roof(kit,1.155,-.197,.167,.221,.029,'shell')
        roof(kit,1.626,-.319,.073,.046,.024,'green')
    check_mounts(kit.bm,b._surface,brand,'wings')
    return b,kit
