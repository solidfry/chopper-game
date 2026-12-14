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

def profiles(base):
    # Stations follow hull coordinates. Each cab is local to its own socket.
    deck=[]
    for key,offset,front,rear in [('cargocab',1.57,3.365,1.571),('cargo',0,1.569,-2.52)]:
        cuts=[offset-front+(front-rear)*i/48 for i in range(49)]
        deck.extend(lo for _,lo,_ in section(base/'lifter'/'parts'/(key+'.glb'),cuts))
    error=max(abs(y+1.17) for y in deck)
    print('Cargo deck max error (mm):',round(error*1000,3))
    assert error<.002, error
    # Stop before the fin or pusher. Check the underside along the main spar.
    for cls,key,n,min_depth in [('scout','turnstiletail',14,.39),
                                ('lifter','nightfreighttail',17,.99),
                                ('lifter','halotail',21,.98)]:
        cuts=[.02+i*.1 for i in range(n)]
        data=section(base/cls/'parts'/(key+'.glb'),cuts)
        depth=min(hi-lo for _,lo,hi in data)
        print(key,'minimum section depth (m):',round(depth,3))
        assert depth>=min_depth,(key,depth)
        assert all(a[1]<b[1] for a,b in zip(data,data[1:])),(key,'lower edge dips')

if __name__=='__main__':
    for root in sys.argv[1:] or ['.']:
        if Path(root).resolve()==Path(__file__).resolve().parent:
            profiles(Path(root)/'kits')
    for cls in ('lifter','scout'):
        for root in sys.argv[1:] or ['.']:
            worst=measure(root,cls)
            if Path(root).resolve()==Path(__file__).resolve().parent:
                limits=(.04,.01,.01) if cls=='lifter' else (.025,.01,.022)
                assert all(a<=b for a,b in zip(worst,limits)),(cls,worst,limits)
