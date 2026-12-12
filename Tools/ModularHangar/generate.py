"""Build isolated M1 components in metres. +X aft, Z up, Y across."""
import json
import math
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parent
CAT = json.loads((ROOT / 'catalog.json').read_text())
PALETTE = dict(shell='d7dfdf', trim='87959e', dark='394653', joint='1b252f',
               black='0b121a', paint='ff5915', glass='164867', ice='89eaff', hot='ff962e')
MATS = {}
BUILDERS = {}


def part(key, **options):
    def register(fn):
        BUILDERS[key] = lambda: fn(**options)
        return fn
    return register


def surface(mat, vertices, faces):
    mesh = bpy.data.meshes.new(mat)
    mesh.from_pydata(vertices, [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(MATS[mat])
    obj = bpy.data.objects.new(mat, mesh)
    group.objects.link(obj)
    obj.parent = origin


def bridge(mat, rings):
    n = len(rings[0])
    end = (len(rings)-1)*n
    faces = [tuple(reversed(range(n))), tuple(range(end, end+n))]
    for row in range(0, end, n):
        for i in range(n):
            a, b = row+i, row+(i+1)%n
            faces.append((a,b,b+n,a+n))
    surface(mat, sum(rings, []), faces)


def hull(mat, rows, y=0, bevel=.26):
    """Each station specifies X, half breadth, floor, roof."""
    rings = []
    for x,w,b,t in rows:
        h = min((t-b)*.32, w*bevel)
        a = w*(1-bevel)
        rings.append([(x,y+j,k) for j,k in [
            (-a,b),(a,b),(w,b+h),(w,t-h),(a,t),(-a,t),(-w,t-h),(-w,b+h)]])
    bridge(mat, rings)


def box(mat,x,y,z,l,w,h):
    hull(mat, [(a,w/2,z-h/2,z+h/2) for a in (x-l/2,x+l/2)],y,min(.18,h/w*.5))


def plate(mat, xz, y, thickness):
    bridge(mat, [[(x,j,z) for x,z in xz] for j in (y-thickness/2,y+thickness/2)])


def tube(mat, a, b, r, r2=None, n=12, hollow=0):
    a,b = Vector(a),Vector(b)
    axis = (b-a).normalized()
    u = axis.orthogonal().normalized()
    v = axis.cross(u)
    dirs = [u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n) for i in range(n)]
    def ring(c, radius):
        return [c+d*radius for d in dirs]
    rings = [ring(a,r),ring(b,r2 or r)]
    if not hollow:
        return bridge(mat,rings)
    rings += [ring(b,hollow),ring(a,hollow)]
    faces = []
    for j in range(4):
        for i in range(n):
            faces.append([row*n+col for row,col in ((j,i),(j,(i+1)%n),((j+1)%4,(i+1)%n),((j+1)%4,i))])
    surface(mat,sum(rings,[]),faces)


@part('kestrel')
@part('bastion', heavy=True)
def core(heavy=False):
    hull('joint',[(-1.35,.7,-.59,.67),(-1.21,.73,-.63,.7),
                  (1.07,.74,-.63,.7),(1.4,.46,-.36,.46),(1.45,.41,-.31,.41)])
    box('dark',0,0,-.57,2.2,1.22,.3)
    box('dark',0,0,.74,1.38,1.12,.24)
    hull('shell',[(-1.28,.72,-.52,.68),(-1.07,.87,-.62,.79),
                  (-.52,.89,-.62,.8),(-.4,.8,-.54,.69)])
    hull('trim' if heavy else 'shell',[(-.38,.78,-.52,.66),(.57,.83,-.55,.73),
                                       (1.04,.77,-.47,.61),(1.35,.46,-.32,.44)])
    for s in (-1,1):
        if heavy:
            plate('dark',[(-1.15,-.47),(-1.15,.48),(-.89,.69),(-.5,.69),
                          (-.37,.46),(-.37,-.45)],.87*s,.16)
            for j in range(3):
                box('trim', .07+j*.32,s*.79,-.27,.28,.21,.58)
            box('paint',-.83,s*.96,.26,.55,.04,.2)
            box('shell',.25,s*.51,.73,1.23,.36,.22)
        else:
            plate('dark',[(-1.21,-.27),(-1.21,.37),(-.98,.62),(-.58,.62),
                          (-.58,.18),(-.93,-.27)],s*.873,.052)
            for j in range(3):
                x = -1.16+j*.16
                plate('paint',[(x,.06),(x+.22,.36),(x+.33,.36),(x+.11,.06)],s*.91,.024)
        for j in range(4):
            box('black',.24+j*.15,s*.818,-.32,.08,.04,.21)
    box('paint',-.91,0,.787,.27,1.18,.044)
    box('joint',-1.31,0,.01,.085,1.41,1.23)


@part('vista')
@part('vault', heavy=True)
def cockpit(heavy=False):
    w = .85 if heavy else .76
    x = -1.78 if heavy else -2.44
    hull('dark',[(x,.32,-.39,-.21),(x+.32,w*.8,-.57,-.12),(-.65,w,-.64,.03),(0,.69,-.57,.24)])
    hull('shell',[(x-.04,.29,-.34,-.21),(x+.26,w*.78,-.48,-.12),
                  (-.66,w+.027,-.51,-.01),(-.06,.75,-.48,.11)])
    hull('joint',[(x+.26,w*.72,-.15,-.09),(-.78,w,-.04,.65),(-.24,.74,.04,.67),(0,.69,.02,.62)],bevel=.33)
    # A framed visor with separate windscreen facets and a central spine.
    p = x+.31
    hull('glass',[(p,w*.74,-.095,-.055),(-.78,w+.026,.008,.699),(-.2,.77,.095,.73)],bevel=.31)
    for s in (-1,1):
        tube('trim',(p,s*w*.73,-.09),(-.78,s*(w+.024),.01),.023)
        tube('joint',(-.78,s*(w+.027),.016),(-.78,s*w*.72,.707),.038)
        tube('trim',(-.2,s*.765,.075),(-.2,s*.53,.74),.038)
        tube('ice',(x+.13,s*.48,-.21),(x+.42,s*w*.85,-.17),.028)
        if heavy:
            plate('trim',[(x+.06,-.27),(-.93,-.07),(-.32,-.055),(-.61,-.48),
                          (-1.38,-.48)],s*.755,.22)
            box('paint',-.92,s*.87,-.29,.45,.032,.12)
    tube('joint',(p,0,-.05),(-.78,0,.716),.033 if not heavy else .07)
    hull('shell',[(-.84,.56,.675,.709),(-.64,.6,.68,.79),(-.12,.55,.68,.78),(0,.5,.6,.68)])
    hull('paint',[(x-.066,.299,-.34,-.19),(x+.135,.49,-.41,-.15)])
    box('joint',x-.071,0,-.269,.03,.365,.099)
    box('ice',x-.093,0,-.265,.016,.24,.036)


@part('halo')
@part('fork', heavy=True)
def tail(heavy=False):
    end = 3.67 if heavy else 2.78
    hull('dark',[(0,.4,-.33,.34),(.22,.42,-.32,.34),(.62,.28,-.19,.29),(end,.14,.13,.4)])
    hull('shell',[(.16,.44,-.18,.32),(.49,.351,-.1,.36),(end-.3,.17,.216,.452),(end,.11,.26,.4)])
    hull('paint',[(.54,.353,-.12,.36),(.79,.33,-.086,.37)])
    if heavy:
        box('trim',end-.23,0,.32,.61,2.13,.16)
        for s in (-1,1):
            plate('shell',[(end-.66,.12),(end+.03,1.23),(end+.42,1.23),(end+.19,.16),
                           (end+.27,-.31),(end-.06,-.31)],s*.96,.145)
            plate('paint',[(end-.13,.97),(end+.03,1.23),(end+.44,1.23),(end+.39,.97)],s*.96,.155)
        tube('dark',(end-.17,0,.29),(end+.21,0,.29),.26,.23)
        tube('ice',(end+.21,0,.29),(end+.22,0,.29),.146)
    else:
        plate('shell',[(2.84,.81),(3.42,1.48),(3.86,1.48),(3.77,.83),(3.35,1.0)],0,.2)
        plate('paint',[(3.22,1.24),(3.42,1.49),(3.88,1.49),(3.81,1.24)],0,.215)
        plate('trim',[(2.8,-.046),(3.39,-.66),(3.69,-.66),(3.6,-.16),(3.25,-.2)],0,.14)
        for mat,y,r,h in [('shell',.154,.696,.523),('joint',.17,.598,.49),('paint',.178,.641,.599)]:
            tube(mat,(3.32,-y,.38),(3.32,y,.38),r,n=32,hollow=h)
        tube('trim',(3.32,-.2,.38),(3.32,.2,.38),.143)
        for j in range(9):
            a = j*math.tau/9
            tube('dark',(3.32,0,.38),(3.32+.53*math.cos(a),0,.38+.53*math.sin(a)),.058,.036,5)

@part('swift')
@part('atlas', heavy=True)
def rotor(heavy=False):
    for mat,b,t,r,r2 in [('trim',0,.16,.54,.41),('joint',.16,.27,.33,.31),
                         ('trim',.27,.55,.157,.157),('paint',.33,.39,.19,.19),
                         ('dark',.51,.66,.43,.46),('shell',.66,.77,.38,.27)]:
        tube(mat,(0,0,b),(0,0,t),r,r2,16)
    n = 4 if heavy else 3
    for i in range(n):
        a = math.tau*i/n + (.31 if heavy else .26)
        def point(x,y,z):
            return (x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a),z)
        tube('trim',point(.26,0,.57),point(.82,0,.57),.1,.077)
        tip = 4.4 if heavy else 4.13
        w = .208 if heavy else .159
        def section(x,y,h,z):
            return [point(x,y+j,z+k) for j,k in [(-h,-.027),(h,-.027),(h,.028),(-h,.028)]]
        bridge('dark',[section(.62,0,.089,.57),section(1,0,w,.62),section(tip-.35,.19,w*.79,.58)])
        bridge('paint',[section(tip-.35,.19,w*.79,.58),section(tip-.19,.24,w*.73,.57)])
        bridge('trim',[section(tip-.19,.24,w*.73,.57),section(tip,.31,.069,.55)])


