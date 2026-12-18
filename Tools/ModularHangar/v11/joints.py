"""Core-to-tail joints (plain Python).

Every core ends, and every tail starts, at the tail mount with the class
socket profile. A core and a tail that differ there leave a step or a wedge
that pokes out of the joint.

audit() compares each core end with each tail root of a class.

rebuild_zone() is used by refit.py. The V10.4 Lifter core pinched in 0.2 m
before the joint and flared out to it; the Lifter tail narrowed 13 cm in the
first 26 cm behind its root. Seen from below, both read as kinks and points.
Moving the old vertices did not work: the coarse rings had no points where
the socket has corners, and stretched faces showed it. So the zone between
the last frame ring that the part keeps and the joint is built again: rings
every 4 cm with a column at every frame point and socket corner, a monotone
taper between the frame and the socket (no dip and no overshoot), and a
sealed core end (freight.close_ends), as cargo.afterbody() gives the Cargo core.
"""
import json
import sys
from math import atan2, ceil, cos, sin, tau
from pathlib import Path
from refit import batches, islands

ROOT = Path(__file__).resolve().parent
ANGLES = 360     # 1 degree samples for the audit
INSET = .005     # metres inside the joint plane where a section is taken
FIXED = {}       # classes whose tails are stored in assembled coordinates

Y0 = .247        # socket centre height
# Socket corners on the +z side, top to bottom: the sealed end ring of the
# Cargo core (cargo.afterbody `socket`). Every tail root lies on it
# (baseline.check_cargo).
SOCKET_RING = [(1.063, 0.), (1.063, .39816), (.945496, .59724), (.470584, .93378),
               (.31228, .948), (-.19364, .86268), (-.497192, .63516), (-.569, .50244),
               (-.569, 0.)]
# part -> (x of the frame ring it keeps, x of the joint). The gear, wings,
# boosters, vent and rotor tower of all four Lifter cores attach before 2.79.
ZONES = {'lifter': (2.79, 3.23), 'liftertail': (.54, 0.)}
STATION = .06            # metres between new rings
FILL = 6/360*tau         # widest angle between columns
MERGE = .5/360*tau       # columns closer than this are one column


def section(streams, x, hull=False):
    """Segments (y, z) where the part crosses x. Fittings at the joint count
    in the audit: they poke out of the joint as much as the hull does. With
    hull=True only the largest island counts (rebuild_zone() reshapes the hull)."""
    keep = max(islands(streams), key=len) if hull else None
    segs = []
    for _, v, _, _, faces in streams:
        for f in faces:
            p = [v[i] for i in f]
            if keep is not None and p[0] not in keep:
                continue
            s = [q[0]-x for q in p]
            cut = []
            for i in range(3):
                a, b, sa, sb = p[i], p[(i+1) % 3], s[i], s[(i+1) % 3]
                if sa*sb < 0:
                    k = sa/(sa-sb)
                    cut.append((a[1]+k*(b[1]-a[1]), a[2]+k*(b[2]-a[2])))
            if len(cut) == 2:
                segs.append(cut)
    return segs


def centre(segs):
    ys = [p[0] for s in segs for p in s]
    return (min(ys)+max(ys))/2


def profile(segs, y0):
    """Outer radius per angle around (y0, 0)."""
    radius = []
    for k in range(ANGLES):
        t = k*tau/ANGLES
        dy, dz = cos(t), sin(t)
        best = 0.
        for (ay, az), (by, bz) in segs:
            ey, ez = by-ay, bz-az
            den = dy*ez-dz*ey
            if abs(den) < 1e-12:
                continue
            r = ((ay-y0)*ez-az*ey)/den
            u = ((ay-y0)*dz-az*dy)/den
            if r > 0 and -1e-9 <= u <= 1+1e-9:
                best = max(best, r)
        radius.append(best)
    return radius


def at(radius, t):
    """Radius at any angle, linear between samples."""
    k = (t % tau)/tau*ANGLES
    i = int(k)
    w = k-i
    return radius[i % ANGLES]*(1-w)+radius[(i+1) % ANGLES]*w


