"""M4 detailing in assembled coordinates, +Z forward, Y up.
Read the last approved surfaces once per slot. Details are independently
projected and exported on that slot so paired or swapped parts remain local.
"""
import bpy, json, struct
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from forms.geo import Builder
from forms.materials import C
from fittings import plate, handle, fastener, check_mounts, cover, trace

def retessellate(positions,normals,uv,tris):
    # Some inherited panel cuts consist of three points on one line. Use the
    # neighbouring triangle's diagonal within this material. Interpolate the
    # packed attributes on its side of the seam without moving the outline.
    from collections import defaultdict
    edges=defaultdict(list)
    def key(i,j):
        return tuple(sorted((positions[i],positions[j])))
    def sides(tri):
        for i in range(3):yield tri[i],tri[i-2],tri[i-1]
    for j,tri in enumerate(tris):
        for a,b,_ in sides(tri):edges[key(a,b)].append(j)
    changed=set()
    for i,tri in enumerate(tris):
        if i in changed:continue
        a,b,c=max(sides(tri),key=lambda e:(Vector(positions[e[1]])-Vector(positions[e[0]])).length)
        ab=Vector(positions[b])-Vector(positions[a])
        ac=Vector(positions[c])-Vector(positions[a])
        if ab.length<.012 or ab.cross(ac).length>ab.length*.000012:continue
        t=ab.dot(ac)/ab.length_squared
        if not .008<t<.992:continue
        pair=edges[key(a,b)]
        if len(pair)!=2:continue
        j=pair[0] if pair[1]==i else pair[1]
        if i==j or j in changed:continue
        for u,v,d in sides(tris[j]):
            if positions[u]!=positions[b] or positions[v]!=positions[a]:continue
            if edges.get(key(c,d)):continue
            if ab.cross(Vector(positions[d])-Vector(positions[a])).length<.00001:continue
            q=len(positions)
            positions.append(positions[c])
            normals.append(tuple(Vector(normals[v]).lerp(Vector(normals[u]),t).normalized()))
            uv.append(tuple(Vector(uv[v]).lerp(Vector(uv[u]),t)))
            tris[i]=(u,q,d)
            tris[j]=(q,v,d)
            changed.update((i,j))
            break

def restore(base,record,slot,group,root,mats):
    raw=(base/record['asset']).read_bytes()
    n=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+n])
    def read(index,fmt):
        a=doc['accessors'][index]
        buf=doc['bufferViews'][a['bufferView']]
        start=28+n+buf.get('byteOffset',0)+a.get('byteOffset',0)
        return list(struct.iter_unpack(fmt,raw[start:start+struct.calcsize(fmt)*a['count']]))
    offset=Vector(slot['mount'])
    key=record['id']
    brand=record['brand']
    sid=slot['id']
    points,faces=[],[]
    for p in doc['meshes'][0]['primitives']:
        mat=doc['materials'][p['material']]
        attr=p['attributes']
        positions=read(attr['POSITION'],'<fff')
        normals=read(attr['NORMAL'],'<fff')
        uv=read(attr['TEXCOORD_0'],'<ff')
        idx=[i for i, in read(p['indices'],'<I')]
        tris=list(zip(idx[::3],idx[1::3],idx[2::3]))
        if sid in ('cab','core') and not mat.get('extras',{}).get('forge'):
            retessellate(positions,normals,uv,tris)
        verts,norm=[],[]
        for (a,h,c),(na,nh,nc) in zip(positions,normals):
            v=Vector((a,-c,h))+offset
            normal=Vector((na,-nc,nh))
            verts.append(v-offset)
            norm.append(normal.normalized())
            points.append((v.y,v.z,-v.x))
        count=len(points)-len(verts)
        faces.extend((a+count,b+count,c+count) for a,b,c in tris)
        mesh=bpy.data.meshes.new(key+'_'+mat['name'])
        mesh.from_pydata(verts,[],tris,shade_flat=False)
        mesh.materials.append(mats[C(mat['name'])])
        tex=mesh.uv_layers.new(name='Packed')
        tex.data.foreach_set('uv',[v for tri in tris for i in tri for v in uv[i]])
        mesh.normals_split_custom_set_from_vertices(norm)
        mesh.update()
        obj=bpy.data.objects.new(mesh.name,mesh)
        obj['forge']=bool(mat.get('extras',{}).get('forge'))
        group.objects.link(obj)
        obj.parent=root
    b=Builder()
    tree=BVHTree.FromPolygons(points,faces,all_triangles=True)
    b.hit=lambda origin,direction,everything=False:tree.ray_cast(Vector(origin),Vector(direction))[:2]
    for d in ((1,) if sid in ('wings','boost') else (-1,1)):
        RECIPES[brand][key](b,d)
    check_mounts(b.bm,tree,brand,key)
    gap,point=max(((tree.find_nearest(v.co)[3],v.co) for v in b.bm.verts),key=lambda pair:pair[0])
    # A long edge can still tilt off a raised lip even when the other
    # end passes the contact test. Include grab rails in the 120 mm limit.
    assert gap<=.12, ('M4 fitting clearance',key,round(gap*1000,1),tuple(point))
    return b

