"""Hard-edged flank panels fitted against the untouched skin snapshot."""
from forms.materials import C

def flank(b,d,rows,face,offset=.043,rim='gunmetal',edge=.013,embed=.029,start_lift=None):
    # Rows are (forward, lower edge, upper edge). The plate follows the hull
    # along its length. A recessed bed and a narrow bevel catch separate light.
    loops=[]
    for z,low,high in rows:
        mid=(high+low)/2
        def x(y):
            p,_=b.hit((d*4,y,z),(-d,0,0))
            if p is None: raise ValueError(('panel misses skin',y,z))
            return abs(p.x)
        bot,top=x(low),x(high)
        a=max(bot,x(mid)-(top-bot)/2)
        c=max(top,x(mid)+(top-bot)/2)
        lift=start_lift if start_lift is not None and not loops else offset
        bevel=min(edge,(high-low)*.34,lift*.8)
        pts=[(bot-embed,low),(a+lift-bevel,low),(a+lift,low+bevel),
             (c+lift,high-bevel),(c+lift-bevel,high),(top-embed,high)]
        loops.append([b.bm.verts.new((d*u,v,z)) for u,v in pts])
    for l,r in zip(loops,loops[1:]):
        for i,role in enumerate(('carbon','carbon',rim,face,rim,rim)):
            b._face([l[i-1],l[i],r[i],r[i-1]],C(role))
    b._face(loops[0],C(rim))
    b._face(loops[-1][::-1],C(rim))