def kit(cls):
    data = json.loads((ROOT/'kits'/cls/'manifest.json').read_text())
    mount = next(s for s in data['slots'] if s['id'] == 'tail')['mountGltf'][0]
    parts = {p['id']: (p['slot'], ROOT/'kits'/cls/p['asset']) for p in data['parts']}
    return mount, parts


def end_profile(path, x, y0=None, hull=False):
    segs = section(list(batches(path)), x, hull)
    y0 = centre(segs) if y0 is None else y0
    return y0, profile(segs, y0)


def audit(classes=('scout', 'gunship', 'assault', 'lifter')):
    """{(core, tail): worst radial mismatch in mm} at the tail mount."""
    found = {}
    for cls in classes:
        mount, parts = kit(cls)
        cores = {k: p for k, (slot, p) in parts.items() if slot == 'core'}
        tails = {k: p for k, (slot, p) in parts.items() if slot == 'tail'}
        ends = {k: end_profile(p, mount-INSET) for k, p in cores.items()}
        for c, (y0, rc) in ends.items():
            for t, path in tails.items():
                _, rt = end_profile(path, mount+INSET if FIXED.get(cls) else INSET, y0)
                found[(c, t)] = round(max(abs(a-b) for a, b in zip(rc, rt))*1000, 1)
    return found


def ray(segs, y0, t):
    """Exact outer radius of a section at angle t (no sampling)."""
    dy, dz = cos(t), sin(t)
    best = 0.
    for (ay, az), (by, bz) in segs:
        ey, ez = by-ay, bz-az
        den = dy*ez-dz*ey
        if abs(den) < 1e-12:
            continue
        r = ((ay-y0)*ez-az*ey)/den
        u = ((ay-y0)*dz-az*dy)/den
        if r > 0 and -1e-9 <= u <= 1+1e-9:
            best = max(best, r)
    return best


def angle(p):
    return atan2(p[2], p[1]-Y0)


def polygon(points):
    """Closed outline (segments) through (y, z) points, in angle order."""
    ring = sorted(points, key=lambda q: atan2(q[1], q[0]-Y0))
    return list(zip(ring, ring[1:]+ring[:1]))


def socket():
    return polygon(SOCKET_RING+[(y, -z) for y, z in SOCKET_RING if z > 0])


def monotone(r0, m0, r1, m1, length, u):
    """Cubic from r0 (slope m0) to r1 (slope m1) that never dips below or
    rises above both ends (Fritsch-Carlson limits on the end slopes)."""
    d = (r1-r0)/length
    def limit(m):
        if d == 0 or m*d <= 0:
            return 0.
        return min(m, 3*d) if d > 0 else max(m, 3*d)
    m0, m1 = limit(m0), limit(m1)
    u2, u3 = u*u, u*u*u
    return ((2*u3-3*u2+1)*r0+(u3-2*u2+u)*length*m0
            + (-2*u3+3*u2)*r1+(u3-u2)*length*m1)


def columns(*angle_sets):
    """Column angles: socket corners first (exact), then frame points, mirrored,
    with no gap wider than FILL."""
    cols = []
    def add(t):
        t = (t+tau/2) % tau-tau/2
        if all(abs((t-c+tau/2) % tau-tau/2) > MERGE for c in cols):
            cols.append(t)
    for group in angle_sets:
        for t in group:
            add(t)
            add(-t)
    cols.sort()
    filled = []
    for a, b in zip(cols, cols[1:]+[cols[0]+tau]):
        n = max(1, ceil((b-a)/FILL))
        filled.extend(a+(b-a)*k/n for k in range(n))
    return [(t+tau/2) % tau-tau/2 for t in filled]


