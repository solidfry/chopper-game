"""V11 geometry corrections. Read V10.4 as immutable and publish only changed parts."""
from collections import defaultdict
from pathlib import Path
import json
import struct
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / 'v10.4'
PARTS = HERE / 'parts'


def batches(path):
    raw = path.read_bytes()
    n = struct.unpack_from('<I', raw, 12)[0]
    doc = json.loads(raw[20:20+n])
    def read(index, fmt):
        a = doc['accessors'][index]
        view = doc['bufferViews'][a['bufferView']]
        start = 28+n+view.get('byteOffset', 0)+a.get('byteOffset', 0)
        return list(struct.iter_unpack(fmt, raw[start:start+struct.calcsize(fmt)*a['count']]))
    for p in doc['meshes'][0]['primitives']:
        attr = p['attributes']
        idx = [i for i, in read(p['indices'], '<I')]
        yield (doc['materials'][p['material']]['name'], read(attr['POSITION'],'<fff'),
               read(attr['NORMAL'],'<fff'), read(attr['TEXCOORD_0'],'<ff'),
               list(zip(idx[::3],idx[1::3],idx[2::3])))


def islands(streams):
    # Weld only for component classification. Keep original split normals and UVs.
    adjacency = defaultdict(set)
    for _, points, _, _, faces in streams:
        for face in faces:
            a,b,c = (points[i] for i in face)
            adjacency[a].update((b,c))
            adjacency[b].update((a,c))
            adjacency[c].update((a,b))
    while adjacency:
        pending = [next(iter(adjacency))]
        group = set()
        while pending:
            v = pending.pop()
            if v not in group:
                group.add(v)
                pending.extend(adjacency.pop(v))
        yield group


def bounds(group, mount):
    forward, height, span = zip(*[(-x-mount[0],y+mount[1],-z-mount[2]) for x,y,z in group])
    return tuple(round(v,3) for axis in (forward,height,span) for v in (min(axis),max(axis)))


def inspect(cls, *ids):
    base = OLD/'kits'/cls
    data = json.loads((base/'manifest.json').read_text())
    for part in data['parts']:
        if part['id'] not in ids:
            continue
        mount = next(s['mountGltf'] for s in data['slots'] if s['id']==part['slot'])
        streams = list(batches(base/part['asset']))
        print(part['id'])
        for group in islands(streams):
            box = bounds(group,mount)
            if box[-1]<0 or ('rotor' in part['id'] and box[-2]>1):
                continue
            roles = [r for r,pts,*_ in streams if not group.isdisjoint(pts)]
            print(len(group), '/'.join(roles), *box)
