"""Rehydrate exported V8/V8.3 surfaces in Blender and add fitted assemblies."""
import json,struct,math
import bpy
import numpy as np
from sections import section
import bulkhead, assault_detail, lifter_detail
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from forms.geo import Builder,chamfer_ring,rot_x
from forms.materials import C
from panels import flank

SLOTS={'cab','core','rotor','boost'}
A,S,CV,V='Arcus','Switchyard','Corvid','Vanta'

def aft_profile(base,record,cls):
    # Preserve each socket and taper into it from the body. The source meshes
    # include curved sections and UV seams, so work in actual longitudinal cuts.
    ends={'scout':1.78,'gunship':2.64,'assault':2.29}
    end=ends[cls]
    start=end-{'scout':1.092,'gunship':1.135,'assault':1.123}[cls]
    xs=np.linspace(start,end-.001,59)
    old=np.array(section(base/record['asset'],xs))
    u=((xs-start)/(end-start))[:,None]
    # Elliptic shoulders ease out into straight flanks. Do not pull the
    # Switchyard cargo rail or lower armour up into the primary skin.
    toward=(1-u)**np.array([1.25,1.11,1.6])
    target=old[-1]+(old[0]-old[-1])*toward
    if record['id']=='thirdrail':
        target[:,1]=old[:,1]
    if record['id']=='harrow':
        # Lift the low saddle before the tail and carry more width rearward.
        target[:,0]+=.026*np.sin(np.pi*u[:,0])
        target[:,1]-=.027*np.sin(np.pi*u[:,0])
    target[-1]=old[-1]
    values=target/old
    slope=np.gradient(values,xs,axis=0)
    def apply(v,n):
        if start<v.x<end-.001:
            iy=1 if v.z<0 else 2
            sy,sz=(np.interp(v.x,xs,values[:,j]) for j in (0,iy))
            dy,dz=(np.interp(v.x,xs,slope[:,j]) for j in (0,iy))
            n.y/=sy
            n.z/=sz
            n.x-=n.y*v.y*dy+n.z*v.z*dz
            v.y*=sy
            v.z*=sz
    return apply

def restore(cls,base,record,slot,group,root,mats):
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
    discs=record.get('sweptDiscsUnity',[])
    single=sid=='rotor' and len(discs)<=1
    dual=key in ('citadelrotor','harrowrotor')
    radius=0
    stretch={'scout':1.216,'gunship':1.167,'assault':1.177,'lifter':1.13}[cls]
    if dual:stretch=1.34 if cls=='gunship' else 1.39
    # Fit the existing textured hull to the deck, retaining the upper chine
    # and both interface sections. Measure the actual skin at regular stations.
    if key in ('cargo','cargocab'):
        stations=np.linspace(-3.229,1.569,92) if key=='cargo' else np.linspace(1.571,4.16,57)
        floor_y=section(base/record['asset'],[-z-offset.x for z in stations])
        depth=np.array([-lo for _,lo,_ in floor_y])
        target=np.interp(stations,[-3.229,-2.536,1.57,3.379,3.93,4.16],
                         [.569,1.142,1.17,1.142,.71,depth[-1]])
        ratio=target/depth
        ratio[0]=ratio[-1]=1.
        slope=np.gradient(ratio,stations)
    reshape=aft_profile(base,record,cls) if sid=='core' and cls!='lifter' else None
    front=bulkhead.apply_to_part(base,record) if key in bulkhead.CURVES else None
    points,faces=[],[]
    for p in doc['meshes'][0]['primitives']:
        mat=doc['materials'][p['material']]
        attr=p['attributes']
        positions=read(attr['POSITION'],'<fff')
        normals=read(attr['NORMAL'],'<fff')
        uv=read(attr['TEXCOORD_0'],'<ff')
        idx=[i for i, in read(p['indices'],'<I')]
        tris=list(zip(idx[::3],idx[1::3],idx[2::3]))
        verts,norm=[],[]
        for (a,h,c),(na,nh,nc) in zip(positions,normals):
            v=Vector((a,-c,h))+offset
            normal=Vector((na,-nc,nh))
            if reshape:reshape(v,normal)
            if front:front(v,normal)
            if single or (dual and v.z>=discs[0]['low']-.01):
                # Span grows outboard of the hub. Inverse transpose keeps
                # the blade shading correct through the radial stretch.
                if discs:
                    nearest=min(discs,key=lambda d:(v.x+d['z'])**2+(v.y-d['x'])**2)
                    centre=Vector((-nearest['z'],nearest['x'],v.z))
                else:centre=Vector((0,0,v.z))
                radial=v-centre
                r=radial.length
                if r>.49:
                    ratio=1+(stretch-1)*(1-.49/r)
                    v=centre+radial*ratio
                    unit=radial/r
                    correction=unit.dot(normal)*(1/stretch-1/ratio)
                    normal.x=normal.x/ratio+unit.x*correction
                    normal.y=normal.y/ratio+unit.y*correction
                    radius=max(radius,(v-centre).length)
            if key in ('cargo','cargocab') and v.z<0 and stations[0]<-v.x<stations[-1]:
                k=float(np.interp(-v.x,stations,ratio))
                normal.z/=k
                normal.x+=normal.z*v.z*float(np.interp(-v.x,stations,slope))
                v.z*=k
            verts.append(v-offset)
            norm.append(normal.normalized())
            points.append((v.y,v.z,-v.x))
        count=len(points)-len(verts)
        faces.extend((a+count,b+count,c+count) for a,b,c in tris)
        mesh=bpy.data.meshes.new(key+'_'+mat['name'])
        mesh.from_pydata(verts,[],tris,shade_flat=False)
        mesh.materials.append(mats[C(mat['name'])])
        tex=mesh.uv_layers.new(name='Packed')
        tex.data.foreach_set('uv',[v for i in idx for v in uv[i]])
        mesh.normals_split_custom_set_from_vertices(norm)
        mesh.update()
        obj=bpy.data.objects.new(mesh.name,mesh)
        obj['forge']=bool(mat.get('extras',{}).get('forge'))
        group.objects.link(obj)
        obj.parent=root
    b=Builder()
    tree=BVHTree.FromPolygons(points,faces,all_triangles=True)
    b.hit=lambda origin,direction,everything=False:tree.ray_cast(Vector(origin),Vector(direction))[:2]
    if dual or single:
        for d in discs:d['radius']=radius
    if sid=='rotor':transmission(b,cls,brand,key,discs)
    if sid=='boost':engines(b,cls,brand,points)
    if key in ('cargo','cargocab'):floor(b,key)
    if cls=='lifter':
        if sid in ('cab','core','wings','boost'):
            b.fittings=Builder()
            b.fittings.hit=b.hit
            lifter_detail.fit(b.fittings,brand,sid,tree)
    elif sid in ('cab','core'):bodywork(b,cls,brand,sid)
    return b

