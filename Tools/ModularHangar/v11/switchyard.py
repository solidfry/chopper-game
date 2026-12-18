"""Switchyard Cleat wing: one hull, the tip bent down into the end plate.

The V10.4 Cleat was a flat wing with a separate dark end plate pushed
through its tip and a tan block laid over the join. Here the wing keeps
its root cuff and inner skin up to the -1.34 station; from there the
same section runs out, turns down through a 90 degree knuckle and becomes
the end plate, so wing and plate read as one pressed part. The three
vents move onto the new plate face. glTF metres: x aft, y up, -z outboard.

Below it: the Third Rail wing mount (receiver, flange), its plate shading
(hard_edges) and the rebuilt rear of the Mk III Visor cab (shoulder).
"""
from collections import defaultdict
from math import atan2, cos, pi, sin
from mathutils import Vector

KEEP = -1.34        # outermost authored station that stays
TIP = -1.69         # authored tip section, before its cap bevel
PLATE_OUTER = -1.839  # outer face of the end plate (vents sit on it)
PLATE_HALF = .06    # half thickness of the end plate
RADIUS = .12        # knuckle radius at mid-thickness
BOTTOM = -.447      # lower edge of the end plate
# End plate leading and trailing edge at the knuckle exit and the bottom
# (the authored plate outline).
PLATE_TOP = (.53, 1.378)
PLATE_BOTTOM = (.777, 1.55)
BEND_STEPS = 8
PLATE_STEPS = 3
CAP_INSET = .012
SMOOTH = .82        # cos 35 degrees: corners closer than this share a normal
VENT_DROP = .045    # vents move down to clear the knuckle
VENT_SCALE = .82    # and get a little shorter to stay on the flat


def ring(points, z):
    """12 section points at station z, in loop order from the leading edge."""
    pts = sorted({(p[0], p[1]) for p in points if abs(p[2]-z) < 1e-4})
    assert len(pts) == 12, (z, len(pts))
    cx = sum(p[0] for p in pts)/12
    cy = sum(p[1] for p in pts)/12
    pts.sort(key=lambda p: atan2(p[1]-cy, p[0]-cx))
    # Start at the lowest leading edge point so both rings agree.
    start = min(range(12), key=lambda i: (round(pts[i][0], 3), pts[i][1]))
    return pts[start:]+pts[:start]


def local(section):
    """(x, t) with t measured from the mid line of the section."""
    ys = [p[1] for p in section]
    mid = (max(ys)+min(ys))/2
    return [(x, y-mid) for x, y in section], mid


def reshape(section, lead, trail, half):
    xs = [p[0] for p in section]
    ts = [abs(p[1]) for p in section]
    a, b, h = min(xs), max(xs), max(ts)
    return [(lead+(x-a)*(trail-lead)/(b-a), t*half/h) for x, t in section]


