"""Four independent class interfaces. V7 is a read-only source of released parts."""
from pathlib import Path
import json

BASE=Path(__file__).resolve().parent.parent/'v7'/'kits'
# Common mounting sections, nacelle outlet (x,y,z,scale), deck and landing datum.
CLASSES={
 'scout':((.50,-1.78),[(.73,-.7,.846),(.36,-.258,.407)],(-2.31,.145),(.76,.513,-1.25,.79),(.94,1.48,3.31),(1.58,-.97,-1.27,.81)),
 'gunship':((.54,-2.64),[],(-3.47,.185),(.67,.602,-2.21,1),(1.045,1.62,4.18),(1.81,-1.53,-1.55,.96)),
 'assault':((.69,-2.29),[(1.08,-.899,1.076),(.706,-.53,.69)],(-3.01,.293),(1.294,.877,-1.795,1.16),(1.229,1.94,4.63),(2.09,-.96,-1.78,1.19)),
 'lifter':((1.57,-3.23),[(1.115,-.896,1.217),(.706,-.15,.851)],(-4.083,.324),(1.191,1.131,-2.527,1.33),(1.277,2.20,5.45),(2.87,-2.52,-2.04,1.29))
}
FAMILIES={key:dict(zip(('planes','sections','trim','drive','deck','legs'),values),id=key,index=i)
          for i,(key,values) in enumerate(CLASSES.items())}

# Unity ChassisDefinition snapshot. Stats in the bars are preview values only.
MAKERS={
 'Corvid':[
   (1,70,60,[35,39,18,20],'Scout','Bubble','Two blade','Spar','Tabs','Ram','Pipe','Rail skids'),
   (2,100,90,[27,27,30,32],'Gunship','Split deck','Cross','Rudder','Plank','Bypass','Bell','Step skids'),
   (3,150,130,[20,21,39,34],'Assault','Bulkhead','Anvil','High fin','Spar caps','Intake XL','Twin bell','Field struts'),
   (4,110,100,[19,17,27,43],'Lifter','Crew bay','Tandem lift','Box boom','Outrigger','Haul','Stack pair','Wide track')],
 'Vanta':[
   (21,66,57,[38,43,14,18],'Needle','Slit','Whisper','Quill','Shard','Veil','Slot','Narrow fork'),
   (22,95,86,[33,38,21,26],'Harrow','Nightglass','Twin disc','Spine','Cranked','Shroud','Slit','Inset fork'),
   (23,142,124,[25,27,36,32],'Citadel','Facet','Twin XL','Crest','Scythe','Shadow','Gills','Low track'),
   (24,104,95,[23,20,24,42],'Cargo','Bridge','Quad disc','V-tail','Chine','Tunnel','Split slot','Bay wheels')]
}
STATS={'Corvid':[(4,4,8,2),(5,5,3,13),(6,6,5,5),(5,4,6,7),(9,3,5,8),(5,5,3,3),(3,3,6,4)],
       'Vanta':[(6,7,4,2),(7,8,2,11),(7,8,4,4),(7,6,4,5),(12,4,3,5),(7,6,2,3),(4,5,3,4)]}
DESCRIPTIONS={
 'Corvid':['Standard-issue light frame with a short cabin and exposed running gear.',
           'A workhorse fuselage with a stepped nose and a reinforced belly.',
           'Heavy cheek plates and a deep keel distinguish the standard Assault.',
           'A broad freight body with a square cabin and ribbed cargo panels.'],
 'Vanta':['A low Blackline hull with a fine, tapered nose and a single rotor.',
          'A narrow Blackline canopy and swept shoulders meet a twin rotor deck.',
          'A wide chined hull with twin outboard rotors in its factory build.',
          'A sealed freight cabin designed around a four-rotor factory deck.']
}

def catalog(key):
    m=json.loads((BASE/key/'manifest.json').read_text())
    old=m.pop('parts'),m.pop('trims')
    del m['validation'],m['factoryColors']
    i=FAMILIES[key]['index']
    for s in m['slots']:
        for p in s['parts']:
            p['description']=p['description'].replace('Fits either ','Fits any ')
    for brand,rows in MAKERS.items():
        uid,hp,weight,stats,*names=rows[i]
        preset=dict(name=names[0],group='Factory',build={})
        for s,name,values in zip(m['slots'],names,[stats]+STATS[brand]):
            slot=s['id']
            pid=names[0].lower()+('' if slot=='core' else slot)
            p=dict(id=pid,name=name,brand=brand,stats=values,
                   description=f"{brand} {s['name'].lower()} for all four {key} frames.")
            if slot=='core':
                p.update(unityChassisId=uid,baseHealth=hp,weightBudget=weight,
                         ability=f'{hp} HP / {weight} weight budget',description=DESCRIPTIONS[brand][i])
            if slot=='gear':
                p['parents']=['cab','core']
                if brand=='Corvid' and i<2: p['type']='skids'
                else: p.update(type='wheels',wheelCount=3 if brand=='Vanta' and i<3 else 4)
            s['parts'].append(p)
            preset['build'][slot]=pid
        m['presets'].append(preset)
    return m,old
