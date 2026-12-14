"""Corvid M2 and M3 airframes. +Z forward, Y vertical. Dimensions in metres.
Keep each housing and its fasteners on one socket. Only build the right wing
and engine here, since the loader mirrors their transforms.
"""
from forms.geo import Builder,chamfer_ring
from forms.materials import C
from corvid_airframe import SEAMS
from fittings import fastener,plate,check_mounts
from assault_detail import cover

# Fixed aft contours match the V9.2.1 boom sockets. Intermediate stations
# control width, belly, deck and crown. Preserve clearance above the rear gears.
AFT={
 'gunship':(-2.64,[(0,.485),(.122,.476),(.182,.472),(.234,.446),(.277,.403),
                   (.364,.316),(.407,.273),(.445,.23),(.4844,.145),(.478,.095),
                   (.430,-.066),(.364,-.158),(.296,-.245),(.205,-.267),(0,-.268)]),
 'assault':(-2.29,[(0,.69),(.193,.69),(.289,.69),(.36,.653),(.427,.612),
                   (.485,.545),(.594,.391),(.648,.314),(.7031,.162),(.697,.076),
                   (.65,-.208),(.559,-.361),(.45,-.489),(.388,-.522),(0,-.53)])
}
BODY={
 'gunship':[(.383,.769,-.737,1.029,.356),(.116,.782,-.732,1.052,.386),
            (-.423,.782,-.716,1.052,.388),(-1.127,.751,-.685,.936,.318),
            (-1.484,.68,-.597,.866,.271),(-1.93,.585,-.448,.659,.212),
            (-2.345,.517,-.341,.522,.191)],
 'assault':[(.486,1.206,-1.026,1.197,.751),(.196,1.217,-1.008,1.219,.826),
            (-.487,1.212,-.965,1.212,.807),(-1.062,1.126,-.906,1.055,.672),
            (-1.421,.988,-.779,.909,.528),(-1.737,.845,-.68,.795,.398),
            (-2.063,.75,-.586,.715,.308)]
}

def body(b,cls):
    sections=[SEAMS[cls]]
    for z,w,low,top,cap in BODY[cls]:
        h=top-low
        # A single flat flank between the upper and lower chines.
        half=[(0,top),(.67*cap,top),(cap,top),(cap+.062,top-.047),
              (cap+.091,top-.094),(w*.837,low+.751*h),(w-.068,low+.694*h),
              (w-.012,low+.641*h),(w,low+.526*h),(w-.012,low+.289*h),
              (w-.024,low+.199*h),(w*.831,low+.079*h),(w*.767,low+.036*h),
              (w*.671,low),(0,low)]
        # Carry the seam facets into the slab over two stations instead of
        # twisting a slanted shoulder straight into a near-vertical wall.
        weight={.383:.65,.116:.18,.486:.58,.196:.16,-2.345:.51,-2.063:.5}.get(z,0)
        if weight:
            ref=(SEAMS if z>0 else AFT)[cls][1]
            scale=w/max(x for x,_ in ref)
            mid=[(x*scale,low+(y-ref[-1][1])*h/(ref[0][1]-ref[-1][1])) for x,y in ref]
            half=[(x+(a-x)*weight,y+(c-y)*weight) for (x,y),(a,c) in zip(half,mid)]
        sections.append((z,half))
    sections.append(AFT[cls])
    loops=[b._verts([(x,y,z) for x,y in half+[(-a,v) for a,v in half[-2:0:-1]]])
           for z,half in sections]
    for a,c in zip(loops,loops[1:]):
        for i in range(len(a)):
            j=(i+1)%len(a)
            k=min(i,len(a)-1-i)
            b._face([a[i],a[j],c[j],c[i]],C('dark' if k>=9 else 'hull'))
    b._face(loops[0][::-1],C('joint'))
    b._face(loops[-1],C('joint'))

