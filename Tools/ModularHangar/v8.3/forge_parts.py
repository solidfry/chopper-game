"""Read production shells as data. Build the modular interfaces in a fresh scene."""
from pathlib import Path
from functools import lru_cache
import bmesh
import bpy
import numpy as np
from forms import seams, hardware
from forms.materials import C
from forms.geo import Builder

SOURCES={'Corvid':('Kit02',7811,210),'Vanta':('Blackline_MaterialWorks',15031,80)}
PALETTE=['hull','hull_dark','hull','gunmetal','metal','rubber','glass','paint','red','green',
         'hull','hull','hull','hull','carbon','hull','primer','hull','hull','paint','hot','red','green','metal','black']

@lru_cache(None)
def islands(brand):
    name,count,components=SOURCES[brand]
    src=Path(__file__).resolve().parents[2]/'PartForge/blend'/(name+'.blend')
    with bpy.data.libraries.load(str(src),link=False) as (_,data):
        data.meshes=['Chassis_Lifter']
    m=data.meshes[0]
    parent=list(range(len(m.vertices)))
    def root(v):
        while parent[v]!=v:
            parent[v]=parent[parent[v]]
            v=parent[v]
        return v
    for e in m.edges:
        a,b=e.vertices
        parent[root(a)]=root(b)
    groups={}
    for p in m.polygons:groups.setdefault(root(p.vertices[0]),[]).append(p)
    if (len(parent),len(groups))!=(count,components):
        raise ValueError(f'Review {name} component mapping after Forge topology change')
    return m,list(groups.values())

def append(b,brand,parts,transform):
    m,groups=islands(brand)
    layer=b.bm.loops.layers.uv.get('ForgeUV') or b.bm.loops.layers.uv.new('ForgeUV')
    vs={}
    for index in parts:
        for p in groups[index]:
            u,v=m.uv_layers['Palette'].data[p.loop_start].uv
            role=PALETTE[int(u*5)+5*(4-int(v*5))]
            for i in p.vertices:
                if i in vs:continue
                x,aft,y=m.vertices[i].co
                vs[i]=b.bm.verts.new(transform(x,y,-aft))
            f=b._face([vs[i] for i in p.vertices],C(role))
            for loop,j in zip(f.loops,p.loop_indices):loop[layer].uv=m.uv_layers['UVMap'].data[j].uv

def fade(t):
    t=min(1,max(0,t))
    return t*t*(3-2*t)

def joint(x,y,plane):
    # Intersect a ray from the bulkhead centre with the shared M4 polygon.
    pts=seams.joints[plane]
    cy=(pts[0][1]+pts[-1][1])/2
    dx,dy=abs(x),y-cy
    for (a,b),(c,d) in zip(pts,pts[1:]):
        den=dx*(d-b)-dy*(c-a)
        if abs(den)<1e-9:continue
        t=(a*dy-(b-cy)*dx)/den
        if -1e-5<=t<=1.00001:
            return (1 if x>=0 else -1)*(a+t*(c-a)),b+t*(d-b)
    return x,y

def section_corners(bm,plane):
    # Sparse Kit02 side panels can span several corners in one edge. Add a
    # vertex on each ray, preserving loop UVs before the final socket fit.
    outline=seams.joints[plane]
    cy=(outline[0][1]+outline[-1][1])/2
    for e in list(bm.edges):
        a,b=e.verts
        if max(abs(v.co.z-plane) for v in (a,b))>.000015:continue
        x,y=a.co.x,a.co.y-cy
        dx,dy=b.co.x-x,b.co.y-cy-y
        cuts=[]
        for u,w in outline+ [(-u,w) for u,w in outline[1:-1]]:
            w-=cy
            det=dx*w-dy*u
            if abs(det)<1e-9:continue
            t=(u*y-w*x)/det
            if .0001<t<.9999 and (x+t*dx)*u+(y+t*dy)*w>0:cuts.append(t)
        last=0.
        for t in sorted(set(cuts)):
            _,a=bmesh.utils.edge_split(e,a,(t-last)/(1-last))
            last=t

