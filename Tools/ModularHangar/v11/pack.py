"""Assemble and verify a self-contained interchange archive from the staged kits."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT/'ModularHangar-v11.zip'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def package(archive_path=ARCHIVE, extra=None):
    bindings = json.loads((ROOT/'bindings.json').read_text())
    profile = json.loads((ROOT/'profile.json').read_text())
    checks = {}
    pending = archive_path.with_suffix('.tmp')
    with ZipFile(pending, 'w', compression=ZIP_DEFLATED, compresslevel=5) as archive:
        def add(name, source=None, expected=None):
            assert name not in checks, name
            data = (source or ROOT/name).read_bytes()
            checks[name] = digest(data)
            if expected and checks[name]!=expected:
                raise ValueError('Changed since build '+name)
            archive.writestr(name,data)
            return data

        add('EXPORT.md')
        if extra:
            extra(add,bindings)
        add('bindings.json')
        add('profile.json')
        rims=json.loads(add('rims/index.json'))
        assert set(rims)=={key for kit in bindings.values() for key,s in kit.items() if 'rim' in s}
        masks=json.loads(add('stencils/masks.json'))
        for name,expected in masks.items():
            add('stencils/'+name,expected=expected)
        for name,expected in profile['sha256'].items():
            add('textures/'+name,expected=expected)
        add('textures/Corvid.png', ROOT.parent/'v10.4/kits/lifter/Corvid.png')
        for name in ['finish.js','settings.mjs','materialworks.js','panels.js']:
            add('reference/v11/src/'+name,ROOT/'src'/name)
        for name in ['pattern.js','surface.js']:
            add('reference/v10.4/src/'+name,ROOT.parent/'v10.4/src'/name)
        for cls,recipes in bindings.items():
            base = 'kits/'+cls+'/'
            kit = json.loads(add(base+'manifest.json'))
            catalog = json.loads(add(base+'catalog.json'))
            assert all(kit[k]==v for k,v in catalog.items())
            wires = json.loads(add(base+'wire/index.json'))['files']
            parts = kit['parts']+kit['trims']
            assert set(recipes)==set(wires)=={p['id'] for p in parts}
            for p in parts:
                key = p['id']
                spec=recipes[key]
                if 'rim' in spec:
                    assert spec['sha256']==rims[key]['source']
                    add('rims/'+spec['rim'],expected=rims[key]['sha256'])
                if 'stencil' in spec:
                    assert spec['stencil']['mask'] in masks and len(spec['stencil']['placement'])==5
                    if 'badge' in spec['stencil']:
                        assert 'core.png' in masks
                if 'screenPitch' in spec:
                    assert 'screen.png' in masks and min(spec['screenPitch'])>0
                add(base+p['asset'],expected=recipes[key]['sha256'])
                wire = wires[key]
                data = add(base+'wire/'+wire['file'])
                assert len(data)==24*wire['segments']
        archive.writestr('SHA256SUMS',''.join(checks[k]+'  '+k+'\n' for k in sorted(checks)))

    with ZipFile(pending) as archive:
        assert archive.testzip() is None
        assert set(archive.namelist())==set(checks)|{'SHA256SUMS'}
        for line in archive.read('SHA256SUMS').decode().splitlines():
            expected,name = line.split('  ',1)
            assert digest(archive.read(name))==expected,name
    pending.replace(archive_path)
    print(archive_path.name,len(checks),'verified files',archive_path.stat().st_size,'bytes')


if __name__=='__main__':
    package()