def side_hardware(b,heavy,d):
    # The belly rail starts at the existing Assault sill. The short M2 rail
    # starts aft of the cab blend, clear of the wraparound shoulder option.
    if heavy:
        plate(b,d,[(.69,-.338,-.056),(.415,-.348,-.071),(.095,-.385,-.102),
                   (-.741,-.39,-.101),(-1.119,-.34,-.115),(-1.398,-.27,-.16)],'hull',.058)
    # Deep structural bed and removable bay covers below the engine deck.
    z0=.216 if heavy else .089
    hi=.526 if heavy else .296
    lo=-.606 if heavy else -.489
    station=-1.32 if heavy else -1.409
    plate(b,d,[(z0,lo+.22,hi-.123),(z0-.091,lo+.025,hi),(-.518,lo,hi),
               (-1.047,lo+.064,hi-.039),(station,lo+.196,hi-.174)],'dark',.045)
    with cover(b):
        for z in (z0-.145,-.501,-1.022):
            plate(b,d,[(z+.054,lo+.139,hi-.09),(z+.026,lo+.098,hi-.047),
                       (z-.026,lo+.098,hi-.047),(z-.055,lo+.139,hi-.09)],'hull',.057)
        for a,c in ((z0-.218,-.423),(-.583,-.945)):
            plate(b,d,[(a,lo+.134,hi-.126),(a-.042,lo+.093,hi-.075),
                       (c+.038,lo+.093,hi-.075),(c,lo+.134,hi-.126)],'hull',.019)
    with cover(b):
        for z in (z0-.145,-.501,-1.022):
            for y in (lo+.171,hi-.127):fastener(b,d,z,y,.023)
        # Dark recessed lock and staggered intake slits.
        for j in range(4):
            z=-.623-j*.077
            plate(b,d,[(z,hi-.237,hi-.119),(z-.039,hi-.23,hi-.113)],'carbon',.018)
        plate(b,d,[(z0-.235,hi-.219,hi-.112),(-.391,hi-.224,hi-.118)],'trim',.012)
        plate(b,d,[(z0-.258,hi-.172,hi-.137),(-.352,hi-.178,hi-.143)],'metal',.022)
        plate(b,d,[(z0-.17,lo+.082,lo+.127),(-.532,lo+.064,lo+.117),
                   (-1.068,lo+.123,lo+.163)],'trim',.024)
    if heavy:
        with cover(b):
            # Folded latch below the wing. Keep a distinct outline in clay
            # as well as in painted mode.
            plate(b,d,[(-.6,-.408,-.242),(-.925,-.384,-.219)],'trim',.03)
            plate(b,d,[(-.64,-.345,-.308),(-.88,-.331,-.29)],'metal',.045)
        # One fitted cover. Put the fasteners directly on the finished
        # surface, clear of the diagonal break between the two planes.
        plate(b,d,[(-1.068,-.147,.276),(-1.147,-.237,.357),
                   (-1.306,-.188,.341),(-1.463,-.083,.288),
                   (-1.567,.062,.231)],'hull',.078)
        with cover(b):
            for z,y in [(-1.193,.263),(-1.193,-.131),(-1.458,.133)]:
                fastener(b,d,z,y,.026)
        return
    plate(b,d,[(-1.158,-.104,.218),(-1.287,-.173,.273),
               (-1.455,-.126,.238),(-1.507,-.039,.131)],'trim',.037)
    with cover(b):
        for i in range(2):
            z=-1.265-i*.089
            plate(b,d,[(z,-.042,.157),(z-.041,-.03,.156)],'paint',.014)

# Engine coordinates are measured from the intake face, with a shared rear
# spigot per class for all four independent exhaust options.
def engine(b,heavy):
    x,y,z,w,h,end=(1.294,.877,.588,.924,.708,-1.847) if heavy else (
                      .67,.602,.371,.679,.469,-2.255)
    def section(t,width,height,shift=0):
        return chamfer_ring(t,w*width,h*height,.314,y=y,x=x+shift,top_scale=.958)
    rim=.382 if heavy else .332
    exit_h=.358 if heavy else .322
    rings=[section(z,.878,.824),section(z-.048,.978,.93),section(z-.146,1,1),
           section(z-.392,1,1),section(end+.837,.972,.943),
           section(end+.468,.858,.877),section(end+.324,.774,.821),
           section(end+.156,.693,.75),chamfer_ring(end+.049,rim,exit_h,.32,y=y,x=x),
           chamfer_ring(end,rim,exit_h,.32,y=y,x=x)]
    b.raw_loft(rings,C('hull'),cap_front=C('black'),cap_back=C('joint'),
               swatches=[C('trim'),C('dark'),None,None,None,C('dark'),C('trim'),C('dark'),C('trim')])
    # Integral inner saddle reaches the narrower alternate cores.
    b.raw_loft([chamfer_ring(z-.232,.36 if heavy else .203,.193,.31,y=y-.069,
                            x=.907 if heavy else .365),
                chamfer_ring(-1.212,.39 if heavy else .218,.238,.31,y=y-.063,
                            x=.894 if heavy else .373)],C('dark'))
    return x,y,z,w,h,end