def zipper(loop, ring):
    """Triangles (as position triples) between two closed rings of positions,
    advancing the ring whose next point comes first. Each ring is in loop
    order (either direction); its parameter is the angle unwrapped along the
    loop, so two points at one angle (a lip) keep their order."""
    def unwrap(seq):
        if sum((angle(q)-angle(p)+tau/2) % tau-tau/2 for p, q in zip(seq, seq[1:]+seq[:1])) < 0:
            seq = seq[::-1]
        k = min(range(len(seq)), key=lambda i: angle(seq[i]))
        seq = seq[k:]+seq[:k]
        out, t = [], angle(seq[0])
        for i, p in enumerate(seq):
            if i:
                t += max(1e-7, (angle(p)-angle(seq[i-1])+tau/2) % tau-tau/2)
            out.append((t, p))
        return out+[(out[0][0]+tau, seq[0])]
    a, b = unwrap(loop), unwrap(ring)
    i = j = 0
    tris = []
    while i < len(a)-1 or j < len(b)-1:
        if j == len(b)-1 or (i < len(a)-1 and a[i+1][0] <= b[j+1][0]):
            tris.append((a[i][1], a[i+1][1], b[j][1]))
            i += 1
        else:
            tris.append((a[i][1], b[j+1][1], b[j][1]))
            j += 1
    return tris


def outer_loop(edges):
    """(closed loop of points, [(outer path, inner path)]) from the border
    edges of a frame ring. Usually a plain cycle. Where the ring has a step,
    two paths join the same two points; the loop takes the one farther from
    the socket centre and the other is returned to be closed flat."""
    from collections import defaultdict
    graph = defaultdict(set)
    for a, b in edges:
        graph[a].add(b)
        graph[b].add(a)
    forks = [q for q, ns in graph.items() if len(ns) > 2]
    if not forks:
        start = next(iter(graph))
        loop, prev, here = [start], None, start
        while True:
            here, prev = next(q for q in graph[here] if q != prev), here
            if here == start:
                break
            loop.append(here)
        assert len(loop) == len(graph), 'frame ring is not one loop'
        return loop, []
    assert len(forks) == 2 and all(len(graph[q]) == 3 for q in forks), len(forks)
    a, b = forks
    paths = []
    for first in graph[a]:
        path, prev, here = [a], a, first
        while here != b:
            path.append(here)
            prev, here = here, next(q for q in graph[here] if q != prev)
        paths.append(path+[b])
    paths.sort(key=len)
    radius = lambda path: max(((q[1]-Y0)**2+q[2]**2)**.5 for q in path[1:-1]) if len(path) > 2 else 0
    short = sorted(paths[:2], key=radius, reverse=True)
    loop = paths[2][:-1]+short[0][::-1][:-1]
    return loop, [(short[0], short[1])]


def zipper_open(a, b):
    """Triangles between two open paths that share both ends."""
    tris = []
    i = j = 0
    measure = lambda path: [sum(((p[1]-q[1])**2+(p[2]-q[2])**2)**.5 for p, q in zip(path[:k], path[1:k+1]))
                            for k in range(len(path))]
    ma, mb = measure(a), measure(b)
    ta, tb = [m/ma[-1] for m in ma], [m/mb[-1] for m in mb]
    while i < len(a)-1 or j < len(b)-1:
        if j == len(b)-1 or (i < len(a)-1 and ta[i+1] <= tb[j+1]):
            tris.append((a[i], a[i+1], b[j]))
            i += 1
        else:
            tris.append((a[i], b[j+1], b[j]))
            j += 1
    return tris