def strip(b,d,a,c,y,t,role,lift=.025):
    plate(b,d,[(a,y-t/2,y+t/2),(c,y-t/2,y+t/2)],role,lift)

def top(b,x,z,width,length,role,depth=.027):
    if b.lay((x,3,z),(0,-1,0),(depth,width,length),C(role),embed=.011) is None:
        raise ValueError(('roof miss',x,z))

def latch(b,d,z,y):
    strip(b,d,z-.069,z+.069,y,.067,'joint',.019)
    strip(b,d,z-.047,z+.047,y,.026,'metal',.032)

def vent(b,d,z,y,length,height,n,slant=0,role='trim'):
    # A recessed grille with individual blades on the outer plate. Offset
    # each blade's upper edge aft for a swept bank on the Vanta housings.
    strip(b,d,z+length/2,z-length/2,y,height,'joint',.021)
    pitch=(length-.055-abs(slant))/n
    with cover(b):
        for i in range(n):
            center=z+pitch*(i-(n-1)/2)
            a=height*.38
            if slant:
                # Project a raked flat blade along the underlying side normal.
                b.lay((4*d,y,center),(-d,0,0),(.031,pitch*.43,2*a),
                      C(role),forward=(0,2*a,-slant),embed=.012)
            else:
                strip(b,d,center-pitch*.21,center+pitch*.21,y,2*a,role,.014)

def hatch(b,d,z,y,length,height,face):
    # Short straight sections keep the corners seated on curved skins.
    def panel(w,h,mat,depth):
        r=min(.045,h*.2)
        plate(b,d,[(z+w/2,y-h/2+r,y+h/2-r),(z+w/2-r,y-h/2,y+h/2),
                   (z-w/2+r,y-h/2,y+h/2),(z-w/2,y-h/2+r,y+h/2-r)],mat,depth)
    panel(length,height,'joint',.014)
    panel(length-.038,height-.038,face,.024)
    with cover(b):
        for side in (-1,1):
            fastener(b,d,z+side*(length*.5-.068),y,.019)

def pins(b,d,points,r=.019):
    for z,y in points:
        fastener(b,d,z,y,r)

def pad(b,x,z,w,length,face='hull',depth=.033):
    # Edge and insert sample the same face normal on the swept upper skin.
    top(b,x,z,w,length,'joint',depth)
    top(b,x,z,w-.042,length-.044,face,depth+.013)

def brace(b,d,z,y,h,w=.109,face='trim'):
    # Squared strap with a visible foot and nut at each end.
    strip(b,d,z-w/2,z+w/2,y,h,face,.036)
    with cover(b):
        for side in (-1,1):
            fastener(b,d,z,y+side*(h/2-.062),.03)

def sill(b,d,points,r=.021,role='trim'):
    trace(b,d,points,r,role)
    for (z,y),(z1,y1) in zip(points,points[1:]):
        def at(t):return (z+(z1-z)*t,y+(y1-y)*t)
        trace(b,d,[at(.39),at(.61)],r+.009,'metal')

def pipe(b,d,path,r=.026):
    # Return both ends into the host. Collars and bends share part space.
    coords=[]
    for i,(z,y) in enumerate(path):
        p,_=b.hit((d*4,y,z),(-d,0,0))
        if p is None:raise ValueError(('pipe misses',z,y))
        p.x+=d*(-.017 if i in (0,len(path)-1) else .044)
        coords.append(p)
    b.tube(coords,r,C('metal'),segments=8)
    for z,y in (path[1],path[-2]):
        x=b.hull_x(d,y,z)
        b.cylinder((d*(x-.025),y,z),(d*(x+.04),y,z),r*1.48,C('trim'),segments=8)

