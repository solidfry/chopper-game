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


def densify(streams, near, y0, outer, step=5/360*tau, passes=3):
    """Split outer-skin edges near the joint until none spans more than `step`
    around the socket centre. A coarse end ring cannot take the socket shape:
    it has no vertex at the socket's corners. A marked edge is split at its
    midpoint in every face that uses it, so no cracks open. Faces split into
    2, 3 or 4 by how many of their edges are marked (no cascade)."""
    span = lambda a, b: abs((atan2(a[2], a[1]-y0)-atan2(b[2], b[1]-y0)+tau/2) % tau-tau/2)
    key = lambda a, b: (a, b) if a < b else (b, a)
    for _ in range(passes):
        marked = set()
        uses = {}
        for _, v, _, _, faces in streams:
            for f in faces:
                p = [v[i] for i in f]
                for i in range(3):
                    a, b = p[i], p[(i+1) % 3]
                    uses[key(a, b)] = uses.get(key(a, b), 0)+1
                    if near(a) and near(b) and outer(a) and outer(b) and span(a, b) > step:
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


def fit(streams, key, slot, cls):
    """(denser streams, vertex moves) that blend a core end or a tail root
    onto the socket profile of the class. Each vertex moves out or in by the
    exact difference between the socket and the part's own outline at its
    angle, faded out over BLEND metres from the joint."""
    socket = SOCKET[cls]
    mount, parts = kit(cls)
    base = ROOT.parent/'v10.4'/'kits'/cls/'parts'/(socket+'.glb')
    tsegs = section(list(batches(base)), mount-INSET, True)
    y0 = centre(tsegs)
    target = profile(tsegs, y0)
    tail = slot['id'] == 'tail'
    plane = INSET if tail else mount-INSET
    depth = (lambda p: p[0]) if tail else (lambda p: mount-p[0])
    outer = lambda p: ((p[1]-y0)**2+p[2]**2)**.5 > .75*at(target, atan2(p[2], p[1]-y0))
    streams = densify(streams, lambda p: depth(p) < BLEND, y0, outer)
    osegs = section(streams, plane, True)
    moves = {}
    cache = {}
    for _, v, _, _, _ in streams:
        for p in v:
            d = depth(p)
            if d >= BLEND or p in moves:
                continue
            w = 1-max(0., d)/BLEND
            w = w*w*(3-2*w)
            dy, dz = p[1]-y0, p[2]
            r = (dy*dy+dz*dz)**.5
            if r < 1e-6:
                continue
            t = atan2(dz, dy)
            k = round(t, 4)
            if k not in cache:
                have = ray(osegs, y0, t)
                cache[k] = ray(tsegs, y0, t)-have if have > 0 else 0.
            if not outer(p):
                continue
            step = w*cache[k]
            moves[p] = (0., dy/r*step, dz/r*step)
    return streams, moves


if __name__ == '__main__':
    result = audit(sys.argv[1:] or ('scout', 'gunship', 'assault', 'lifter'))
    for (c, t), mm in sorted(result.items(), key=lambda x: -x[1]):
        print(f'{c:14s} {t:18s} {mm:6.1f} mm')