def rebuild_zone(key, streams):
    """Streams with the hull between the frame ring and the joint built again
    (see the module notes). New faces are shell. A core end is left open on
    the socket ring: freight.close_ends() seals the Lifter core. UVs are left
    at 0: refit projects the texture on these parts (RETILE)."""
    frame, joint = ZONES[key]
    lo, hi = min(frame, joint), max(frame, joint)
    hull = max(islands(streams), key=len)
    # A tail root keeps its hidden cap (the joint plane); a core end loses its
    # old end faces and gets a new sealed cap on the socket ring.
    tail = joint < frame
    cap = lambda ps: tail and all(abs(q[0]-joint) < 1e-6 for q in ps)
    def in_zone(ps):
        return (all(q in hull for q in ps) and all(lo-1e-5 <= q[0] <= hi+1e-5 for q in ps)
                and not cap(ps))
    kept = [(r, v, n, u, [f for f in faces if not in_zone([v[i] for i in f])])
            for r, v, n, u, faces in streams]
    # Edges the removed faces shared with kept faces: the frame loop, and on a
    # tail the root loop.
    from collections import Counter
    def edges(ss, test):
        c = Counter()
        for _, v, _, _, faces in ss:
            for f in faces:
                ps = [v[i] for i in f]
                if all(q in hull for q in ps) and test(ps):
                    for i in range(3):
                        c[frozenset((ps[i], ps[(i+1) % 3]))] += 1
        return c
    removed = edges(streams, in_zone)
    left = edges(kept, lambda ps: True)
    open_edges = [tuple(e) for e in removed if left[e]]
    border = {q for e in open_edges for q in e}
    frame_edges = [e for e in open_edges if all(abs(q[0]-frame) < 1e-5 for q in e)]
    joint_edges = [e for e in open_edges if all(abs(q[0]-joint) < 1e-5 for q in e)]
    joint_loop = outer_loop(joint_edges)[0] if joint_edges else []
    frame_loop, steps = outer_loop(frame_edges)
    assert len(frame_loop) >= 8 and len({q for e in frame_edges for q in e})+len(joint_loop) == len(border), (key, len(border))
    assert bool(joint_loop) == tail, (key, len(joint_loop))
    # Shape at the frame: its own outline, and the slope of the kept hull
    # just behind it; at the joint: the socket, met level.
    step = 1 if joint > frame else -1
    length = abs(joint-frame)
    outline = polygon([(q[1], q[2]) for q in frame_loop])
    behind = section(kept, frame-step*.05, True)
    target = socket()
    cols = columns([angle((0,)+c) for c in SOCKET_RING],
                   [angle(q) for q in frame_loop], [angle(q) for q in joint_loop])
    count = max(2, ceil(length/STATION))
    # Seen from below, the widest point of the frame (the lower chine) and of
    # the socket (its upper corner) are at different heights. Each column on
    # its own would narrow both before the joint and the outline would swell
    # back out at it. So every ring is scaled across to a half breadth that
    # runs monotone from the frame to the socket.
    breadth = lambda pts: max(abs(q[-1]) for q in pts)
    w0 = breadth(frame_loop)
    w_behind = max((abs(z) for seg in behind for _, z in seg), default=0.)
    wm0 = (w0-w_behind)/.05 if w_behind else 0.
    w1 = breadth(SOCKET_RING)
    rings = []
    for k in range(1, count if tail else count+1):
        u = k/count
        x = frame+step*length*u
        ring = []
        for t in cols:
            r0, r1 = ray(outline, Y0, t), ray(target, Y0, t)
            m0 = (r0-ray(behind, Y0, t))/.05 if ray(behind, Y0, t) > 0 else 0.
            r = monotone(r0, m0, r1, 0., length, u)
            ring.append((x, Y0+r*cos(t), r*sin(t)))
        if k < count:
            scale = monotone(w0, wm0, w1, 0., length, u)/breadth(ring)
            ring = [(x, y, z*scale) for x, y, z in ring]
        rings.append(ring)
    tris = zipper(frame_loop, rings[0])
    for a, b in zip(rings, rings[1:]):
        for j in range(len(cols)):
            k = (j+1) % len(cols)
            tris += [(a[j], a[k], b[k]), (a[j], b[k], b[j])]
    if tail:
        tris += zipper(rings[-1], joint_loop)
    # A step in the frame ring (two paths around one stretch) keeps the outer
    # path; the sliver between the paths closes flat, facing the joint.
    flat = []
    for outer_path, inner_path in steps:
        flat += zipper_open(outer_path, inner_path)
    # Face outward.
    def normal(t):
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = t
        ux, uy, uz, wx, wy, wz = bx-ax, by-ay, bz-az, cx-ax, cy-ay, cz-az
        return (uy*wz-uz*wy, uz*wx-ux*wz, ux*wy-uy*wx)
    def outward(t):
        n = normal(t)
        c = [sum(q[i] for q in t)/3 for i in range(3)]
        return t if n[1]*(c[1]-Y0)+n[2]*c[2] >= 0 else (t[0], t[2], t[1])
    tris = [outward(t) for t in tris if len(set(t)) == 3]
    tris += [t if normal(t)[0]*(joint-frame) > 0 else (t[0], t[2], t[1]) for t in flat if len(set(t)) == 3]
    smooth = {}
    for t in tris:
        n = normal(t)
        for q in t:
            s = smooth.setdefault(q, [0., 0., 0.])
            for i in range(3):
                s[i] += n[i]
    out = []
    done = set()   # a role can come in several streams: add once
    for role, v, n, uv, faces in kept:
        v, n, uv, faces = list(v), list(n), list(uv), list(faces)
        if role == 'shell' and role not in done:
            done.add(role)
            index = {}
            for i, q in enumerate(v):
                index.setdefault(q, i)
            def vertex(q):
                if q not in index:
                    s = smooth[q]
                    k = sum(c*c for c in s)**.5 or 1
                    index[q] = len(v)
                    v.append(q)
                    n.append(tuple(c/k for c in s))
                    uv.append((0., 0.))
                return index[q]
            faces += [tuple(vertex(q) for q in t) for t in tris]
        out.append((role, v, n, uv, faces))
    return out