@part('dart')
@part('anvil', heavy=True)
def wings(heavy=False):
    length = 2.38 if heavy else 2.04
    def section(y, x, w, z, h):
        return [(x+j,y,z+k) for j,k in [(-w,-h*.3),(-w*.72,h),(w,h*.54),(w,-h),(-w*.81,-h)]]
    a = section(.69,0,.53,0,.14)
    b = section(length-.21,.18 if heavy else .46,.41 if heavy else .248,-.12,.083)
    c = section(length,.27 if heavy else .58,.38 if heavy else .22,-.106,.07)
    bridge('trim' if heavy else 'shell',[a,b])
    bridge('paint',[b,c])
    if heavy:
        hull('dark',[(-.45,.13,-.23,-.05),(-.33,.18,-.26,.1),(.65,.18,-.24,.12),(.91,.12,-.2,0)],length)
        box('ice',-.457,length,-.127,.02,.17,.052)
    else:
        plate('dark',[(.31,-.14),(.68,.14),(.88,.14),(.81,-.18)],length,.075)


@part('surge')
@part('hammer', heavy=True)
def booster(heavy=False):
    y = 1.026
    box('joint',.02,.775,-.034,1.39,.38,.45)
    if heavy:
        hull('trim',[(-.98,.275,-.21,.22),(-.83,.39,-.325,.33),(.6,.39,-.325,.33),(.89,.298,-.25,.26)],y)
        box('joint',-.98,y,0,.06,.47,.395)
        for i in range(4):
            box('dark',-1.019,y,-.14+.094*i,.026,.445,.04)
        for i in range(3):
            box('dark',-.42+.36*i,y+.389,0,.31,.056,.345)
        box('paint',.54,y,0,.145,.8,.66)
    else:
        tube('dark',(-.88,y,0),(.89,y,0),.317,.272,16)
        tube('shell',(-.845,y,0),(.46,y,0),.326,.36,16)
        tube('paint',(-.91,y,0),(-.803,y,0),.346,n=16,hollow=.254)
        tube('black',(-.914,y,0),(-.911,y,0),.255,n=16)
        tube('trim',(-.982,y,0),(-.915,y,0),.052,.128)
        tube('trim',(.46,y,0),(.78,y,0),.36,.294,16)
        for i in range(4):
            box('dark',.01+i*.105,y+.339,0,.06,.03,.16)


