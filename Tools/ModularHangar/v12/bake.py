"""Bake seamless metric panel normals plus a signed recess mask. Run in Blender."""
import hashlib,base64
import json
import sys
from pathlib import Path
import numpy as np
import bpy

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'v11'))
sys.dont_write_bytecode=True
from rims import png
from refit import batches,islands

# Factory finish on painted panels and their exposed metal edging.
# Each role specifies metallic fraction, perceptual roughness and wear gain.
# These leave skin colour, glass, protected atlas pixels and decals untouched.
coats={
    'Corvid':     {'shell':[.24,.55,.83], 'dark':[.29,.62,.76], 'trim':[.64,.46,.76], 'metal':[.79,.39,.72]},
    'Switchyard': {'shell':[.32,.61,.74], 'dark':[.38,.66,.70], 'trim':[.71,.42,.64], 'metal':[.84,.33,.58]},
    'Arcus':      {'shell':[.12,.34,.30], 'dark':[.19,.39,.34], 'trim':[.58,.32,.39], 'metal':[.76,.29,.45]},
    'Vanta':      {'shell':[.21,.46,.48], 'dark':[.17,.54,.48], 'trim':[.59,.39,.48], 'metal':[.75,.35,.50]}
}

# Width in metres of the chip-prone band along hard edges of painted panels.
# Kit02 uses 17 mm. Vanta composite does not flake like paint on metal, and a
# 17 mm band covered its narrow roof chamfers, which read as frayed seams.
chips={'Corvid':.017,'Switchyard':.017,'Arcus':.017,'Vanta':.006}

# Tile size in metres, frames, stringers, fixing pitch, relief and groove
# half-width in millimetres, edge polish, patina gain.
styles={
    'Corvid': (1.92,[.16,.77,1.36],[.12,.66,1.17,1.58],.106,2.45,7.1,.42,.89),
    'Switchyard': (1.92,[.58,1.39],[.25,1.14],.36,3.55,10.5,.60,.91),
    'Arcus': (2.4,[.33,1.74],[.22,1.36],0,1.65,6.4,.22,.54),
    'Vanta': (2.16,[.34,1.38],[.13,.82,1.53],0,2.3,7.8,.28,.76)
}

def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)

def tile(brand,length,frames,rails,pitch,depth,radius):
    n=1024
    step=length/n
    y,x=np.mgrid[:n,:n].astype('f')*step+step/2
    recess=np.zeros_like(x)
    raised=np.zeros_like(x)
    def repeat(t,width=length):
        return t-width*np.floor(t/width+.5)
    def channel(distance):
        nonlocal recess,raised
        d=np.abs(distance)
        r=radius*.001
        groove=1-smooth(.001,r,d)
        # Shoulder chamfer around a heavy casting. On composite panels
        # only the narrow seal and a shallow overlap are visible.
        if brand=='Switchyard':
            groove=.69*groove+.31*(1-smooth(r*.85,r*1.95,d))
        elif brand=='Vanta':
            groove=np.maximum(groove,.32*(1-smooth(.001,.005,abs(distance-.017))))
        recess=np.maximum(recess,groove)
        lip=.105 if brand=='Arcus' else .17
        raised=np.maximum(raised,lip*(1-smooth(.0006,.0037,abs(d-1.17*r))))
    def fixing(u,v,valid):
        nonlocal recess,raised
        # Signed heights describe the recessed seat, flush head and drive.
        # Leave a clear margin either side of intersecting seams.
        if brand=='Switchyard':
            # Quarter-turn captive lock, clipped rectangular rebate.
            d=np.hypot(np.maximum(abs(u)-.006,0),np.maximum(abs(v)-.013,0))
            seat=1-smooth(.001,.005,abs(d-.012))
            drive=1-smooth(.001,.004,np.hypot(np.maximum(abs(u)-.006,0),v))
            head=1-smooth(.004,.011,d)
        else:
            d=np.hypot(u,v)
            seat=1-smooth(.001,.0036,abs(d-.008))
            drive=1-smooth(.001,.004,d)
            head=1-smooth(.003,.008,d)
        recess=np.maximum(recess,np.where(valid,.87*seat+.60*drive,0))
        raised=np.maximum(raised,np.where(valid,.34*head,0))
    if brand=='Vanta':
        # Jog the longitudinal join at a shallow angle between frames.
        x=x+.29*np.clip(np.abs(repeat(y-.52))-.20,0,.48)
    for i,start in enumerate(frames):
        width=(frames[(i+1)%len(frames)]-start)%length
        side=repeat(x-start)
        channel(side)
        along=(x-start)%length
        for j,rail in enumerate(rails):
            if (i+j)%3==1:
                continue
            d=repeat(y-rail)
            channel(np.where(along<width,d,1.))
            if brand=='Corvid' and j%2==0:
                step_x=width/round(width/pitch)
                fixing(d-.024,repeat(along,step_x),(along>.052)&(along<width-.052))
        if pitch:
            step_y=length/round(length/pitch)
            # Evaluate clearance at the fastener centre so the entire
            # recess disappears if it would land on a seam.
            local=repeat(y-.045,step_y)
            clear=np.minimum.reduce([abs(repeat(y-local-rail)) for j,rail in enumerate(rails)
                                     if (i+j)%3!=1])
            fixing(side-(.054 if brand=='Switchyard' else .024),local,
                   clear>(.067 if brand=='Switchyard' else .045))
    return (raised-recess)*depth*.001,step