# Each entry identifies an entire welded fitting by its fore/aft extent
# (metres, +forward). Both halves must match. No slicing through hull triangles.
# A third value is the hit count for a kit fitting whose halves are offset.
REMOVE = {
    # V13.5: Twin Stack side cover, the box inside it whose corners came out
    # through its face, and the slats, tag and bolts on it. switchyard.guard()
    # builds the new armour.
    'twin': [(-1.381,.223),(-1.118,-.023),(-.273,-.221),(-.403,-.351),(-.533,-.481),(-.663,-.611),
             (-.793,-.741),(.02,.145),(.157,.203),(-.391,-.345),(-1.08,-1.034),(-1.466,-1.42)],
    'needle': [(-.943,.288),(-.815,.132),(-.61,.064),(-.711,.46),(-.743,.099),
               (-.53,.214),(-.119,.127),
               # V13.4: skewed roof louvres beside the rotor pylon.
               (-.491,-.39),(-.583,-.482),(-.675,-.57),(-.767,-.662),
               # V13.4: angled slats and bent bar in the side box below the pod.
               (-1.113,-1.041,1),(-1.053,-.981,1),(-.993,-.922,1),
               (-1.117,-1.045,1),(-1.057,-.985,1),(-.997,-.925,1),(-1.153,-.8),(-1.161,-.877)],
    'needlecab': [(1.146,3.089),(1.464,2.638),(1.726,2.322),(.532,3.437),
                  (.667,2.795),(.956,2.657)],
    # V13.4: stepped slats on the aft face of the Vanta rotor pylon.
    'needlerotor': [(-.382,-.339),(-.449,-.406),(-.516,-.473),(-.583,-.54)],
    'harrowrotor': [(-.452,-.4),(-.532,-.48),(-.611,-.559),(-.691,-.639)],
    'citadelrotor': [(-.458,-.405),(-.538,-.485),(-.619,-.566),(-.699,-.646)],
    'harrow': [(-1.496,.101),(-1.354,-.046),(-.944,-.194),(-1.055,-1.012),
               (-1.149,-1.106),(-1.243,-1.2),(-1.032,.075),(-.204,-.066),(-.182,-.088),
               # V13.4: slatted side box below the pod (as Needle).
               (-1.849,-1.331),(-1.793,-1.692),(-1.717,-1.615,1),(-1.718,-1.617,1),(-1.64,-1.539),(-1.563,-1.462,1),(-1.565,-1.463,1),
               (-1.487,-1.386),(-1.869,-1.298)],
    'harrowcab': [(1.061,2.477),(1.266,2.398),(1.592,2.303),(1.722,1.777),
                  (1.608,1.663),(1.494,1.549),(1.569,1.707),(1.591,1.685)],
    'citadel': [(-.42,.604),(-.13,.448),(-1.325,.69),(-1.039,.455),(.519,.561),
                (-1.191,-1.149),(-.743,-.68),(-.872,-.809),(-1.001,-.938),(-1.13,-1.067),(-1.259,-1.196),
                # V13.4: slatted side box below the pod (as Needle).
                (-1.459,-.913),(-1.404,-1.297,1),(-1.406,-1.299,1),(-1.319,-1.216,1),(-1.323,-1.216,1),(-1.238,-1.131),(-1.156,-1.05),
                (-1.073,-.966,1),(-1.075,-.968,1),(-1.509,-.855)],
    'citadelcab': [(.69,3.184),(1.081,2.821),(1.691,2.75),(.802,.845),(2.932,2.975)],
    'cargotail': [(-3.941,-3.276),(-3.914,-3.306)],
    # V13.4 Vanta pods: the top slats were coplanar with their plate (z-fight).
    # Keep the five side louvres; remove the loose rods, struts and bars round them.
    'needleboost': [(-.707,.193),(-.471,.089),(-.596,.141),
                    (-.504,-.468),(-.412,-.376),(-.32,-.284),(-.228,-.192),
                    (-.895,-.849),(-.801,-.755),(-.707,-.661),(-.958,-.838),(-.915,-.88),
                    (-.578,-.462),(-.437,-.015)],
    'harrowboost': [(-1.317,.141),(-.935,-.026),(-1.138,.057),
                    (-.441,-.393),(-.546,-.498),(-.651,-.603),(-.756,-.708),(-.861,-.813),
                    (-.669,-.015),(-.879,-.719)],
    'citadelboost': [(-.991,.339),(-.643,.186),(-.828,.262),
                     (-.023,.053),(-.138,-.084),(-.252,-.198),(-.366,-.312),(-.48,-.426),(-.594,-.54),
                     (-.529,.089),(-.708,-.563)],
    'cargoboost': [(-1.21,.927),(-.651,.681),(-.948,.804),(-.516,.59),(-.754,-.573)],
    # V13.4: slatted side box (as Needle).
    'cargo': [(-2.349,-1.852),(-2.295,-2.197),(-2.222,-2.124),(-2.15,-2.052),(-2.077,-1.979),
              (-2.005,-1.906)]
}
# Compress only the pedestal. Carry the airfoil, hubs and discs down rigidly.
LOWER = {'harrowrotor': (1.015,1.345,.179), 'citadelrotor': (1.194,1.665,.277)}
# Keep the rear tower fixed and preserve the required 50 mm between swept discs.
LIFTER_FRONT_SETBACK = .11
WINGS = {'assaultwings','gunshipwings','scoutwings'}
RETILE = WINGS | {'cargo','cargocab','liftercab','lifterglass','lifter','liftertail',
                  'scout','gunship','assault','scoutboost','gunshipboost','assaultboost'}