# The Lifter cockpit-to-body joint ring (x = -1.57) has points that the rings
# 20 cm either side do not: the upper side stands 49 mm out and the lower
# chine is pinched 48 mm in. The faces between twist and show as long dark
# slivers on both sides. Each joint ring point goes to the midway outline of
# the two neighbouring rings, so the side runs straight through the joint.
# The cockpit and the body move the same points the same way: they still meet.
FRONT = {'lifter': -1.57, 'liftercab': 0., 'lifterglass': 0.}   # joint x in part coordinates
FRONT_SPAN = .2      # metres from the joint to the neighbouring rings
FRONT_Y0 = .065      # centre height of the Lifter front ring
FRONT_TOLERANCE = .008   # metres off the midway outline before a point moves


def even_joint(key, streams):
    old = ROOT.parent/'v10.4'/'kits'/'lifter'/'parts'
    cab = section(list(batches(old/'liftercab.glb')), -FRONT_SPAN, True)
    core = section(list(batches(old/'lifter.glb')), -1.57+FRONT_SPAN, True)
    x0 = FRONT[key]
    hull = max(islands(streams), key=len)
    moved = {}
    for p in hull:
        if abs(p[0]-x0) > 1e-6:
            continue
        dy, dz = p[1]-FRONT_Y0, p[2]
        r = (dy*dy+dz*dz)**.5
        if r < .05:
            continue
        t = atan2(dz, dy)
        a, b = ray(cab, FRONT_Y0, t), ray(core, FRONT_Y0, t)
        # Only the points that stand out or are pinched in: points already
        # near the outline (bevel clusters) stay, or a bevel folds.
        if a > 0 and b > 0 and abs((a+b)/2-r) > FRONT_TOLERANCE:
            k = (a+b)/2/r
            moved[p] = (p[0], FRONT_Y0+dy*k, dz*k)
    return [(role, [moved.get(q, q) for q in v], n, uv, faces) for role, v, n, uv, faces in streams]


if __name__ == '__main__':
    result = audit(sys.argv[1:] or ('scout', 'gunship', 'assault', 'lifter'))
    for (c, t), mm in sorted(result.items(), key=lambda x: -x[1]):
        print(f'{c:14s} {t:18s} {mm:6.1f} mm')
