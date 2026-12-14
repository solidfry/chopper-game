"""M3 detailing in assembled coordinates, +Z forward, Y up.
Read the last approved surfaces once per slot. Details are independently
projected and exported on that slot so paired or swapped parts remain local.
"""
import bpy, json, struct
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from forms.geo import Builder, chamfer_ring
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
        if key in ('lockgatecab','lockgate'):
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
        RECIPES[brand][sid](b,d)
    check_mounts(b.bm,tree,brand,key)
    return b

def rib(b,coords,thickness=.018,role='trim'):
    b.tube(coords,thickness,C(role),segments=6)

def strip(b,d,a,c,y,t,role,lift=.025):
    plate(b,d,[(a,y-t/2,y+t/2),(c,y-t/2,y+t/2)],role,lift)

def top(b,x,z,width,length,role,depth=.027):
    if b.lay((x,3,z),(0,-1,0),(depth,width,length),C(role),embed=.011) is None:
        raise ValueError(('roof miss',x,z))

def latch(b,d,z,y):
    strip(b,d,z-.069,z+.069,y,.067,'joint',.019)
    strip(b,d,z-.047,z+.047,y,.026,'metal',.032)

def corvid_cab(b,d):
    # The two independent windows have narrow drip rails, hinge pins
    # and separate latches. Keep the screen centres free of extra framing.
    rib(b,[(.657*d,1.156,1.146),(.695*d,1.214,1.302),
           (.676*d,1.203,1.536),(.619*d,1.138,1.902)],.02,'trim')
    rib(b,[(.555*d,.797,2.348),(.59*d,.828,2.439),
           (.582*d,.792,2.685),(.546*d,.713,2.986)],.019,'trim')
    for x,y,z in [(.764,.503,1.268),(.731,.438,1.729),(.664,.312,2.494),(.627,.236,2.869)]:
        b.lathe((d*x,y,z-.069),(0,0,1),[(0,.028),(.018,.036),(.09,.036),
                (.105,.028)],C('trim'),segments=8,cap_end=C('metal'))
    # Rear door pull anchored under the blind pillar.
    handle(b,d,1.011,.701,.157,.079)
    for z in (1.336,1.975,2.342,2.941):
        fastener(b,d,z,-.363,.023)
    latch(b,d,2.834,-.442)
    for z in (3.214,3.525):
        fastener(b,d,z,-.282,.021)
    # Narrow stepped return over the forward cheek.
    trace(b,d,[(3.566,-.055),(3.128,.02),(2.653,.086)],.017,'dark')
    for z in (2.27,2.61):
        strip(b,d,z-.038,z+.038,.105,.143,'trim',.035)
    # Slotted sill beneath the nose. Only the first section carries a flash.
    plate(b,d,[(3.789,-.631,-.463),(3.624,-.709,-.458),
               (3.136,-.772,-.563),(3.074,-.731,-.602)],'dark',.04)
    with cover(b):
        for j in range(4):
            z=3.643-j*.101
            strip(b,d,z,z-.05,-.567-j*.017,.099,'joint',.017)
    # Short roof stiffener with an inset service catch.
    top(b,d*.439,1.454,.053,.334,'trim',.036)
    top(b,d*.406,2.58,.044,.268,'trim',.03)
    b.box((d*.312,.329,4.24),(.084,.044,.186),C('trim'))
    for y in (-.488,-.202):
        b.box((d*.52,y,4.164),(.079,.057,.273),C('dark'))

def switch_cab(b,d):
    # Industrial windscreen frame. Rails follow the actual front glass in
    # depth, with a common horizontal sill terminating at the corner posts.
    def front(x,y):
        p,_=b.hit((d*x,y,5),(0,0,-1))
        if p is None:raise ValueError(('window frame',x,y))
        return tuple(p)
    rib(b,[front(x,y) for x,y in [(.687,.784),(.707,.71),(.725,.626),
        (.742,.543),(.758,.44),(.768,.316),(.783,.187),(.796,.054),(.808,-.074)]],.032,'dark')
    rib(b,[front(x,-.071) for x in (0,.28,.52,.7,.804,.876)],.032,'trim')
    rib(b,[front(x,.786) for x in (0,.254,.535,.697)],.033,'dark')
    if d==1:
        rib(b,[front(0,y) for y in (-.057,.126,.264,.379,.486,.576,.666,.748,.801)],.025,'trim')
    # Short wiper parked alongside the post.
    rib(b,[front(.62,-.056),front(.58,.061),front(.537,.18),
           front(.502,.303),front(.46,.409)],.011,'joint')
    # Metal corner protectors, two tow eyes and a slatted sill.
    rib(b,[(d*.868,-.359,3.507),(d*.718,-.476,3.755),
           (d*.632,-.483,3.803),(d*.169,-.483,3.803),(d*.116,-.461,3.707)],.043,'trim')
    for x in (.231,.597):
        b.box((d*x,-.486,3.756),(.071,.113,.132),C('dark'))
    for j in range(3):
        b.box((d*.135,-.196-.071*j,3.757),(.253,.031,.026),C('joint'))
    # Reinforced hatch hinge, rescue rail and painted locking clips.
    handle(b,d,1.648,.818,.57,.098)
    for z in (1.241,1.912):
        latch(b,d,z,.218)
    for z in (1.248,1.972):
        strip(b,d,z-.047,z+.047,.693,.13,'trim',.038)
    for z in (1.29,1.977,2.702,3.184):
        fastener(b,d,z,-.151,.023)
    # Raised removable roof cover and two retaining clips.
    top(b,d*.484,1.64,.451,.716,'dark',.031)
    top(b,d*.484,1.64,.399,.665,'hull',.05)
    for z in (1.409,1.872):
        top(b,d*.694,z,.102,.057,'trim',.069)
    for j in range(4):
        top(b,d*.484,1.426+j*.096,.242,.038,'joint',.056)

