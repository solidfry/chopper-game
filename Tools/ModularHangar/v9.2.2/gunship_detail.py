"""M2 Gunship. Shape both halves of the socket, then fit the finish to each part."""
import numpy as np
from sections import section
from forms.materials import C
from assault_detail import cover,trace
from fittings import plate,fastener,handle,check_mounts

# Distances from the front bulkhead, half-width, keel, crown (metres).
# Keep the first 200 mm nearly parallel so cross-brand joints stay straight.
SOCKET=(.766,-.738,1.015)
PROFILES={
 'gunship':(.98,(.23,.771,-.735,1.03),(.54,.764,-.73,1.057)),
 'gunshipcab':(1.24,(.23,.758,-.735,1.017),(.57,.73,-.731,1.009)),
 'thirdrail':(1.02,(.23,.768,-.693,1.013),(.55,.779,-.668,1.03)),
 'visor':(.94,(.23,.767,-.703,.961),(.55,.773,-.695,.845)),
 'harrow':(1.46,(.28,.774,-.713,1.046),(.77,.765,-.654,1.03),(1.13,.722,-.593,.96)),
 'harrowcab':(1.19,(.25,.762,-.741,1.027),(.65,.739,-.764,1.022)),
 'lance':(.78,(.24,.77,-.705,1.052),(.47,.793,-.672,1.13)),
 'tandem':(1.02,(.23,.754,-.702,1.016),(.59,.72,-.664,1.005))
}

def interface(base,record):
    key=record['id']
    span,*knots=PROFILES[key]
    cab=record['slot']=='cab'
    sign=-1 if cab else 1
    stations=np.linspace(0,span,81)
    cuts=sign*np.maximum(stations,.0001)-(0 if cab else .54)
    original=np.array(section(base/record['asset'],cuts))
    rail=key in ('visor','thirdrail')
    if rail:
        # Switchyard has a separate 150 mm deep keel runner. Tuck it into
        # the belly at the swap plane, then bring it out under the hull.
        original[:,1]=np.interp(stations,[0,.25,.65,span],
                      [-.661,-.672,-.692,original[-1,1]+.15])

    anchors=np.array([(0,*SOCKET),*knots,(span,*original[-1])])
    factors=np.stack([np.interp(stations,anchors[:,0],a) for a in anchors[:,1:].T],axis=1)/original
    slopes=np.gradient(factors,stations,axis=0)*sign
    def shape(v,n):
        u=max(0,(v.x+.54)*sign)
        if u>=span:return
        if rail and v.z<-.661:
            t=min(1,u/.58)
            fade=.01+.99*t
            n.z/=fade
            if t<1:n.x-=sign*n.z*(v.z+.661)*.99/.58
            v.z=-.661+(v.z+.661)*fade
        for axis,i in ((1,0),(2,1 if v.z<0 else 2)):
            f=np.interp(u,stations,factors[:,i])
            n[axis]/=f
            n.x-=n[axis]*v[axis]*np.interp(u,stations,slopes[:,i])
            v[axis]*=f
    return shape


def corvid(b,d,slot):
    if slot=='cab':
        # Faceted storm frame around two clear panes, with replaceable sill
        # plates. End the front pane before the existing nose louvres.
        trace(b,d,[(3.834,-.127),(3.147,-.105),(2.433,-.076),
                   (1.654,-.039),(1.077,-.008),(1.013,.144),(1.003,.715),
                   (1.027,.917)],.046,'trim')
        trace(b,d,[(2.451,-.049),(2.377,.482),(2.303,.758)],.046,'hull')
        trace(b,d,[(3.762,.137),(3.36,.263),(2.853,.493),
                   (2.345,.717),(1.798,.845),(1.076,.93)],.032,'dark')
        plate(b,d,[(3.648,-.239,-.171),(3.347,-.339,-.14),
                   (2.667,-.345,-.112),(2.533,-.246,-.114)],'hull',.059)
        with cover(b):
            for i in range(5):
                z=3.238-i*.114
                plate(b,d,[(z,-.282,-.192),(z-.065,-.279,-.175)],'carbon',.026)
        plate(b,d,[(2.432,-.286,-.091),(2.271,-.437,-.079),
                   (1.532,-.445,-.047),(1.124,-.316,-.029),
                   (1.063,-.179,-.038)],'hull',.066)
        with cover(b):
            plate(b,d,[(2.309,-.268,-.18),(2.17,-.343,-.138),
                       (1.592,-.331,-.115),(1.451,-.201,-.102)],'dark',.022)
            for z in (2.298,1.224):fastener(b,d,z,-.136)
            for i in range(3):
                z=1.53-.085*i
                plate(b,d,[(z,-.27,-.161),(z-.04,-.255,-.154)],'paint',.033)
        with cover(b):handle(b,d,1.916,-.226,.431,.074)
    if slot=='core':
        plate(b,d,[(.117,-.416,.284),(-.117,-.494,.319),
                   (-.727,-.433,.319),(-1.251,-.285,.24)],'dark',.031)
        with cover(b):
            for z in (-.115,-.532,-.949):
                plate(b,d,[(z+.061,-.332,.282),(z-.067,-.346,.287)],'hull',.048)
                for y in (.22,-.295):fastener(b,d,z,y,.026)
            plate(b,d,[(-.214,.107,.243),(-.428,.105,.242)],'trim',.036)
            plate(b,d,[(-.643,.106,.241),(-.847,.108,.237)],'trim',.036)
        handle(b,d,-1.161,.108,.289,.102)