def cleat(streams):
    from refit import islands
    streams = trim_root(streams)
    groups = sorted(islands(streams), key=len, reverse=True)
    hull = groups[0]
    vents = [g for g in groups if len(g) == 24 and
             {r for r, v, *_ in streams if not g.isdisjoint(v)} == {'metal'}]
    assert len(vents) == 3, len(vents)

    inner, mid_inner = local(ring(hull, KEEP))
    tip, mid = local(ring(hull, TIP))
    tip_half = max(abs(t) for _, t in tip)
    tip_lead, tip_trail = min(x for x, _ in tip), max(x for x, _ in tip)
    plate_mid = PLATE_OUTER+PLATE_HALF
    start = plate_mid+RADIUS            # z where the knuckle starts
    top = mid-RADIUS                    # y where the knuckle ends

    # Path stations: (section in (x,t), centre (y,z), normal (y,z)).
    stations = []
    for k in range(1, 4):
        u = k/3
        z = KEEP+(start-KEEP)*u
        sec = [(xa+(xb-xa)*u, ta+(tb-ta)*u) for (xa, ta), (xb, tb) in zip(inner, tip)]
        stations.append((sec, (mid_inner+(mid-mid_inner)*u, z), (1., 0.)))
    for k in range(1, BEND_STEPS+1):
        u = k/BEND_STEPS
        a = u*pi/2
        lead = tip_lead+(PLATE_TOP[0]-tip_lead)*u
        trail = tip_trail+(PLATE_TOP[1]-tip_trail)*u
        half = tip_half+(PLATE_HALF-tip_half)*u
        stations.append((reshape(tip, lead, trail, half),
                         (mid-RADIUS*(1-cos(a)), start-RADIUS*sin(a)), (cos(a), -sin(a))))
    for k in range(1, PLATE_STEPS+1):
        u = k/PLATE_STEPS
        y = top+(BOTTOM+CAP_INSET-top)*u
        lead = PLATE_TOP[0]+(PLATE_BOTTOM[0]-PLATE_TOP[0])*u
        trail = PLATE_TOP[1]+(PLATE_BOTTOM[1]-PLATE_TOP[1])*u
        stations.append((reshape(tip, lead, trail, PLATE_HALF), (y, plate_mid), (0., -1.)))
    lead, trail = PLATE_BOTTOM
    stations.append((reshape(tip, lead+CAP_INSET, trail-CAP_INSET, PLATE_HALF-CAP_INSET),
                     (BOTTOM, plate_mid), (0., -1.)))

    def place(sec, centre, normal):
        return [Vector((x, centre[0]+t*normal[0], centre[1]+t*normal[1])) for x, t in sec]

    rings = [[Vector((x, y, KEEP)) for x, y in ring(hull, KEEP)]]
    rings += [place(*s) for s in stations]

    faces = []          # (role, [a, b, c])
    def quad(role, a, b, c, d):
        faces.append((role, [a, b, c]))
        faces.append((role, [a, c, d]))
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        role = 'dark' if i == len(rings)-2 else 'shell'
        for j in range(12):
            quad(role, a[j-1], a[j], b[j], b[j-1])
    last = rings[-1]
    for j in range(1, 11):
        faces.append(('dark', [last[0], last[j], last[j+1]]))

    # Orient every face outward. The loft is wound one way throughout, so
    # one vote over all its faces (against the nearest section centre)
    # decides it; the bottom cap faces down.
    centres = [sum(r, Vector())/12 for r in rings]
    def facing(a, b, c):
        centroid = (a+b+c)/3
        near = min(centres, key=lambda q: (q-centroid).length)
        return (b-a).cross(c-a).dot(centroid-near)
    loft = [tri for role, tri in faces if not all(p in last for p in tri)]
    flip = sum(facing(*t) for t in loft) < 0
    oriented = []
    for role, (a, b, c) in faces:
        cap = all(p in last for p in (a, b, c))
        n = (b-a).cross(c-a)
        if n.length < 1e-12:
            continue
        if (n.y > 0) if cap else flip:
            b, c = c, b
            n = -n
        oriented.append((role, (a, b, c), n.normalized(), n.length/2))

    # Smooth the knuckle: corners share the normals of neighbouring faces
    # that turn less than 35 degrees.
    around = defaultdict(list)
    for _, tri, n, area in oriented:
        for p in tri:
            around[tuple(p)].append((n, area))
    out = defaultdict(lambda: ([], [], [], []))
    for role, tri, n, _ in oriented:
        v, nn, uv, f = out[role]
        first = len(v)
        for p in tri:
            s = sum((m*w for m, w in around[tuple(p)] if m.dot(n) > SMOOTH), Vector())
            v.append(tuple(p))
            nn.append(tuple(s.normalized() if s.length > 1e-9 else n))
            uv.append((0., 0.))     # the exporter projects metric UVs
        f.append((first, first+1, first+2))

    # Keep the authored hull from the root to the KEEP station.
    kept = []
    for role, v, n, uv, tris in streams:
        tris = [t for t in tris if v[t[0]] in hull and all(v[i][2] >= KEEP-1e-5 for i in t)]
        kept.append((role, v, n, uv, tris))

    # The vents, lowered and shortened onto the flat of the new plate.
    moved = {}
    for g in vents:
        ys = [p[1] for p in g]
        centre = (max(ys)+min(ys))/2
        for p in g:
            moved[p] = (p[0], centre-VENT_DROP+(p[1]-centre)*VENT_SCALE, p[2])
    for role, v, n, uv, tris in streams:
        if role == 'metal':
            tris = [t for t in tris if v[t[0]] in moved]
            kept.append((role, [moved.get(p, p) for p in v], n, uv, tris))

    merged = defaultdict(lambda: ([], [], [], []))
    for role, v, n, uv, tris in kept + [(r, *s) for r, s in out.items()]:
        mv, mn, mu, mf = merged[role]
        used = sorted({i for t in tris for i in t})
        index = {}
        for i in used:
            index[i] = len(mv)
            mv.append(v[i]); mn.append(n[i]); mu.append(uv[i])
        mf.extend(tuple(index[i] for i in t) for t in tris)
    return [(r, *s) for r, s in merged.items() if s[3]]