def engine_hardware(b,spec,heavy):
    x,y,z,w,h,end=spec
    # Lipped intake and inset horizontal slats. Preserve the dark inner well.
    for j in range(-2,3):
        v=y+j*h*.119
        b.box((x,v,z+.009),(w*(.674 if abs(j)<2 else .59),.028,.046),C('trim'))
    b.box((x,y,z+.019),(.036,h*.717,.068),C('dark'))
    for i in (-1,1):
        b.box((x+i*w*.336,y,z+.005),(.023,h*.533,.039),C('metal'))
    # External cooling bank. Each blade has a folded leading edge.
    a=z-.523
    c=end+.826
    plate(b,1,[(a,y-h*.151,y+h*.144),(a-.083,y-h*.259,y+h*.238),
               (c+.096,y-h*.264,y+h*.231),(c,y-h*.123,y+h*.127)],'joint',.029)
    with cover(b):
        for i in range(8):
            u=a-.121-(a-c-.272)*i/7
            plate(b,1,[(u,y-h*.184,y+h*.141),(u-.039,y-h*.188,y+h*.183)],'trim',.051)
        plate(b,1,[(a-.077,y+h*.206,y+h*.286),(c+.092,y+h*.201,y+h*.277)],'dark',.034)
    for j,u in enumerate((a+.095,c-.089)):
        # Full wrap retaining bands with a machined buckle on the side.
        rings=[]
        for t in (u+.053,u-.053):
            f=max(0,(z-.392-t)/(z-.392-end-.837))
            rings.append(chamfer_ring(t,w*(1.034-.026*f),h*(1.041-.052*f),.314,
                                      y=y,x=x,top_scale=.958))
        b.raw_loft(rings,C('trim'))
        with cover(b):
            plate(b,1,[(u+.064,y-.081,y+.081),(u-.064,y-.081,y+.081)],'dark',.027)
        with cover(b):
            fastener(b,1,u,y,.034)
    # Narrow identification flash and top inspection hatch.
    plate(b,1,[(z-.213,y-h*.193,y+h*.207),(z-.293,y-h*.193,y+h*.207)],'paint',.016)
    if heavy:
        # Raised intake on the M3. A low spine is enough on the tandem M2.
        y0=y+h*.5
        b.raw_loft([chamfer_ring(z-.181,.452,.134,.36,x=x,y=y0+.034),
                    chamfer_ring(z-.279,.493,.165,.33,x=x,y=y0+.049),
                    chamfer_ring(z-.548,.477,.146,.33,x=x,y=y0+.039),
                    chamfer_ring(z-.742,.383,.058,.32,x=x,y=y0-.006)],
                    C('hull'),cap_front=C('black'),swatches=[C('trim'),None,None])
        for i in (-1,1):
            b.box((x,y0+.041+i*.023,z-.183),(.369,.013,.024),C('metal'))
        # Separate raised cover over the aft cooling bank.
        b.raw_loft([chamfer_ring(t,width,hi-lo,.37,x=x,y=(hi+lo)*.5)
                    for t,width,lo,hi in [(-.271,.542,1.159,1.249),
                         (-.398,.669,1.133,1.351),(-1.069,.652,1.127,1.334),
                         (-1.508,.395,1.074,1.191)]],C('dark'),cap_back=C('trim'))
        for k in range(6):
            b.box((x,1.344-.0028*k,-.459-.102*k),(.403,.037,.045),C('trim'))
    else:
        for t in (a-.28,c+.279):
            anchor=(x,3,t)
            b.lay(anchor,(0,-1,0),(.031,w*.479,.396),C('dark'),embed=.012)
            b.lay(anchor,(0,-1,0),(.046,w*.416,.344),C('hull'),embed=.012)
            for k in (-1,1):
                b.lay((x+k*w*.151,3,t),(0,-1,0),(.053,.028,.163),C('trim'),embed=.011)

# Station columns are span, leading edge, trailing edge, upper skin and depth.
WINGS={
 'gunship':[(.415,.172,-.964,.032,.242),(.856,.136,-.917,.021,.225),
            (1.063,.064,-.919,.018,.191),(1.99,-.294,-1.085,-.032,.147),
            (2.343,-.471,-1.146,-.055,.133)],
 'assault':[(.688,.456,-.911,.198,.283),(1.268,.421,-.836,.182,.264),
            (1.556,.374,-.835,.171,.238),(2.523,.193,-.913,.096,.201),
            (2.976,.051,-.948,.059,.182)]
}

