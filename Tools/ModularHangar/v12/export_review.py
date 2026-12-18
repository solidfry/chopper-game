"""Extend the verified V11 interchange with a reproducible V12 material overlay."""
import base64,hashlib,struct
from cockpits import cockpits,source
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'v11'))
from pack import package
from refit import batches
from baseline import irregular_edges

def overlay(add,bindings):
    add('V12.md',ROOT/'V12.md')
    decks=json.loads(add('interiors.json',ROOT/'interiors.json'))
    assert decks['parts'].keys()=={k for kit in bindings.values() for k,b in kit.items() if 'rim' in b}
    for deck in decks['parts'].values():
        assert deck['points'] and deck['faces']
        assert all(len(p)==3 and all(-6<v<6 for v in p) for p in deck['points'])
        for shade,a,b,c in deck['faces']:
            assert 0<=shade<len(decks['palette']) and len({a,b,c})==3
            assert 0<=min(a,b,c)<=max(a,b,c)<len(deck['points'])
    variants={}
    for cls,part,variant,dest,prefix in cockpits():
        folder=dest.relative_to(ROOT).as_posix()+'/'
        pilot=json.loads(add(folder+'index.json',dest/'index.json'))
        assert pilot['part']==variant and pilot['resolution']==2048
        recipe=bindings[cls][part]
        src=source(cls,part,variant)
        assert pilot['source']==hashlib.sha256(src.read_bytes()).hexdigest()
        assert 'stencil' in recipe and pilot['stencilTexels']>0
        assert (pilot['glassTexels']>0)==('rim' in recipe)
        assert pilot['corners']==sum(3*len(f) for *_,f in batches(src))
        variants[variant]=dict(part=part,classId=cls,folder=folder,source=pilot['source'])
        assert set(pilot['sha256'])=={'BakeUV.bin','Normal.png','SkinMask.png','SkinWear.png'}
        for filename,digest in pilot['sha256'].items():
            data=add(folder+filename,dest/filename,digest)
            if filename.endswith('.bin'):
                assert len(data)==8*pilot['corners']
                for a,b,c,d,e,f in struct.iter_unpack('<6f',data):
                    assert all(-1e-5<=n<=1.00001 for n in (a,b,c,d,e,f))
                    assert (c-a)*(f-b)!=(e-a)*(d-b),variant
            else:
                assert data[16:24]==(2048).to_bytes(4,'big')*2 and data[24:26]==bytes([8,6])
        assert pilot['exposed'][0]==0<pilot['exposed'][1]<pilot['exposed'][2]<pilot['paintSamples']
    assert len(variants)==21 and len({v['source'] for v in variants.values()})==21
    catalog=ROOT/'pilot/catalog.json'
    catalog.write_text(json.dumps(variants,indent=2)+'\n')
    add('pilot/catalog.json',catalog)
    print(len(variants),'cockpit bakes including both Harrow fits')
    add('reference/cycles_gpu.py',ROOT.parent/'cycles_gpu.py')
    maps=json.loads(add('surfaces.json',ROOT/'surfaces.json'))
    for brand in ('Corvid','Switchyard','Arcus','Vanta'):
        coats=maps[brand]['coats']
        assert set(coats)=={'shell','dark','trim','metal'}
        for metal,rough,gain in coats.values():
            assert 0<=metal<=1 and 0<rough<=1 and 0<gain<=1
        assert coats['metal'][0]>coats['shell'][0] and coats['metal'][1]<coats['shell'][1]
    plates=json.loads(add('plates.json',ROOT/'plates.json'))
    pair=json.loads(add('joined/fit.json',ROOT/'joined/fit.json'))
    wire=json.loads(add('joined/wire/index.json',ROOT/'joined/wire/index.json'))
    assert set(pair)=={'harrow','harrowcab'}
    collar=[]
    for key,variant in pair.items():
        assert bindings['gunship'][key]['sha256']==variant['source']
        path='joined/'+key+'.glb'
        assert irregular_edges(add(path,ROOT/path,variant['sha256']))==(0,0)
        path_wire='joined/wire/'+key+'.bin'
        assert len(add(path_wire,ROOT/path_wire))==wire['files'][key]['segments']*24
        mount=0 if key=='harrowcab' else .54
        collar.append({(h,z) for r,v,n,uv,f in batches(ROOT/path) if r=='trim'
                       for x,h,z in v if abs(x+mount)<1e-5})
        old=ROOT.parent/'v11/kits/gunship/parts'/(key+'.glb')
        for a,b in zip(batches(old),batches(ROOT/path),strict=True):
            if a[0]=='glass':
                assert a==b
    assert len(collar[0])==52 and collar[0]==collar[1]
    for k,spec in maps.items():
        name=k+'.png'
        add('textures/relief/'+name,ROOT/'textures'/name,spec['sha256'])
    for name in ('pilot.py','cockpits.py','bake.py','glass.js','interiors.py','relief.js','project.mjs','studio.py','build.mjs','harrow.py'):
        add('reference/v12/'+name,ROOT/name)
    total=covered=0
    seen=set()
    for cls,kit in bindings.items():
        src=ROOT.parent/'v11/kits'/cls
        data=json.loads((src/'manifest.json').read_text())
        for part in data['parts']:
            key=part['id']
            if part['brand']=='Switchyard' and part['slot'] in ('wings','boost'):
                assert key not in plates,key
            if key not in plates:
                continue
            assert key not in seen
            seen.add(key)
            checked=set()
            for binding,batch in zip(kit[key]['primitives'],batches(src/part['asset']),strict=True):
                role=binding['name']
                if role not in plates[key] or binding['atlas']:
                    continue
                name,strength,count,bits=plates[key][role]
                assert role==batch[0] and role in ('shell','dark') and role not in checked
                assert name in (part['brand'],key) and name in maps and 0<strength<=1
                assert count==len(batch[-1])
                mask=base64.b64decode(bits,validate=True)
                assert len(mask)==(count+7)//8 and int.from_bytes(mask,'little').bit_length()<=count
                active=sum(b.bit_count() for b in mask)
                assert active>0
                total+=1
                covered+=active
                checked.add(role)
            assert checked==plates[key].keys()
        for preset in data['presets']:
            if preset['group']=='Factory':
                assert all(preset['build'][slot] in seen for slot in ['core','cab','tail'])
    assert seen==plates.keys()
    print(len(seen),'parts',total,'material assignments',covered,'triangles with relief')

if __name__=='__main__':
    package(ROOT/'ModularHangar-v12.zip',overlay)
