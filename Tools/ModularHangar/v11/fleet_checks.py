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
            return 0.
    return abs(sum(poly[i][0]*poly[i-1][1]-poly[i-1][0]*poly[i][1] for i in range(len(poly))))/2


def coplanar(streams, mount):
    owner = {p: i for i, g in enumerate(islands(streams)) for p in g}
    tris = []
    for role, v, _, _, faces in streams:
        for f in faces:
            a, b, c = (v[i] for i in f)
            n = cross(sub(b, a), sub(c, a))
            length = dot(n, n)**.5
            if length < 1e-12:
                continue
            n = tuple(x/length for x in n)
            tris.append((role, (a, b, c), n, dot(n, a), owner[a]))
    bins = defaultdict(list)
    key = lambda n, d: (round(n[0]*25), round(n[1]*25), round(n[2]*25), round(d/.002))
    for i, t in enumerate(tris):
        bins[key(t[2], t[3])].append(i)
    found = {}
    pairs = {}
    for i, (role, pts, n, d, gi) in enumerate(tris):
        k = key(n, d)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for dd in (-1, 0, 1):
                        for j in bins.get((k[0]+dx, k[1]+dy, k[2]+dz, k[3]+dd), ()):
                            if j <= i:
                                continue
                            other, qts, m, e, gj = tris[j]
                            if dot(n, m) < PARALLEL or abs(d-e) > PLANE:
                                continue
                            if any(max(p[x] for p in pts) < min(p[x] for p in qts) or
                                   max(p[x] for p in qts) < min(p[x] for p in pts) for x in range(3)):
                                continue
                            drop = max(range(3), key=lambda x: abs(n[x]))
                            axes = [x for x in range(3) if x != drop]
                            area = clip_area([(p[axes[0]], p[axes[1]]) for p in pts],
                                             [(p[axes[0]], p[axes[1]]) for p in qts])
                            if area > 0:
                                # One finding per pair of fittings (welded islands).
                                entry = pairs.setdefault((min(gi, gj), max(gi, gj)), [0., set(), [0., 0., 0.]])
                                entry[0] += area
                                entry[1].update((role, other))
                                for x in range(3):
                                    entry[2][x] += area*sum(p[x] for p in pts+qts)/6
    for area, roles, weighted in pairs.values():
        if area > AREA:
            # Report in assembled metres, +forward, as REMOVE does. Fold the
            # span so a mirrored pair of faults gives one label.
            c = [w/area for w in weighted]
            where = (round(-c[0]-mount[0], 2), round(c[1]+mount[1], 2), round(abs(c[2]+mount[2]), 2))
            label = f"coplanar {'/'.join(sorted(roles))} at {where}"
            found[label] = found.get(label, 0)+round(area*1e6)   # mm²
    return found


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
