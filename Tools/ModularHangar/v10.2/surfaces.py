"""M2 detailing in assembled coordinates, +Z forward, Y up.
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
        if sid in ('cab','core'):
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
    # end passes the contact test. Include grab rails in the 100 mm limit.
    assert gap<=.1, ('M2 fitting clearance',key,round(gap*1000,1),tuple(point))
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

def piano(b,d,points):
    # Segmented sill with short polished sleeves.
    trace(b,d,points,.019,'trim')
    for (z,y),(z1,y1) in zip(points,points[1:]):
        def at(t):return (z+(z1-z)*t,y+(y1-y)*t)
        trace(b,d,[at(.4),at(.6)],.025,'metal')

def corvid_cab(b,d):
    # Straight cockpit rails following the two levels of the tandem glass.
    # Keep the existing structural posts visible between panes.
    piano(b,d,[(1.111,.385),(1.723,.336),(2.277,.25)])
    piano(b,d,[(2.543,.215),(2.94,.165),(3.422,.085)])
    trace(b,d,[(1.101,.975),(1.426,.951),(1.61,.894)],.024,'dark')
    trace(b,d,[(1.865,.882),(2.206,.774)],.022,'dark')
    for z,y in [(1.28,.282),(2.066,.191),(2.728,.103)]:
        latch(b,d,z,y)
    # Separate lower door steps, each fixed to the existing cheek.
    for z,y in [(1.396,-.417),(2.418,-.425)]:
        handle(b,d,z,y,.236,.068)
    pins(b,d,[(1.157,-.113),(1.758,-.111),(2.271,-.117),
              (2.68,-.16),(3.098,-.203),(3.596,-.224),(3.81,-.242)])
    # Folded cap behind the two nose lights.
    hatch(b,d,3.91,-.107,.284,.123,'trim')
    trace(b,d,[(3.057,-.415),(3.37,-.415),(3.705,-.379)],.017,'dark')

def corvid_core(b,d):
    # Exposed aft equipment bay, accessible below the engine bed.
    hatch(b,d,-1.739,.098,.542,.288,'hull')
    with cover(b):
        vent(b,d,-1.744,.098,.312,.128,4,role='trim')
    trace(b,d,[(-.251,-.305),(-.621,-.323),(-1.126,-.32)],.021,'trim')
    pins(b,d,[(.047,-.212),(-.297,-.205),(-.718,-.209),
              (-1.11,-.202),(-1.532,-.181),(-1.925,-.122)],.022)
    latch(b,d,-.06,.267)

def corvid_drive(b,d):
    # Retain the deep slatted openings. Add an external runner and
    # joint clamps instead of drawing a second grille over them.
    strip(b,d,-.104,-1.44,.763,.04,'trim',.023)
    for z in (-.154,-.745,-1.376):
        strip(b,d,z-.036,z+.036,.768,.065,'metal',.038)
    for z in (.107,-1.697):
        trace(b,d,[(z,.456),(z,.584),(z,.713),(z,.778)],.027,'trim')
    pins(b,d,[(.224,.677),(.228,.514),(-1.821,.572),(-2.022,.577)],.022)
    strip(b,d,-1.808,-2.02,.698,.046,'dark',.019)
    top(b,.798,-.636,.172,.057,'metal',.031)

def corvid_wing(b,d):
    # The raised tip fence already frames this short wing.
    pad(b,1.36,-.378,.303,.235)
    for x in (1.284,1.435):
        top(b,x,-.381,.043,.125,'trim',.058)
    for x,z in [(1.253,-.809),(1.604,-.834),(1.943,-.872)]:
        top(b,x,z,.312,.047,'dark',.026)
        top(b,x,z,.06,.091,'metal',.041)
    top(b,2.13,-.718,.082,.249,'trim',.03)
    top(b,2.13,-.715,.042,.158,'paint',.044)

def harrow_cab(b,d):
    # Swept post behind the front seat and a fine upper cap tracking the
    # screen edge. Keep the small inset panel of the rear seat unobstructed.
    trace(b,d,[(2.614,.132),(2.494,.467),(2.31,.87)],.035,'dark')
    trace(b,d,[(2.664,.147),(2.527,.482),(2.352,.851)],.013,'metal')
    trace(b,d,[(2.483,.825),(2.875,.743),(3.392,.55),(3.838,.37)],.019,'trim')
    piano(b,d,[(1.626,.14),(2.504,.122),(3.048,.114),(3.656,.094)])
    latch(b,d,1.638,.021)
    vent(b,d,3.324,-.189,.476,.178,5,.077,'metal')
    trace(b,d,[(2.701,-.339),(3.219,-.327),(3.611,-.291)],.014,'trim')
    pins(b,d,[(1.332,-.315),(1.968,-.31),(2.402,-.292),(3.822,-.14)])
    # Rear pillar follows the glazing cut, clear of the cab socket.
    plate(b,d,[(1.025,.401,.762),(1.182,.4,.793),(1.285,.501,.715)],'dark',.016)
    with cover(b):
        for z in (1.09,1.173):
            strip(b,d,z-.018,z+.018,.595,.211,'trim',.018)

def harrow_core(b,d):
    vent(b,d,-1.59,.201,.518,.184,5,.08,'metal')
    trace(b,d,[(-1.306,.107),(-1.436,.042),(-1.868,.043)],.014,'trim')
    pins(b,d,[(.105,-.163),(-.281,-.17),(-.708,-.149),(-1.154,-.113)])
    latch(b,d,-.135,.033)

def harrow_drive(b,d):
    top(b,.758,-.623,.186,.584,'joint',.031)
    for i in range(5):
        top(b,.758,-.417-.105*i,.142,.048,'trim',.047)
    trace(b,d,[(.111,.461),(.073,.613),(.018,.757)],.017,'trim')
    strip(b,d,-.015,-.669,.483,.042,'trim',.022)
    strip(b,d,-.719,-.879,.483,.042,'paint',.022)
    hatch(b,d,-1.895,.617,.28,.138,'trim')
    pins(b,d,[(-.172,.733),(-1.373,.727),(-1.591,.502)])

def harrow_wing(b,d):
    # Breaks in the trailing strip flank the existing tip flash.
    for x,z in [(1.435,-.857),(1.729,-.937),(2.053,-1.008)]:
        top(b,x,z,.253,.061,'dark',.024)
        top(b,x,z,.045,.089,'metal',.04)
    pad(b,1.388,-.527,.125,.262,'trim')
    top(b,2.272,-.952,.081,.147,'joint',.025)
    top(b,2.272,-.95,.045,.091,'paint',.039)

def lance_cab(b,d):
    # Thin silver canopy joints over the existing white access doors.
    piano(b,d,[(1.071,.433),(1.602,.416),(2.115,.387)])
    piano(b,d,[(2.39,.331),(2.799,.268),(3.338,.166)])
    trace(b,d,[(2.278,.384),(2.257,.588),(2.192,.768)],.021,'dark')
    for z,y in [(1.52,.312),(2.571,.185)]:
        latch(b,d,z,y)
    pins(b,d,[(1.217,-.072),(1.957,-.064),(2.722,-.073),(3.113,-.059)])
    vent(b,d,1.652,-.327,.379,.126,4)
    hatch(b,d,2.877,-.27,.361,.13,'dark')
    with cover(b):
        strip(b,d,2.804,2.949,-.269,.026,'metal',.012)
    # A straight cap at the base of the glass on the tapering nose.
    trace(b,d,[(3.343,.166),(3.52,.11),(3.622,.046)],.015,'trim')

def lance_core(b,d):
    # Keep a clear margin above the lower wrap where the root meets the wing.
    for z in (-.242,-1.163):
        latch(b,d,z,.202)
    trace(b,d,[(-.158,-.183),(-.847,-.188),(-1.259,-.18)],.015,'trim')
    pins(b,d,[(-.073,-.225),(-.947,-.223),(-1.333,-.221)])
    hatch(b,d,-1.748,-.166,.35,.132,'dark')

def arcus_drive(b,d,ribbon=False):
    # Both housings share a hatch design. The long ribbon has a broader
    # shoulder and moves its inspection latch to the edge of the duct.
    z,y=(-.221,.737) if ribbon else (-.251,.756)
    hatch(b,d,z,y,.472,.139,'dark')
    with cover(b):
        strip(b,d,z-.114,z+.114,y,.028,'paint',.015)
    for j in (-1.556,-1.875):
        trace(b,d,[(j,.523),(j,.617),(j,.714),(j,.786)],.017,'trim')
    if ribbon:
        pad(b,.859,-.121,.239,.376)
        top(b,.859,-.105,.112,.043,'metal',.061)
        pins(b,d,[(-.764,.753),(-1.106,.721),(-1.71,.622)])
    else:
        trace(b,d,[(.134,.575),(.134,.705),(.134,.822)],.021,'trim')
        pins(b,d,[(.026,.643),(-.523,.689),(-1.313,.682),(-1.71,.622)])

def foil(b,d):
    pad(b,1.205,-.419,.167,.247)
    top(b,1.205,-.404,.055,.129,'trim',.055)
    for x,z in [(1.202,-.753),(1.54,-.801)]:
        top(b,x,z,.322,.058,'dark',.023)
        top(b,x,z,.066,.089,'metal',.036)
    top(b,1.795,-.655,.067,.234,'trim',.026)
    top(b,1.795,-.653,.036,.135,'paint',.037)

def kite(b,d):
    pad(b,1.364,-.6,.195,.374)
    for z in (-.52,-.677):
        top(b,1.364,z,.113,.034,'trim',.057)
    for x,z in [(1.438,-1.065),(1.839,-1.163),(2.248,-1.264),(2.64,-1.369)]:
        top(b,x,z,.357,.062,'dark',.025)
        top(b,x,z,.064,.097,'metal',.041)
    pad(b,2.687,-1.151,.132,.178,'trim')

def yard_cab(b,d):
    # External guard following the long lower windscreen and two lift
    # points along the recessed door. Keep the visor nose clean.
    trace(b,d,[(2.453,.195),(2.775,.127),(3.179,.064),(3.68,.009),(4.102,-.02)],.021,'trim')
    for z,y in [(2.569,.164),(3.034,.091),(3.544,.031)]:
        trace(b,d,[(z-.051,y+.01),(z+.051,y-.01)],.031,'metal')
    latch(b,d,1.258,.251)
    latch(b,d,2.562,-.09)
    trace(b,d,[(1.123,-.404),(1.758,-.399),(2.381,-.4),(2.912,-.385)],.022,'trim')
    pins(b,d,[(1.132,-.282),(1.593,-.315),(2.194,-.303),
              (2.855,-.281),(3.718,-.292),(3.989,-.264)],.024)
    vent(b,d,3.401,-.436,.452,.111,5)
    for z in (1.194,1.519):
        top(b,d*.355,z,.158,.068,'trim',.041)

def yard_core(b,d):
    # Aft access panel fits behind the mounting saddle on the narrow kit.
    hatch(b,d,-1.716,.118,.519,.313,'hull')
    with cover(b):
        handle(b,d,-1.713,.117,.206,.048)
    pins(b,d,[(.087,-.27),(-.303,-.263),(-.863,-.263),(-1.403,-.237),(-1.886,-.23)],.025)
    strip(b,d,-1.291,-1.944,-.125,.045,'trim',.026)
    latch(b,d,-.12,.33)

def intake(b,d):
    # Keep the original lifting loop clear. Seat the smaller grille on
    # the flat deck ahead of the factory stripe, away from the raised lip.
    for x in (.75,1.074):
        top(b,x,.167,.046,.289,'trim',.033)
    top(b,.842,-1.165,.204,.352,'joint',.029)
    for j in range(4):
        top(b,.842,-1.04-j*.081,.162,.042,'trim',.046)
    latch(b,d,.018,.774)
    pins(b,d,[(.209,.73),(-.218,.756),(-.853,.562),(-1.286,.561)],.025)

def twin(b,d):
    # Slim inlet straps stop before the raised exhaust lip.
    for z in (.067,-1.468):
        top(b,.698,z,.223,.068,'trim',.038)
        top(b,1.073,z,.185,.068,'trim',.036)
    for z in (-.428,-.976):
        top(b,.695,z,.124,.064,'metal',.036)
    pins(b,d,[(.179,.722),(-.369,.651),(-1.058,.663),(-1.444,.616)],.024)
    for z in (-1.714,-1.916):
        trace(b,d,[(z,.478),(z,.583),(z,.703)],.022,'trim')

def armour(b,d):
    # Deep, box-sided outer sponson. Reinforce the lower seam, keeping
    # fittings away from the wrap over the interchangeable cabin.
    for a,c in [(1.379,.862),(.304,-.606),(-.806,-1.622)]:
        strip(b,d,a,c,-.156,.046,'trim',.027)
    for z in (1.342,.942,.236,-.468,-.893,-1.528):
        fastener(b,d,z,-.147,.028)
    handle(b,d,-1.238,.353,.271,.074)
    pad(b,1.297,-.962,.191,.49)
    for z in (-.824,-1.094):
        top(b,1.298,z,.127,.047,'trim',.059)
    vent(b,d,1.858,.087,.279,.163,3)

def cleat(b,d):
    pad(b,1.473,-.706,.276,.501)
    for z in (-.58,-.834):
        top(b,1.473,z,.181,.054,'trim',.057)
    top(b,1.451,-1.122,.52,.078,'dark',.033)
    for x in (1.265,1.644):
        top(b,x,-1.12,.067,.137,'metal',.048)
    pins(b,d,[(-.494,-.164),(-1.151,-.169)],.023)

# M2 has two alternate wing and cooling sets for the original skid builds.
RECIPES={
    'Arcus':dict(tandem=lance_cab,lance=lance_core,foil=foil,kite=kite,
                 cowling=arcus_drive,ribbon=lambda b,d:arcus_drive(b,d,True)),
    'Switchyard':dict(visor=yard_cab,thirdrail=yard_core,armour=armour,
                       cleat=cleat,intake=intake,twin=twin),
    'Corvid':dict(gunshipcab=corvid_cab,gunship=corvid_core,
                   gunshipboost=corvid_drive,gunshipwings=corvid_wing),
    'Vanta':dict(harrowcab=harrow_cab,harrow=harrow_core,
                  harrowboost=harrow_drive,harrowwings=harrow_wing)
}
