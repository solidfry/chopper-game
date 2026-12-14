"""Corvid tail family. The deep spar, service bays and banded fin follow Kit02."""
from math import sin,cos,pi
from forms import seams,arcus
from forms.geo import Builder
from forms.materials import C
from panels import flank

SPECS={
    'assaulttail':((-3.028,.238),'Deep box spar with twin service bays, a striped high fin and a high-mounted rotor.'),
    'gunshiptail':((-3.373,.216),'Low-profile girder with exposed collars and an aft-swept rudder.'),
    'scouttail':((-2.295,.151),'Light framed spar with a clipped fin and three-blade rotor.'),
}
# Longitudinal position, half beam, lower and upper edges of the slab.
ROWS={
    'assaulttail':[(-2.58,.568,-.374,.682),(-3.13,.412,-.194,.659),
                   (-4.14,.324,-.105,.651),(-5.63,.227,-.018,.643),
                   (-6.495,.159,.016,.631),(-6.612,.133,.071,.617)],
    'gunshiptail':[(-2.916,.416,-.235,.493),(-3.458,.314,-.151,.514),
                   (-4.167,.259,-.08,.525),(-5.671,.18,.005,.547),
                   (-6.515,.137,.044,.553),(-6.655,.111,.094,.542)],
    'scouttail':[(-2.03,.298,-.212,.401),(-2.446,.224,-.141,.391),
                 (-3.226,.18,-.068,.391),(-4.37,.141,.021,.407),
                 (-5.12,.119,.069,.411),(-5.193,.098,.112,.388)]}
# Lower leading edge, upper leading edge, root and tip chords, top, rotor radius, span.
FINS={'assaulttail':(-4.742,-6.013,1.944,.925,1.948,.706,1.426),
      'gunshiptail':(-5.832,-6.685,.866,.434,1.491,.591,1.114),
      'scouttail':(-4.573,-5.053,.659,.323,1.229,.466,.832)}

def ring(row,margin=0):
    z,w,l,h=row
    w+=margin
    l-=margin
    h+=margin
    t=h-l
    half=[(0,h),(.636*w,h),(.811*w,h-.039*t),(w,h-.167*t),(w,l+.58*t),
          (w,l+.164*t),(.811*w,l+.034*t),(.665*w,l),(0,l)]
    return [(x,y,z) for x,y in half]+[(-x,y,z) for x,y in half[-2:0:-1]]

def sample(rows,z):
    for a,b in zip(rows,rows[1:]):
        if a[0]>=z>=b[0]:
            t=(z-a[0])/(b[0]-a[0])
            return (z,*(x+t*(y-x) for x,y in zip(a[1:],b[1:])))
    raise ValueError(z)

def collar(b,rows,z,scale):
    width=.061*scale
    profile=[(1,-.009),(.71,.022),(.46,.029),(-.46,.029),(-.71,.022),(-1,-.009)]
    b.raw_loft([ring(sample(rows,z+t*width),height*scale) for t,height in profile],
               C('gunmetal'),swatches=[None,None,C('paint'),None,None])

def panel(b,side,rows,start,end,f):
    # A shallow recess, surround and four retaining heads. Follow every change
    # in taper so that both panel edges stay seated on the flat of the boom.
    def outline(inset):
        a=start-inset
        c=end+inset
        for z in [a,a-.058*f]+[r[0] for r in rows if c+.058*f<r[0]<a-.058*f]+[c+.058*f,c]:
            _,w,l,h=sample(rows,z)
            gap=(h-l)*.234+inset
            if z==a or z==c:gap+=.036*f
            yield z,l+gap,h-gap
    flank(b,side,list(outline(0)),'carbon',.019*f,edge=.007*f)
    flank(b,side,list(outline(.027*f)),'hull',.028*f,edge=.006*f)
    for z in (start-.081*f,end+.081*f):
        _,w,l,h=sample(rows,z)
        for t in (.329,.671):
            b.lathe((side*(w+.021*f),l+t*(h-l),z),(side,0,0),
                    [(0,.022*f),(.017*f,.022*f),(.022*f,.013*f)],C('gunmetal'),segments=6)