ARMOURED = {'scoutclosed','gunshipclosed','assaultclosed'}
GLAZING = {'nightfreightcab','citadelcab','harrowcab','lockgatecab'}
TAIL_HUBS = {'scouttail':.066,'gunshiptail':.083}
# V10.4 gear and tails that only need the z-fight lift in rebuild().
FLUSH = {'aegisgear','assaultgear','assaulttail','cargowings','citadelgear','citadeltail','duct',
         'fieldgear','halogear','harrowgear','harrowtail','intake','lockgategear','lockgatetail',
         'needlegear','needletail','nightfreightgear','nightfreighttail','reeds','thirdrail',
         'trestle','turnstilegear','turnstiletail','wispgear','wisptail'}
CHANGED = FLUSH | {'lifterwings'} | set(REMOVE) | set(LOWER) | WINGS | RETILE | GLAZING | set(TAIL_HUBS) | {
    'turnstile','nightfreight','lance','aegis','pusher','aegistail','halotail',
    'scout','scoutboost','nightfreightwings','gunship','assault','gunshipboost','assaultboost'}


def corvid(data, cls):
    slot = next(s for s in data['slots'] if s['id']=='cab')
    old = slot['parts'][2]
    assert old['id']==cls+'cab'
    original = next(p for p in data['parts'] if p['id']==old['id'])
    key = cls+('glass' if cls=='lifter' else 'closed')
    data['parts'].append(dict(original,id=key,sourceId=old['id'],asset='parts/'+key+'.glb'))
    new = dict(old,id=key)
    closed, glass = (old,new) if cls=='lifter' else (new,old)
    closed.update(name='Enclosed',description='Corvid sealed crew deck with a solid armoured brow.')
    glass.update(name=old['name']+' glass' if cls!='lifter' else 'Crew glass',
                 description='Corvid panoramic glass cockpit.')
    slot['parts'][2]=closed
    slot['parts'].append(glass)
    for preset in data['presets']:
        if preset['group']=='Factory' and preset['build']['core']==cls:
            preset['build']['cab']=closed['id']


def crown(f,h):
    # Lift the dip between Citadel's two canopy arches to a single cubic
    # tangent to the original roof at either end. Carry the seals with it.
    stations = [(1.232,1.148),(1.29,1.144),(1.464,1.126),(1.638,1.104),
                (1.87,1.053),(2.16,.965),(2.566,.834),(2.856,.768),
                (3.146,.712),(3.32,.661),(3.494,.591)]
    if f<=1.232 or f>=3.494 or h<=.29:
        return 0
    t = (f-1.232)/2.262
    target = 1.148-.557*t*t*(3-2*t)+2.262*t*(1-t)*(-.078*(1-t)+.447*t)
    for (a,y),(b,z) in zip(stations,stations[1:]):
        if f<=b:
            w = min(1,(h-.29)/.33)
            return (target-y-(z-y)*(f-a)/(b-a))*w*w*(3-2*w)


def corner_normals(vertices, faces, directions):
    """Per-corner shading normals. A vertex normal more than 60 degrees off its
    own face (smoothed across a hard corner in the source) shades the face as
    if it faced elsewhere: the V10.4 Lifter belly strip faced aft and looked
    light and streaked. Such corners take the area-weighted normal of the
    faces at that vertex that lie within 30 degrees of the face."""
    from mathutils import Vector
    weighted = [(Vector(vertices[b])-Vector(vertices[a])).cross(Vector(vertices[c])-Vector(vertices[a]))
                for a,b,c in faces]
    unit = [n.normalized() if n.length > 1e-12 else None for n in weighted]
    around = defaultdict(list)
    for f, face in enumerate(faces):
        for i in face:
            around[i].append(f)
    corners = []
    for f, face in enumerate(faces):
        n = unit[f]
        for i in face:
            d = directions[i]
            if n is not None and d.dot(n) < .5:
                d = sum((weighted[g] for g in around[i] if unit[g] is not None and unit[g].dot(n) > .866),
                        Vector()).normalized()
            corners.append(d)
    return corners


