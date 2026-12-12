"""Independent M1 service details. All coordinates are relative to the module origin."""
import math

def build(slot,heavy,kit):
    global hull, tube, box, plate
    hull,tube,box,plate=kit
    fittings(slot,heavy)

def rail(mat,points,r=.014,n=8):
    for a,b in zip(points,points[1:]):
        tube(mat,a,b,r,n=n)


def joint_face(x,w,h,z=0):
    # Flush alignment plate and recessed service lock visible on separation.
    box('trim',x,0,z,.044,2*w,2*h)
    tube('joint',(x-.032,0,z),(x+.032,0,z),w*.68,n=16)
    tube('metal',(x-.039,0,z),(x+.039,0,z),w*.4,n=10)
    for j in [-1,1]:
        for k in [-1,1]:
            tube('joint',(x-.04,j*w*.75,z+k*h*.72),(x+.04,j*w*.75,z+k*h*.72),.031,n=6)


def fittings(slot,heavy):
    if slot=='core':
        joint_face(-1.33,.62,.53)
        joint_face(1.434,.345,.29,.04)
        hull('shell' if not heavy else 'trim',[(-1.18,.54,.62,.765),(-.57,.61,.64,.849),
                (.34,.61,.69,.848),(1.18,.48,.36,.572),(1.38,.32,.29,.452)])
        tube('joint',(0,0,.82),(0,0,.877),.557,n=32)
        for s in (-1,1):
            box('joint',-.395,s*.81,-.18,1.22,.182,.35)
            box('metal',-.395,s*.902,-.175,1.046,.046,.235)
            box('joint',.345,s*.798,.343,1.395,.21,.469)
            for x in (-1.24,-1.15):
                box('metal',x,s*.735,.12,.033,.07,.64)
            for x in (-.76,.76):
                box('joint',x,s*.45,-.64,.432,.334,.185)
                tube('metal',(x,s*.45,-.739),(x,s*.45,-.701),.139)
            for x in (-1.08,-.63):
                for z in (.53,.015):
                    y=.955 if heavy else .884
                    tube('metal',(x,s*(y-.02),z),(x,s*(y+.022),z),.022,n=6)
            if heavy:
                # External tubing, release latches and two longitudinal stiffeners.
                rail('metal',[(-1.11,s*.952,.51),(-.936,s*.99,.596),(-.625,s*.99,.596),(-.57,s*.908,.55)],.021)
                for x in (.07,.39,.71):
                    box('joint',x,s*.904,-.427,.16,.026,.067)
                    box('metal',x,s*.924,-.431,.086,.019,.03)
            else:
                rail('paint',[(-1.17,s*.83,-.41),(-1.01,s*.875,-.44),(-.65,s*.875,-.44),(-.41,s*.78,-.46)],.014)
            for i in range(5):
                x=.61+i*.068
                box('joint',x,s*.45,.726-(x-.61)*.22,.036,.178,.027)
    if slot=='cab':
        joint_face(-.018,.62,.53)
        nose=-1.78 if heavy else -2.44
        for s in (-1,1):
            if heavy:
                plate('shell',[(nose+.19,-.24),(-1.04,.166),(-.32,.201),(-.21,.004),(-.39,-.308),(-1.3,-.413)],s*.83,.168)
                plate('dark',[(-1.23,-.16),(-.973,.073),(-.51,.073),(-.49,-.17)],s*.915,.018)
                for i in range(4):
                    x=-1.087+i*.118
                    rail('trim',[(x,s*.927,-.137),(x+.067,s*.927,.047)],.019)
                rail('trim',[(-1.47,s*.619,-.052),(-.79,s*.614,.729),(-.25,s*.526,.762)],.05)
                rail('dark',[(-1.375,s*.653,-.16),(-.77,s*.836,.321),(-.2,s*.731,.347)],.048)
                box('trim',-.483,s*.27,.777,.448,.497,.063)
            else:
                rail('trim',[(nose+.32,s*.39,-.06),(-.78,s*.531,.709),(-.2,s*.531,.742)],.024)
                rail('joint',[(-.73,s*.782,-.055),(-.955,s*.762,-.336),(-.981,s*.724,-.444)],.012)
                rail('paint',[(nose+.263,s*.598,-.318),(-.661,s*.792,-.273),(-.089,s*.76,-.235)],.016)
                box('joint',-.377,s*.766,-.12,.17,.063,.04)
                box('metal',-.375,s*.797,-.119,.117,.013,.017)
            tube('joint',(nose-.077,.146*s,-.27),(nose-.126,.146*s,-.27),.08)
            tube('ice',(nose-.126,.146*s,-.27),(nose-.133,.146*s,-.27),.052)
        hull('dark',[(nose+.268,.27,-.496,-.352),(nose+.67,.422,-.627,-.42),(-.55,.51,-.684,-.56),(-.14,.5,-.593,-.496)])
    if slot=='tail':
        joint_face(.019,.345,.29)
        for x,w,b,t in [(.108,.424,-.264,.356),(.332,.408,-.168,.349)]:
            hull('trim',[(x,w,b,t),(x+.048,w-.009,b,t)])
        # Banded inspection hatches on the boom, beside the service rail.
        end=3.67 if heavy else 2.78
        for x in (1.09,2.17):
            def section(at,lip):
                t=(at-.49)/(end-.79)
                return (at,.351-.181*t+lip,-.10+.316*t-lip,.36+.092*t+lip)
            hull('joint',[section(x,.005),section(x+.024,.005)])
            hull('trim',[section(x+.026,.008),section(x+.054,.008)])
        for s in (-1,1):
            if heavy:
                rail('metal',[(.37,s*.363,-.102),(.719,s*.27,-.132),(2.823,s*.189,.094),(3.35,s*.163,.21)],.025)
                for i in range(3):
                    x=1.12+.73*i
                    box('trim',x,0,.39+(x-1.12)*.033,.064,.49-i*.061,.052)
                for x in (3.598,3.761,3.924):
                    tube('metal',(x,s*.987,.76),(x,s*1.05,.76),.021,n=6)
            else:
                for j in range(8):
                    a=j*math.tau/8
                    x,z=3.32+.665*math.cos(a),.38+.665*math.sin(a)
                    tube('joint',(x,s*.151,z),(x,s*.17,z),.017,n=6)
                tube('metal',(3.32,s*.179,.38),(3.32,s*.23,.38),.116,.064,n=16)
                rail('trim',[(.775,s*.309,-.038),(2.478,s*.158,.192)],.016)
    if slot=='rotor':
        for z,r,h,mat in [(.119,.476,.043,'joint'),(.248,.354,.038,'metal'),(.409,.255,.046,'trim'),(.464,.23,.022,'joint')]:
            tube(mat,(0,0,z),(0,0,z+h),r,n=32)
        for i in range(8):
            a=math.tau*i/8
            x,y=.459*math.cos(a),.459*math.sin(a)
            tube('metal',(x,y,.118),(x,y,.181),.026,n=6)
        blades=4 if heavy else 3
        for j in range(blades):
            a=math.tau*j/blades+(.31 if heavy else .26)
            def p(x,y,z):
                return (x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a),z)
            tube('metal',p(.462,0,.57),p(.548,0,.57),.123,n=12)
            tube('joint',p(.624,0,.57),p(.791,0,.57),.112,.095,n=12)
            for s in (-1,1):
                tube('metal',p(.228,s*.075,.432),p(.726,s*.054,.553),.021,n=8)
                tube('trim',p(.25,s*.13,.58),p(.61,s*.067,.59),.031,n=8)
            tube('metal',p(.7,0,.657),p(.7,0,.696),.048,n=6)
    if slot=='wings':
        box('joint',0,.824,0,.944,.31,.188)
        for i in range(4):
            x=-.282+.2*i
            tube('metal',(x,.94,.029),(x,.94,.13),.024,n=6)
        if heavy:
            box('shell',.14,1.43,-.226,.859,.26,.141)
            for i in range(4):
                box('dark',-.07+i*.135,1.43,-.305,.062,.236,.038)
            rail('metal',[(-.22,2.481,.021),(-.19,2.481,.179),(.05,2.481,.179),(.109,2.481,.084)],.015)
            box('shell',.16,2.38,.064,.81,.272,.105)
        else:
            rail('trim',[(.267,1.11,.026),(.618,1.794,-.057)],.016)
            box('ice',.686,2.039,.115,.19,.081,.04)
    if slot=='boost':
        y=1.026
        tube('metal',(.804,y,0),(.899,y,0),.285,n=24)
        if heavy:
            for i in (-1,1):
                box('shell',-.045,1.34,i*.232,1.344,.175,.128)
                rail('metal',[(-.515,y+i*.183,.317),(-.493,y+i*.183,.42),(-.265,y+i*.183,.42),(-.235,y+i*.183,.32)],.018)
            for i in range(7):
                box('metal',-.511+.079*i,1.45,0,.035,.037,.244)
            for x in (.214,.31,.406):
                box('joint',x,1.45,0,.024,.036,.245)
        else:
            for i in range(12):
                a=math.tau*i/12
                tube('trim',(-.919,y+.1*math.cos(a),.1*math.sin(a)),(-.919,y+.251*math.cos(a+.26),.251*math.sin(a+.26)),.017,.01,n=5)
            for x,r in [(-.693,.334),(-.24,.346),(.439,.363)]:
                tube('joint',(x,y,0),(x+.019,y,0),r,n=32,hollow=r-.037)
            tube('paint',(-.253,y,0),(-.207,y,0),.35,n=32,hollow=.316)
            rail('metal',[(-.61,1.187,.261),(-.393,1.207,.299),(.375,1.207,.309),(.461,1.175,.264)],.017)
    if slot=='vent':
        y=1.026
        if heavy:
            for x in (.161,.298,.435):
                box('trim',x,y,0,.042,.705-(x-.161)*.184,.501-(x-.161)*.31)
            for i in (-1,1):
                box('shell',.38,y,i*.216,.532,.51,.061)
        else:
            for i in range(12):
                a=math.tau*i/12
                d,c=math.cos(a),math.sin(a)
                tube('metal',(.195,y+.256*d,.256*c),(.468,y+.247*d,.247*c),.016,.01,n=6)
            tube('shell',(.022,y,0),(.14,y,0),.293,.283,24,.23)
            tube('black',(.409,y,0),(.415,y,0),.154,n=20)
    if slot=='gear':
        for s in (-1,1):
            for f in (-1,1):
                bottom=(f*1.013,s*.88,-.52)
                tube('metal',(f*.487,s*.44,.039),bottom,.036,n=10)
                tube('joint',(f*.905,s*.707,-.252),(f*.934,s*.75,-.316),.094,n=10)
                tube('shell',(f*.766,s*.471,.07),(f*.856,s*.62,-.137),.114,.09,n=12)
                if heavy:
                    x=bottom[0]
                    for k in range(6):
                        a=k*math.tau/6
                        xx=x+.117*math.sin(a)
                        z=-.52+.117*math.cos(a)
                        tube('metal',(xx,s*.998,z),(xx,s*1.015,z),.018,n=6)
                    for k in (-1,1):
                        tube('rubber',(x,s*(.88+k*.04),-.52),(x,s*(.88+k*.071),-.52),.287,n=28)
                else:
                    tube('metal',(bottom[0]-.082,s*.88,-.54),(bottom[0]+.082,s*.88,-.54),.096,n=12)

