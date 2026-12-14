"""M3 detailing in assembled coordinates, +Z forward, Y up.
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

def arcus_cab(b,d):
    # The navy sill splits at the centre post. Silver hinge sleeves sit on
    # its two straight runs. Leave the middle of the glass uninterrupted.
    trace(b,d,[(1.17,.627),(1.42,.566),(1.84,.53),(2.305,.5)],.019,'dark')
    trace(b,d,[(2.565,.487),(2.88,.46),(3.23,.384),(3.528,.307)],.017,'dark')
    for z,y in [(1.54,.56),(2.105,.515),(2.762,.469),(3.226,.381)]:
        trace(b,d,[(z-.069,y+.009),(z+.069,y-.009)],.027,'metal')
    trace(b,d,[(2.446,.543),(2.415,.78),(2.374,.973)],.023,'trim')
    latch(b,d,1.901,.424)
    # Short service lid ahead of the original light strip, with the intake
    # below it on the lower wrap. No added chevrons on the white cheek.
    hatch(b,d,3.356,-.042,.372,.155,'hull')
    vent(b,d,3.159,-.383,.443,.139,5)
    for z in (1.58,1.98,2.58,2.965):
        fastener(b,d,z,-.306,.019)
    top(b,d*.267,1.522,.053,.356,'trim',.029)

def arcus_core(b,d):
    # Service spine above the wing shoulder and twin panel clips.
    trace(b,d,[(.136,.348),(-.34,.342),(-.91,.339),(-1.26,.328)],.016,'trim')
    for z in (-.284,-.93):
        latch(b,d,z,.255)
    vent(b,d,-1.308,-.13,.366,.161,4)
    for z in (-.197,-.764,-1.12):
        fastener(b,d,z,-.372,.021)

def arcus_drive(b,d):
    # White cowling, dark inspection hatch and stainless intake band.
    trace(b,d,[(.224,.703),(.224,.862),(.224,1.012),(.224,1.116)],.024,'trim')
    hatch(b,d,-.215,.964,.562,.164,'dark')
    with cover(b):
        strip(b,d,-.322,-.106,.963,.028,'paint',.012)
    for z in (.096,-.38,-.975,-1.248):
        fastener(b,d,z,.751,.022)
    top(b,1.275,-.137,.27,.472,'trim',.032)
    top(b,1.275,-.137,.226,.425,'hull',.048)
    for z in (-.266,-.008):
        top(b,1.27,z,.14,.036,'metal',.06)
    strip(b,d,-1.217,-1.462,.862,.068,'trim',.023)

def arcus_wing(b,d):
    # Spanwise inspection strip and separate hinge blocks.
    top(b,1.726,-.783,.549,.096,'dark',.028)
    top(b,2.218,-.798,.399,.096,'dark',.028)
    for x in (1.555,1.926,2.348):
        top(b,x,-.791,.084,.149,'metal',.046)
    top(b,2.265,-.438,.169,.273,'trim',.031)
    top(b,2.265,-.438,.131,.232,'hull',.045)
    top(b,2.612,-.645,.104,.21,'dark',.031)
    top(b,2.612,-.645,.058,.146,'paint',.045)

def vanta_cab(b,d):
    # The windscreen has a single swept divider and a stepped sill. Keep
    # the small existing inset window unbroken behind it.
    trace(b,d,[(1.54,.204),(2.24,.185),(2.95,.167),(3.72,.145)],.019,'trim')
    trace(b,d,[(2.48,.192),(2.365,.474),(2.226,.822)],.033,'dark')
    trace(b,d,[(2.439,.201),(2.327,.473),(2.195,.809)],.012,'metal')
    trace(b,d,[(2.583,.737),(2.969,.639),(3.383,.527),(3.641,.421)],.016,'trim')
    for z in (1.836,2.7,3.195):
        strip(b,d,z+.062,z-.062,.151,.053,'metal',.024)
    latch(b,d,1.806,.034)
    vent(b,d,3.417,-.246,.379,.154,4,.055,'metal')
    for z in (1.567,2.174,2.808):
        fastener(b,d,z,-.278,.021)
    trace(b,d,[(1.224,-.395),(2.102,-.392),(2.897,-.383),(3.108,-.323)],.016,'trim')

def vanta_core(b,d):
    vent(b,d,-1.186,.23,.547,.235,5,.079,'metal')
    trace(b,d,[(-1.504,.046),(-1.025,.044),(-.86,.105)],.015,'trim')
    latch(b,d,-.527,-.007)
    for z in (.107,-.412,-.757):
        fastener(b,d,z,-.3,.022)

def vanta_drive(b,d):
    # Heat shield along the top of the intake with a bank of cooling fins.
    top(b,1.296,-.288,.327,.717,'joint',.033)
    for j in range(6):
        top(b,1.296,.003-j*.114,.267,.053,'trim',.055)
    for z in (.151,-.93):
        trace(b,d,[(z+.054,.682),(z,.777),(z-.066,.889)],.023,'trim')
        fastener(b,d,z,.74,.024)
    strip(b,d,.089,-.529,.741,.044,'trim',.021)
    strip(b,d,-.563,-.708,.741,.044,'paint',.021)
    hatch(b,d,-1.274,.884,.318,.195,'trim')

def vanta_wing(b,d):
    # Swept leading edge. Flush tie plates on either side of the gold band.
    for x,z,w in [(1.693,-.196,.167),(2.484,-.899,.166)]:
        top(b,x,z,w,.218,'joint',.03)
        for a in (-.053,.053):
            top(b,x,z+a,w-.033,.038,'metal',.045)
    top(b,1.745,-.85,.39,.095,'dark',.033)
    top(b,2.109,-.919,.294,.094,'dark',.032)
    for x,z in [(1.642,-.852),(1.897,-.85),(2.188,-.918)]:
        top(b,x,z,.061,.117,'trim',.052)

RECIPES={
    'Arcus':dict(cab=arcus_cab,core=arcus_core,boost=arcus_drive,wings=arcus_wing),
    'Vanta':dict(cab=vanta_cab,core=vanta_core,boost=vanta_drive,wings=vanta_wing)
}