def rebuild(base, part, slot, mats):
    import bpy
    from mathutils import Vector
    from export_kit import export_part, OUT
    from lids import PANELS,separate
    from coachwork import REVISED, refine
    from service import HATCHES,service
    from fairings import CABS,dress
    key = part['id']
    source = base/'parts'/(part.get('sourceId',key)+'.glb')
    if key in WINGS and key!='scoutwings':
        source = HERE.parent/'v9.6/kits'/base.name/part['asset']
    streams = list(batches(source))
    if key=='thirdrail':
        # Before the z-fight lift, while the mount panels are still islands.
        from switchyard import receiver
        streams = receiver(streams)
    if key=='twin':
        from switchyard import guard
        streams = guard(streams)
    if key=='visor':
        from switchyard import shoulder
        streams = shoulder(streams)
    if key in WINGS:
        from corvid import wing
        streams = wing(key,list(islands(streams)))
    if key in PANELS:
        streams = separate(key,streams,islands(streams),slot['mountGltf'])
    if key=='lifterwings':
        from lifter_hardware import pod
        streams=pod(streams,list(islands(streams)))
    if key=='cargo':
        from cargo import afterbody,close_keel
        hull=max(islands(streams),key=len)
        streams=close_keel(afterbody(streams,hull),hull)
    from joints import FRONT, ZONES, even_joint, rebuild_zone
    if key in FRONT:
        # Even out the Lifter cockpit-to-body joint ring (joints.py).
        streams=even_joint(key,streams)
    if key in ZONES:
        # The Lifter body rear and tail root are built again between their
        # last frame ring and the socket (joints.py), as afterbody() does
        # for the Cargo core.
        streams=rebuild_zone(key,streams)
    if key=='cargocab':
        from cargo import canopy
        streams = canopy(slot['mountGltf'])
    if key=='cargorotor':
        from fairing import saddle
        streams=saddle(streams,islands(streams),slot['mountGltf'])
    discard = set()
    offsets = {}
    if key in ('nightfreight','turnstile','lance','aegis'):
        from bodywork import redundant
        groups=list(islands(streams))
        hull=max(groups,key=len)
        for g in groups:
            if g is not hull and redundant(key,len(g),bounds(g,slot['mountGltf'])):
                discard.update(g)
        streams=[(r,v,n,u,[t for t in tris if v[t[0]] not in discard]) for r,v,n,u,tris in streams]
        discard.clear()
        if key=='turnstile':
            from cleanup import inlays
            from seams import conform
            streams=conform(inlays(streams,slot['mountGltf'],False,layout=[
                ((-.758,.293,-.344,.149,.077),[(0,'joint'),(.018,'trim'),(.032,'dark')])
            ]))
    if key in ('pusher','aegistail','halotail'):
        from bodywork import wrap_tail
        streams=wrap_tail(streams,key)
    if key=='lifterboost':
        for g in islands(streams):
            a,b,*_=bounds(g,slot['mountGltf'])
            if len(g)==24 and (a,b)==(.685,.929):
                offsets.update({p:(.076,-.028) for p in g})
        assert len(offsets)==48
    if key in TAIL_HUBS or key in ('bearing','mill','citadel','citadelcab','aegiscab'):
        for g in islands(streams):
            a,b,lo,hi,w,t = bounds(g,slot['mountGltf'])
            if key in TAIL_HUBS and len(g)==72 and lo>.8 and w<-.2 and t>0:
                # Extend the original shaft through the blade roots.
                for point in g:
                    offsets[point] = (0,TAIL_HUBS[key]*max(0,point[2])/-w)
            if key in ('bearing','mill') and len(g)==54 and (lo,hi)==(1.045,1.09):
                discard.update(g)
            if key in ('citadel','citadelcab','aegiscab') and len(g) in (18,27,60) and -.33<lo<-.24 and b-a<.05:
                discard.update(g)
        if key in TAIL_HUBS:
            assert offsets,key
    if slot['id']=='rotor':
        if key=='lifterrotor':
            # Move the complete forward assembly, including the full length
            # of each blade. The connecting spine ends inside the housing.
            for g in islands(streams):
                a,b,lo,hi,*_=bounds(g,slot['mountGltf'])
                if (a,b)==(2.028,3.572) or (lo>1.8 and hi<2.7 and (a+b)/2>0):
                    offsets.update({p:(LIFTER_FRONT_SETBACK,0) for p in g})
            front=next(d for d in part['sweptDiscsUnity'] if d['z']>0)
            front['z']=round(front['z']-LIFTER_FRONT_SETBACK,6)
        # The old straight erosion strips diverge from the washed-out blade tips.
        # Remove the separate boxes without crossing into the blade skin or hub.
        strips = []
        for g in islands(streams):
            if len(g) not in (8,24):
                continue
            dx,dy,dz = [max(axis)-min(axis) for axis in zip(*g)]
            if dx+dz>.7 and dy<.024 and [r for r,v,*_ in streams if not g.isdisjoint(v)]==['metal']:
                strips.append(g)
                discard.update(g)
        assert 2<=len(strips)<=12, (key,len(strips))
    if key in REMOVE:
        groups = list(islands(streams))
        for lo, hi, *count in REMOVE[key]:
            hits = [g for g in groups if all(abs(x-y)<.0015 for x,y in zip(bounds(g,slot['mountGltf']), (lo,hi)))]
            # A third value gives the hit count for a fitting that is not mirrored.
            expected = count[0] if count else 1 if slot.get('paired') else 12 if key=='cargotail' and lo==-3.914 else 2
            assert len(hits)==expected and all(len(g)<100 for g in hits), (key,lo,hi,len(hits))
            for group in hits:
                discard.update(group)
    if key in ('scout','gunship','assault'):
        from corvid import receiver
        streams=receiver(key,streams,max(islands(streams),key=len))
    if key=='scoutboost' or (slot['id']=='cab' and key!='cargocab'):
        from cleanup import redundant,inlays
        groups = list(islands(streams))
        hull = max(groups,key=len)
        for group in groups:
            if group is hull or not group.isdisjoint(discard):
                continue
            if key=='assaultclosed' and len(group)==40 and min(p[1] for p in group)>.60:
                discard.update(group)
                continue
            roles = {r for r,v,*_ in streams if not group.isdisjoint(v)}
            if redundant(part.get('sourceId',key),len(group),bounds(group,slot['mountGltf']),roles):
                discard.update(group)
        streams = [(r,v,n,u,[t for t in tris if v[t[0]] not in discard]) for r,v,n,u,tris in streams]
        discard.clear()
        if key in ('scoutcab','scoutclosed'):
            streams = inlays(streams,slot['mountGltf'],True)
    if key in ('scoutboost','gunshipboost','assaultboost','lifterboost'):
        from corvid import intake
        streams=intake(key,streams,list(islands(streams)),bounds)
    if key=='lifterboost':
        from lifter_hardware import compressor
        streams=compressor(streams,list(islands(streams)))
    if key in ('gunshipcab','gunshipclosed'):
        from corvid import cheek
        streams=cheek(streams,max(islands(streams),key=len))
    if key in ARMOURED:
        from armour import enclose
        streams=enclose(streams,max(islands(streams),key=len),key,slot['mountGltf'])
    if key=='nightfreightcab':
        from glazing import windscreen
        hull = max(islands(streams), key=len)
        streams = list(windscreen(streams,hull,slot['mountGltf']))
    elif key in GLAZING:
        from glazing import continuous
        streams=continuous(streams,max(islands(streams),key=len),key,slot['mountGltf'],islands,bounds)
        if key=='lockgatecab':
            # An integrated door with one flush pull clears the glass frame.
            streams=inlays(streams,slot['mountGltf'],True,layout=[
                ((1.014,2.105,.158,.727,.133),[(0,'joint'),(.014,'shell')]),
                ((1.158,1.427,.262,.329,.016),[(0,'trim'),(.010,'joint'),(.022,'metal')])])
    if key in ('liftercab','lifterglass','lifter'):
        from cleanup import freight_windows
        streams = freight_windows(streams,list(islands(streams)),slot['mountGltf'],
                                  key!='lifter',key=='lifterglass',bounds)
    if key in GLAZING or key in ARMOURED or key in ('scoutcab','lifter','liftercab','lifterglass'):
        from seams import conform
        # The Scout's aft trim intersects the mating plane twice within
        # 14 microns. Weld the two cuts before rounding positions to GLB.
        streams = conform(streams,.00002) if key in ('scoutcab','scoutclosed') else conform(streams)
    if key=='tandem':
        from bodywork import lance_sill
        streams=lance_sill(streams)
    if key in ('lance','tandem','aegis','aegiscab','wispcab','halocab','lockgatecab','citadelcab','harrowcab'):
        from bodywork import fair
        streams=fair(streams,key,slot['mountGltf'])
    if key in REVISED:
        streams = refine(key,streams,slot['mountGltf'])
    if key=='cleat':
        # One hull: the wing tip bends down into the end plate.
        from switchyard import cleat
        streams = cleat(streams)
    if key in HATCHES:
        streams = service(key,streams)
    if key in CABS:
        streams = dress(key,streams,slot['mountGltf'])
    if key in ('visor','thirdrail'):
        from switchyard import hard_edges
        streams = hard_edges(streams)
    project = key in RETILE | REVISED | set(HATCHES) | CABS | ARMOURED or key=='cargorotor'
    # Only the Corvid tandem rotor retains Forge-mapped nacelles on revised rotors.
    raw = source.read_bytes()
    doc = json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
    mapped = {i for i,p in enumerate(doc['meshes'][0]['primitives'])
              if doc['materials'][p['material']].get('extras',{}).get('forge')}
    # Fittings that lie flat on a larger face z-fight. Lift each one 1.5 mm
    # proud of the face below it (fleet_checks.lift); the check then passes.
    # Twins a few mm out of line, and fittings that cross the centreline by a
    # few mm, are put in line first on bodies and cockpits (symmetrize).
    from fleet_checks import settle, MIRRORED
    kept = [(r,c,n,u,[t for t in f if c[t[0]] not in discard]) for r,c,n,u,f in streams]
    moves = settle(kept, slot['mountGltf'], slot['id'] in MIRRORED)
    group = bpy.context.scene.collection
    root = bpy.data.objects.new(key,None)
    group.objects.link(root)
    for batch,(role, coords, normals, uv, faces) in enumerate(streams):
        faces = [t for t in faces if coords[t[0]] not in discard]
        if not faces:
            continue
        # The exporter computes bounds and contact candidates from Blender vertices.
        # Unreferenced vertices from removed fittings must leave those streams too.
        index = {v:i for i,v in enumerate(sorted({v for face in faces for v in face}))}
        coords, normals, uv = ([stream[i] for i in index] for stream in (coords, normals, uv))
        faces = [tuple(index[i] for i in face) for face in faces]
        vertices, directions = [], []
        for (x,h,z),(nx,nh,nz) in zip(coords,normals):
            dx,dz = offsets.get((x,h,z),(0,0))
            mx,mh,mz = moves.get((x,h,z),(0,0,0))
            x+=dx+mx
            h+=mh
            z+=dz+mz
            if key=='citadelcab':
                f = -x-slot['mountGltf'][0]
                # Inverse transpose of the roof deformation for split normals.
                dh = (crown(f,h+.001)-crown(f,h-.001))/.002
                df = (crown(f+.02,h)-crown(f-.02,h))/.04
                nh /= 1+dh
                nx += df*nh
                h += crown(f,h)
            if key in LOWER:
                low,high,delta = LOWER[key]
                t = (h+slot['mountGltf'][1]-low)/(high-low)
                h -= delta*max(0,min(1,t))
                if 0 < t < 1:
                    nh /= 1-delta/(high-low)
            vertices.append((x,-z,h))
            directions.append(Vector((nx,-nz,nh)).normalized())
        mesh = bpy.data.meshes.new(key+'_'+role)
        mesh.from_pydata(vertices,[],faces,shade_flat=False)
        mesh.materials.append(mats[role])
        if not project:
            mesh.uv_layers.new(name='Packed').data.foreach_set('uv',[v for tri in faces for i in tri for v in uv[i]])
        mesh.normals_split_custom_set(corner_normals(vertices,faces,directions))
        mesh.update()
        obj = bpy.data.objects.new(mesh.name,mesh)
        obj['forge'] = batch in mapped and not project and not (
            key=='lifterboost' and role in ('shell','dark') or
            key=='lifterwings' and role=='shell')
        obj.parent = root
        group.objects.link(obj)
    bpy.context.view_layer.update()
    result = export_part(root, part, slot)
    if key in PANELS:
        exported = list(batches(OUT/(key+'.glb')))
        separate(key,exported,islands(exported),slot['mountGltf'],check=True)
    part.update(result[0])
    if key in LOWER:
        for disc in part['sweptDiscsUnity']:
            disc['low'] -= LOWER[key][2]
    print(key, part['triangles'], 'triangles', flush=True)
    return part, *result[1:]


