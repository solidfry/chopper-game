"""Cockpit geometry variants and stable bake paths for the hangar and archive."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
CLASSES=('scout','gunship','assault','lifter')


def cockpits():
    """Yield (class, part, variant, output directory, proof prefix)."""
    for cls in CLASSES:
        kit=json.loads((ROOT.parent/'v11/kits'/cls/'manifest.json').read_text())
        for part in kit['parts']:
            if part['slot']!='cab':
                continue
            key=part['id']
            # Keep the original four enclosed Corvid paths stable.
            if key==('liftercab' if cls=='lifter' else cls+'closed'):
                name='' if cls=='gunship' else cls
                yield cls,key,key,ROOT/'pilot'/name,'pilot-'+(name+'-' if name else '')
            else:
                variants=(key,key+'-joined') if key=='harrowcab' else (key,)
                for variant in variants:
                    yield cls,key,variant,ROOT/'pilot'/variant,'pilot-'+variant+'-'


def source(cls,key,variant):
    if variant=='harrowcab-joined':
        return ROOT/'joined'/'harrowcab.glb'
    return ROOT.parent/'v11/kits'/cls/'parts'/(key+'.glb')
