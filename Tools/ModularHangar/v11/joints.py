"""Core-to-tail joints (plain Python).

Every core ends, and every tail starts, at the tail mount with the class
socket profile. A core and a tail that differ there leave a step or a wedge
that pokes out of the joint (Lifter core with any tail, before V13.5).

profile() samples the outer hull section as a radius per angle around the
socket centre. audit() compares each core end with each tail root of a class.
fit() is used by refit.py: it blends the last BLEND metres of a core, or the
first BLEND metres of a tail, onto the socket profile of the class.
"""
import json
import sys
from math import atan2, cos, sin, tau
from pathlib import Path
from refit import batches, islands

ROOT = Path(__file__).resolve().parent
ANGLES = 360   # 1 degree: coarser sampling overshoots at socket corners
BLEND = .3       # metres over which a core or tail is blended onto the socket
INSET = .005     # metres inside the joint plane where a section is taken
# The socket of each class is the profile most of its cores end with.
SOCKET = {'lifter': 'nightfreight'}
CAP = {'lifter': 'cargo'}   # core whose sealed end ring is the tail socket
FIXED = {}   # classes whose tails are stored in assembled coordinates


def section(streams, x, hull=False):
    """Segments (y, z) where the part crosses x. Fittings at the joint count
    in the audit: they poke out of the joint as much as the hull does. With
    hull=True only the largest island counts (fit() reshapes the hull)."""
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


def densify(streams, near, y0, outer, step=5/360*tau, passes=3, skin=None, flat=False):
    """Split outer-skin edges near the joint until none spans more than `step`
    around the socket centre. A coarse end ring cannot take the socket shape:
    it has no vertex at the socket's corners. A marked edge is split at its
    midpoint in every face that uses it, so no cracks open. Faces split into
    2, 3 or 4 by how many of their edges are marked (no cascade)."""
    span = lambda a, b: abs((atan2(a[2], a[1]-y0)-atan2(b[2], b[1]-y0)+tau/2) % tau-tau/2)
    key = lambda a, b: (a, b) if a < b else (b, a)
    grown = set()   # split points: outer by birth (outer() may test membership)
    accept = lambda p: p in grown or outer(p)
    for _ in range(passes):
        marked = set()
        uses = {}
        for _, v, _, _, faces in streams:
            for f in faces:
                p = [v[i] for i in f]
                for i in range(3):
                    a, b = p[i], p[(i+1) % 3]
                    uses[key(a, b)] = uses.get(key(a, b), 0)+1
                    if near(a) and near(b) and accept(a) and accept(b) and span(a, b) > step \
                            and (not flat or abs(a[0]-b[0]) < .001) \
                            and (skin is None or skin(tuple((x+y)/2 for x, y in zip(a, b)))):
                        marked.add(key(a, b))
        # An edge shared by more than two faces stays whole: splitting it
        # would multiply the non-manifold edges that baseline.py counts.
        marked = {e for e in marked if uses[e] <= 2}
        if not marked:
            break
        out = []
        for role, v, n, u, faces in streams:
            v, n, u = list(v), list(n), list(u)
            mids = {}
            def mid(i, j):
                k = (min(i, j), max(i, j))
                if k not in mids:
                    mids[k] = len(v)
                    v.append(tuple((a+b)/2 for a, b in zip(v[i], v[j])))
                    grown.add(v[-1])
                    m = [a+b for a, b in zip(n[i], n[j])]
                    length = sum(x*x for x in m)**.5 or 1
                    n.append(tuple(x/length for x in m))
                    u.append(tuple((a+b)/2 for a, b in zip(u[i], u[j])))
                return mids[k]
            new = []
            for f in faces:
                cut = [key(v[f[i]], v[f[(i+1) % 3]]) in marked for i in range(3)]
                count = sum(cut)
                # Rotate so the split edges come first: (a,b) always, (b,c) if two.
                r = next((i for i in range(3) if cut[i] and (count != 2 or cut[(i+1) % 3])), 0)
                a, b, c = f[r], f[(r+1) % 3], f[(r+2) % 3]
                if count == 0:
                    new.append(f)
                elif count == 1:
                    m = mid(a, b)
                    new += [(a, m, c), (m, b, c)]
                elif count == 2:
                    m, q = mid(a, b), mid(b, c)
                    new += [(m, b, q), (a, m, q), (a, q, c)]
                else:
                    m, q, w = mid(a, b), mid(b, c), mid(c, a)
                    new += [(a, m, w), (m, b, q), (w, q, c), (m, q, w)]
            out.append((role, v, n, u, new))
        streams = out
    return streams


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


BAND = (40, 55)   # degrees from straight up: the top is left alone (rotor tower)
LOFT = {'lifter': {'lifter': (2.6, 'core'), 'liftertail': (.26, 'tail')}}
TOP = .068   # a tail root loft ends here on top: the rotor tower stands close behind