def yard_cab(b,d):
    # Segmented brow, thick blind pillar and a steel lower rail. Preserve
    # the narrow black glazing and the broad, armoured first read.
    trace(b,d,[(2.483,.81),(2.792,.811),(3.241,.795),(3.641,.772),
               (4.009,.729),(4.232,.68)],.037,'trim')
    for z,y in [(2.659,.84),(3.528,.806),(4.014,.755)]:
        strip(b,d,z-.051,z+.051,y,.139,'dark',.033)
        with cover(b):fastener(b,d,z,y,.028)
    sill(b,d,[(2.453,.128),(3.114,.123),(3.834,.112),(4.331,.098)],.024)
    brace(b,d,2.336,.346,.457,.144)
    for z in (2.456,3.761,4.271):
        brace(b,d,z,-.296,.379,.104)
    trace(b,d,[(2.375,-.669),(2.821,-.657),(3.28,-.628),(3.765,-.592),(4.104,-.502)],.035,'dark')
    for z,y in [(2.675,-.476),(3.526,-.468),(4.009,-.421)]:
        latch(b,d,z,y)
    # A pair of wear pads at the outer front corners.
    strip(b,d,4.57,4.809,-.296,.087,'trim',.046)
    pins(b,d,[(2.979,-.1),(3.33,-.102),(4.461,-.239),(4.79,-.291)],.027)

def yard_core(b,d):
    # Lower loading rail below the wing pods. The end catches are still
    # visible when the deep factory shoulders are installed.
    for z in (.801,.512):
        brace(b,d,z,-.615,.351,.137,'trim')
    for z in (-.13,-1.364):
        handle(b,d,z,-.749,.315,.086)
    hatch(b,d,-2.246,.432,.437,.248,'dark')
    with cover(b):latch(b,d,-2.247,.433)
    pins(b,d,[(.281,.547),(-.681,.562),(-1.503,.566),(-2.538,.338)],.027)

def yard_drive(b,d):
    # Clamp the broad engine case in three places. Leave the existing
    # horizontal pull, louvre bank and amber bars visible between straps.
    for z in (.806,-.907,-1.996):
        brace(b,1,z,1.079,.445,.112)
    for a,c in [(.72,-.42),(-.967,-1.871)]:
        strip(b,1,a,c,1.294,.048,'dark',.024)
    pad(b,1.454,-1.249,.464,.601,'trim',.03)
    for j in range(5):
        top(b,1.454,-1.456+j*.104,.369,.043,'metal',.059)
    for z in (.702,.923):
        top(b,1.41,z,.527,.051,'trim',.047)
    pins(b,1,[(.499,.859),(-.287,.859),(-1.433,1.221)],.023)

def yard_wing(b,d):
    # The side pod is a removable freight cassette. Two thick end frames
    # catch the light and leave the three diagonal paint bars unobstructed.
    for z in (.251,-.722):
        brace(b,1,z,.088,.614,.118)
    for z in (1.07,-1.488):
        b.box((1.822,.68,z),(.472,.047,.491),C('dark'))
        for off in (-.139,.139):
            b.box((1.811,.709,z+off),(.348,.033,.064),C('trim'))
    for z in (.281,-.658):
        b.box((1.879,.691,z),(.557,.051,.096),C('trim'))
    for z in (1.312,.784,-1.238,-1.731):
        fastener(b,1,z,.344,.033)
    for a,c in [(1.333,.782),(-1.217,-1.734)]:
        strip(b,1,a,c,.414,.067,'trim',.033)

def lifter_cab(b,d):
    # Work around the Forge nose cap, ladder and recessed side panels.
    # Offset sections of tubing follow the step behind the windshield.
    pipe(b,d,[(2.743,.613),(2.826,.617),(3.032,.634),(3.309,.637),
              (3.434,.619),(3.486,.588)],.03)
    brace(b,d,2.124,-.149,.371,.131)
    for z in (2.805,3.726):
        latch(b,d,z,-.303)
    trace(b,d,[(2.805,-.857),(3.156,-.868),(3.585,-.842),(3.85,-.79)],.033,'trim')
    pins(b,d,[(2.343,-.656),(2.651,-.172),(3.211,.221),(3.56,.203),
              (3.877,-.396),(3.978,-.704),(4.156,-.524)],.026)
    # Independent corner plates frame the rounded lower nose.
    plate(b,d,[(4.061,-.77,-.626),(4.154,-.793,-.528),
              (4.262,-.75,-.497),(4.333,-.698,-.537)],'trim',.031)
    with cover(b):fastener(b,d,4.203,-.638,.031)