ROOT_LEAD = -.08    # Cleat root leading edge: inside the Third Rail mount plate
ROOT_OUT = -.892    # outermost station the root trim reaches


def trim_root(streams):
    """Shorten the root chord about the trailing edge, so the leading edge
    no longer hangs 16 cm ahead of the mount plate."""
    from refit import islands
    hull = max(islands(streams), key=len)
    root = [p for p in hull if p[2] >= ROOT_OUT-1e-5]
    lead = min(p[0] for p in root)
    trail = max(p[0] for p in root)
    scale = (trail-ROOT_LEAD)/(trail-lead)
    moved = {p: (trail-(trail-p[0])*scale, p[1], p[2]) for p in root}
    return [(r, [moved.get(p, p) for p in v], n, uv, f) for r, v, n, uv, f in streams]


def receiver(streams):
    """Third Rail wing mount: drop the two tall octagon panels on each side.
    Every wing root crossed both of them; the dark mount plate stays."""
    from refit import islands
    panels = set()
    for g in islands(streams):
        roles = {r for r, v, *_ in streams if not g.isdisjoint(v)}
        xs = [p[0] for p in g]; ys = [p[1] for p in g]; zs = [abs(p[2]) for p in g]
        if (len(g) == 24 and 'shell' in roles and -.04 < min(xs) and max(xs) < 1.13
                and -.43 < min(ys) and max(ys) < .19 and .6 < min(zs) and max(zs) < .86):
            panels |= g
    assert len(panels) == 96, len(panels)
    streams = [(r, v, n, uv, [t for t in f if v[t[0]] not in panels]) for r, v, n, uv, f in streams]
    return flange(streams)


# The mount plate becomes a root flange: a band just deeper than the wing
# roots (y -0.24 to 0.06 where they cross it), with the bolt row under it.
PLATE_Y = (-.52, .253)      # authored plate, lowest and highest point
FLANGE_Y = (-.34, .12)
PLATE_SLOPE = .1906         # |z| gained per metre of y along the plate face
LOOSE_BOLTS = (-.111, .981) # bolts that would hang off the shorter flange (min x)


def flange(streams):
    from refit import islands
    plates, bolts = set(), set()
    for g in islands(streams):
        xs = [p[0] for p in g]; ys = [p[1] for p in g]; zs = [abs(p[2]) for p in g]
        if len(g) == 24 and abs(min(xs)+.125) < 2e-3 and abs(max(xs)-1.328) < 2e-3 and .55 < min(zs):
            plates |= g
        elif (len(g) == 21 and any(abs(min(xs)-b) < 5e-3 for b in LOOSE_BOLTS)
              and -.32 < min(ys) and max(ys) < -.24 and .6 < min(zs) < .8):
            bolts |= g
    assert len(plates) == 48 and len(bolts) == 84, (len(plates), len(bolts))
    scale = (FLANGE_Y[1]-FLANGE_Y[0])/(PLATE_Y[1]-PLATE_Y[0])
    moved = {}
    for x, y, z in plates:
        y2 = FLANGE_Y[0]+(y-PLATE_Y[0])*scale
        side = 1 if z > 0 else -1
        moved[x, y, z] = (x, y2, z+side*PLATE_SLOPE*(y2-y))
    return [(r, [moved.get(q, q) for q in v], n, uv, [t for t in f if v[t[0]] not in bolts])
            for r, v, n, uv, f in streams]