def switchyard(b,d,slot):
    if slot=='cab':
        # The long central wedge stays exposed even with the Mk III outriggers.
        trace(b,d,[(4.524,-.063),(3.376,.047),(2.41,.152),(2.23,.461)],.031,'trim')
        plate(b,d,[(2.39,.202,.385),(2.142,.124,.569),
                   (1.445,.155,.619),(1.31,.234,.487)],'dark',.044)
        with cover(b):
            plate(b,d,[(2.297,.266,.371),(2.113,.203,.507),
                       (1.491,.236,.529),(1.397,.286,.456)],'hull',.038)
        with cover(b):
            for z in (2.071,1.947,1.823,1.699):
                plate(b,d,[(z,.292,.422),(z-.061,.319,.454)],'carbon',.022)
            fastener(b,d,1.534,.372,.032)
        # Parallel impact strips following the lower jaw.
        plate(b,d,[(2.314,-.276,-.14),(2.018,-.367,-.054),
                   (1.283,-.348,-.033),(1.057,-.208,-.085)],'hull',.049)
        with cover(b):
            plate(b,d,[(2.131,-.241,-.171),(1.894,-.256,-.131),
                       (1.331,-.213,-.109)],'joint',.028)
            for i in range(3):
                z=1.571-i*.093
                plate(b,d,[(z,-.201,-.124),(z-.046,-.194,-.117)],'paint',.044)
    if slot=='core':
        # Also visible with the slimmer Cleat option.
        plate(b,d,[(.125,-.432,.154),(-.087,-.52,.253),
                   (-.98,-.467,.244),(-1.328,-.32,.131)],'trim',.044)
        with cover(b):
            for z in (-.223,-.841):
                plate(b,d,[(z+.255,-.34,.075),(z+.157,-.419,.178),
                           (z-.216,-.387,.172),(z-.285,-.311,.093)],'hull',.048)
            for z in (-.015,-.698,-1.013):
                fastener(b,d,z,-.278,.034)

def wing(b,key):
    if key=='armour':
        # Cast end caps and recessed seams around the two original inset bays.
        for z in (.412,-.687,-1.918):
            plate(b,1,[(z+.059,-.122,.367),(z-.052,-.134,.372)],'trim',.044)
            with cover(b):
                for y in (-.062,.306):fastener(b,1,z,y,.026)
        plate(b,1,[(1.637,-.086,.242),(1.511,-.145,.348),
                   (.932,-.141,.375),(.79,-.058,.301)],'hull',.037)
        with cover(b):
            plate(b,1,[(1.461,.013,.217),(.978,.014,.236)],'dark',.016)
            for i in range(3):
                z=1.368-.116*i
                plate(b,1,[(z,.065,.185),(z-.055,.071,.199)],'paint',.025)
        handle(b,1,-.104,.427,.412,.078)
        return
    # Lay each cap in the plane of the host wing. The outboard vane of
    # the Kite sits higher than the root and has a different sweep.
    x,z,slant={
        'gunshipwings':(1.318,-.363,.11),'cleat':(1.278,-.478,.14),
        'kite':(1.79,-.87,.32),'foil':(1.316,-.512,.214),
        'harrowwings':(1.774,-.796,.28)
    }[key]
    rugged=key in ('gunshipwings','cleat')
    for i in (-1,0,1):
        u=x+i*.124
        v=z-i*slant*.124
        pos=b.lay((u,2,v),(0,-1,0),(.033 if rugged else .017,
                  .065 if rugged else .039,.417 if rugged else .287),
                  C('trim' if i or rugged else 'paint'),forward=(slant,0,1),embed=.009)
        if pos is None:raise ValueError(('Wing surface missed',key,u,v))
        if rugged:
            for offset in (-.146,.146):
                b.lay((u+offset*slant,2,v+offset),(0,-1,0),(.045,.044,.042),C('metal'),embed=.01)