def band(t):
    """1 on the sides and the bottom, fading to 0 towards the top."""
    a = abs(t)*360/tau
    lo, hi = BAND
    w = min(1., max(0., (a-lo)/(hi-lo)))
    return w*w*(3-2*w)


def relax(streams, zone, y0, radius=.95, rounds=40):
    """Flip diagonals inside the zone towards the shorter one, measured on the
    unrolled skin (x, angle*radius). Splitting a ring leaves fans: one vertex
    of the next ring joined to many new points, which shade as a starburst.
    Flipping turns them into an even strip between the two rings. Winding
    and boundary edges are kept."""
    from math import pi
    out = []
    for role, v, n, u, faces in streams:
        # The skin is split per face group (hard edges, UV seams), so faces in
        # the zone share positions, not indices. Weld them there; refit
        # recomputes the zone's shading normals afterwards.
        canon = {}
        faces = [[canon.setdefault(v[i], i) for i in f] if all(zone(v[i]) for i in f) else list(f)
                 for f in faces]
        uv = lambda i: (v[i][0], atan2(v[i][2], v[i][1]-y0)*radius)
        def length(i, j):
            (xa, sa), (xb, sb) = uv(i), uv(j)
            ds = (sb-sa+pi*radius) % (2*pi*radius)-pi*radius
            return ((xb-xa)**2+ds*ds)**.5
        def cross(o, a, b):
            (xo, so), (xa, sa), (xb, sb) = uv(o), uv(a), uv(b)
            w = lambda d: (d+pi*radius) % (2*pi*radius)-pi*radius
            return (xa-xo)*w(sb-so)-w(sa-so)*(xb-xo)
        for _ in range(rounds):
            edges = {}
            for k, f in enumerate(faces):
                for i in range(3):
                    edges.setdefault((f[i], f[(i+1) % 3]), []).append(k)
            spans = {frozenset((v[f[i]], v[f[(i+1) % 3]])) for f in faces for i in range(3)}
            flipped = 0
            done = set()
            for (a, b), ks in list(edges.items()):
                if len(ks) != 1 or (b, a) not in edges or len(edges[(b, a)]) != 1:
                    continue
                k1, k2 = ks[0], edges[(b, a)][0]
                if k1 in done or k2 in done:
                    continue
                f1, f2 = faces[k1], faces[k2]
                if not all(zone(v[i]) for i in f1+f2):
                    continue
                c = next(i for i in f1 if i not in (a, b))
                d = next(i for i in f2 if i not in (a, b))
                if v[c] == v[d] or frozenset((v[c], v[d])) in spans:
                    continue
                if length(c, d) >= length(a, b)-1e-6:
                    continue
                # Both faces must face the same way in 3D, or this is a fold.
                def normal(f):
                    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = (v[i] for i in f)
                    ux, uy, uz, wx, wy, wz = bx-ax, by-ay, bz-az, cx-ax, cy-ay, cz-az
                    m = (uy*wz-uz*wy, uz*wx-ux*wz, ux*wy-uy*wx)
                    k = sum(q*q for q in m)**.5 or 1
                    return [q/k for q in m]
                if sum(p*q for p, q in zip(normal(f1), normal(f2))) < .5:
                    continue
                # Only a convex quad flips (both new triangles keep their winding).
                if cross(a, d, c)*cross(a, b, c) <= 0 or cross(d, b, c)*cross(a, b, c) <= 0:
                    continue
                faces[k1], faces[k2] = [a, d, c], [d, b, c]
                spans.add(frozenset((v[c], v[d])))
                done.update((k1, k2))
                flipped += 1
            if not flipped:
                break
        out.append((role, v, n, u, [tuple(f) for f in faces]))
    return out