CREASE = .978       # cos 12 degrees: a sharper turn than this is a hard edge


def hard_edges(streams):
    """Plate shading for the Third Rail hulls. Their sections already have six
    flat sides, but V10.4 smoothed the normals across the 30 degree side chine
    and the bevels, so the plates read as one soft shape. Each corner takes the
    area-weighted normal of the painted faces at that point that lie within
    CREASE of its own face. Positions do not change."""
    from refit import islands
    hull = max(islands(streams), key=len)
    skin = ('shell', 'dark')
    def weigh(v, t):
        a, b, c = (Vector(v[i]) for i in t)
        return (b-a).cross(c-a)
    around = defaultdict(list)
    for role, v, _, _, faces in streams:
        if role in skin:
            for t in faces:
                w = weigh(v, t)
                if v[t[0]] in hull and w.length > 1e-9:
                    for i in t:
                        around[v[i]].append((w, w.normalized()))
    out = []
    for role, v, n, uv, faces in streams:
        if role not in skin:
            out.append((role, v, n, uv, faces))
            continue
        v, n, uv = list(v), list(n), list(uv)
        made, result = {}, []
        for t in faces:
            w = weigh(v, t)
            if v[t[0]] not in hull or w.length <= 1e-9:
                result.append(t)
                continue
            own, corners = w.normalized(), []
            for i in t:
                s = sum((m for m, d in around[v[i]] if d.dot(own) > CREASE), Vector()).normalized()
                key = (i, tuple(round(q, 4) for q in s))
                if key not in made:
                    made[key] = len(v)
                    v.append(v[i]); n.append(tuple(s)); uv.append(uv[i])
                corners.append(made[key])
            result.append(tuple(corners))
        out.append((role, v, n, uv, result))
    return out


SHOULDER = -.63     # cab station where the plates turn toward the joint
SEAM = -.022        # front edge of the joint band
WATERLINE = -.33    # the lower paint starts here
# Plate corners (y, z) on the shoulder ring and on the body joint ring: roof
# edge, bevel, side chine, lower chine, keel bevel. The plates run straight
# between them, so the side chine is one line down to the joint.
CORNERS = [((.838, .507), (1.015, .219)), ((.822, .532), (.930, .363)),
           ((.154, .772), (.003, .766)), ((-.234, .700), (-.212, .727)),
           ((-.751, .604), (-.703, .428)),
           ((-.793, .526), (-.738, .242))]


