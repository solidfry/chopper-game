"""Compare actual triangle sections across the joins. Run after generation."""
import struct,json,sys
from pathlib import Path

def section(path,station,angles=()):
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
    if angles:
        import math
        return [[max(x*math.cos(a)+y*math.sin(a) for x,y in c)
                 for a in map(math.radians,angles)] for c in cuts]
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

def citadel(base):
    root=Path(base)/'kits/assault/parts'
    angles=(0,35,45,55,90,-90)
    cuts=[.001+i*.01 for i in range(72)]
    before=section(root/'citadelcab.glb',[-x for x in cuts[::-1]],angles)
    after=section(root/'citadel.glb',[x-.69 for x in cuts],angles)
    def hollow(data):
        return max(min(max(data[:i+1]),max(data[i:]))-v for i,v in enumerate(data))
    dips=[hollow(values) for values in zip(*(before+after))]
    print(base,'Citadel dip (mm) at',angles,[round(v*1000,1) for v in dips])
    return dips

def aft(base,cls):
    root=Path(base)/'kits'/cls
    kit=json.loads((root/'manifest.json').read_text())
    plane=next(s for s in kit['slots'] if s['id']=='tail')['mount'][0]
    # Sample the root before the stabilisers. The overall section includes
    # shallow panel lips, collars and the separate Third Rail belly pan.
    near=[.003+i*.02 for i in range(36)]
    cores,tails={},{}
    for part in kit['parts']:
        if part['slot']=='core':
            cores[part['id']]=section(root/part['asset'],[plane-u for u in reversed(near)])
        if part['slot']=='tail':
            tails[part['id']]=section(root/part['asset'],near)
    def reversal(seq):
        return max(x-min(seq[:i+1]) for i,x in enumerate(seq))
    errors=[]
    for cid,c in cores.items():
        for tid,t in tails.items():
            width,low,high=zip(*(c+t))
            errors.append((reversal(width),reversal([-v for v in low]),reversal(high)))
    worst=list(map(max,zip(*errors)))
    print(base,cls,len(errors),'tail joins. Max reverse taper (mm) side, keel, roof:',[round(v*1000) for v in worst])
    return worst

def gunship_socket(base):
    # A rail projecting below just one half can disappear from the local
    # dip test. Check both sides of the actual socket at 15-degree intervals.
    root=Path(base)/'kits/gunship'
    kit=json.loads((root/'manifest.json').read_text())
    plane=next(s for s in kit['slots'] if s['id']=='cab')['mount'][0]
    profiles=[]
    for part in kit['parts']:
        if part['slot'] not in ('cab','core'):continue
        cut=plane+.0001 if part['slot']=='core' else -.0001
        profiles.append(section(root/part['asset'],[cut],range(-90,91,15))[0])
    assert len(profiles)==8
    spread=max(max(column)-min(column) for column in zip(*profiles))
    print(base,'Gunship socket maximum spread (mm):',round(spread*1000,2))
    return spread

def profiles(base):
    # Stations follow hull coordinates. Each cab is local to its own socket.
    # Check exported geometry up to the duct. On Lockgate include the
    # underside of the entire housing up to the bevel on its rear corner.
    for cls,key,end in [('scout','turnstiletail',2.2),('gunship','duct',2.77),
                        ('assault','lockgatetail',4.38),('lifter','nightfreighttail',2.38)]:
        points=[.04+(end-.04)*i/96 for i in range(97)]
        profile=section(base/cls/'parts'/(key+'.glb'),points)
        keel=[lo for w,lo,hi in profile]
        drop=max(max(keel[:i+1])-k for i,k in enumerate(keel))
        print(key,'largest downward step (mm)',round(drop*1000,2))
        assert drop<.001,(key,drop)
    roof=section(base/'lifter/parts/cargotail.glb',[.02+.05*i for i in range(31)])
    drop=roof[0][2]-min(h for _,_,h in roof)
    print('Cargo upper line drop before fins (mm):',round(drop*1000,2))
    assert drop<.005,drop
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
        spread=gunship_socket(root)
        if Path(root).resolve()==Path(__file__).resolve().parent:
            assert spread<.002,spread
    for cls in ('scout','gunship','assault'):
        for root in sys.argv[1:] or ['.']:
            drift=aft(root,cls)
            if Path(root).resolve()==Path(__file__).resolve().parent:
                limits={'scout':(.027,.003,.024),'gunship':(.038,.003,.042),'assault':(.031,.003,.004)}
                assert all(a<=b for a,b in zip(drift,limits[cls])),(cls,drift)
    for root in sys.argv[1:] or ['.']:
        dips=citadel(root)
        if Path(root).resolve()==Path(__file__).resolve().parent:
            # Diagonal readings include the raised canopy rim on the cab.
            assert all(a<=b for a,b in zip(dips,(.013,.046,.036,.026,.003,.003))),dips
    for cls in ('lifter','scout','assault','gunship'):
        for root in sys.argv[1:] or ['.']:
            worst=measure(root,cls)
            if Path(root).resolve()==Path(__file__).resolve().parent:
                limits={'gunship':(.016,.018,.015),'lifter':(.04,.01,.01),'scout':(.025,.01,.022),'assault':(.042,.005,.005)}[cls]
                assert all(a<=b for a,b in zip(worst,limits)),(cls,worst,limits)