def case(b,rows,role,corner=.29):
    b.raw_loft([chamfer_ring(z,w,high-low,corner,y=(low+high)/2,top_scale=.884)
                for z,w,low,high in rows],C(role),cap_front=C('gunmetal'),cap_back=C('dark'))

def floor(b,key):
    # One straight freight deck split at the cab bulkhead. A single ramp
    # returns to the M4 tail interface behind the rear axle.
    forward=key=='cargocab'
    rows=([(3.931,.743,-.749,-.367),(3.379,1.374,-1.17,-.523),
           (2.718,1.671,-1.17,-.635),(1.57,1.791,-1.17,-.619)] if forward else
          [(1.57,1.791,-1.17,-.619),(.928,1.91,-1.17,-.518),
           (-1.918,1.91,-1.17,-.378),(-2.536,1.757,-1.17,-.283),
           (-3.218,1.087,-.568,-.191)])
    case(b,rows,'dark',.426)
    for side in (-1,1):
        rail=([(3.32,.555),(2.711,.739),(1.57,.812)] if forward else
              [(1.57,.812),(.92,.867),(-1.842,.867),(-2.482,.799)])
        b.raw_loft([chamfer_ring(z,.149,.206,.292,x=x*side,y=-1.034) for z,x in rail],C('trim'))
        if not forward:
            for z in (.657,-.843,-1.863):
                b.box((side*.947,-1.024,z),(.053,.133,.238),C('carbon'))
                b.box((side*.975,-1.019,z),(.014,.026,.119),C('green'))

def transmission(b,cls,brand,key,discs):
    # Main gearbox and a set of flanking tension links. The tower assembly
    # stays on the rotor slot during swaps, independent of the engine beds.
    if key in ('lifterrotor','cargorotor'):return
    top={'scout':.925,'gunship':1.061,'assault':1.143,'lifter':1.307}[cls]
    f={'scout':.79,'gunship':.935,'assault':.946,'lifter':.968}[cls]
    z=discs[0]['z'] if len(discs)==1 else 0
    z=min(z,.419)
    role='dark' if brand in (S,CV) else 'hull'
    case(b,[(z+a*f,w*f,top-.131*f,top+h*f) for a,w,h in
            [(.48,.439,.048),(.286,.679,.198),(.062,.792,.285),
             (-.34,.736,.215),(-.79,.523,.091),(-.82,.427,.014)]],role)
    b.lathe((0,top+.114*f,z),(0,1,0),[(0,.313*f),(.141*f,.339*f,C('metal')),
            (.181*f,.299*f,C('dark')),(.241*f,.212*f)],C('gunmetal'),segments=14)
    for side in (-1,1):
        b.cylinder((side*.316*f,top+.038*f,z-.377*f),(side*.141*f,top+.329*f,z-.036*f),
                   .042*f,C('steel'),segments=8)
        for i in range(4):
            b.box((side*.211*f,top+(.151-i*.024)*f,z-(.456+.085*i)*f),
                  (.123*f,.063*f,.046*f),C('carbon'),rotation=rot_x(-19))