def shoulder(streams):
    """Mk III Visor: the last 0.63 m before the body was a soft S-shaped
    blend, and the side chine faded out and began again lower down. Build it
    again as flat plates. Both end rings keep their points, so the cab front
    and the body socket fit as before."""
    from refit import islands
    hull = max(islands(streams), key=len)

    def loop(x):
        pts = [p for p in hull if abs(p[0]-x) < 1e-5]
        return sorted(pts, key=lambda p: atan2(p[2], p[1]-.05))

    def chains(points, which):
        marks = [c[which] for c in CORNERS]
        marks = [(y, -z) for y, z in marks]+[(y, z) for y, z in reversed(marks)]
        at = [min(range(len(points)), key=lambda i: (points[i][1]-y)**2+(points[i][2]-z)**2)
              for y, z in marks]
        worst = max(((points[i][1]-y)**2+(points[i][2]-z)**2)**.5 for i, (y, z) in zip(at, marks))
        assert worst < .004 and len(set(at)) == len(at), (which, worst)
        out = []
        for a, b in zip(at, at[1:]+at[:1]):
            n = len(points)
            step = 1 if (b-a) % n <= n//2 else -1
            chain, i = [points[a]], a
            while i != b:
                i = (i+step) % n
                chain.append(points[i])
            out.append(chain)
        assert sum(len(c)-1 for c in out) == len(points), (which, [len(c) for c in out])
        return out

    front, back = chains(loop(SHOULDER), 0), chains(loop(0.), 1)
    made = []
    def split(tri):
        """Cut a triangle at the waterline. Shared edges get the same cut."""
        side = [0 if abs(p[1]-WATERLINE) < 3e-3 else 1 if p[1] > WATERLINE else -1 for p in tri]
        if 1 not in side or -1 not in side:
            return [(tri, 1 in side)]
        above, below = [], []
        for i in range(3):
            p, q, a, b = tri[i], tri[(i+1) % 3], side[i], side[(i+1) % 3]
            if a >= 0: above.append(p)
            if a <= 0: below.append(p)
            if a*b < 0:
                lo, hi = sorted((p, q))
                m = tuple(Vector(lo).lerp(Vector(hi), (WATERLINE-lo[1])/(hi[1]-lo[1])))
                above.append(m); below.append(m)
        return [((poly[0], poly[i], poly[i+1]), up) for poly, up in ((above, True), (below, False))
                for i in range(1, len(poly)-1)]

    u = (SEAM-SHOULDER)/-SHOULDER
    def cut(p, q):
        return tuple(Vector(p).lerp(Vector(q), u))
    def bulge(p, q):
        mid = (Vector(p)+Vector(q))/2
        return (mid.y-.05)**2+mid.z**2
    for a, b in zip(front, back):
        # A plate that twists gets one straight fold, corner to corner, on the
        # diagonal that stands out. Each half is flat.
        if bulge(a[-1], b[0]) > bulge(a[0], b[-1]):
            a, b = a[::-1], b[::-1]
        pivot, far = a[0], b[-1]
        role = 'skin'
        for p, q in zip(b, b[1:]):
            c, d = cut(pivot, p), cut(pivot, q)
            made += [(role, (pivot, c, d)), ('joint', (c, d, q)), ('joint', (c, q, p))]
        for p, q in zip(a, a[1:]):
            c, d = cut(p, far), cut(q, far)
            made += [(role, (p, q, d)), (role, (p, d, c)), ('joint', (c, d, far))]

    made = [('joint' if role == 'joint' else 'shell' if up else 'dark', t)
            for role, tri in made for t, up in split(tri)]

    result, used = [], set()
    for role, v, n, uv, faces in streams:
        v, n, uv = list(v), list(n), list(uv)
        keep = [t for t in faces if v[t[0]] not in hull or
                max(v[i][0] for i in t) <= SHOULDER+1e-5 or min(v[i][0] for i in t) >= -1e-5]
        if role in ('shell', 'dark', 'joint') and role not in used:
            used.add(role)
            for r, tri in made:
                if r != role:
                    continue
                a, b, c = map(Vector, tri)
                w = (b-a).cross(c-a)
                assert w.length > 1e-9, tri
                mid = (a+b+c)/3
                if w.dot(Vector((0, mid.y-.05, mid.z))) < 0:
                    b, c, w = c, b, -w
                first = len(v)
                for p in (a, b, c):
                    v.append(tuple(p)); n.append(tuple(w.normalized())); uv.append((0., 0.))
                keep.append((first, first+1, first+2))
        result.append((role, v, n, uv, keep))
    assert used == {'shell', 'dark', 'joint'}
    return result


# Twin Stack guard section (outboard, y) over the outer engine, from the gap
# between the engines, over the top and down the side. Each point has its own
# start and end along x, which gives the clipped outline. A face between two
# neighbouring points is always flat.
ENGINE = (1.073, .712)      # outer engine axis; bands reach .219 m
GUARD = [((.930, .950), -.13, 1.215), ((1.110, .990), -.13, 1.215), ((1.300, .900), -.13, 1.215),
         ((1.375, .730), -.05, 1.155), ((1.345, .585), .09, 1.015)]
