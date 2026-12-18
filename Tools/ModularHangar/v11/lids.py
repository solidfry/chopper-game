"""Separate inspection covers, surrounds and straps on the existing top planes."""
from mathutils import Vector

# Fore/aft and lateral centres in assembled metres. Outermost part first.
# The legacy lay() helper sank thicker inserts deeper, leaving faces coplanar.
PANELS = {
    'wispboost': [(-.39,.738,(-.463,))],
    'ribbon': [(-.121,.859,(-.106,))],
    'aegisboost': [(-.137,1.275,(-.266,-.009))],
    'haloboost': [(.504,1.331,(.389,.637))],
    'lifterboost': [(.298,1.405,(.078,.483))]
}


def planes(key,groups,mount):
    boxes = []
    for g in groups:
        if len(g)!=8:
            continue
        center = sum(map(Vector,sorted(g)),Vector())/8
        boxes.append((-center.x-mount[0],-center.z-mount[2],g))
    for station,span,belts in PANELS[key]:
        def match(f):
            return [g for x,z,g in boxes if abs(x-f)<.006 and abs(z-span)<.016]
        lids = sorted(match(station),key=lambda g:max(x for x,y,z in g)-min(x for x,y,z in g),reverse=True)
        layers = 1 if key=='lifterboost' else 2
        assert len(lids)>=layers,(key,station,len(lids))
        frame = lids[0]
        # The short vertical edges identify the local top even on a banked lid.
        p = Vector(max(frame,key=lambda p:(p[1],p)))
        up = max(((p-Vector(q)).normalized() for q in sorted(frame)),key=lambda n:n.y)
        assert up.y>.87
        def top(group):
            return sorted(group,key=lambda q:(up.dot(Vector(q)),q))[-4:]
        level = sum(up.dot(Vector(v)) for v in top(frame))/4
        assert max(abs(up.dot(Vector(v))-level) for v in top(frame))<.0001,(key,station)
        if layers==2:
            yield top(lids[1]),up,level,.006
        for f in belts:
            hits = [g for g in match(f) if g not in lids[:layers]]
            assert len(hits)==1,(key,f,len(hits))
            yield top(hits[0]),up,level,.013


def separate(key,streams,groups,mount,check=False):
    updates = {}
    for vertices,normal,base,rise in planes(key,groups,mount):
        for v in vertices:
            pos = Vector(v)
            delta = base+rise-normal.dot(pos)
            if check:
                assert abs(delta)<.00005,(key,delta)
            else:
                assert abs(delta)<.035,(key,delta)
                updates[v] = tuple(pos+normal*delta)
    if not check:
        return [(role,[updates.get(v,v) for v in points],normals,uv,faces)
                for role,points,normals,uv,faces in streams]


if __name__=='__main__':
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).parent))
    from refit import OLD,batches,islands,json
    for folder in sorted((OLD/'kits').iterdir()):
        if not (folder/'manifest.json').exists():
            continue
        data=json.loads((folder/'manifest.json').read_text())
        for part in data['parts']:
            key=part['id']
            if key in PANELS:
                streams=list(batches(folder/part['asset']))
                m=next(s['mountGltf'] for s in data['slots'] if s['id']==part['slot'])
                fixed=separate(key,streams,islands(streams),m)
                separate(key,fixed,islands(fixed),m,check=True)
                print(key,'checked')
