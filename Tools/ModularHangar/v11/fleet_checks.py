"""Fleet-wide surface checks on the built V11 kit parts and the V12 joined
meshes (plain Python).

1. Coplanar overlap: two triangles that face the same way, lie in the same
   plane and cover the same area flicker in the viewer (z-fighting).
2. Mirror: on a body or cockpit (one piece across the centreline) each
   fitting on one side must have a twin at the mirrored place on the other
   side, and a fitting across the centreline must be symmetric.

Known findings are listed in known_defects.json. The check fails only on a
finding that is not in that list, and reports listed findings that are gone,
so the list only gets shorter. Run `python -B fleet_checks.py --update` after
a deliberate change to rewrite the list.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path
from refit import batches, islands

ROOT = Path(__file__).resolve().parent
KNOWN = ROOT/'known_defects.json'
JOINED = ROOT.parent/'v12'/'joined'   # V12 joined meshes (harrow.py)
PLANE = .0005        # metres between planes that still z-fight
PARALLEL = .9995     # cosine between normals that still z-fight
AREA = 2e-5          # m² (20 mm²) of shared area before a pair counts
MIRROR = .0015       # metres of mirror error allowed (GLB rounding reaches 1.1 mm)
MIRRORED = {'core', 'cab'}   # rotors, tails and gear are not mirror images


def sub(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
def dot(a, b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def clip_area(p, q):
    """Area of the overlap of two 2D triangles (Sutherland-Hodgman)."""
    return clip(p, q)[0]


def clip(p, q):
    """(area, polygon) of the overlap of two 2D triangles."""
    def ccw(t):
        s = (t[1][0]-t[0][0])*(t[2][1]-t[0][1])-(t[1][1]-t[0][1])*(t[2][0]-t[0][0])
        return t if s > 0 else t[::-1]
    poly, q = list(ccw(p)), ccw(q)
    for i in range(3):
        a, b = q[i], q[(i+1) % 3]
        side = lambda v: (b[0]-a[0])*(v[1]-a[1])-(b[1]-a[1])*(v[0]-a[0])
        out = []
        for j in range(len(poly)):
            u, v = poly[j], poly[(j+1) % len(poly)]
            su, sv = side(u), side(v)
            if su >= 0: out.append(u)
            if su*sv < 0:
                t = su/(su-sv)
                out.append((u[0]+t*(v[0]-u[0]), u[1]+t*(v[1]-u[1])))
        poly = out
        if len(poly) < 3:
            return 0., []
    return abs(sum(poly[i][0]*poly[i-1][1]-poly[i-1][0]*poly[i][1] for i in range(len(poly))))/2, poly


def close(poly, n, d, m, e, axes, drop):
    """Share of an overlap where the two faces lie within PLANE of each other.

    Two faces at a small angle cross: only a band along the crossing flickers.
    The gap is linear over the overlap, so the share is how much of its range
    falls inside +-PLANE."""
    if not poly:
        return 0.
    height = lambda k, o, u, v: (o-k[axes[0]]*u-k[axes[1]]*v)/k[drop]
    gaps = [height(m, e, u, v)-height(n, d, u, v) for u, v in poly]
    low, high = min(gaps), max(gaps)
    if high-low < 1e-9:
        return 1. if abs(low) < PLANE else 0.
    return max(0., min(high, PLANE)-max(low, -PLANE))/(high-low)


def overlaps(streams):
    """Pairs of welded islands with coplanar, same-facing, overlapping faces.

    Returns the islands and {(gi, gj): [area m², roles, area-weighted centre,
    plane normal, plane offset]} with gi <= gj."""
    groups = list(islands(streams))
    owner = {p: i for i, g in enumerate(groups) for p in g}
    tris = []
    for role, v, _, _, faces in streams:
        for f in faces:
            a, b, c = (v[i] for i in f)
            n = cross(sub(b, a), sub(c, a))
            length = dot(n, n)**.5
            if length < 1e-12:
                continue
            n = tuple(x/length for x in n)
            tris.append((role, (a, b, c), n, dot(n, a), owner[a], length/2))
    bins = defaultdict(list)
    key = lambda n, d: (round(n[0]*25), round(n[1]*25), round(n[2]*25), round(d/.002))
    for i, t in enumerate(tris):
        bins[key(t[2], t[3])].append(i)
    pairs = {}
    for i, (role, pts, n, d, gi, _) in enumerate(tris):
        k = key(n, d)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for dd in (-1, 0, 1):
                        for j in bins.get((k[0]+dx, k[1]+dy, k[2]+dz, k[3]+dd), ()):
                            if j <= i:
                                continue
                            other, qts, m, e, gj, _ = tris[j]
                            if dot(n, m) < PARALLEL or abs(d-e) > PLANE:
                                continue
                            if any(max(p[x] for p in pts) < min(p[x] for p in qts) or
                                   max(p[x] for p in qts) < min(p[x] for p in pts) for x in range(3)):
                                continue
                            drop = max(range(3), key=lambda x: abs(n[x]))
                            axes = [x for x in range(3) if x != drop]
                            area, poly = clip([(p[axes[0]], p[axes[1]]) for p in pts],
                                              [(p[axes[0]], p[axes[1]]) for p in qts])
                            area *= close(poly, n, d, m, e, axes, drop)
                            if area > 0:
                                # One finding per pair of fittings (welded islands).
                                entry = pairs.setdefault((min(gi, gj), max(gi, gj)), [0., set(), [0., 0., 0.], n, d])
                                entry[0] += area
                                entry[1].update((role, other))
                                for x in range(3):
                                    entry[2][x] += area*sum(p[x] for p in pts+qts)/6
    sizes = [0.]*len(groups)
    for t in tris:
        sizes[t[4]] += t[5]
    return groups, sizes, pairs


def coplanar(streams, mount):
    found = {}
    for area, roles, weighted, _, _ in overlaps(streams)[2].values():
        if area > AREA:
            # Report in assembled metres, +forward, as REMOVE does. Fold the
            # span so a mirrored pair of faults gives one label.
            c = [w/area for w in weighted]
            where = (round(-c[0]-mount[0], 2), round(c[1]+mount[1], 2), round(abs(c[2]+mount[2]), 2))
            label = f"coplanar {'/'.join(sorted(roles))} at {where}"
            found[label] = found.get(label, 0)+round(area*1e6)   # mm²
    return found


STEP = .0015   # metres a smaller fitting stands proud of the face below it


def lift(streams, passes=8):
    """lift_once until no fitting z-fights. Returns {original position: move}."""
    where = {c: c for _, coords, _, _, _ in streams for c in coords}
    for _ in range(passes):
        moves = lift_once(streams)
        if not moves:
            break
        shift = lambda c: tuple(a+b for a, b in zip(c, moves.get(c, (0, 0, 0))))
        streams = [(r, [shift(c) for c in coords], n, u, f) for r, coords, n, u, f in streams]
        where = {o: shift(c) for o, c in where.items()}
    return {o: tuple(a-b for a, b in zip(c, o)) for o, c in where.items() if c != o}


def lift_once(streams):
    """Vertex moves {position: (dx, dy, dz)} that clear every z-fight between
    fittings. In each shared plane the smaller fitting stands STEP proud of
    the larger one it overlaps; a fitting on top of several stands one STEP
    above the highest. Only the vertices in that plane move, so the fitting
    keeps its outline and its other faces just get 1.5 mm deeper."""
    groups, sizes, pairs = overlaps(streams)
    planes = defaultdict(dict)   # plane -> island -> larger islands below it
    exact = {}                   # plane -> (normal, offset) of its first pair
    for (gi, gj), (area, _, _, n, d) in pairs.items():
        if gi == gj or area <= AREA:
            continue
        if abs(sizes[gi]-sizes[gj]) < 1e-3*max(sizes[gi], sizes[gj]):
            continue   # mirror twins: lifting one breaks the symmetry; fix by hand
        small, large = sorted((gi, gj), key=lambda g: (sizes[g], g))
        plane = (round(n[0]*50), round(n[1]*50), round(n[2]*50), round(d/.001))
        exact.setdefault(plane, (n, d))
        planes[plane].setdefault(small, set()).add(large)
        planes[plane].setdefault(large, set())
    moves = {}
    for plane, below in planes.items():
        level = {}
        for g in sorted(below, key=lambda g: (-sizes[g], -g)):
            level[g] = 1+max((level[h] for h in below[g]), default=-1)
        n, d = exact[plane]
        for g, steps in level.items():
            for p in groups[g] if steps else ():
                if abs(dot(n, p)-d) < .004:
                    old = moves.get(p, (0., 0., 0.))
                    moves[p] = tuple(old[i]+n[i]*STEP*steps for i in range(3))
    return moves


def mirror(streams, mount):
    groups = []
    for g in islands(streams):
        pts = [(-x-mount[0], y+mount[1], -z-mount[2]) for x, y, z in g]
        lo = [min(p[i] for p in pts) for i in range(3)]
        hi = [max(p[i] for p in pts) for i in range(3)]
        centre = [sum(p[i] for p in pts)/len(pts) for i in range(3)]
        groups.append((len(g), lo, hi, centre))
    found = {}
    for size, lo, hi, c in groups:
        label = f"mirror {size} pts fore {lo[0]:.3f}..{hi[0]:.3f} up {lo[1]:.3f}..{hi[1]:.3f}"
        if lo[2] < -MIRROR and hi[2] > MIRROR:
            error = max(abs(lo[2]+hi[2]), abs(c[2]))
            if error > MIRROR and size < 2000:
                found[label+" centre"] = round(error*1000, 1)
            continue
        if hi[2] <= MIRROR:
            continue   # report each pair once, from the +span side
        def miss(o):
            osize, olo, ohi, oc = o
            return max(abs(lo[0]-olo[0]), abs(hi[0]-ohi[0]), abs(lo[1]-olo[1]), abs(hi[1]-ohi[1]),
                       abs(lo[2]+ohi[2]), abs(hi[2]+olo[2]), abs(c[0]-oc[0]), abs(c[1]-oc[1]),
                       abs(c[2]+oc[2])) if osize == size else 9
        best = min((miss(o) for o in groups), default=9)
        if best > MIRROR:
            found[label+" side"] = round(best*1000, 1) if best < 9 else None
    return found


def check(path, slot):
    streams = list(batches(path))
    found = coplanar(streams, slot['mountGltf'])
    if slot['id'] in MIRRORED:
        found.update(mirror(streams, slot['mountGltf']))
    return found


def run():
    results = {}
    joined = json.loads(JOINED.joinpath('fit.json').read_text()) if JOINED.exists() else {}
    for manifest in sorted((ROOT/'kits').glob('*/manifest.json')):
        kit = json.loads(manifest.read_text())
        slots = {s['id']: s for s in kit['slots']}
        for part in kit['parts']:
            slot = slots[part['slot']]
            found = check(manifest.parent/part['asset'], slot)
            if found:
                results[part['id']] = found
            # V12 replaces some parts with a joined mesh (harrow.py): check it too.
            if part['id'] in joined:
                found = check(JOINED/(part['id']+'.glb'), slot)
                if found:
                    results['v12 '+part['id']] = found
    missing = set(joined) - {p['id'] for m in (ROOT/'kits').glob('*/manifest.json')
                             for p in json.loads(m.read_text())['parts']}
    assert not missing, f'joined parts with no kit part: {missing}'
    return results


def main(update=False):
    results = run()
    if update or not KNOWN.exists():
        KNOWN.write_text(json.dumps(results, indent=1, sort_keys=True)+'\n')
        print('known_defects.json written:', sum(map(len, results.values())), 'findings in', len(results), 'parts')
        return
    known = json.loads(KNOWN.read_text())
    new = {(p, k): v for p, f in results.items() for k, v in f.items() if k not in known.get(p, {})}
    gone = [(p, k) for p, f in known.items() for k in f if k not in results.get(p, {})]
    count = lambda kind: sum(k.startswith(kind) for f in results.values() for k in f)
    print(f'fleet checks: {count("coplanar")} coplanar overlaps, {count("mirror")} mirror errors '
          f'({len(gone)} fixed since the list, {len(new)} new)')
    for p, k in gone:
        print('  fixed:', p, k)
    for (p, k), v in new.items():
        print('  NEW:', p, k, v)
    assert not new, 'New surface defects. Fix them, or run fleet_checks.py --update for a deliberate change.'


if __name__ == '__main__':
    main('--update' in sys.argv)