GUARD_THICK = .03
GUARD_BEVEL = .012
VENT = (2, .33, .83, .052, .020, .015)    # strip end point, x0, x1, half width, corner, depth
FINS = 5
STANDOFFS = (.12, .60)      # between the bands, clear of both


def guard(streams):
    """Armour over the Twin Stack's outer engine: one folded plate with a
    recessed vent. It replaces the V10.4 cover, which had a twisted face, a
    second box cutting through it, and cut across the tan intake ring. The rail
    and pad that would sit inside the guard are removed."""
    from refit import islands
    hidden = set()
    for g in islands(streams):
        lo, hi = min(p[0] for p in g), max(p[0] for p in g)
        if max(p[2] for p in g) < -.95 and ((len(g) == 24 and abs(lo-.331) < 2e-3 and abs(hi-1.117) < 2e-3)
                                            or (len(g) == 8 and abs(lo+.101) < 2e-3)):
            hidden |= g
    assert len(hidden) == 32, len(hidden)
    faces = defaultdict(list)

    def face(role, points, out):
        points = [Vector(p) for p in points]
        n = sum(((points[i]-points[0]).cross(points[i+1]-points[0]) for i in range(1, len(points)-1)), Vector())
        assert n.length > 1e-9, (role, points)
        if n.dot(Vector(out)) < 0:
            points.reverse()
            n = -n
        for i in range(1, len(points)-1):
            faces[role].append(((points[0], points[i], points[i+1]), n.normalized()))

    pts = [Vector(p) for p, _, _ in GUARD]
    centre = Vector(ENGINE)
    def normal(a, b):
        n = Vector((-(b-a).y, (b-a).x)).normalized()
        return n if n.dot((a+b)/2-centre) > 0 else -n
    normals = [normal(a, b) for a, b in zip(pts, pts[1:])]
    def offset(i, d):
        """Section point i moved d toward the engine, square to both plates."""
        a, b = normals[max(i-1, 0)], normals[min(i, len(normals)-1)]
        return pts[i]-(a+b)*(d/(1+a.dot(b)))
    last = len(pts)-1
    first_dir, last_dir = (pts[1]-pts[0]).normalized(), (pts[last-1]-pts[last]).normalized()
    outer = [pts[0]+first_dir*GUARD_BEVEL]+pts[1:last]+[pts[last]+last_dir*GUARD_BEVEL]
    drop = [offset(i, GUARD_BEVEL) for i in range(last+1)]
    inner = [offset(i, GUARD_THICK) for i in range(last+1)]
    def at(p, x):
        return (x, p.y, -p.x)
    def out3(n):
        return (0, n.y, -n.x)
    begin, end = [g[1] for g in GUARD], [g[2] for g in GUARD]
    b = GUARD_BEVEL

    vent, x0, x1, half, corner, depth = VENT
    for i in range(last):
        n = normals[i]
        ring = [at(outer[i], begin[i]+b), at(outer[i], end[i]-b), at(outer[i+1], end[i+1]-b), at(outer[i+1], begin[i+1]+b)]
        if i != vent-1:
            face('shell', ring, out3(n))
        else:
            # A clipped opening, its walls, a dark floor and upright fins that
            # stop below the face. Nothing crosses the guard's skin.
            mid, along = (outer[i]+outer[i+1])/2, (outer[i+1]-outer[i]).normalized()
            def hole(h, c, d):
                flat = [(x0+c, -h), (x1-c, -h), (x1, -h+c), (x1, h-c), (x1-c, h), (x0+c, h), (x0, h-c), (x0, -h+c)]
                return [at(mid+along*w-n*d, x) for x, w in flat]
            rim, lip = hole(half, corner, 0.), hole(half-.006, corner, .006)
            floor = hole(half-.006, corner, depth)
            pair = [(7, 0), (1, 2), (3, 4), (5, 6)]
            for k, (p, q) in enumerate(pair):
                face('shell', [ring[k], rim[p], rim[q]], out3(n))
                r = pair[(k+1) % 4][0]
                face('shell', [ring[k], rim[q], rim[r], ring[(k+1) % 4]], out3(n))
            middle = Vector(at(mid, (x0+x1)/2))
            for k in range(8):
                m = (k+1) % 8
                toward = middle-(Vector(rim[k])+Vector(rim[m]))/2
                face('trim', [rim[k], rim[m], lip[m], lip[k]], Vector(out3(n))*.1+toward)
                face('joint', [lip[k], lip[m], floor[m], floor[k]], toward)
            face('dark', floor, out3(n))
            for k in range(FINS):
                x = x0+(x1-x0)*(k+1)/(FINS+1)
                w, t = half-.012, .007
                box = [[at(mid+along*s*w-n*d, x+e*t) for e, s in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                       for d in (depth+.003, .004)]
                face('metal', box[1], out3(n))
                face('metal', box[0], [-q for q in out3(n)])
                core = sum((Vector(p) for r in box for p in r), Vector())/8
                for s in range(4):
                    m = (s+1) % 4
                    side = [box[0][s], box[0][m], box[1][m], box[1][s]]
                    face('metal', side, sum((Vector(p) for p in side), Vector())/4-core)
        face('dark', [at(inner[i], begin[i]), at(inner[i], end[i]), at(inner[i+1], end[i+1]), at(inner[i+1], begin[i+1])],
             [-q for q in out3(n)])
        for side, edge, sign in ((-1, begin, 1), (1, end, -1)):
            face('trim', [at(outer[i], edge[i]+sign*b), at(outer[i+1], edge[i+1]+sign*b),
                          at(drop[i+1], edge[i+1]), at(drop[i], edge[i])], Vector(out3(n))+Vector((side, 0, 0)))
            face('joint', [at(drop[i], edge[i]), at(drop[i+1], edge[i+1]), at(inner[i+1], edge[i+1]), at(inner[i], edge[i])],
                 (side, 0, 0))
    for i, way in ((0, -first_dir), (last, -last_dir)):
        n = normals[min(i, last-1)]
        face('trim', [at(outer[i], begin[i]+b), at(outer[i], end[i]-b), at(drop[i], end[i]), at(drop[i], begin[i])],
             Vector(out3(way))+Vector(out3(n)))
        face('joint', [at(drop[i], begin[i]), at(drop[i], end[i]), at(inner[i], end[i]), at(inner[i], begin[i])], out3(way))

    # Standoffs: from just inside the engine skin to just inside the plate.
    for i in (0, last-1):
        n = normals[i]
        reach = (pts[i]-centre).dot(n)-GUARD_THICK+.008
        u = Vector((-n.y, n.x))
        foot = (pts[i]+pts[i+1])/2
        slide = max(-.03, min(.03, (foot-centre).dot(u)))
        for x in STANDOFFS:
            box = [[at(centre+n*d+u*(slide+s*.025), x+e*.035) for e, s in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                   for d in (.185, reach)]
            core = sum((Vector(p) for r in box for p in r), Vector())/8
            for side in (box[0], box[1], *([box[0][s], box[0][(s+1) % 4], box[1][(s+1) % 4], box[1][s]] for s in range(4))):
                face('joint', side, sum((Vector(p) for p in side), Vector())/4-core)

    result = []
    for role, v, n, uv, tris in streams:
        v, n, uv = list(v), list(n), list(uv)
        tris = [t for t in tris if v[t[0]] not in hidden]
        for tri, m in faces.pop(role, ()):
            start = len(v)
            for p in tri:
                v.append(tuple(p)); n.append(tuple(m))
                # Metric box mapping, as on the authored parts (1 unit = 1 m).
                uv.append((p.z, p.y) if abs(m.x) > max(abs(m.y), abs(m.z)) else
                          (p.x, p.z) if abs(m.y) > abs(m.z) else (p.x, p.y))
            tris.append((start, start+1, start+2))
        result.append((role, v, n, uv, tris))
    assert not faces, list(faces)
    return result
