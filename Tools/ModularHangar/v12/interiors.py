"""Build the flight decks in local glTF metres. Run in background Blender."""
from pathlib import Path
import sys, json
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT.parent/'v11'))
from refit import batches

# Seat station, headrest top, distance off centre, scale, dash station, dash height
layouts={
    'wispcab':(.88,.68,.225,.86,1.75,.15),
    'turnstilecab':(1.06,.65,.22,.85,1.85,.21),
    'needlecab':(.82,.444,0,.9,1.66,.12),
    'scoutcab':(1.04,.68,.226,.88,1.91,.23),
    'tandem':(.72,.88,0,1,1.53,.37),
    'visor':(1.95,.39,0,.86,2.88,.04),
    'harrowcab':(1.10,.90,0,1,2.06,.29),
    'gunshipcab':(.98,.85,0,.94,1.87,.27),
    'aegiscab':(.88,1.02,.305,1.1,1.93,.45),
    'lockgatecab':(1.8,.72,.34,1,2.47,.20),
    'citadelcab':(1.05,1.01,.35,1.14,2.23,.33),
    'assaultcab':(1.,1.06,.245,1,1.96,.4),
    'halocab':(.85,.94,.33,1.03,1.75,.12),
    'nightfreightcab':(1.1,.64,.36,1,2.22,.21),
    'cargocab':(.92,.70,.35,1.12,1.78,-.05),
    'lifterglass':(1.96,1.04,.29,.78,2.58,.38),
}
# Linear RGB. Shell, upholstery, webbing, screens, bolster, hardware,
# buckle release, display edge. Low emission is confined to the instruments.
palette=[[.006,.010,.016],[.042,.066,.092],[.169,.181,.169],[.008,.095,.126],
         [.021,.033,.049],[.142,.173,.19],[.45,.11,.024],[.095,.54,.55]]
emission=[0,0,0,.7,0,0,0,1.1]
# Share the pane settings between the viewer and the Cycles showroom.
glazing={
    'Arcus':      dict(tint=[.003,.016,.024],transmission=.51,roughness=.078),
    'Vanta':      dict(tint=[.002,.009,.016],transmission=.39,roughness=.085),
    'Switchyard': dict(tint=[.005,.014,.016],transmission=.425,roughness=.11),
    'Corvid':     dict(tint=[.004,.013,.019],transmission=.46,roughness=.098),
}

def bulkhead(points,faces):
    """Inset the Cargo pressure wall ahead of the shared M4 socket."""
    from cargo import section
    # Crosswise strips avoid a fan of skinny triangles at the centre.
    # The bevel runs out towards the inside of the cabin, clear of its skin.
    profile=section(1.57+.084)
    rings=[]
    for depth,scale in ((.052,.994),(.084,.955)):
        sides=[[],[]]
        for w,h in profile:
            for side,indices in zip((-1,1),sides):
                if side==1 and w==0:
                    indices.append(sides[0][-1])
                    continue
                indices.append(len(points))
                points.append([-depth,round(h*scale,6),round(side*w*scale,6)])
        rings.append(sides)
    def quad(a,b,c,d,shade):
        if a!=b:
            faces.append([shade,a,b,c])
        if c!=d:
            faces.append([shade,a,c,d])
    for j,(left,right) in enumerate(rings):
        for i in range(len(profile)-1):
            a,b,c,d=left[i],right[i],right[i+1],left[i+1]
            if j==0:
                quad(a,b,c,d,0)
            else:
                quad(b,a,d,c,0)
    def perimeter(sides):
        return sides[0]+sides[1][-2:0:-1]
    back,front=map(perimeter,rings)
    for i in range(len(front)):
        quad(back[i-1],back[i],front[i],front[i-1],1)

