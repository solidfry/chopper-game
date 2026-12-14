"""Assault surface kit. +Z forward, +Y up. All features stay on their own host."""
from forms.materials import C
from panels import flank
from contextlib import contextmanager
from mathutils import Vector
from mathutils.bvhtree import BVHTree

@contextmanager
def cover(b):
    # Nested fittings seat against the finished cover, even on compound
    # curves. Restore the clean hull projection for the next assembly.
    previous=b.hit
    b.bm.normal_update()
    surface=BVHTree.FromBMesh(b.bm)
    def project(origin,direction,everything=False):
        p,n=previous(origin,direction)
        q,m,_,_=surface.ray_cast(Vector(origin),Vector(direction))
        if q is not None and (p is None or abs(q.x)>abs(p.x)):return q,m
        return p,n
    b.hit=project
    try:yield
    finally:b.hit=previous

def inset(b,d,rows,role,offset=.042,edge=.009):
    flank(b,d,rows,role,offset,edge=edge,embed=.023)

def trace(b,d,path,radius,role):
    # Project several points along every rail, including the bends. This keeps
    # the window frames seated on the actual canopy even where it curls under.
    pts=[]
    for (z0,y0),(z1,y1) in zip(path,path[1:]):
        count=max(1,round(max(abs(z0-z1),abs(y0-y1))/.087))
        for i in range(count):
            t=i/count
            y=y0+t*(y1-y0)
            z=z0+t*(z1-z0)
            p,_=b.hit((d*4,y,z),(-d,0,0))
            if p is None:raise ValueError(('frame missed skin',z,y))
            pts.append(p)
    z,y=path[-1]
    pts.append(b.hit((d*4,y,z),(-d,0,0))[0])
    b.tube(pts,radius,C(role),segments=6)

def latch(b,d,z,y,size=.024,lift=.034):
    x=b.hull_x(d,y,z)
    b.lathe((d*(x+lift-.019),y,z),(d,0,0),
            [(0,size),(.023,size),(.029,size*.7)],C('trim'),segments=6,cap_end=C('metal'))

def sill(b,d,brand,cab):
    # Match the rail ends across every manufacturer at the common bulkhead.
    # Their bevels make the seam. Both pieces move with their slots.
    role={'Arcus':'dark','Vanta':'dark','Corvid':'hull','Switchyard':'hull'}[brand]
    if cab:
        rows=[(3.184,-.231,-.173),(2.912,-.389,-.107),(2.269,-.401,-.077),
              (1.746,-.377,-.066),(1.291,-.351,-.058),(.982,-.346,-.057),(.69,-.338,-.056)]
    else:
        rows=[(.69,-.338,-.056),(.413,-.366,-.073),(.101,-.424,-.112),
              (-.501,-.442,-.178),(-1.113,-.411,-.223),(-1.325,-.342,-.264)]
    # The Corvid cab already has a deep cast base for this panel.
    if brand=='Corvid' and cab:
        rows=rows[:3]+[(1.998,-.389,-.087),(1.713,-.361,-.076),
                       (1.196,-.349,-.061),(.908,-.343,-.059),rows[-1]]
    inset(b,d,rows,role,.079,.023)
    if cab:
        steps=[(2.821,-.286,-.212),(2.201,-.281,-.164),(1.687,-.241,-.143),(1.081,-.217,-.131)]
        inset(b,d,steps,'carbon',.094,.007)
        if brand in ('Vanta','Arcus'):
            inset(b,d,[(2.75,-.257,-.231),(2.186,-.219,-.187),(1.691,-.191,-.171)],
                  'green' if brand=='Vanta' else 'paint',.104,.002)
        else:
            for i in range(3):
                z=2.687-.143*i
                inset(b,d,[(z,-.261,-.219),(z-.089,-.258,-.213)],'hot',.109,.004)
    else:
        inset(b,d,[(.455,-.269,-.179),(.129,-.297,-.219),(-.603,-.321,-.253),
                   (-1.039,-.329,-.282)],'carbon',.097,.007)
    for z in ((.823,2.953) if cab else (.54,-1.17)):
        latch(b,d,z,-.232 if cab or z>0 else -.301,.022,.085)

