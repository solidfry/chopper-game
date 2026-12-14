"""M2 is the existing Gunship kit. These class-local interfaces are prototype IDs."""
from pathlib import Path
import json

# Body dimensions use the original Forge axes. Each pair of brands shares both joints.
FAMILIES={
 'scout':dict(code='M1',arc='wisp',yard='turnstile',planes=(.50,-1.78),
    sections=[(.73,-.7,.846),(.36,-.258,.407)],trim=(-2.31,.145),
    drive=(.76,.513,-1.25,.79),deck=(.94,1.48,3.31),legs=(1.61,-.92,-1.26,.81),
    names=[['Wisp','Panorama','Compact coax','Fan fin','Flick','Sprint','Pinjet','Low skids'],
           ['Turnstile','Brow','Tripod','Short duct','Stub','Scoop','Grille','Trail wheels']],
    stats=[[39,44,10,18],[31,34,24,22]],
    text=['A light teardrop pod with a wraparound canopy and quick handling.',
          'A compact armoured cab trades some agility for protection.']),
 'assault':dict(code='M3',arc='aegis',yard='lockgate',planes=(.69,-2.29),
    sections=[(1.08,-.899,1.076),(.706,-.53,.69)],trim=(-3.01,.293),
    drive=(1.294,.877,-1.795,1.16),deck=(1.229,1.94,4.63),floors=(-1.712,-1.796),
    names=[['Aegis','Rake','Duplex XL','Twin fins','Gull','Crest','Flux','Fair wheels'],
           ['Lockgate','Slab visor','Fortress','Deep duct','Bastion','Kiln','Baffle','Tailwheel']],
    stats=[[26,28,32,32],[13,12,46,36]],
    text=['A broad winged frame with precise handling for its class.',
          'A deep armoured hull with the highest base health of these eight chassis.']),
 'lifter':dict(code='M4',arc='halo',yard='nightfreight',planes=(1.57,-3.23),
    sections=[(1.115,-.896,1.217),(.706,-.15,.851)],trim=(-4.083,.324),
    drive=(1.191,1.131,-2.527,1.33),deck=(1.277,2.20,5.45),floors=(-1.986,-2.022),
    names=[['Halo','Flight deck','High coax','Wide fins','Delta','Stream','Halo jet','Load wheels'],
           ['Nightfreight','High cab','Mill XL','Cargo duct','Side pods','Freight','Stack','Twin bogies']],
    stats=[[24,21,21,43],[15,13,32,44]],
    text=['A wide cargo cabin with a long window strip and a raised flight deck.',
          'A high freight bridge leaves open space below the spine for cargo.'])
}
# ChassisDefinition data from Assets/Chopper/Data/Loadout. Never reuse prototype part IDs as Unity IDs.
UNITY={
 'wisp':(31,63,60),'turnstile':(11,80,66),'lance':(32,90,90),'thirdrail':(12,115,99),
 'aegis':(33,135,130),'lockgate':(13,172,143),'halo':(34,99,100),'nightfreight':(14,126,110)
}

GEAR={
    'aegis':dict(wheelCount=3,description='A compact nose fork and two faired main wheels tucked under the shoulders.'),
    'lockgate':dict(wheelCount=3,description='A wide forward track and a short rear fork under a swept tail fin.'),
    'halo':dict(wheelCount=3,description='A single nose wheel and large faired mains on outboard cargo supports.'),
    'nightfreight':dict(wheelCount=8,description='Four reinforced legs with twin tyres on each axle leave the cargo bay open.')
}

def catalog(class_id):
    data=json.loads((Path(__file__).parent/'../v5/catalog.json').read_text())
    cfg=FAMILIES.get(class_id)
    if cfg:
        a,b=cfg['planes']
        x,y,z,k=cfg['drive']
        data.update(classId=class_id,interface=cfg['code'],presets=[])
        for i,s in enumerate(data['slots']):
            slot=s['id']
            s['mount']={'cab':[-a,0,0],'tail':[-b,0,0],'rotor':[0,0,cfg['deck'][0]],
                'vent':[-z,0,y],'gear':[0,0,-.4]}.get(slot,[0,0,0])
            s['parts']=s['parts'][:2]
            for j,p in enumerate(s['parts']):
                chassis=cfg['arc' if j==0 else 'yard']
                p.update(id=chassis if not i else chassis+slot,name=cfg['names'][j][i])
                if not i:
                    p.pop('ability',None)
                    p.update(stats=cfg['stats'][j],description=cfg['text'][j])
                else:
                    p['description']=f"{p['brand']} {class_id} {s['name'].lower()}. Fits either {class_id} chassis."
                    if slot=='gear':
                        p['parents']=['cab','tail'] if chassis=='lockgate' else ['cab','core']
                        if chassis in GEAR:
                            p.update(GEAR[chassis])
                        p['type']='skids' if not j and class_id=='scout' else 'wheels'
        for j in range(2):
            data['presets'].append(dict(name=cfg['names'][j][0],group='Factory',
                build={s['id']:s['parts'][j]['id'] for s in data['slots']}))
    if class_id=='gunship':
        for core in data['slots'][0]['parts']:
            core['description']={'lance':'A light, streamlined hull built for speed and precise turns.',
                'thirdrail':'A rugged all-rounder with extra capacity for heavy equipment.'}[core['id']]
    for p in data['slots'][0]['parts']:
        uid,hp,budget=UNITY[p['id']]
        p.update(unityChassisId=uid,baseHealth=hp,weightBudget=budget,ability=f'{hp} HP / {budget} weight budget')
    return data



def stage_gunship():
    # Preserve M2 assets and their IDs, including the player-facing V5 presets.
    import shutil
    root=Path(__file__).parent
    out=root/'kits'/'gunship'
    out.mkdir(exist_ok=True,parents=True)
    data=catalog('gunship')
    old=json.loads((root/'../v5/manifest.json').read_text())
    for slot,source in zip(old['slots'],data['slots']):
        assert slot['id']==source['id']
        slot.update(source)
    for part in old['parts']+old['trims']:
        dest=out/part['asset']
        dest.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(root/'../v5'/part['asset'],dest)
    (out/'catalog.json').write_text(json.dumps(data,indent=2))
    (out/'manifest.json').write_text(json.dumps(old,indent=2))

if __name__=='__main__':
    stage_gunship()