def core(b,d,heavy):
    # Stay inside both socket blend zones and below the wing root.
    if heavy:
        trace(b,d,[(.186,-.553),(-.505,-.579),(-1.01,-.504),(-1.298,-.423)],.023,'dark')
        handle(b,d,-.26,-.316,.278,.089)
        for z in (-.457,-.072):
            fastener(b,d,z,-.468)
        for j in range(4):
            z=-1.329-j*.064
            strip(b,d,z,z-.033,.458-j*.021,.116,'joint',.016)
    else:
        plate(b,d,[(-1.205,-.299,.124),(-1.25,-.425,.214),
                   (-1.469,-.365,.166),(-1.536,-.19,.062)],'dark',.038)
        with cover(b):
            for j in range(4):
                z=-1.254-j*.064
                strip(b,d,z,z-.035,-.096,.298,'trim',.033)
        for z in (.116,-.684):
            strip(b,d,z-.034,z+.034,-.538,.264,'trim',.046)
        for j in range(3):
            z=-1.211-j*.097
            strip(b,d,z,z-.049,.436,.118,'paint',.018)
    for z in (-.171,-.681,-1.042):
        fastener(b,d,z,-.626,.025)

def corvid_drive(b,d):
    # Armoured top rails and exposed tie rod on the lower edge of the bank.
    for x in (1.064,1.512):
        rib(b,[(x,1.284,-.421),(x,1.371,-.472),(x,1.357,-1.015),
               (x,1.222,-1.231)],.024,'trim')
    handle(b,1,-.47,.601,.754,.068)
    for z in (.297,-1.256):
        latch(b,1,z,.846)
    for i in range(3):
        z=-1.295-i*.087
        strip(b,1,z,z-.041,.936,.143-i*.013,'joint',.026)
    # Front intake guard and retaining nuts.
    for x in (1.025,1.561):
        b.box((x,.876,.583),(.035,.483,.076),C('dark'))
        for y in (.68,1.069):
            b.lathe((x,y,.593),(0,0,1),[(0,.034),(.036,.034)],
                    C('trim'),segments=6,cap_end=C('metal'))

def switch_drive(b,d):
    # Four slats sit over a dark bed with two straight protective shoulders.
    top(b,1.316,-.393,.508,.558,'joint',.036)
    for i in range(5):
        top(b,1.316,-.181-i*.101,.414,.043,'trim',.062)
    for x in (1.044,1.582):
        rib(b,[(x,1.157,.058),(x,1.235,-.022),(x,1.235,-.724),
               (x,1.14,-.843)],.034,'dark')
    strip(b,1,.311,-.818,.672,.049,'trim',.041)
    for z in (.229,-.916):
        strip(b,1,z+.039,z-.039,.736,.223,'trim',.053)
        with cover(b):
            fastener(b,1,z,.721,.026)
    for z in (-1.234,-1.402):
        strip(b,1,z+.041,z-.041,.897,.319,'dark',.039)
    strip(b,1,-1.267,-1.377,.888,.075,'paint',.027)
    handle(b,1,-.207,1.065,.512,.093)

def corvid_wing(b,d):
    # Access hatch on the wing and a narrow tip lamp.
    top(b,2.037,-.303,.477,.303,'joint',.064)
    top(b,2.037,-.303,.409,.254,'hull',.079)
    for x in (1.912,2.163):
        top(b,x,-.297,.049,.158,'trim',.091)
    for z in (-.74,-.639,-.538):
        strip(b,1,z+.025,z-.025,.026,.089,'trim',.019)
    b.box((3.014,.3,-.778),(.04,.046,.163),C('red'))

def switch_wing(b,d):
    # Deep boxed outrigger. Cap each bank with steel instead of adding
    # another raised panel in front of the existing cooling slots.
    strip(b,1,.084,-.793,.244,.042,'dark',.045)
    strip(b,1,.101,-.838,-.074,.055,'dark',.043)
    for z in (.226,-.922):
        strip(b,1,z+.044,z-.044,.071,.337,'trim',.049)
        with cover(b):
            for y in (-.034,.185):fastener(b,1,z,y,.029)
    top(b,1.583,-.24,.385,.743,'dark',.031)
    top(b,1.583,-.24,.343,.699,'hull',.048)
    for z in (-.491,.006):
        top(b,1.58,z,.374,.052,'trim',.069)
    # Recessed grille on the vertical forward face of the pod.
    b.box((1.585,.092,.51),(.292,.304,.052),C('joint'))
    for j in range(4):
        b.box((1.585,-.015+j*.071,.538),(.253,.032,.047),C('trim'))
    b.box((1.594,.279,.517),(.203,.04,.051),C('paint'))

RECIPES={
    'Corvid':dict(cab=corvid_cab,core=lambda b,d:core(b,d,True),boost=corvid_drive,wings=corvid_wing),
    'Switchyard':dict(cab=switch_cab,core=lambda b,d:core(b,d,False),boost=switch_drive,wings=switch_wing)
}