def hood(brand):
    # Swaged ribs carry load between the front and rear screw stations.
    # Fade the rib ends into the plate rather than outlining a false pane.
    ribs={
      'scoutclosed':[(1.32,.67,1.83,.628,2.32,.485)],
      'gunshipclosed':[(1.28,.853,1.72,.818,1.921,.725),(2.29,.602,2.61,.565,2.85,.464)],
      'assaultclosed':[(1.335,1.026,1.71,.991,1.90,.895),(2.28,.792,2.63,.74,2.89,.621)]}
    step=3/1536
    y,x=np.mgrid[:768,:1536].astype('f')*step+step/2
    x+=.75
    field=np.zeros_like(x)
    for a,b,c,d,e,f in ribs[brand]:
        dist=np.full_like(x,10)
        for x0,y0,x1,y1 in [(a,b,c,d),(c,d,e,f)]:
            u,v=x1-x0,y1-y0
            t=np.clip(((x-x0)*u+(y-y0)*v)/(u*u+v*v),0,1)
            dist=np.minimum(dist,np.hypot(x-x0-u*t,y-y0-v*t))
        field+=.00138*(1-smooth(.014,.036,dist))-.00124*(1-smooth(.001,.008,abs(dist-.036)))
        # Recessed end fixings, with a fine annular lip.
        for u,v in [(a,b),(e,f)]:
            r=np.hypot(x-u,y-v)
            field+=.0016*(1-smooth(.008,.014,r))-.00282*(1-smooth(.001,.005,abs(r-.015)))
    return field,step

def encode(h,step,alpha=None):
    # Physical surface gradient, +V is up. Periodic central differences prevent tile seams.
    nx,ny=[(np.roll(h,1,k)-np.roll(h,-1,k))/(2*step) for k in (1,0)]
    normal=np.stack([nx,ny,np.ones_like(nx)],axis=-1)
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    rgba=np.dstack((normal*.5+.5,.5+h/.008 if alpha is None else alpha))
    assert np.isfinite(rgba).all() and rgba.min()>=0 and rgba.max()<=1
    return png(np.rint(rgba[::-1]*255).astype('uint8'))

def coverage(batch,slot,hood):
    # Classify connected faces within a material, so painted inspection
    # covers and wing sockets inset into the main shell stay uninterrupted.
    _,points,_,_,faces=batch
    keep=set()
    for group in islands([batch]):
        dims=sorted(np.ptp(np.array(list(group)),axis=0))
        if hood:
            accept=min(p[1] for p in group)>.03 and dims[2]>1.2
        elif slot=='wings':
            accept=dims[1]>.26 and dims[2]>.57
        elif slot=='boost':
            accept=dims[1]>.24 and dims[2]>.55
        else:
            accept=dims[1]>.43 and dims[2]>1.15
        if accept:
            keep.update(group)
    mask=[points[t[0]] in keep for t in faces]
    if not any(mask):
        return None
    return [len(mask),base64.b64encode(np.packbits(mask,bitorder='little')).decode()]

