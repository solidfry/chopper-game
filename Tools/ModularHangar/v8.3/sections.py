"""Compare actual triangle sections across the joins. Run after generation."""
import struct,json,sys
from pathlib import Path

def section(path,station):
    raw=path.read_bytes()
    size=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+size])
    def stream(i,fmt):
        a=doc["accessors"][i]
        pos=doc['bufferViews'][a['bufferView']]['byteOffset']+28+size
        return list(struct.iter_unpack(fmt,raw[pos:pos+struct.calcsize(fmt)*a['count']]))
    cuts=[[] for z in station]
    for pr in doc['meshes'][0]['primitives']:
        pts=stream(pr['attributes']['POSITION'],'<fff')
        ids=[k for k, in stream(pr['indices'],'<I')]
        for i in range(0,len(ids),3):
            t=ids[i:i+3]
            for a,b in zip(t,t[1:]+t[:1]):
                z,y,x=pts[a]
                u,v,w=pts[b]
                if u<=z:continue
                for j,d in enumerate(station):
                    if z<=d<u:
                        f=(d-z)/(u-z)
                        cuts[j].append((abs(x+f*(w-x)),y+f*(v-y)))
    return [(max(x for x,y in c),min(y for x,y in c),max(y for x,y in c)) for c in cuts]

def measure(base,cls):
    root=Path(base)/'kits'/cls
    kit=json.loads((root/'manifest.json').read_text())
    plane=-next(s for s in kit['slots'] if s['id']=='cab')['mount'][0]
    radius=.68 if cls=='lifter' else .39
    samples=[.001+radius*i/20 for i in range(21)]
    cabs,cores={},{}
    for p in kit['parts']:
        if p['slot']=='cab':
            cabs[p['id']]=section(root/p['asset'],[-s for s in reversed(samples)])
        if p['slot']=='core':
            cores[p['id']]=section(root/p['asset'],[s-plane for s in samples])
    def hollow(values):
        # Largest local dip below BOTH adjacent peaks, anywhere in the join.
        return max(min(max(values[:i+1]),max(values[i:]))-x for i,x in enumerate(values))
    metrics=[]
    for cab,left in cabs.items():
        for core,right in cores.items():
            width,bottom,roof=zip(*(left+right))
            metrics.append((hollow(width),hollow([-y for y in bottom]),hollow(roof)))
    worst=list(map(max,zip(*metrics)))
    print(base,cls,len(metrics),'pairs. Max dip (mm) per side, keel, roof:',[round(v*1000) for v in worst])
    return worst

if __name__=='__main__':
    for cls in ('lifter','scout'):
        for root in sys.argv[1:] or ['.']:
            worst=measure(root,cls)
            if Path(root).resolve()==Path(__file__).resolve().parent:
                limits=(.04,.01,.01) if cls=='lifter' else (.025,.01,.022)
                assert all(a<=b for a,b in zip(worst,limits)),(cls,worst,limits)