def wing_ring(row,pad=0):
    x,f,a,y,h=row
    f+=pad
    a-=pad
    y+=pad
    h+=pad*2
    length=f-a
    return [(x,v,z) for v,z in [(y-h*.46,f),(y-.026,f-length*.067),
             (y,f-length*.21),(y,a+length*.294),(y-h*.347,a),
             (y-h*.63,a),(y-h,a+length*.212),(y-h,f-length*.139)]]

def wing(b,rows):
    b.raw_loft([wing_ring(row) for row in rows],C('hull'),cap_back=C('trim'),
               swatches=[C('dark'),C('trim'),C('hull'),C('paint')])

def wing_hardware(b,rows,heavy):
    def at(x):
        for a,c in zip(rows,rows[1:]):
            if a[0]<=x<=c[0]:
                return tuple(v+(w-v)*(x-a[0])/(c[0]-a[0]) for v,w in zip(a,c))
        raise ValueError(x)
    root=rows[1][0]
    tip=rows[-1][0]
    # Two nested root flanges and the end stop clamp the continuous spar.
    for x,width,role in ((root,.12,'hull'),(root+.144,.054,'dark'),
                         (tip-.298,.056,'trim'),(tip-.073,.12,'dark')):
        b.raw_loft([wing_ring(at(x+t*width),p) for t,p in
                   [(.5,.014),(.346,.034),(-.346,.034),(-.5,.014)]],C(role))
    # Capped access panel follows wing incidence. Parallel narrow raised
    # seams run along the spar and leave the painted tip exposed.
    a,c=root+.202,tip-.361
    def strap(lo,hi,depth,role):
        rings=[]
        for u in (a,a+.056,c-.053,c):
            x,f,r,y,h=at(u)
            l=f-(f-r)*lo
            t=f-(f-r)*hi
            pad=.024 if u in (a,c) and l-t>.071 else 0
            rings.append([(x,y+v,z) for v,z in [(-.014,l-pad),(depth,l-pad),
                         (depth,t+pad),(-.014,t+pad)]])
        b.raw_loft(rings,C(role))
    strap(.271,.672,.011,'trim')
    strap(.31,.623,.023,'hull')
    strap(.189,.223,.019,'metal')
    strap(.692,.722,.013,'dark')
    for x in (a+.058,c-.058):
        _,f,r,y,_=at(x)
        for q in (.361,.561):
            b.lathe((x,y+.008,f-(f-r)*q),(0,1,0),[(0,.023),(.024,.023),
                    (.028,.016)],C('trim'),segments=6,cap_end=C('metal'))
    if heavy:
        # Gusset along the forward shoulder of the broad M3 wing.
        for u in (root+.294,tip-.461):
            _,f,r,y,h=at(u)
            b.box((u,y+.019,(f+r)/2),(.047,.065,(f-r)*.61),C('trim'))
    # Swept upturned end fence, clipped at the front. Slight visual lift on
    # the light wing, wider and deeper end plate on the heavy wing.
    x,f,r,y,h=rows[-1]
    lift=.358 if heavy else .229
    def end(t,p):
        return [(t,v,z) for z,v in [(f-.027,y-.064),(f-.14,y+.007),
               (r+.205,y+lift+p),(r+.023,y+lift+p),(r-.016,y-h-.021),
               (r+.061,y-h-.054),(f-.14,y-h-.057)]]
    b.raw_loft([end(x-.052,0),end(x+.019,0),end(x+.034,-.022)],
               C('paint' if heavy else 'trim'),cap_back=C('dark'))
    if heavy:
        b.raw_loft([wing_ring(at(u),.009) for u in (tip-.249,tip-.158)],C('paint'))
    b.box((x+.037,y+lift-.051,r+.119),(.018,.034,.127),C('paint'))
    for j in range(4):
        b.box((x+.038,y-h*.606,r+.116+j*.071),(.022,h*.51,.033),C('trim'))

def build(cls,slot):
    heavy=cls=='assault'
    skin=Builder()
    if slot=='core':body(skin,cls)
    elif slot=='boost':spec=engine(skin,heavy)
    elif slot=='wings':wing(skin,WINGS[cls])
    else:raise ValueError(slot)
    skin.snapshot_surface()
    kit=Builder()
    kit.hit=skin.hit
    if slot=='core':
        for d in (-1,1):side_hardware(kit,heavy,d)
    elif slot=='boost':engine_hardware(kit,spec,heavy)
    else:wing_hardware(kit,WINGS[cls],heavy)
    check_mounts(kit.bm,skin._surface,'Corvid',cls+'/'+slot)
    return skin,kit
