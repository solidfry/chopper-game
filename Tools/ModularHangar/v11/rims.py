"""Bake rolled cockpit gaskets from pane perimeters. Run in Blender after refit."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import struct
import sys
import zlib

import numpy as np

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
sys.dont_write_bytecode=True
from refit import batches
from seams import conform


def png(pixels):
    # Straight alpha holds the material mask independently of the tangent normal.
    def chunk(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
    h,w,_=pixels.shape
    header=struct.pack('>IIBBBBB',w,h,8,6,0,0,0)
    scan=b''.join(b'\0'+row.tobytes() for row in pixels)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'IDAT',zlib.compress(scan,7))+chunk(b'IEND',b'')


def gasket(streams,key):
    edges=Counter()
    for _,v,_,_,faces in conform(streams):
        for tri in faces:
            for i,j in zip(tri,tri[1:]+tri[:1]):
                edges[tuple(sorted((v[i],v[j])))]+=1
    border=np.array([pair for pair,n in edges.items() if n==1])
    assert len(border)>6,key
    # Unroll the roof and sides together. The forward rake gives the front
    # panes UV area even on a vertical windscreen. Coordinates are part-local.
    x,h,z=border.transpose(2,0,1)
    rise=.42 if key!='cargocab' else 1.25
    points=np.stack([x+.55*h,np.arctan2(z,h+rise)*.86],axis=2)
    origin=points.min(axis=(0,1))-.06
    size=points.max(axis=(0,1))-origin+.06
    pitch=max(.00235,max(size)/1536)
    width,height=np.ceil(size/pitch).astype(int)
    size=np.array([width,height])*pitch
    points=(points-origin)/pitch-.5
    d=np.full((height,width),.06,dtype=np.float32)
    # Evaluate the shortest distance to a real boundary. Internal diagonals
    # and duplicated vertices at normal splits never imprint on the pane.
    pad=int(.06/pitch)+1
    for a,b in points:
        start,end=np.floor(np.minimum(a,b)).astype(int)-pad,np.ceil(np.maximum(a,b)).astype(int)+pad
        i,j=np.maximum(start,0)
        k,l=np.minimum(end,[width,height])
        yy,xx=np.ogrid[j:l,i:k]
        dx,dy=b-a
        t=np.clip(((xx-a[0])*dx+(yy-a[1])*dy)/max(1e-9,dx*dx+dy*dy),0,1)
        dist=np.hypot(xx-a[0]-t*dx,yy-a[1]-t*dy)*pitch
        np.minimum(d[j:l,i:k],dist,out=d[j:l,i:k])
    # Rounded retaining bead and the small recessed line inside it.
    bead=np.exp(-((d-.012)/.007)**2)
    channel=np.exp(-((d-.023)/.004)**2)
    profile=.0043*bead-.00135*channel
    dy,dx=np.gradient(profile,pitch)
    normal=np.stack((-dx,dy,np.ones_like(d)),axis=2)
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    mask=np.clip((d-.024)/.006,0,1)
    rgba=np.empty((height,width,4),dtype=np.uint8)
    rgba[:,:,:3]=np.rint(normal*127.5+127.5)
    rgba[:,:,3]=np.rint(64+191*mask)
    return png(rgba),dict(origin=origin.tolist(),size=size.tolist(),rise=rise)


def bake():
    out=ROOT/'rims'
    out.mkdir(exist_ok=True)
    index={}
    for cls in ['scout','gunship','assault','lifter']:
        delta=json.loads((ROOT/'parts'/(cls+'.json')).read_text())
        for entry in delta['cab']['parts']:
            key=entry['id']
            path=ROOT/'parts'/(key+'.glb')
            streams=[b for b in batches(path) if b[0]=='glass']
            if not streams:
                assert key in ('liftercab','scoutclosed','gunshipclosed','assaultclosed')
                continue
            blob,spec=gasket(streams,key)
            (out/(key+'.png')).write_bytes(blob)
            index[key]=dict(spec,sha256=hashlib.sha256(blob).hexdigest(),
                            source=hashlib.sha256(path.read_bytes()).hexdigest())
            print(key,len(blob),flush=True)
    assert len(index)==16
    (out/'index.json').write_text(json.dumps(index,indent=2)+'\n')


if __name__=='__main__':
    bake()
