"""Reform the V8 Scout sections in place on a private copy of the exported kit."""
import sys, struct, json
import numpy as np
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
assert sys.argv[-1]=='scout'
from export_kit import ROOT, import_kit, audit
SOURCE=ROOT.parents[2]/'v8/kits/scout'

def scale(z,brand):
    # All cabs meet the same wider ring. Keep the nose tips and the outlet beds.
    peak={'Arcus':.286,'Switchyard':.183,'Corvid':.225,'Vanta':.227}[brand]
    def ease(t):
        t=t.clip(0,1)
        return t*t*(3-2*t)
    return 1+.154*ease((1.26-z)/.76)*ease((z+1.16)/.81)+(peak-.154)*ease((.5-z)/.52)*ease((z+1.16)/.81)

def adapt(path,record):
    if record['slot'] not in ('core','cab'):return
    raw=bytearray(path.read_bytes())
    size=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+size])
    doc['asset']['generator']='ModularHangar v8.2'
    def attribute(index):
        a=doc['accessors'][index]
        v=doc['bufferViews'][a['bufferView']]
        assert a['componentType']==5126 and a['type']=='VEC3' and 'byteStride' not in v
        return a,np.ndarray((a['count'],3),'<f4',raw,28+size+v.get('byteOffset',0)+a.get('byteOffset',0))
    for primitive in doc['meshes'][0]['primitives']:
        attrs=primitive['attributes']
        pa,p=attribute(attrs['POSITION'])
        na,n=attribute(attrs['NORMAL'])
        z=-p[:,0].astype(float)+(.5 if record['slot']=='cab' else 0)
        k=scale(z,record['brand'])
        slope=(scale(z+.0001,record['brand'])-scale(z-.0001,record['brand']))/.0002
        # Inverse transpose of the lateral deformation in glTF coordinates.
        n[:,2]/=k
        n[:,0]+=n[:,2]*p[:,2]*slope
        n/=np.linalg.norm(n,axis=1)[:,None]
        p[:,2]*=k
        for a,values in ((pa,p),(na,n)):
            a.update(min=values.min(0).tolist(),max=values.max(0).tolist())
    header=json.dumps(doc,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(raw)+len(header)-size,len(header),b'JSON')+header+raw[20+size:])

cat=json.loads((SOURCE/'catalog.json').read_text())
manifest=json.loads((SOURCE/'manifest.json').read_text())
built,trims=import_kit(SOURCE,cat,(manifest['parts'],manifest['trims']),adapt)
manifest['validation'].update(audit(cat,built,trims))
for core,_,points,_ in built.values():
    if core['slot']!='core':continue
    beam=max(abs(v.y) for v in points if -.85<v.x<.85)
    for cab,_,verts,_ in built.values():
        if cab['slot']!='cab':continue
        assert beam>=1.05*max(abs(v.y) for v in verts), (core['id'],cab['id'],beam)
        for vs in (points,verts):
            assert .835<max(abs(v.y) for v in vs if abs(v.x+.5)<.0001)<.847
    print(core['id'],round(beam*2,3))
(ROOT/'catalog.json').write_text(json.dumps(cat,indent=2))
(ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2))