def deck(key):
    path=next((ROOT.parent/'v11/kits').glob('*/parts/'+key+'.glb'))
    hull=[]
    for name,v,_,_,f in batches(path):
        hull.append((name,BVHTree.FromPolygons(v,f,all_triangles=True)))
    points,faces=[],[]
    def pad(x,y,z,depth,height,width,lean,shade):
        # Chamfered cross section, reclined with the seat. Bevel the front lip.
        start=len(points)
        for fore,t in [(-depth/2,1),(depth*.32,1),(depth/2,.84)]:
            for u,v in [(-.69,-1),(.69,-1),(1,-.7),(1,.65),(.69,1),(-.69,1),(-1,.65),(-1,-.7)]:
                h=v*height*t*.5
                points.append([round(c,5) for c in (-x-fore+h*lean,y+h,z+u*width*t*.5)])
        for ring in [0,8]:
            for i in range(8):
                a,b=start+ring+i,start+ring+(i+1)%8
                faces.extend([[shade,a,b,b+8],[shade,a,b+8,a+8]])
        for i in range(1,7):
            faces.extend([[shade,start,start+i+1,start+i],[shade,start+16,start+16+i,start+17+i]])
    x,y,offset,s,c,h=layouts[key]
    for z in ([-offset,offset] if offset else [0]):
        # Coordinates on the raked seat face. Depth increases toward the nose.
        def chair(f,down,lateral,d,height,w,shade,lean=.22):
            pad(x+f*s,y-down*s,z+lateral*s,d*s,height*s,w*s,lean,shade)
        chair(.225,.81,0,.53,.17,.40,0,0)
        if key!='lifterglass':
            chair(.165,.978,0,.275,.244,.315,0,0)
        chair(.08,.51,0,.16,.61,.426,0)
        chair(.154,.50,0,.077,.513,.32,1)
        chair(0,.125,0,.184,.255,.26,0,.17)
        chair(.095,.135,0,.061,.184,.225,1,.17)
        # Shoulder bolsters and harnesses. Follow the cushion rake,
        # turning in to meet at one quick-release buckle above the lap.
        for side in [-1,1]:
            chair(.155,.49,.166*side,.116,.423,.072,4)
            path=[(.26,.111,.123),(.31,.115,.155),(.46,.105,.193),
                  (.58,.068,.229),(.675,.024,.248)]
            rings=[]
            for down,span,fore in path:
                base=len(points)
                for df,dz in [(-.016,-.022),(.006,-.022),(.006,.022),(-.016,.022)]:
                    points.append([round(q,5) for q in (-x-(fore+df)*s,y-down*s,z+(side*span+dz)*s)])
                if rings:
                    for i in range(4):
                        a,b=rings[-1]+(i-1)%4,rings[-1]+i
                        faces.extend([[2,a,b+4,b],[2,a,a+4,b+4]])
                rings.append(base)
            for base,order in [(rings[0],(0,1,2,3)),(rings[-1],(0,3,2,1))]:
                a,b,d,e=[base+i for i in order]
                faces.extend([[2,a,b,d],[2,a,d,e]])
            chair(.178,.365,.112*side,.022,.047,.058,5)
            chair(.188,.363,.112*side,.009,.021,.044,0)
        chair(.251,.668,0,.044,.076,.097,0)
        chair(.273,.668,0,.013,.036,.049,6)
        # A recessed instrument binnacle, glare shield and separate flight
        # and systems screens. Screens face aft, toward the seated pilot.
        def console(f,down,lateral,d,height,w,shade):
            pad(c+f*s,h-down*s,z+lateral*s,d*s,height*s,w*s,-.26,shade)
        if key!='lifterglass':
            console(.006,.403,0,.211,.36,.326,0)
        console(.018,.171,0,.314,.265,.418,0)
        console(-.045,.039,0,.345,.063,.422,4)
        console(-.153,.148,0,.029,.161,.357,4)
        for side in (-1,1):
            console(-.171,.143,.083*side,.018,.094,.148,3)
            console(-.186,.095,.083*side,.009,.009,.123,7)
        # Central control column with a raked handgrip on the seat base.
        chair(.407,.715,0,.083,.13,.105,0,0)
        chair(.403,.562,0,.042,.247,.045,5,-.18)
        chair(.374,.417,0,.069,.132,.068,4,.34)
        chair(.356,.361,0,.063,.051,.077,0,0)
    if key=='cargocab':
        bulkhead(points,faces)
    # Check every triangle, including both seat shoulders and the dashboard.
    mesh=BVHTree.FromPolygons(points,[f[1:] for f in faces],all_triangles=True)
    hits={name:len(hit) for name,bvh in hull if (hit:=mesh.overlap(bvh))}
    assert not hits,(key,hits)
    return dict(points=points,faces=faces)

if __name__=='__main__':
    data=dict(palette=palette,emission=emission,glazing=glazing,parts={k:deck(k) for k in layouts})
    (ROOT/'interiors.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