def lifter_core(b,d):
    # The factory skin already has five metal window posts. Use the
    # posts as stations for the exposed lower runner and its footings.
    for z in (.798,.006,-.805,-1.596):
        strip(b,d,z-.066,z+.066,-.06,.193,'trim',.04)
        with cover(b):fastener(b,d,z,-.06,.035)
    for a,c in [(1.13,.89),(.74,.112),(-.11,-.702),(-.913,-1.446),(-1.702,-2.074)]:
        trace(b,d,[(a,-.124),((a+c)/2,-.119),(c,-.124)],.031,'metal')
    brace(b,d,-2.653,.182,.454,.131)
    latch(b,d,1.102,.117)
    pins(b,d,[(.577,.132),(-.381,.131),(-1.246,.126),(-2.037,.121)],.022)

def lifter_drive(b,d):
    # Rear cooling pack, two retaining bands and a short exposed line.
    vent(b,1,-.826,1.125,.611,.224,6,role='metal')
    for z in (.857,-.352,-1.287):
        brace(b,1,z,1.125,.433,.098)
    pipe(b,1,[(.699,1.296),(.611,1.315),(.282,1.312),
              (-.083,1.307),(-.147,1.281)],.021)
    top(b,1.405,.298,.19,.609,'dark',.026)
    for z in (.078,.483):
        top(b,1.405,z,.233,.051,'metal',.042)
    pins(b,1,[(.533,.908),(-.097,.908),(-.687,.91),(-1.028,.91)],.023)

def lifter_wing(b,d):
    # Keep the salvaged red canisters and tool recesses. Add an external
    # guard rail across the top with two inspection lids inboard of it.
    for x,z in [(1.676,.654),(1.672,-1.642)]:
        pad(b,x,z,.301,.614,'hull',.033)
        for off in (-.189,.189):
            top(b,x,z+off,.232,.055,'trim',.059)
    for a,c in [(1.015,.36),(.192,-.995),(-1.231,-1.946)]:
        top(b,1.895,(a+c)/2,.047,a-c,'trim',.051)
    for z in (1.13,.287,-1.13,-2.093):
        top(b,1.764,z,.375,.071,'metal',.06)
        fastener(b,d,z,-.559,.032)
    pipe(b,d,[(-2.211,-.633),(-2.269,-.643),(-2.393,-.652),
              (-2.448,-.674),(-2.501,-.721)],.031)
def cargo_cab(b,d):
    # Leave the flush roof and broad single screen alone. A short angled
    # divider meets the existing sill ahead of the side window.
    trace(b,d,[(3.476,.325),(3.351,.574),(3.213,.853),(3.128,1.064)],.032,'dark')
    trace(b,d,[(3.522,.29),(3.392,.564),(3.261,.853),(3.173,1.038)],.012,'metal')
    sill(b,d,[(2.203,.298),(2.716,.275),(3.136,.259),(3.462,.245)],.019)
    latch(b,d,2.475,.164)
    trace(b,d,[(3.612,.147),(3.873,.164),(4.115,.194)],.018,'trim')
    pins(b,d,[(2.17,-.347),(2.718,-.337),(3.253,-.337),(3.62,-.342)],.02)
    vent(b,d,3.899,-.183,.337,.143,4,.052,'metal')
    trace(b,d,[(2.47,-.872),(2.853,-.862),(3.198,-.822),(3.586,-.75)],.02,'trim')

def cargo_core(b,d):
    # A pair of flush sliding doors above the factory deck. Lock blocks
    # and upper tracks sit on each door, not across the centre gap.
    for a,c in [(.973,.137),(-.432,-1.411)]:
        trace(b,d,[(a,-.204),((a+c)/2,-.198),(c,-.204)],.016,'trim')
        for z in (a-.104,c+.104):
            strip(b,d,z-.034,z+.034,-.204,.084,'metal',.02)
        latch(b,d,(a+c)/2,-.621)
    vent(b,d,-2.101,-.334,.497,.176,5,.079,'metal')
    pins(b,d,[(-1.781,-.57),(-2.282,-.58),(-2.457,-.211)],.022)

def cargo_drive(b,d):
    # Heat shroud on the side of the engine. No roof additions where the
    # low quad rotor carrier bears on the roof.
    vent(b,d,-1.602,1.021,.548,.158,5,.049,'metal')
    for z in (.907,-1.174,-2.011):
        trace(b,d,[(z+.043,.922),(z,1.035),(z-.046,1.151)],.02,'trim')
    strip(b,d,.59,-.516,.944,.031,'trim',.021)
    strip(b,d,-.573,-.754,.944,.031,'paint',.021)
    pins(b,d,[(.72,.961),(-.932,.959)],.017)