@part('flare')
@part('vector', heavy=True)
def vent(heavy=False):
    y = 1.026
    # A shared spigot overlaps either turbine casing by 6 cm.
    tube('joint',(-.06,y,0),(.06,y,0),.18,n=16)
    if heavy:
        hull('dark',[(0,.3,-.26,.26),(.22,.34,-.25,.25),(.68,.295,-.19,.16)],y)
        box('black',.684,y,0,.04,.5,.27)
        for i in (-1,1):
            box('hot',.71,y,i*.067,.015,.43,.033)
    else:
        tube('joint',(0,y,0),(.39,y,0),.28,.22,16)
        tube('trim',(.18,y,0),(.46,y,0),.26,.251,16,.195)
        tube('hot',(.375,y,0),(.41,y,0),.19,n=16)


@part('glide')
@part('rover', heavy=True)
def gear(heavy=False):
    for s in (-1,1):
        for f in (-1,1):
            a = (f*.76,s*.47,.08)
            b = (f*1.013,s*.88,-.52)
            tube('trim',a,b,.098,.062,8)
            tube('dark',a,(f*.89,s*.67,-.234),.124,.114,8)
            if heavy:
                x = f*1.013
                for mat,w,r in [('black',.112,.281),('trim',.122,.158),('joint',.14,.087)]:
                    tube(mat,(x,s*.88-w,-.52),(x,s*.88+w,-.52),r,n=20)
        if not heavy:
            for x1,z1,x2,z2 in [(-1.83,-.367,-1.51,-.54),(-1.53,-.54,1.43,-.54),(1.41,-.54,1.6,-.44)]:
                tube('dark',(x1,s*.88,z1),(x2,s*.88,z2),.082,n=8)
            tube('paint',(-1.49,s*.88,-.54),(-1.31,s*.88,-.54),.088,n=8)


