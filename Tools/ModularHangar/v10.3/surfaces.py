"""M1 detailing in assembled coordinates, +Z forward, Y up.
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
    # end passes the contact test. Include grab rails in the 80 mm limit.
    assert gap<=.08, ('M1 fitting clearance',key,round(gap*1000,1),tuple(point))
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

def sill(b,d,points,r=.014,role='trim'):
    # Follow the outside of each pane. Keep the swept edge of the glass
    # unobscured by seating the ferrules on the sill instead of the glass.
    trace(b,d,points,r,role)
    for (z,y),(z1,y1) in zip(points,points[1:]):
        def at(t):return (z+(z1-z)*t,y+(y1-y)*t)
        trace(b,d,[at(.39),at(.61)],r+.007,'metal')

def band(b,d,z,y,rake=0):
    trace(b,d,[(z+rake,y-.092),(z,y),(z-rake,y+.092)],.016,'trim')
    fastener(b,d,z,y,.018)

def scout_cab(b,d):
    # The three panes and the blunt nose are Corvid landmarks. Add
    # individual hinges below the window mullions and a short roof rail.
    sill(b,d,[(1.279,.21),(1.701,.178),(2.231,.134),(2.643,.119),(3.037,.109)],.017)
    latch(b,d,1.552,.098)
    latch(b,d,2.47,.048)
    for z in (1.101,1.611):
        top(b,d*.369,z,.124,.056,'metal',.035)
    trace(b,d,[(1.005,-.369),(1.511,-.365),(2.086,-.36),(2.51,-.351)],.017,'trim')
    pins(b,d,[(1.123,-.058),(1.394,-.263),(1.935,-.262),(2.236,-.188),
              (2.839,-.183),(3.04,-.188)],.018)
    # Short rub strip along the return beneath the nose lamps.
    strip(b,d,2.853,3.064,-.351,.046,'trim',.018)

def scout_core(b,d):
    # Leave the shoulder free for the deeper Switchyard wing.
    vent(b,d,-1.055,.126,.228,.123,3,role='trim')
    pins(b,d,[(-.117,-.252),(-.492,-.238),(-.824,-.191),(-1.104,-.118)])
    strip(b,d,-.931,-1.209,-.015,.036,'trim',.016)

def scout_drive(b,d):
    # The existing exposed grille needs an upper rail and a band at the
    # outlet. Retain the gaps between the louvres in the wire view.
    strip(b,1,-.084,-.653,.627,.034,'trim',.025)
    for z in (-.132,-.587):
        strip(b,1,z-.028,z+.028,.635,.057,'metal',.035)
    band(b,1,-.935,.523)
    top(b,.784,-.279,.21,.051,'metal',.026)
    pins(b,1,[(-.221,.436),(-.491,.432)],.017)

def scout_wing(b,d):
    # Compact, bolted tip fence with a thin rear hinge.
    top(b,1.286,-.296,.207,.039,'dark',.027)
    for x in (1.213,1.356):
        top(b,x,-.295,.04,.072,'metal',.037)
    for z in (.016,-.258):
        fastener(b,1,z,-.115,.019)
    top(b,1.492,-.135,.044,.195,'trim',.029)

def needle_cab(b,d):
    # A single tapered frame following the existing corner of the broad
    # dark canopy. The two raked cuts below echo the swept wingtip.
    sill(b,d,[(1.196,.231),(1.726,.156),(2.362,.073),(2.923,.026)],.012,'dark')
    trace(b,d,[(1.114,.508),(1.55,.552),(1.934,.552)],.014,'trim')
    vent(b,d,1.157,-.292,.299,.151,3,.058,'metal')
    for z in (2.865,2.976):
        trace(b,d,[(z+.024,-.275),(z-.026,-.187)],.014,'trim')
    pins(b,d,[(1.506,-.274),(2.016,-.272),(2.56,-.248),(3.228,-.204)],.016)
    latch(b,d,1.694,.064)
    top(b,d*.237,1.312,.043,.351,'trim',.027)

def needle_core(b,d):
    vent(b,d,-1.019,.087,.285,.142,3,.051,'metal')
    trace(b,d,[(-.808,.021),(-.913,-.052),(-1.148,-.053)],.012,'trim')
    pins(b,d,[(-.132,-.209),(-.54,-.198),(-.852,-.186)],.017)

def needle_drive(b,d):
    top(b,.778,-.348,.164,.389,'joint',.028)
    for j in range(4):
        top(b,.778,-.21-j*.092,.129,.036,'trim',.044)
    band(b,1,-.898,.531,.046)
    strip(b,1,-.015,-.437,.438,.03,'trim',.015)
    strip(b,1,-.462,-.578,.438,.03,'paint',.015)
    pins(b,1,[(-.064,.627),(-.614,.621)],.016)

def needle_wing(b,d):
    # Keep the very narrow upturned tips clear of fittings.
    for x,z in [(1.094,-.346),(1.266,-.419),(1.435,-.502)]:
        top(b,x,z,.138,.047,'dark',.023)
        top(b,x,z,.042,.061,'metal',.035)
    top(b,1.113,-.128,.04,.094,'trim',.021)

def wisp_cab(b,d):
    # Wrap the bubble canopy with a light continuous seal. Keep the white
    # spine free of raised plates and put the service hatch on the navy keel.
    sill(b,d,[(1.155,.217),(1.52,.134),(1.967,.071)],.013,'dark')
    sill(b,d,[(2.137,.045),(2.587,-.021),(3.085,-.069)],.013,'dark')
    latch(b,d,1.32,.117)
    hatch(b,d,1.324,-.292,.414,.139,'dark')
    with cover(b):
        strip(b,d,1.259,1.39,-.29,.024,'metal',.012)
    vent(b,d,2.518,-.377,.286,.116,3)
    pins(b,d,[(1.702,-.319),(2.126,-.356),(2.871,-.245)],.015)

def wisp_core(b,d):
    # Preserve the rising accent line. The fasteners and service opening
    # sit entirely below the stripe.
    hatch(b,d,-1.001,-.105,.308,.128,'dark')
    pins(b,d,[(-.208,-.158),(-.621,-.179),(-1.249,-.09)],.016)
    latch(b,d,-.064,.218)

def wisp_drive(b,d):
    # Brushed retaining strap and a rectangular inspection cover between
    # the inlet lip and the cooling bank. No raised emblem on the cheek.
    band(b,1,.173,.539)
    hatch(b,d,-.174,.593,.313,.114,'dark')
    with cover(b):
        strip(b,1,-.226,-.122,.592,.022,'paint',.012)
    pad(b,.738,-.39,.175,.289,'hull',.024)
    top(b,.74,-.463,.098,.027,'metal',.044)
    pins(b,1,[(-.164,.417),(-.487,.426),(-.96,.466)],.016)

def wisp_wing(b,d):
    # Fine hinge blocks just inside the curled tips.
    top(b,1.167,-.382,.306,.041,'dark',.023)
    for x in (1.061,1.272):
        top(b,x,-.378,.049,.069,'metal',.035)
    top(b,1.339,-.214,.034,.195,'trim',.023)
    top(b,1.073,-.073,.056,.095,'trim',.021)

def yard_cab(b,d):
    # Visor clamps, folded pull and a straight lower door rail. Follow
    # the angular sill of the existing trapezoidal window.
    sill(b,d,[(1.476,.152),(1.91,.113),(2.243,.094),(2.706,.106)],.019)
    handle(b,d,1.183,.08,.193,.051)
    for z in (1.177,1.647):
        top(b,d*.327,z,.094,.062,'trim',.04)
    trace(b,d,[(1.043,-.413),(1.774,-.403),(2.381,-.412),(2.718,-.406)],.018,'trim')
    pins(b,d,[(1.142,-.255),(1.702,-.238),(2.192,-.244),(2.683,-.241)],.02)
    vent(b,d,3.045,-.106,.276,.122,3)

def yard_core(b,d):
    hatch(b,d,-1.016,.085,.313,.19,'hull')
    with cover(b):
        strip(b,d,-.964,-1.069,.086,.039,'trim',.014)
    latch(b,d,-.283,-.248)
    pins(b,d,[(-.063,-.261),(-.567,-.262),(-.952,-.165),(-1.191,-.119)],.019)

def yard_drive(b,d):
    # Boxed inlet with two straps and exposed seams aft of the vent.
    pad(b,.808,-.333,.29,.375,'trim',.028)
    for z in (-.218,-.447):
        top(b,.804,z,.19,.043,'metal',.051)
    for z in (-.806,-.986):
        band(b,1,z,.521)
    pins(b,1,[(.188,.479),(-.184,.407),(-.469,.405)],.019)

def yard_wing(b,d):
    # Retain the factory grille between two vertical bolted bands.
    for z in (-.019,-.431):
        strip(b,d,z-.029,z+.029,-.045,.161,'trim',.024)
        with cover(b):
            for y in (-.099,.007):
                fastener(b,d,z,y,.016)
    for z in (.156,-.355):
        top(b,1.15,z,.16,.049,'trim',.034)
    top(b,1.157,-.238,.17,.049,'metal',.029)

RECIPES={
    'Corvid':dict(scout=scout_core,scoutcab=scout_cab,
                   scoutboost=scout_drive,scoutwings=scout_wing),
    'Vanta':dict(needle=needle_core,needlecab=needle_cab,
                  needleboost=needle_drive,needlewings=needle_wing),
    'Arcus':dict(wisp=wisp_core,wispcab=wisp_cab,
                  wispboost=wisp_drive,wispwings=wisp_wing),
    'Switchyard':dict(turnstile=yard_core,turnstilecab=yard_cab,
                       turnstileboost=yard_drive,turnstilewings=yard_wing)
}