def cargo_wing(b,d):
    # Paired panel breaks above the existing string of small cargo lights.
    for z in (.936,.126,-.807,-1.288):
        top(b,1.431,z,.159,.042,'trim',.026)
        fastener(b,d,z,.367,.019)
    trace(b,d,[(1.063,.326),(.42,.331),(-.301,.336),(-1.25,.326)],.014,'dark')
    for a,c in [(.604,.362),(-.397,-.667)]:
        strip(b,d,a,c,.046,.037,'metal',.016)
    latch(b,d,-1.586,.212)

def halo_cab(b,d):
    # Fine lower canopy seal, two inset catches and a straight service
    # strip that turns the old pointed accent into a practical sill.
    sill(b,d,[(2.212,.014),(2.586,.015),(2.915,-.027),(3.29,-.081),
              (3.58,-.131),(3.872,-.21)],.016,'trim')
    for z,y in [(2.536,-.085),(3.274,-.181)]:
        latch(b,d,z,y)
    plate(b,d,[(2.483,-.356,-.261),(2.532,-.385,-.234),(2.872,-.391,-.241),
               (3.201,-.411,-.26),(3.535,-.447,-.295),(3.812,-.488,-.344),
               (3.858,-.462,-.387)],'dark',.029)
    with cover(b):
        pins(b,d,[(2.572,-.305),(3.737,-.405)],.019)
        trace(b,d,[(2.694,-.305),(2.974,-.317),(3.25,-.34),(3.591,-.391)],.013,'paint')
    vent(b,d,2.751,-.612,.387,.14,4)
    pins(b,d,[(2.17,-.637),(3.135,-.555),(3.445,-.511)],.018)

def halo_core(b,d):
    # Keep a continuous window line along the passenger cabin.
    sill(b,d,[(1.236,-.077),(.654,-.074),(.085,-.073),
              (-.496,-.075),(-1.072,-.08)],.016)
    for z in (.818,.232,-.843):
        latch(b,d,z,-.214)
    trace(b,d,[(1.167,-.569),(.746,-.569),(.239,-.568)],.019,'trim')
    hatch(b,d,-1.592,.307,.357,.171,'hull')
    pins(b,d,[(.812,-.478),(.386,-.463),(-.401,-.264),(-1.239,-.258)],.017)

def halo_drive(b,d):
    # Ceramic shell with fine machined rings and a small service panel.
    for z in (1.063,-.862):
        trace(b,d,[(z,.882),(z,.981),(z,1.111),(z,1.238),(z,1.353)],.02,'trim')
    hatch(b,d,-.301,1.187,.655,.214,'dark')
    with cover(b):
        strip(b,d,-.485,-.142,1.182,.032,'paint',.012)
    for z in (.687,.279,-.25,-.649,-1.727):
        fastener(b,d,z,.939,.019)
    pad(b,1.331,.504,.223,.442,'hull',.029)
    for z in (.389,.637):
        top(b,1.333,z,.134,.038,'trim',.053)

def halo_wing(b,d):
    # Hinges follow the sweep of the foil, short enough to seat on the
    # local curvature. Keep the outer navigation lamp untouched.
    for x,z in [(1.452,-1.546),(1.737,-1.691),(2.025,-1.824),(2.312,-1.931)]:
        top(b,x,z,.239,.054,'dark',.028)
        top(b,x,z,.061,.115,'metal',.041)
    pad(b,1.863,-1.038,.133,.379,'hull',.027)
    top(b,1.863,-1.132,.084,.036,'trim',.05)
    top(b,2.263,-1.36,.091,.317,'trim',.032)
    top(b,2.263,-1.359,.052,.239,'paint',.042)

RECIPES={
    'Switchyard':dict(nightfreight=yard_core,nightfreightcab=yard_cab,
                       nightfreightboost=yard_drive,nightfreightwings=yard_wing),
    'Corvid':dict(lifter=lifter_core,liftercab=lifter_cab,
                   lifterboost=lifter_drive,lifterwings=lifter_wing),
    'Vanta':dict(cargo=cargo_core,cargocab=cargo_cab,
                  cargoboost=cargo_drive,cargowings=cargo_wing),
    'Arcus':dict(halo=halo_core,halocab=halo_cab,
                  haloboost=halo_drive,halowings=halo_wing)
}
