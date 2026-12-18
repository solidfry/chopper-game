"""Closed crew decks. One chamfered, continuous steel hood per variant."""
from mathutils import Vector
from corvid import Skin,cast


# For each section: forward station, crown height, lower edge, half breadth.
# The lower edge follows the shoulder of the original Kit02-style cab. The two
# deeper tandem cabs step down between crew positions without stacked shells.
SECTIONS={
    'scoutclosed':[
        (.98,.80,.272,.660),(1.08,.965,.241,.777),(1.21,1.044,.216,.812),
        (1.63,1.037,.178,.801),(1.93,.997,.151,.784),
        (2.21,.923,.122,.755),(2.37,.853,.11,.728),
        (2.73,.64,.088,.638),(2.98,.423,.074,.54),(3.035,.294,.087,.47)],
    'gunshipclosed':[
        (.92,.990,.383,.486),(1.05,1.155,.382,.592),(1.23,1.238,.369,.624),
        (1.63,1.226,.322,.611),(1.94,1.122,.278,.593),
        (2.10,.996,.246,.585),(2.16,.942,.238,.578),
        (2.46,.909,.195,.566),(2.79,.809,.151,.545),
        (3.15,.597,.111,.495),(3.46,.343,.068,.410),(3.53,.206,.064,.355)],
    'assaultclosed':[
        (1.03,1.151,.57,.67),(1.135,1.322,.536,.775),(1.28,1.448,.509,.811),
        (1.67,1.428,.451,.8),(1.915,1.337,.402,.765),
        (2.081,1.136,.37,.741),(2.137,1.092,.36,.733),
        (2.465,1.081,.306,.721),(2.78,1.012,.263,.693),
        (3.11,.842,.215,.659),(3.399,.577,.178,.555),(3.52,.382,.151,.49)]
}


def hood(key,mount):
    mesh=Skin()
    def ring(f,top,base,w):
        def p(y,span):
            return Vector((-f-mount[0],base+(top-base)*y,span*w))
        side=[p(1,0),p(1,.55),p(.966,.692),p(.836,.835),p(.27,.991),
              p(.184,1),p(.132,.994),p(.077,.966),p(.024,.886),p(0,.56),p(0,0)]
        return side+[Vector((q.x,q.y,-q.z)) for q in side[-2:0:-1]]
    # Fold a short lip over each forward slope. The raised crown and the
    # narrow shadow line are sections of the same plate, with no underside
    # plane crossing the cheek. The Scout has one broad protector.
    rings=[]
    folds={}
    for i,section in enumerate(SECTIONS[key]):
        if i in ((5,) if key=='scoutclosed' else (4,8)):
            a,b=rings[-1],ring(*section)
            for t,lift in ((.36,0),(.43,.027),(.94,.058),(.975,.052),(1.,0)):
                lip=[p.lerp(q,t) for p,q in zip(a,b)]
                for j,v in enumerate(lip):
                    k=min(j,len(lip)-j)
                    if k<=2:
                        v.y+=lift*(.68 if k==2 else 1)
                rings.append(lip)
            folds[len(rings)-2]='joint'
            folds[len(rings)-3]='trim'
        else:
            rings.append(ring(*section))
    count=len(rings[0])
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        for j in range(count):
            k=min(j,count-j-1)
            # A dull lower lip, dark sealing strip and lighter bevels follow
            # the actual plate edge. Keep the broad cheek clear of hardware.
            role=('dark','dark','dark','dark','dark','trim','dark','joint','joint','joint')[k]
            if k<5 and (i==0 or i==len(rings)-2):
                role='trim'
            if i in folds and k<=2:
                role=folds[i]
            m=(j+1)%count
            mesh.face(role,a[j],b[j],b[m],a[m])
    for i in (0,-1):
        end=rings[i] if i==0 else rings[i][::-1]
        center=sum(end,Vector())/len(end)
        for j in range(count):
            mesh.face('dark',center,end[j-1],end[j])
    # Paired captive screws on each cheek sit in the sloped face itself.
    seat=cast(mesh.batches())
    positions={'scoutclosed':[(1.27,.384),(2.48,.277)],
               'gunshipclosed':[(1.24,.54),(1.91,.426),(2.42,.332),(3.08,.225)],
               'assaultclosed':[(1.33,.687),(1.88,.562),(2.42,.464),(3.09,.359)]}
    for f,h in positions[key]:
        for sign in (1,-1):
            origin,right,up=seat(f+mount[0],h,sign)
            mesh.lock(origin,right,up,.023 if key=='scoutclosed' else .027)
    return mesh.batches()


def enclose(streams,hull,key,mount):
    # Fold the old glazing, perimeter and dividers back into the fuselage.
    # Preserve its exact socket and the low vents, lights and inspection doors.
    out=[]
    for role,v,n,u,tris in streams:
        kept,paint=[],[]
        for t in tris:
            low=min(v[i][1] for i in t)
            station=min(-v[i][0] for i in t)
            old_post=key=='scoutclosed' and role=='joint' and all(.95<-v[i][0]<1.04 and v[i][1]>=-.091 for i in t)
            # The forward windscreen gasket descends below the old sill.
            # Repaint it on the enclosed M2/M3 only. Preserve the socket seal.
            old_sill=key in ('gunshipclosed','assaultclosed') and role=='joint' and station>2 and low>-.02
            frame=old_sill or (role in ('joint','trim','dark') and station>.16 and low>.035)
            (paint if role=='glass' or (v[t[0]] in hull and (frame or old_post)) else kept).append(t)
        if kept:
            out.append((role,v,n,u,kept))
        if paint:
            out.append(('shell',v,n,u,paint))
    return out+hood(key,mount)
