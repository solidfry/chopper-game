"""Continuous Corvid and Blackline shells. Units are metres, +Z forward."""
import numpy as np
from . import blackline, skin, seams, detail
from .geo import Builder
from .materials import C

# Corvid's chisel nose, separate crew glazing, squared freight box and exposed spar.
# Each row holds station, half beam, keel and crown.
RUGGED=[
 [(3.34,.32,-.33,.05),(2.82,.59,-.52,.52),(1.89,.76,-.73,.8),(.12,.78,-.72,.95),(-1,.69,-.59,.7),(-2,.33,-.22,.37),(-3.85,.17,.01,.31),(-5.33,.105,.15,.37)],
 [(4.38,.235,-.42,-.01),(3.57,.46,-.63,.27),(2.76,.59,-.77,.66),(1.52,.665,-.73,.97),(0,.73,-.73,1.06),(-1.38,.68,-.61,.89),(-2.8,.436,-.195,.446),(-4,.238,-.014,.382),(-5.22,.184,.018,.45),(-6.81,.105,.16,.51)],
 [(4.05,.425,-.44,.16),(3.47,.858,-.78,.49),(2.32,1.03,-.938,.94),(1.42,1.085,-.98,1.04),(.03,1.16,-.969,1.24),(-1.44,1,-.815,.94),(-2.53,.573,-.39,.64),(-4.5,.263,-.07,.39),(-6.41,.119,.13,.492)],
 [(4.78,.57,-.557,.225),(4.31,.864,-.773,.815),(3.47,1.04,-.958,1.27),(1.98,1.1,-1.01,1.238),(0,1.106,-1.039,1.32),(-2.39,1.052,-.93,1.17),(-3.41,.65,-.21,.78),(-4.73,.337,.008,.631),(-6.66,.204,.13,.622)]
]
NAMES=['needle','harrow','citadel','cargo']

def stations(i,vanta):
    if not vanta:return RUGGED[i]
    # Adapt the production Blackline tracks to the common roof, outboard exhausts
    # and gear shoes. The long M2 and M3 tails carry the existing aft fork.
    name=NAMES[i]
    data=[]
    for z,w,base,roof in blackline.STATIONS[name]:
        w*= [.72,.63,.741,.792][i]
        if i==1:
            if z>0:w*=.914
            if z<-3.7:base=min(base,.049)
        if i==2 and z<-4:z=-4+(z+4)*1.47
        if i==3:
            roof*=.801
            base-=.15
            if z<-3.7:break
        if i==0:base-=.042
        if i==1 and z<=.20:roof+=.04
        if i==2 and z<0:base+=.048
        data.append((z,w,base,roof))
    if i==3:data.extend([(-4.63,.58,-.027,.65),(-5.46,.401,.058,.533),(-6.1,.102,.17,.37)])
    return data