def fin(b,key,f):
    le,tip,chord,end,high,r,span=FINS[key]
    base=ROWS[key][-1][-1]-.195*f
    heavy=key=='assaulttail'
    def cross(t):
        if heavy:
            # Wide triangular fillet at the foot, squared trailing edge
            # and a short clipped cap. Use the same surface for the stripes.
            stations=[(0,le,chord,.195),(.129,-4.957,1.803,.183),
                      (.308,-5.426,1.423,.154),(.792,-5.861,1.104,.117),
                      (.935,-5.978,.996,.109),(1,tip,end,.096)]
            for a,b in zip(stations,stations[1:]):
                if t<=b[0]:
                    u=(t-a[0])/(b[0]-a[0])
                    return (base+t*(high-base),*(v+u*(w-v) for v,w in zip(a[1:],b[1:])))
            raise ValueError(t)
        lead=le+t*(tip-le)
        length=chord+t*(end-chord)
        return base+t*(high-base),lead,length,(.14-.061*t)*f
    def section(t):
        y,z,c,w=cross(t)
        return [(x*w,y,z-u*c) for x,u in [(0,0),(.72,.035),(1,.119),(1,.848),
               (.42,1),(-.42,1),(-1,.848),(-1,.119),(-.72,.035)]]
    levels=(0,.129,.308,.792,.935,.972,1) if heavy else (0,.126,.765,.931,.972,1)
    b.raw_loft([section(t) for t in levels],C('hull'),
               swatches=[C('gunmetal')]+[None]*(len(levels)-4)+[C('dark'),C('paint')])
    for d in (-1,1):
        # Diagonal hazard paint on both faces of the fin, clear of the hub.
        for i in range(3):
            parts=[]
            for u in (.149,.455,.817):
                t=(.322+i*.09+.121*(u-.149)) if heavy else .121+i*.114+.185*(u-.149)
                def point(v,offset):
                    y,z,c,w=cross(v)
                    return (d*(w+offset),y,z-u*c)
                parts.append([point(t,-.008),point(t,.005),point(t+.054,.005),point(t+.054,-.008)])
            b.raw_loft(parts,C('paint'))
        if heavy:
            # Two strong stations key the stabiliser to the end of the spar.
            b.raw_loft([[(d*x,v,z) for x,v in ((.13,.228),(.28,.257),(.306,.498),
                         (.222,.593),(.113,.6))] for z in (-5.08,-5.68)],C('dark'))
            for z in (-5.175,-5.583):
                b.lathe((d*.264,.392,z),(d,0,0),[(0,.045),(.048,.045),(.055,.033)],
                        C('trim'),segments=8,cap_end=C('metal'))
        lead=-4.951 if heavy else le+.583*f
        y=base-.105*f
        arcus._surface(b,(d*.041,y,lead),(d*span,y+.067*f,lead-.204*f),
                       .653*f,.361*f,.153,C('hull'),rows=7,bands=[None]*5+[C('dark'),C('paint')])
        arcus._surface(b,(d*(span-.035*f),y+.038*f,lead-.217*f),
                       (d*(span+.062*f),y+.244*f,lead-.372*f),
                       .367*f,.189*f,.124,C('dark'),rows=3,tip_swatch=C('paint'))
    y,z,c,w=cross(.754)
    z-=c*.529
    # Outboard blades clear the endplate and sit aft of the stabilisers.
    if heavy:
        b.lathe((-.196,y,z),(1,0,0),[(0,.171),(.037,.213),(.301,.213),(.396,.147)],
                C('dark'),segments=12,cap_end=C('trim'))
    b.lathe((.173*f,y,z),(-1,0,0),[(0,.073*f),(.071*f,.121*f),(.294*f,.134*f,C('trim')),
            (.336*f,.098*f),(.461*f,.078*f),(.516*f,.05*f)],C('metal'),segments=12)
    if heavy:
        b.lathe((-.267,y,z),(-1,0,0),[(0,.094),(.074,.128),(.179,.113),(.218,.061)],
                C('trim'),segments=12,cap_end=C('metal'))
    n=3 if key=='scouttail' else 4
    for i in range(n):
        angle=.42+2*pi*i/n
        sections=[]
        for t,width,sweep in [(.056,.065,0),(.255,.096,.009),(.872,.082,.038),(1,.069,.069)]:
            sections.append([(-.414*f+u*f,y+t*r*cos(angle)-(v*width+sweep)*f*sin(angle),
                              z+t*r*sin(angle)+(v*width+sweep)*f*cos(angle))
                             for u,v in [(-.014,-.5),(-.008,.5),(.014,.5),(.008,-.5)]])
        b.raw_loft(sections,C('dark'),swatches=[C('gunmetal'),None,C('paint')])
    b.box((0,high+.015*f,tip-.188*f),(.094*f,.049*f,.146*f),C('red'))

def build(key):
    b=Builder()
    rows=ROWS[key]
    scale={'scouttail':.621,'gunshiptail':.786,'assaulttail':1}[key]
    plane=min(seams.joints)
    half=seams.joints[plane]
    if len(half)==8:
        half=half[:3]+[tuple((x+y)*.5 for x,y in zip(half[2],half[3]))]+half[3:]
    first=[(x,y,plane) for x,y in half]+[(-x,y,plane) for x,y in half[-2:0:-1]]
    b.raw_loft([first]+[ring(r) for r in rows],C('hull'),cap_front=C('gunmetal'),cap_back=C('dark'))
    b.snapshot_surface()
    station=rows[1][0]-.209*scale
    for off in (0,.222):collar(b,rows,station-off*scale,scale)
    a=station-.347*scale
    c=-4.935 if key=='assaulttail' else rows[3][0]+.082*scale
    mid=(a+c)/2
    for side in (-1,1):
        panel(b,side,rows,a,mid+.038*scale,scale)
        panel(b,side,rows,mid-.038*scale,c,scale)
        if key=='assaulttail':
            # Keep access doors clear of the stabiliser block.
            for z in (-5.851,-5.983,-6.115):
                flank(b,side,[(z,.214,.423),(z-.061,.24,.449)],'joint',.021,edge=.005)
    fin(b,key,scale)
    return b