def engines(b,cls,brand,points):
    # A raised intake shoulder and inset cooling vanes follow each actual
    # nacelle, including the optional long and short gunship versions.
    if cls=='lifter' and brand in (CV,S):return
    z0=max(z for x,y,z in points)
    span=z0-min(z for x,y,z in points)
    high=max(y for x,y,z in points)
    low=min(y for x,y,z in points)
    h=high-low
    mid=(high+low)*.5
    def row(t,a,c):
        return (z0-span*t,mid+a*h,mid+c*h)
    # Gunship has wraparound shoulder parts at the bottom of the drive.
    rows=[row(.084,.002,.178),row(.193,-.164,.312),row(.504,-.19,.293),row(.676,-.079,.112)]
    if any(b.hull_x(1,y,z) is None for z,lo,hi in rows for y in (lo,hi)):return
    if brand==V:
        # Vanta uses a long recessed split intake with a cool light in the lip.
        flank(b,1,[row(.114,-.079,.105),row(.205,-.178,.143),
                   row(.511,-.11,.202),row(.653,.058,.121)],'dark',.058,edge=.016)
        flank(b,1,[row(.145,-.017,.056),row(.227,-.123,.09),
                   row(.486,-.078,.146),row(.587,.051,.108)],'carbon',.068,edge=.008)
        flank(b,1,[row(.176,-.021,.022),row(.304,-.005,.031),row(.512,.068,.097)],
              'green',.08,edge=.002)
        return
    if brand==A:
        # Arcus fairings continue the painted stripe along a shallow blade.
        flank(b,1,[row(.112,-.084,.064),row(.221,-.178,.134),
                   row(.473,-.154,.112),row(.651,-.087,-.014)],'hull',.06)
        flank(b,1,[row(.171,-.062,.011),row(.298,-.114,.038),
                   row(.578,-.074,-.032)],'dark',.073,edge=.006)
        flank(b,1,[row(.197,-.041,-.012),row(.396,-.052,-.019)],
              'paint',.089,edge=.003)
        return
    if brand==CV:
        # Corvid has a deeper segmented cooler in a pair of retaining bands.
        for t in (.117,.539):
            flank(b,1,[row(t,-.192,.239),row(t+.064,-.189,.232)],
                  'gunmetal',.096,edge=.021)
        flank(b,1,[row(.174,-.163,.172),row(.536,-.131,.163)],'carbon',.053)
        for i in range(7):
            t=.204+i*.045
            flank(b,1,[row(t,-.121,.127),row(t+.018,-.12,.125)],'metal',.067,edge=.006)
        flank(b,1,[row(.136,-.052,.147),row(.156,-.049,.139)],'paint',.108,edge=.004)
        return
    flank(b,1,rows,'dark',.071,edge=.018)
    flank(b,1,[row(.175,-.047,.133),row(.247,-.125,.201),row(.506,-.099,.165),
               row(.579,-.046,.108)],'carbon',.089,edge=.009)
    for i in range(5):
        t=.248+.048*i
        flank(b,1,[row(t,-.098,.176),row(t+.019,-.094,.174)],
              'metal',.112,edge=.006)
    flank(b,1,[row(.113,.056,.128),row(.159,.056,.128)],
          'paint',.088,edge=.004)

def bodywork(b,cls,brand,slot):
    if cls=='assault':return assault_detail.fit(b,brand,slot)
    if cls!='gunship':return
    # Lower cheek frames and service panels retain the maker's original
    # canopy cut and do not cross the common cockpit joint.
    f=1.0
    if cls=='gunship' and brand==S and slot=='core':return
    if slot=='cab':
        rows=[(2.485,-.209,-.117),(2.307,-.327,-.046),(1.344,-.346,-.005),(.654,-.259,.036)]
        trim=[(2.269,-.234,-.171),(1.723,-.201,-.088),(.903,-.148,-.076)]
    else:
        rows=[(.311,-.363,-.258),(.093,-.472,-.215),(-.675,-.457,-.193),(-1.073,-.323,-.224)]
        trim=[(.096,-.364,-.302),(-.462,-.371,-.245),(-.759,-.341,-.247)]
    def scaled(rows):
        return [(z*f,lo*f,hi*f) for z,lo,hi in rows]
    for d in (-1,1):
        if any(b.hull_x(d,y,z) is None for z,lo,hi in scaled(rows+trim) for y in (lo,hi)):continue
        flank(b,d,scaled(rows),'dark' if brand in (A,V) else 'hull',.072*f,edge=.022*f)
        flank(b,d,scaled(trim),'carbon',.086*f,edge=.008)
        if slot=='cab':
            flank(b,d,scaled([(2.146,-.212,-.178),(1.712,-.164,-.133)]),
                  'green' if brand==V else 'paint' if brand==A else 'hot',.096*f,edge=.004)
            if brand in (CV,S):
                for i in range(3):
                    z=.773+.085*i
                    flank(b,d,scaled([(z,-.174,-.037),(z+.048,-.173,-.042)]),'paint',.098*f)

