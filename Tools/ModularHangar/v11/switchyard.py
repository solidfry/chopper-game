"""Switchyard Cleat wing: one hull, the tip bent down into the end plate.

The V10.4 Cleat was a flat wing with a separate dark end plate pushed
through its tip and a tan block laid over the join. Here the wing keeps
its root cuff and inner skin up to the -1.34 station; from there the
same section runs out, turns down through a 90 degree knuckle and becomes
the end plate, so wing and plate read as one pressed part. The three
vents move onto the new plate face. glTF metres: x aft, y up, -z outboard.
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