def vanta(b,d,cab):
    if cab:
        # Two separate canopy rails, a graphite A pillar and a recessed
        # triangular service bay leave the uninterrupted front visor visible.
        trace(b,d,[(3.962,.132),(2.618,.156),(1.521,.179),(1.272,.367),(1.303,.97)],.019,'carbon')
        trace(b,d,[(1.304,.957),(1.438,1.032),(1.798,.979),(2.163,.878),
                   (2.804,.709),(3.239,.619),(3.559,.509),(3.867,.357)],.026,'trim')
        # Dark brow across the high rear corner of the windscreen.
        inset(b,d,[(1.844,.981,1.022),(1.693,.998,1.082),(1.363,1.035,1.123),
                   (1.287,.966,1.074)],'dark',.031,.009)
        inset(b,d,[(1.217,.273,.699),(1.118,.211,.841),(.814,.271,.787),(.764,.423,.669)],'dark',.032)
        with cover(b):
            for i in range(4):
                z=1.135-i*.078
                inset(b,d,[(z,.392,.692),(z-.037,.439,.719)],'carbon',.022,.005)
            inset(b,d,[(1.141,.298,.313),(.911,.338,.356)],'green',.021,.002)
        for i in range(3):
            z=3.589-i*.082
            inset(b,d,[(z,-.129,.022),(z-.033,-.134,.016)],'carbon',.023,.003)
    else:
        inset(b,d,[(.604,.307,.443),(.459,.271,.521),(.076,.253,.46),
                   (-.42,.241,.342)],'dark',.034)
        inset(b,d,[(.448,.364,.398),(-.13,.298,.316)],'green',.046,.003)
        for i in range(5):
            z=-.68-i*.129
            inset(b,d,[(z,-.419,-.246),(z-.063,-.402,-.258)],'trim',.108,.006)

def switchyard(b,d,cab):
    if not cab:
        # Engine access covers below the heavier shoulder pods.
        inset(b,d,[(.522,-.569,-.423),(.295,-.665,-.452),(-.57,-.698,-.494),
                   (-.791,-.62,-.512)],'dark')
        for i in range(6):
            z=.271-i*.141
            inset(b,d,[(z,-.606,-.493),(z-.067,-.621,-.507)],'metal',.062)
        return
    trace(b,d,[(3.486,-.013),(2.557,.384),(2.341,.513),(2.309,.785)],.041,'dark')
    # Squared service hatch with raised lip and two recessed cooling banks.
    inset(b,d,[(2.267,.24,.48),(2.106,.127,.693),(1.159,.128,.77),
               (.926,.233,.685),(.911,.344,.539)],'carbon',.039,.018)
    inset(b,d,[(2.214,.284,.479),(2.062,.169,.653),(1.175,.174,.722),
               (.984,.261,.632),(.969,.36,.531)],'hull',.059,.021)
    for i in range(7):
        z=1.922-i*.107
        inset(b,d,[(z,.31,.559),(z-.054,.316,.57)],'carbon',.082,.006)
    for z in (2.013,1.111):
        for h in (.253,.585):latch(b,d,z,h,.029,.071)
    for i in range(3):
        z=1.114-i*.103
        inset(b,d,[(z,-.331,-.102),(z-.055,-.327,-.095)],'paint',.117,.006)

def arcus(b,d,cab):
    if cab:
        trace(b,d,[(3.391,.319),(3.001,.441),(2.163,.508),(1.284,.569),
                   (1.095,.639),(.942,.834),(.921,1.035)],.022,'dark')
        inset(b,d,[(2.758,.174,.21),(2.534,.108,.279),(2.047,.125,.344),
                   (1.268,.195,.406),(1.101,.314,.401)],'hull',.037,.017)
        inset(b,d,[(2.539,.167,.197),(2.051,.182,.221),(1.281,.247,.274)],'paint',.053,.004)
        for i in range(3):
            z=1.027-i*.077
            inset(b,d,[(z,.121,.356),(z-.032,.159,.358)],'dark',.022,.004)
    else:
        inset(b,d,[(.589,.16,.331),(.39,.177,.446),(-.04,.196,.379),
                   (-.314,.226,.301)],'hull')
        inset(b,d,[(.46,.234,.261),(-.174,.253,.271)],'paint',.054,.003)

def corvid(b,d,cab):
    if cab:
        trace(b,d,[(3.746,.143),(2.311,.196),(1.965,.229),(1.79,.321),(1.769,.828),(1.751,.932)],.038,'trim')
        # External frame over the blind side of the crew cabin.
        inset(b,d,[(1.741,.331,.622),(1.619,.263,.789),(.955,.238,.808),
                   (.829,.301,.692)],'dark',.052,.019)
        inset(b,d,[(1.687,.356,.609),(1.575,.319,.726),(1.011,.304,.751),
                   (.896,.36,.657)],'hull',.071,.013)
        with cover(b):
            for z in (1.549,1.317,1.085):
                inset(b,d,[(z,.312,.714),(z-.047,.308,.73)],'gunmetal',.032,.005)
                for y in (.369,.658):latch(b,d,z-.018,y,.023,.037)
        for j in range(4):
            z=3.666-.098*j
            inset(b,d,[(z,-.184,.043),(z-.062,-.181,.046)],'carbon',.043)
    else:
        inset(b,d,[(.552,.177,.371),(.426,.146,.465),(-.245,.173,.366),
                   (-.434,.219,.315)],'dark')
        for i in range(5):
            z=.379-i*.11
            inset(b,d,[(z,.197,.362),(z-.048,.206,.371)],'metal',.061)

def fit(b,brand,slot):
    cab=slot=='cab'
    for d in (-1,1):
        sill(b,d,brand,cab)
        {'Vanta':vanta,'Arcus':arcus,'Corvid':corvid,'Switchyard':switchyard}[brand](b,d,cab)