def shell(brand):
    cv=brand=='Corvid'
    b=Builder()
    def size(x,y,z):
        if cv:
            # Retain the Kit02 ramp and brow. Draw the nose into the load bay
            # with a straight lower sill under the door and service panels.
            taper=fade((z-.47)/3.09)
            return x*(.846-.109*taper),y*(.837 if y>0 else .755),z+min(0,z+2.86)*.41
        return x*(.936-.07*fade((z-1.17)/2.23)),.823*y-.091-.426*fade(-y/.78),z+min(0,z+2.53)*.50
    append(b,brand,[11 if cv else 0],size)
    # Cut additional transverse rings before fitting. Preserve UV interpolation.
    bm=b.bm
    for z in (3.21,2.75,2.49,2.14,1.97,1.77,1.57,1.37,1.17,.92,.68,.285,-2.24,-2.51,-2.79,-3.04,-3.23,-3.49,-3.77):
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                              dist=.00001,plane_co=(0,0,z),plane_no=(0,0,1))
    if cv:
        # Original armoured visor, front lamps, portholes, ladder, ribs, pipes.
        append(b,brand,[12,13,*range(28,65),*range(150,158),*range(167,183),188,189,190],size)
    for v in bm.verts:
        x,y,z=v.co
        # The service outlets stay clear even with a different engine fitted.
        x*=1-.29*fade(1-abs(z+2.65)/.66)*fade((y-.36)/.46)
        if z< -2.4:
            taper=fade((-z-2.4)/.83)
            if cv:
                x*=1-.174*taper
                if y>0:y=y*(1-.194*taper)
                else:y=y*(1-.50*taper)
            else:
                y-=.079*taper
        v.co=(x,y,z)
    for plane in seams.joints:section_corners(bm,plane)
    for v in bm.verts:
        x,y,z=v.co
        for plane,length in ((1.57,1.29),(-3.23,.81)):
            t=fade(1-abs(z-plane)/length)
            if t:
                a,h=joint(x,y,plane)
                x+=t*(a-x)
                y+=t*(h-y)
        # Keep the lower side wall straight through the front collar. The
        # visor, handrails and vents follow the same stations as the skin.
        if -.27<z<2.57:
            if cv:
                lift=np.interp(z,[-.27,.285,.68,.92,1.17,1.37,1.57,1.77,1.97,2.14,2.57],
                               [0,.009,.022,.033,.045,.051,0,.041,.034,0,0])
            else:
                lift=np.interp(z,[-.27,.285,.68,.92,1.17,1.37,1.57,2.14,2.57],
                               [0,.019,.034,.04,.027,.015,0,-.036,0])
            x*=1+lift*fade((abs(x)-.6)/.566)
        if cv and z< -3.23:
            # Keep the ramp sides flat behind the bulkhead.
            x*=1-.046*fade((-z-3.23)/.86)
        v.co=(x,y,z)
    return b

def sponson(b):
    append(b,'Corvid',[15,26,27,68,69,70,195,196],lambda x,y,z:(x*.921,y*.868+.048,z*.791-.548))
    b.box((1.064,-.51,-.234),(.99,.43,3.19),C('hull_dark'))
    b.box((1.27,-.59,-1.804),(.319,.356,1.355),C('gunmetal'))
    return b

def nacelle(b):
    append(b,'Corvid',[18,19,*range(94,117),201,202,203],
           lambda x,y,z:(x*.919,1.107+(y-1.76)*.734,z*.842-.035))
    b.cylinder((1.241,1.107,-1.439),(1.191,1.131,-2.449),.312,C('gunmetal'),segments=16,end_radius=.209)
    return b

def tandem(b):
    # Each tower sits on a common cast channel. The aft tower overhangs
    # the interchangeable ramp, independently of which tail is fitted.
    append(b,'Corvid',[21,22,23,*range(117,127),*range(146,150),206,207],
           lambda x,y,z:(x*.874,1.305+(y-1.55)*.853,z))
    b.box((0,1.189,.166),(.77,.414,5.65),C('hull_dark'))
    b.box((0,1.213,-3.39),(1.155,.271,1.875),C('gunmetal'))
    # Paired rails brace the overhang even on a narrow donor boom.
    for side in [-1,1]:
        b.cylinder((side*.459,.731,-2.563),(side*.459,1.172,-3.285),.086,C('gunmetal'),segments=8)
    for z,y in ((2.8,2.26),(-3.4,3.018)):
        hardware.head(b,0,y,z,3.011,3,14 if z>0 else 69)
    return b