def scratches(base):
    # Linear RGB extracted from Kit02_MaterialWorks. Retain dynamic edge placement.
    profile=json.loads((base/'profile.json').read_text())
    recipe=profile['materials']['body']
    assert all(r[k]==recipe[k] for r in profile['materials'].values() for k in ('bump','weights','cap'))
    path=base/'textures/wear.png'
    assert hashlib.sha256(path.read_bytes()).hexdigest()==profile['sha256']['wear.png']
    im=bpy.data.images.load(str(path))
    im.colorspace_settings.name='Non-Color'
    assert tuple(im.size)==(1024,1024)
    raw=np.empty((1024,1024,4),dtype='f')
    im.pixels.foreach_get(raw.ravel())
    wear=np.minimum(raw[:,:,:2]@recipe['weights'][:2],recipe['cap'])
    wear=wear.reshape(512,2,512,2).mean(axis=(1,3))
    assert .1<wear.mean()<.7 and wear.std()>.02
    return encode(-wear*recipe['bump'],1/512,wear)

def bake():
    out=ROOT/'textures'
    out.mkdir(exist_ok=True)
    data={}
    for key in [*styles,'scoutclosed','gunshipclosed','assaultclosed']:
        if key in styles:
            length,*args,polish,weather=styles[key]
            blob=encode(*tile(key,length,*args))
            spec=dict(span=[length,length],polish=polish,weather=weather,coats=coats[key],chip=chips[key])
        else:
            blob=encode(*hood(key))
            spec=dict(span=[3,1.5],origin=[.75,0],polish=.48,weather=1)
        (out/(key+'.png')).write_bytes(blob)
        data[key]=dict(spec,sha256=hashlib.sha256(blob).hexdigest())
        print(key,len(blob))
    wear=scratches(ROOT.parent/'v11')
    (out/'wearNormal.png').write_bytes(wear)
    data['wearNormal']=dict(sha256=hashlib.sha256(wear).hexdigest(),source='wear.png')
    (ROOT/'surfaces.json').write_text(json.dumps(data,indent=2)+'\n')
    base=ROOT.parent/'v11'
    plates={}
    for cls,bindings in json.loads((base/'bindings.json').read_text()).items():
        kit=json.loads((base/'kits'/cls/'manifest.json').read_text())
        for part in kit['parts']:
            k=part['id']
            strength={'core':1,'tail':.92,'cab':.87,'boost':.57,'wings':.56}.get(part['slot'])
            # Modelled port banks and access covers already carry their own
            # seals. Keep the cast finish but avoid crossing them with locks.
            if part['brand']=='Switchyard' and part['slot'] in ('boost','wings'):
                continue
            if not strength:
                continue
            source=base/'kits'/cls/part['asset']
            assert hashlib.sha256(source.read_bytes()).hexdigest()==bindings[k]['sha256']
            for mat,batch in zip(bindings[k]['primitives'],batches(source),strict=True):
                role=mat['name']
                if mat['atlas'] or role not in ('shell','dark'):
                    continue
                if role=='dark' and k not in data and part['slot'] not in ('tail','cab','core'):
                    continue
                hood_map=role=='dark' and k in data
                name=k if hood_map else part['brand']
                weight=1 if hood_map else strength*(.47 if role=='dark' else 1)
                mask=coverage(batch,part['slot'],hood_map)
                if mask:
                    assert role not in plates.get(k,{})
                    plates.setdefault(k,{})[role]=[name,round(weight,3),*mask]
    (ROOT/'plates.json').write_text(json.dumps(plates,indent=2)+'\n')

if __name__=='__main__':
    bake()