def run(cls):
    import bpy
    import tempfile
    sys.path[:0]=[str(HERE), str(OLD), str(HERE.parent/'v8')]
    import export_kit
    from lids import PANELS
    from coachwork import REVISED
    from service import HATCHES
    from forms.materials import materials, COATS
    bpy.ops.wm.read_factory_settings(use_empty=True)
    base = OLD/'kits'/cls
    data = json.loads((base/'manifest.json').read_text())
    corvid(data,cls)
    COATS.update(data['factoryColors'])
    PARTS.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        export_kit.ROOT = Path(tmp)
        export_kit.OUT = Path(tmp)/'parts'
        export_kit.OUT.mkdir()
        revised = CHANGED | set(PANELS) | REVISED | set(HATCHES) | {p['id'] for p in data['parts'] if p['slot'] in ('cab','rotor')}
        keep = [p for p in data['parts'] if p['id'] not in revised]
        built,trims = export_kit.import_kit(base,data,(keep,data['trims']))
        palette = {b:{m['role']:m for m in materials(b)} for b in COATS}
        changed = {}
        for part in data['parts']:
            key = part['id']
            if key in revised:
                slot = next(s for s in data['slots'] if s['id']==part['slot'])
                built[key] = rebuild(base,part,slot,palette[part['brand']])
                changed[key] = part
        checks = export_kit.audit(data,built,trims)
        for name,(trim,tree,_,_) in trims.items():
            assert {key for key,(p,host,_,_) in built.items() if (p['slot']!='tail' or key==trim['host'])
                    and tree.overlap(host)} == {trim['host']},name
        checks['trimFits']=len(trims)
        for p in changed.values():
            (HERE/p['asset']).write_bytes((Path(tmp)/p['asset']).read_bytes())
        delta = dict(parts=changed,validation=checks,cab=data['slots'][1],presets=data['presets'])
        (PARTS/(cls+'.json')).write_text(json.dumps(delta,indent=2)+'\n')


if __name__=='__main__':
    sys.dont_write_bytecode=True
    for cls in sys.argv[sys.argv.index('--')+1:]:
        run(cls)