def fit(streams, key, slot, cls):
    """(denser streams, vertex moves) that rebuild the hull between a part's
    last own ring and the class socket as a straight loft, sides and bottom.

    The Lifter core narrowed to a notch 0.2 m before the tail joint, then
    widened to the joint; the Lifter tail widened at its root and narrowed
    again 7 cm behind it. Seen from below that read as two kinks. Here every
    outer hull vertex between ring x0 (kept) and the joint (set to the socket
    outline) goes to the straight line between the two outlines at its
    angle. Other pieces that sit on the moved skin move with it."""
    x0, kind = LOFT[cls][key]
    data = json.loads((ROOT/'kits'/cls/'manifest.json').read_text())
    tail_x = next(s['mountGltf'][0] for s in data['slots'] if s['id'] == 'tail')
    # The socket is the sealed end cap of the class's reference core: every
    # tail root already lies on it (baseline.check_cargo), so take its ring.
    cap = max(islands(list(batches(ROOT/'kits'/cls/'parts'/(CAP[cls]+'.glb')))), key=len)
    end = max(x for x, _, _ in cap)
    y0 = .247
    ring = sorted(((h, z) for x, h, z in cap if abs(x-end) < 1e-6 and ((h-y0)**2+z*z)**.5 > .001),
                  key=lambda p: atan2(p[1], p[0]-y0))
    tsegs = list(zip(ring, ring[1:]+ring[:1]))
    joint = 0. if kind == 'tail' else tail_x
    lo, hi = min(x0, joint), max(x0, joint)
    u_of = lambda x: (x-x0)/(joint-x0)
    # A tail root already lies on the socket (baseline.check_cargo) and holds
    # the hidden root cap: leave that plane alone and reshape what is behind.
    if kind == 'tail':
        inside = lambda p: 1e-6 < p[0] <= hi+.002
    else:
        inside = lambda p: lo-.002 <= p[0] <= hi+.002
    hull = max(islands(streams), key=len)
    rings = {}
    def own(x):
        k = round(x, 3)
        if k not in rings:
            rings[k] = section(streams, min(hi-1e-4, max(lo+1e-4, k)), True)
        return rings[k]
    angle = lambda p: atan2(p[2], p[1]-y0)
    radius = lambda p: ((p[1]-y0)**2+p[2]**2)**.5
    # Core: sides and bottom only (the top matches, and carries the tower).
    # Tail: all round, but on top only the short collar behind the root.
    weight = (lambda t: 1.) if kind == 'tail' else band
    reach = lambda t: x0+(TOP-x0)*(1-band(t)) if kind == 'tail' else x0
    zone = lambda p: inside(p) and (kind != 'tail' or p[0] <= reach(angle(p))+.002)
    outer = lambda p: p in hull and zone(p) and weight(angle(p)) > 0 and radius(p) > ray(own(p[0]), y0, angle(p))-.01
    # A chord of the skin has its midpoint on the skin; a diagonal across an
    # end cap does not, and splitting it would put points inside the socket.
    skin = lambda p: zone(p) and weight(angle(p)) > 0 and radius(p) > ray(own(p[0]), y0, angle(p))-.01
    # 2 degree steps: the socket has sharp corners (one each side, 4 degrees
    # above level) that a coarser ring cuts, leaving the ring point proud.
    # Split ring edges only (constant x): a diagonal across the side would
    # be split again and again and multiply the triangles.
    streams = densify(streams, zone, y0, outer, step=2/360*tau, passes=6, skin=skin, flat=True)
    streams = relax(streams, skin, y0)   # outer skin only: never join it to an inner lip
    hull = max(islands(streams), key=len)
    start = section(streams, x0+(1e-4 if joint > x0 else -1e-4), True)
    top = section(streams, TOP-1e-4, True) if kind == 'tail' else start
    def target(p):
        t = angle(p)
        x1 = reach(t)
        u = min(1., max(0., (p[0]-x1)/(joint-x1)))
        k = band(t) if kind == 'tail' else 1.
        a, b = k*ray(start, y0, t)+(1-k)*ray(top, y0, t), ray(tsegs, y0, t)
        return t, (1-u)*a+u*b if a > 0 and b > 0 else None
    moves = {}
    for _, v, _, _, _ in streams:
        for p in v:
            if p in moves or not outer(p):
                continue
            t, r = target(p)
            if r is None:
                continue
            step = weight(t)*(r-radius(p))
            k = radius(p)
            # Kept even when zero: refit recomputes shading normals for every
            # vertex in the reshaped zone, moved or not.
            moves[p] = (0., (p[1]-y0)/k*step, p[2]/k*step)
    # Pieces on the skin ride along with the skin under their centre.
    for group in islands(streams):
        if next(iter(group)) in hull:
            continue
        c = tuple(sum(q[i] for q in group)/len(group) for i in range(3))
        if not inside(c) or band(angle(c)) == 0:
            continue
        # Same step as the mirror image, so a pair of fittings stays a pair.
        steps = []
        for side in (1, -1):
            m = (c[0], c[1], side*abs(c[2]))
            surface = ray(own(m[0]), y0, angle(m))
            t, r = target(m)
            if r is None or radius(m) < surface-.05:
                break
            steps.append(band(t)*(r-surface))
        if len(steps) < 2:
            continue
        step = sum(steps)/2
        k = radius(c)
        for q in group:
            moves[q] = (0., (c[1]-y0)/k*step, c[2]/k*step)
    return streams, moves


if __name__ == '__main__':
    result = audit(sys.argv[1:] or ('scout', 'gunship', 'assault', 'lifter'))
    for (c, t), mm in sorted(result.items(), key=lambda x: -x[1]):
        print(f'{c:14s} {t:18s} {mm:6.1f} mm')
