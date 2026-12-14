"""Projected plates, cabin hardware and connection checks for modular parts."""
from forms.materials import C
from mathutils.bvhtree import BVHTree
from panels import flank
from assault_detail import cover,trace

def plate(b,d,rows,face='hull',lift=.046):
    flank(b,d,rows,face,lift,edge=min(lift*.32,.018),embed=.026)

def fastener(b,d,z,y,r=.029):
    x=b.hull_x(d,y,z)
    b.lathe((d*(x-.016),y,z),(d,0,0),[(0,r),(.024,r),(.031,r*.75)],
            C('trim'),segments=6,cap_end=C('metal'))

def handle(b,d,z,y,length,reach=.124):
    # A folded steel grab iron in two socket pads.
    points=[]
    for i in (-1,1):
        t=z+i*length/2
        x=b.hull_x(d,y,t)
        b.cylinder((d*(x-.025),y,t),(d*(x+.045),y,t),.047,C('trim'),segments=8)
        points.append([(d*(x+.021),y,t),(d*(x+reach-.029),y,t),
                       (d*(x+reach),y,t-i*.048)])
    b.tube(points[0]+points[1][::-1],.022,C('metal'),segments=7)

def frame(b,d,z,y,w,h,t,role='trim'):
    # Clipped corners leave glazing visible. Project each side onto the skin.
    a,c=z-w/2,z+w/2
    lo,hi=y-h/2,y+h/2
    k=min(w,h)*.112
    trace(b,d,[(a,lo+k),(a+k,lo),(c-k,lo),(c,lo+k),(c,hi-k),
               (c-k,hi),(a+k,hi),(a,hi-k),(a,lo+k)],t,role)

def check_mounts(bm,tree,brand,slot):
    # Each detail must intersect its own host, directly or via another fitting.
    if not len(bm.faces):return
    bm.faces.index_update()
    bm.faces.ensure_lookup_table()
    parents=list(range(len(bm.faces)))
    def root(i):
        while parents[i]!=i:
            parents[i]=parents[parents[i]]
            i=parents[i]
        return i
    def join(i,j):
        parents[root(i)]=root(j)
    for edge in bm.edges:
        for f in edge.link_faces[1:]:
            join(edge.link_faces[0].index,f.index)
    surface=BVHTree.FromBMesh(bm,epsilon=.0001)
    for i,j in surface.overlap(surface):join(i,j)
    seated={root(i) for i,_ in surface.overlap(tree)}
    missing={root(i) for i in range(len(parents))}-seated
    if missing:
        locations=[tuple(round(x,3) for x in bm.faces[i].calc_center_median()) for i in missing]
        raise ValueError(('Detached fitting',brand,slot,locations))

