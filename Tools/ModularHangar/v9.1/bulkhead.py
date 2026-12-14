"""M3 common front bulkhead. Sculpt skin before projecting manufacturer panels."""
from sections import section
import numpy as np
from mathutils import Vector
import math

# Half width, keel, roof. Core and cockpit share the same value and tangent.
SOCKET=(1.199,-1.028,1.183)
# End of transition, designer stations between the socket and original skin.
# The last station always samples the input surface at full scale.
CURVES={
 'citadel':(1.08,[(.29,1.207,-1.041,1.198),(.63,1.205,-1.047,1.201)]),
 'citadelcab':(1.23,[(.26,1.188,-1.016,1.166),(.6,1.159,-.998,1.144),(.91,1.126,-.986,1.112)]),
 'assault':(.84,[(.36,1.178,-1.006,1.206)]),
 'assaultcab':(.97,[(.33,1.171,-.999,1.145),(.66,1.145,-.978,1.091)]),
 'aegis':(.74,[(.28,1.207,-.968,1.231)]),
 'aegiscab':(.95,[(.19,1.145,-.988,1.166),(.49,.977,-.919,1.125),(.77,.846,-.879,1.101)]),
 'lockgate':(.74,[(.29,1.242,-1.025,1.181)]),
 'lockgatecab':(.87,[(.32,1.228,-1.031,1.129),(.57,1.278,-1.035,1.057)])}

def apply_to_part(base,record):
    key=record['id']
    cab=record['slot']=='cab'
    sign=-1 if cab else 1
    span,design=CURVES[key]
    s=np.linspace(0,span,81)
    old=np.array(section(base/record['asset'],[sign*max(.0001,d)-(0 if cab else .69) for d in s]))
    # Corvid's raised hatches are hardware outside the underlying skin.
    if key=='assaultcab':
        old[:,0]=np.interp(s,[0,.15,.27,.4,.57,.76,.97],[1.08,1.08,1.09,1.108,1.115,1.106,old[-1,0]])
    anchors=np.array([(0,*SOCKET),*design,(span,*old[-1])])
    goal=np.stack([np.interp(s,anchors[:,0],v) for v in anchors[:,1:].T],axis=1)
    scales=goal/old
    scales[-1]=1
    slopes=np.gradient(scales,s,axis=0)*sign
    # Carry the shoulder across the joint too. Matching only the top, bottom
    # and beam leaves a deep scallop in a three-quarter view. Radii follow
    # the clipped corners of the original Blackline glazing section.
    outline=[(1,0),(1,.06),(.981,.528),(.971,.57),(.91,.838),(.888,.888),
             (.692,.988),(.638,1),(0,1)]
    def shoulder(d):
        if key.startswith(('citadel','lockgate')):a,b=.464,.735
        elif key.startswith('aegis'):a,b=.025,.688
        else:a,b=.113,.635
        u=max(0,min(1,(d-a)/(b-a)))
        return 1-u*u*(3-2*u)
    def fit(v,n):
        d=(v.x+.69)*sign
        if d>=span:return
        k=1 if v.z<0 else 2
        a,b=(np.interp(d,s,scales[:,j]) for j in (0,k))
        da,db=(np.interp(d,s,slopes[:,j]) for j in (0,k))
        n.y/=a
        n.z/=b
        n.x-=n.y*v.y*da+n.z*v.z*db
        v.y*=a
        v.z*=b
        k=shoulder(d)
        if k<=0:return
        w,l,h=(np.interp(d,s,g) for g in goal.T)
        mid=(h+l)*.5
        x,y=abs(v.y)/w,(v.z-mid)/(h-mid)
        if x<.05 or y<.006 or x*x+y*y<.7:return
        for (ax,ay),(bx,by) in zip(outline,outline[1:]):
            if ax*y<ay*x-1e-6 or bx*y>by*x+1e-6:continue
            scale=(ax*by-ay*bx)/(x*(by-ay)-y*(bx-ax))
            if abs(n.x)<.95 and .77<scale<1.48:
                # Use the new facet normal in the reshaped region, including
                # the longitudinal change in width and crown between stations.
                sy=math.copysign(1,v.y)
                ny=sy*(by-ay)/w
                nz=(ax-bx)/(h-mid)
                delta=.025
                dw,dl,dh=((np.interp(d+delta,s,g)-np.interp(d-delta,s,g))*sign/(delta+min(max(d,0),delta)) for g in goal.T)
                nx=-ny*sy*x*scale*dw-nz*((dh+dl)+(dh-dl)*y*scale)*.5
                fac=Vector((nx,ny,nz)).normalized()
                if fac.dot(n)>.35:n[:]=n.lerp(fac,k).normalized()
            v.y*=1+k*(scale-1)
            v.z=mid+(v.z-mid)*(1+k*(scale-1))
            break
    return fit