def export_meshes():
    """Evaluate modifiers and emit compact indexed triangles grouped by paint role."""
    batches = {}
    graph = bpy.context.evaluated_depsgraph_get()
    for child in origin.children:
        obj = child.evaluated_get(graph)
        mesh = obj.to_mesh()
        mesh.calc_loop_triangles()
        local = origin.matrix_world.inverted() @ obj.matrix_world
        for triangle in mesh.loop_triangles:
            name = mesh.materials[triangle.material_index].name
            indices, vertices = batches.setdefault(name, ([], {}))
            for i in triangle.vertices:
                key = tuple(round(v, 5) for v in local @ mesh.vertices[i].co)
                indices.append(vertices.setdefault(key, len(vertices)))
        obj.to_mesh_clear()
    return {k: [list(c for xyz in points for c in xyz), indices]
            for k, (indices, points) in batches.items()}


def check_mounts(models):
    """Test the positive side of mirrored parts and both variants at each joint."""
    trees = {}
    for slot in CAT['slots']:
        trees[slot['id']] = {}
        for part_info in slot['parts']:
            key = part_info['id']
            vertices, triangles = [], []
            for coords, indices in models[key].values():
                offset = len(vertices)
                vertices.extend(Vector(coords[i:i+3]) + Vector(slot['mount'])
                                for i in range(0, len(coords), 3))
                triangles.extend(tuple(offset + k for k in indices[i:i+3])
                                 for i in range(0, len(indices), 3))
            trees[slot['id']][key] = BVHTree.FromPolygons(vertices, triangles, all_triangles=True,
                                                         epsilon=.0001)
    checks = 0
    for slot, modules in trees.items():
        if slot == 'core':
            continue
        parent = 'boost' if slot == 'vent' else 'core'
        for key, mesh in modules.items():
            for base, socket in trees[parent].items():
                assert mesh.overlap(socket), f'No contact between {key} and {base}'
                checks += 1
    print(f'Confirmed {checks} attachment contacts')


def generate():
    global group, origin
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for key, color in PALETTE.items():
        mat = MATS[key] = bpy.data.materials.new(key)
        mat.diffuse_color = [pow(v/255,2.2) for v in bytes.fromhex(color)] + [1]
    models = {}
    for slot in CAT['slots']:
        for item in slot['parts']:
            key = item['id']
            assert key not in models
            group = bpy.data.collections.new(key)
            bpy.context.scene.collection.children.link(group)
            origin = bpy.data.objects.new('M1_'+key,None)
            origin.location = Vector(slot['mount']) + Vector((0,11 if item['brand']=='Switchyard' else 0,0))
            group.objects.link(origin)
            BUILDERS[key]()
            bpy.context.view_layer.update()
            models[key] = export_meshes()
            if slot.get('paired'):
                for child in list(origin.children):
                    mirror = child.copy()
                    mirror.scale.y = -1
                    group.objects.link(mirror)
    check_mounts(models)
    result = dict(colors=PALETTE, models=models)
    (ROOT/'meshes.json').write_text(json.dumps(result,separators=(',',':')))
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'M1.blend'))
    print('Generated',len(models),'modules')


if __name__ == '__main__':
    generate()