def vanta(b,d,slot):
    if slot=='cab':
        # The original unbroken black canopy and its illuminated outline
        # carry the silhouette. Keep the new intake below that outline.
        plate(b,d,[(2.477,-.158,-.081),(2.401,-.241,-.024),
                   (2.181,-.316,.028),(1.359,-.292,.073),
                   (1.061,-.138,.039)],'dark',.047)
        with cover(b):
            plate(b,d,[(2.398,-.152,-.111),(2.251,-.202,-.061),
                       (1.828,-.217,-.029),(1.266,-.121,-.018)],'carbon',.023)
            plate(b,d,[(2.303,-.165,-.15),(2.182,-.186,-.159),
                       (1.592,-.183,-.161)],'green',.031)
            for z in (1.777,1.663,1.549):
                plate(b,d,[(z,-.125,-.066),(z-.055,-.117,-.059)],'trim',.039)
        # A short swept gasket echoes the gold return on the rear of the glass.
        trace(b,d,[(1.271,.259),(1.152,.405),(1.134,.743),
                   (1.238,.947)],.018,'dark')
        plate(b,d,[(1.268,.109,.161),(1.162,.191,.283),
                   (1.065,.268,.305)],'paint',.018)
    if slot=='core':
        plate(b,d,[(.101,.082,.193),(-.174,.024,.286),(-.706,.018,.315),
                   (-1.294,.064,.256),(-1.496,.131,.195)],'dark',.033)
        with cover(b):
            plate(b,d,[(-.046,.149,.18),(-.401,.111,.218),
                       (-.932,.124,.243),(-1.354,.163,.184)],'joint',.019)
            plate(b,d,[(-.194,.131,.149),(-.424,.123,.147),
                       (-.944,.133,.154)],'green',.023)
            for z in (-1.012,-1.106,-1.2):
                plate(b,d,[(z,.111,.21),(z-.043,.126,.207)],'trim',.034)
        plate(b,d,[(.075,-.315,-.232),(-.264,-.413,-.203),
                   (-.775,-.338,-.187),(-1.032,-.239,-.185)],'trim',.026)

def arcus(b,d,slot):
    if slot=='cab':
        # Preserve both door outlines. The leading and rear lights sit at
        # different heights to follow the two tandem seating positions.
        trace(b,d,[(3.514,.122),(3.063,.224),(2.579,.295),
                   (2.48,.319)],.019,'metal')
        trace(b,d,[(2.315,.353),(1.885,.398),(1.399,.427),
                   (.899,.444),(.83,.735)],.021,'dark')
        plate(b,d,[(3.386,-.124,-.047),(3.113,-.227,-.019),
                   (2.54,-.193,-.028),(2.394,-.09,-.043)],'trim',.017)
        plate(b,d,[(2.36,-.18,-.057),(2.155,-.297,-.029),
                   (1.516,-.304,-.023),(1.085,-.216,-.078)],'dark',.034)
        with cover(b):
            plate(b,d,[(2.232,-.165,-.114),(1.939,-.212,-.086),
                       (1.549,-.205,-.106),(1.276,-.166,-.132)],'trim',.018)
            plate(b,d,[(2.106,-.146,-.126),(1.863,-.161,-.133),
                       (1.497,-.166,-.146)],'paint',.029)
            plate(b,d,[(3.167,-.127,-.107),(2.668,-.12,-.091)],'paint',.012)
    if slot=='core':
        plate(b,d,[(.072,.144,.219),(-.227,.115,.281),
                   (-.837,.112,.312),(-1.301,.17,.278),(-1.468,.2,.226)],'shell',.02)
        with cover(b):
            plate(b,d,[(-.067,.183,.201),(-.32,.162,.241),
                       (-.961,.181,.258),(-1.248,.207,.229)],'dark',.016)
            plate(b,d,[(-.293,.184,.204),(-.853,.203,.221)],'paint',.023)
        plate(b,d,[(.083,-.329,-.236),(-.141,-.409,-.222),
                   (-.642,-.416,-.207),(-1.041,-.325,-.213)],'dark',.023)
        with cover(b):
            for z in (-.511,-.644,-.777):
                plate(b,d,[(z,-.344,-.27),(z-.082,-.325,-.254)],'trim',.017)

def fit(b,brand,slot,key,tree):
    if slot=='wings':wing(b,key)
    else:
        recipe={'Corvid':corvid,'Switchyard':switchyard,'Arcus':arcus,'Vanta':vanta}[brand]
        for d in (-1,1):recipe(b,d,slot)
    check_mounts(b.bm,tree,brand,slot)