def hull(cfg,vanta):
    i=cfg['index']
    rows=stations(i,vanta)
    width,belly,crown=[skin.Track(*[(r[0],r[k]) for r in rows]) for k in (1,2,3)]
    def outline(z):
        w,y,t=width(z),belly(z),crown(z)
        h=t-y
        if vanta and i in (0,3):
            # Tuck the upper shoulder clear of the widest Switchyard grille.
            outlet=cfg['drive'][2]
            w*=1-.25*max(0,1-((z-outlet+.15)/.72)**2)**2
        if vanta:
            a=blackline.TOP_WIDTH[NAMES[i]]
            pts=[(0,t),(w*a,t),(.90*w,t-.058*h),(.98*w,y+.77*h),(w,y+.52*h),(.82*w,y+.116*h),(.60*w,y),(0,y)]
            pts=skin.rounded(pts,[0,.053,.044,.032,.035,.028,.026,0],arc=4)
        else:
            pts=[(0,t),(.58*w,t),(.83*w,t-.117*h),(w,y+.53*h),(w,y+.224*h),(.725*w,y),(0,y)]
        half=seams.blend_section(skin.resample(np.array(pts),24,.13),z,.13)
        return np.concatenate((half,half[-2:0:-1]*np.array((-1.,1.))))
    s=skin.Skin(C('hull'))
    nose,end=rows[0][0],rows[-1][0]
    s.build(None,nose,end,outline_at=outline,step=.058,tolerance=.0038)
    front,aft=cfg['planes']
    # The glazing wraps over the roof. Side mullions and a top centre rib use
    # the actual surface faces so they remain flush on every class.
    lo=front+.29
    hi=nose-(.32 if vanta else .26)
    h=[.84,1.,1.03,1.28][i]
    base=([.091,.139,.197,.269][i] if vanta else [-.078,-.054,.117,.231][i])*h
    polygon=[(lo,base+.14),(lo+.29,base),(hi-.18,base-.13),(hi,base+.019),(hi,2),(lo,2)]
    if vanta:
        # Blackline side visor and narrow overhead panel leave a shoulder of
        # graphite between the two, with a continuous illuminated lower edge.
        lo+=[.09,.56,.31,.127][i]
        visor=[(lo,base+.18),(lo+.21,base),(hi-.23,base-.054),
               (hi,base+.045),(hi,1.85),(lo+.044,1.85)]
        s.paint('side',visor,C('glass'),facing=.42)
        s.paint('top',[(0,hi),(.146,hi-.42),(.338,lo+.33),(0,lo-.19)],C('glass'),facing=.34)
        s.band('side',visor[:4],.024,C('green'),facing=.32)
        s.band('side',[(lo-.114,base+.08),(lo+.01,base+.27)],.059,C('paint'),facing=.37)
        s.groove('side',skin.round_rect(lo+.55,base+.215,.341,.147,.038),
                 width=.012,swatch=C('gunmetal'),closed=True,facing=.51)
        s.band('top',[(.103,nose-.035),(.144,hi-.23)],.019,C('paint'),facing=.14)
        s.paint('top',[(0,lo-.19),(.17,lo-.49),(.245,-1.12),(0,-1.39)],C('carbon'),facing=.49)
    else:
        s.paint('side',polygon,C('glass'))
        s.band('side',polygon[:4],.064,C('gunmetal'))
        if i>=2:
            # Raised brow and short side windows on heavy utility cabs.
            s.paint('top',[(0,lo-.18),(1.04,lo-.18),(1.04,lo+.81),(0,lo+.628)],C('hull'),facing=.18)
            s.paint('side',[(lo-.05,base),(hi,base-.18),(hi,base+.048),(lo-.05,base+.125)],C('hull'))
        for part in ([.28,.6] if i==3 else [.48]):
            z=lo+part*(hi-lo)
            s.band('side',[(z,-.24),(z-.24,1.6)],.085,C('hull_dark'))
        s.band('top',[(0,lo-.06),(0,hi+.14)],.073,C('gunmetal'),facing=.18)
        for z in (lo,hi):
            s.band('side',[(z,base-.13),(z,1.9)],.073,C('gunmetal'))
    s.paint('side',[(nose+.1,-1.5),(nose+.1,-.31),(front,-.415),(aft,-.16),(aft,-1.5)],C('hull_dark'))
    s.band('side',[(aft-1.25,.099),(end+.12,.237)],.022 if vanta else .062,C('gunmetal' if vanta else 'paint'))
    for k in range(2 if vanta else 3):
        z=aft-1.23-k*.13
        s.band('side',[(z,-.62),(z-.34,1)],.044 if vanta else .08,C('hull_dark'))
    for k in range(3 if i!=3 else 6):
        z=aft+.33+k*(front-aft-.54)/(3 if i!=3 else 6)
        s.band('side',[(z,-1.17),(z+.16,-.16),(z-.064,.57)],.017 if vanta else .043,C('gunmetal'),facing=.55)
    if not vanta and i==3:
        for z in (.78,.17,-.44,-1.05,-1.66):
            s.paint('side',skin.round_rect(z,.526,.125,.108,.027),C('hot'),facing=.65)
            s.band('side',skin.round_rect(z,.526,.164,.145,.044),.044,C('gunmetal'),closed=True,facing=.65)
    detail.panel_lines(s,True)
    b=Builder()
    s.into(b)
    b.snapshot_surface()
    for side in (-1,1):
        # Access panel and serial flashes along the cheeks.
        level=-.119 if vanta else -.335
        z=lo+.57
        for k in range(3):
            b.lay((side*3,level,z-k*.091),(-side,0,0),(.026,.126,.048),C('paint'),
                  forward=(0,.39,1),embed=.014)
        if not vanta:
            for n in range(2):
                b.lay((side*(.074+n*.109),-.194,6),(0,0,-1),(.042,.062,.062),
                       C('green'),forward=(0,1,0),embed=.018)
            if i>=2:
                b.lay((side*3,-.207,front+.709),(-side,0,0),(.126,.405,.927),C('hull_dark'),embed=.061)
                b.lay((side*3,-.201,front+.709),(-side,0,0),(.137,.331,.837),C('hull'),embed=.047)
                b.lay((side*3,-.189,front+.709),(-side,0,0),(.125,.037,.719),C('green'),embed=.018)
            for k in range(4):
                b.lay((side*3,-.113,nose-.39-k*.09),(-side,0,0),(.042,.164,.045),C('carbon'),embed=.025)
            for k in range(3):
                b.lay((side*3,-.47,aft+.45+k*.41),(-side,0,0),(.064,.243,.118),C('gunmetal'),embed=.04)
    b.snapshot_surface()
    return b
