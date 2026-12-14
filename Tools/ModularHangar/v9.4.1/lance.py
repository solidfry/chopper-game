"""Lance core adapted from the modular V5 Arcus skin. Keep the M2 interfaces."""
import bmesh
import numpy as np
from forms.seams import blend_section
from forms import skin
from forms.geo import Builder
from forms.materials import C
from forms.seams import joints

def _lance_tracks():
    return skin.tracks(dict(
        # Hull: roof, its half-width, chine height and half-width (the widest line, crisp), belly and its half-width.
        yt=[(4.2, -0.2), (3.9, 0.06), (3.4, 0.40), (2.95, 0.62), (2.5, 0.70), (2.32, 0.72), (2.02, 0.90),
            (1.6, 1.0), (0.9, 1.02), (0.3, 1.0), (-0.6, 0.92), (-1.6, 0.74), (-2.6, 0.44), (-3.6, 0.32),
            (-5.5, 0.30), (-7.4, 0.30), (-7.9, 0.27)],
        wt=[(4.2, 0.02), (3.6, 0.10), (2.8, 0.19), (2.2, 0.25), (1.7, 0.37), (0.75, 0.37), (0.35, 0.22), (-1.2, 0.20),
            (-2.6, 0.14), (-4.0, 0.08), (-7.4, 0.07), (-7.9, 0.04)],
        yc=[(4.2, -0.22), (3.6, -0.16), (2.6, -0.08), (1.4, -0.02), (0.0, 0.0), (-1.4, 0.02), (-2.6, 0.12),
            (-4.0, 0.16), (-7.4, 0.18), (-7.9, 0.18)],
        wc=[(4.2, 0.03), (3.8, 0.20), (3.2, 0.40), (2.4, 0.58), (1.4, 0.70), (0.75, 0.72), (0.3, 0.62), (-1.2, 0.60),
            (-2.2, 0.42), (-3.2, 0.24), (-4.5, 0.17), (-7.4, 0.13), (-7.9, 0.08)],
        yb=[(4.2, -0.24), (3.8, -0.36), (3.0, -0.52), (2.0, -0.62), (0.5, -0.66), (-1.0, -0.62), (-2.0, -0.42),
            (-3.0, -0.12), (-4.5, 0.0), (-7.4, 0.06), (-7.9, 0.1)],
        wb=[(4.2, 0.02), (3.6, 0.14), (2.6, 0.26), (1.0, 0.34), (-0.8, 0.32), (-2.2, 0.16), (-3.4, 0.08),
            (-7.4, 0.06), (-7.9, 0.04)],
        # Rotor pylon on the spine.
        sp_top=[(0.9, 0.88), (0.5, 1.06), (0.0, 1.15), (-0.6, 1.13), (-1.4, 0.98), (-2.3, 0.68), (-3.0, 0.36)],
        sp_w=[(0.9, 0.14), (0.3, 0.30), (-1.0, 0.31), (-2.3, 0.18), (-3.0, 0.08)],
        # Wing glove (the stub wing root fillet).
        gr=[(0.4, 0.0), (0.12, 0.2), (-1.05, 0.2), (-1.45, 0.0)],
    ))

def _lance_section(t, z):
    yt, yb = t["yt"](z), t["yb"](z)
    sec = skin.Section(skin.poly(skin.chined(yt, t["wt"](z), t["yc"](z), t["wc"](z), yb, t["wb"](z),
                                             r_top=0.07, r_chine=0.035, r_bottom=0.09)),
                       centre=(0.0, (yt + yb) / 2))
    if -3.0 <= z <= 0.9:
        top, w = t["sp_top"](z), t["sp_w"](z)
        if top > yt - 0.02:
            sec.union(skin.poly(skin.box(0.0, (top + yt - 0.12) / 2, w, (top - yt + 0.12) / 2, 0.07, top_w=w * 0.55)),
                      0.12)
    return sec

def outline(t,z):
    # Keep the same number of vertices at every station, including the
    # common sockets. Use fixed heights across the wing root. When the
    # fairing fades out, each row stays on the same side of the chine.
    trace=_lance_section(t,z).trace()
    half=skin.resample(trace,24,.25)
    if -2.08<z<.53:
        y=np.array([.221,.148,.09,.047,.02,-.012,-.052,-.092,-.133,-.19,-.265])
        x=np.interp(y,trace[::-1,1],trace[::-1,0])
        flank=np.column_stack((x,y))
        upper=skin.resample(np.vstack((trace[trace[:,1]>y[0]],flank[0])),9,.25)
        lower=skin.resample(np.vstack((flank[-1],trace[trace[:,1]<y[-1]])),5,.25)
        # resample assumes a complete half and centres its first and last
        # vertex. Replace those two interior endpoints with the flank.
        g=t["gr"](z)
        flank[:,0]+=g*np.array([0,.01,.10,.31,.55,.84,1.09,1.15,.90,.37,0])
        target=np.vstack((upper[:-1],flank,lower[1:]))
        u=min(1.,(.53-z)/.36,(z+2.08)/.47)
        half+=(target-half)*u*u*(3-2*u)
    half=blend_section(half,z,.25)
    return np.vstack((half,half[-2:0:-1]*np.array([-1.,1.])))

def build():
    b=Builder()
    F=4.2
    t = _lance_tracks()
    hull, dark, groove, glass = C("hull"), C("hull_dark"), C("rubber"), C("glass")
    s = skin.Skin(hull).build(None, F - 0.03, -7.9, outline_at=lambda z:outline(t,z), step=0.035,max_gap=.095,
                              nose=(0.0, -0.21, F + 0.02), tail=(0.0, 0.19, -8.02), tolerance=0.003, corner=0.25)

    # Two-tone: dark below the chine, nose to tail.
    chine = skin.sample(t["yc"], F + 0.1, -8.1, 0.08)
    s.paint("side", chine + [(-8.1, -2.0), (F + 0.1, -2.0)], dark)
    # Glass: flush, wraps the roof, set in a dark frame; a frame bar at the step and down the middle.
    canopy = [(3.52, 0.10), (3.0, 0.25), (2.45, 0.33), (2.2, 0.40), (1.02, 0.44), (0.86, 0.50), (0.70, 1.4),
              (3.80, 1.4)]
    s.recess("side", canopy, glass, 0.012, wall=0.02, rim=dark, rim_width=0.04)
    s.band("side", [(2.33, 0.30), (2.13, 1.4)], 0.05, dark)
    # v2 family line: a hull-coloured roof spine and a windscreen post split the glass into framed panes.
    s.band("top", [(0.0, 3.7), (0.0, 0.5)], 0.22, hull, facing=0.3)
    s.band("front", [(0.0, -0.1), (0.0, 1.3)], 0.05, hull, facing=0.3, depth=(2.4, 4.0))
    # Light line along the upper flank, just over the chine.
    s.band("side", [(z, y + 0.06) for z, y in skin.sample(t["yc"], 3.3, -2.2, 0.1)], 0.022, C("neon_cyan"),
           facing=0.3)

    # Panel lines (intentional: structure stations, doors, hatches, cowlings).
    g = dict(swatch=groove, facing=0.25)
    s.groove("side", [(3.30, -0.62), (3.47, 0.06)], **g)                               # nose cone joint
    s.groove("side", [(2.16, 0.40), (2.16, 0.10), (0.92, 0.10), (0.92, 0.44)], **g)    # pilot door
    s.groove("side", [(3.05, 0.22), (3.05, 0.06), (2.42, 0.06), (2.42, 0.30)], **g)    # gunner door
    s.groove("side", skin.round_rect(2.75, -0.30, 0.34, 0.10, 0.03), closed=True, **g)  # avionics bay
    s.groove("side", skin.round_rect(1.45, -0.30, 0.40, 0.10, 0.03), closed=True, **g)
    s.groove("side", [(0.56, -0.70), (0.56, 0.48)], **g)                               # cabin / engine bay
    s.groove("side", [(0.12, 0.50), (-1.95, 0.50)], **g)                               # cowling lower edge
    for z in (-0.55, -1.35):
        s.groove("side", [(z, 0.50), (z, 0.92)], **g)                                   # cowling doors
    s.groove("side", skin.round_rect(-0.45, -0.32, 0.55, 0.12, 0.03), closed=True, **g)  # fuel bay
    s.groove("side", [(-2.25, -0.6), (-2.25, 0.85)], **g)                              # boom joint
    for z in (-4.0, -5.6):
        s.groove("side", [(z, -0.2), (z, 0.6)], swatch=groove, facing=0.2)
    s.groove("side", [(-2.4, 0.21), (-7.3, 0.24)], swatch=groove, facing=0.4)        # boom seam
    s.groove("top", [(0.13, 0.55), (0.13, -2.1)], swatch=groove, facing=0.5)            # spine panel
    s.groove("top", [(0.0, -0.55), (0.13, -0.55)], swatch=groove, facing=0.5)
    s.vents("side", (-2.0, 0.66), (0.26, 0.15), 4, groove, facing=0.3, depth=(0.25, 1.0))
    s.vents("side", (-3.1, 0.20), (0.36, 0.10), 3, groove, facing=0.4)
    from forms.detail import panel_lines
    panel_lines(s, True)
    s.groove('side',skin.round_rect(-2.035,-.057,.52,.216,.06),closed=True,**g)
    s.into(b)
    bm=b.bm
    layer=bm.faces.layers.int.get('swatch')
    for plane in joints:
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
            dist=.00001,plane_co=(0,0,plane),plane_no=(0,0,1),
            clear_outer=plane>0,clear_inner=plane<0)
        edges=[e for e in bm.edges if e.is_boundary and all(abs(v.co.z-plane)<.0001 for v in e.verts)]
        assert edges,plane
        for f in bmesh.ops.holes_fill(bm,edges=edges,sides=0)['faces']:f[layer]=C('gunmetal')
    clean_cuts(bm,layer)
    return bm

def clean_cuts(bm,layer):
    # The colour boundaries cut extra vertices into straight edges. An
    # n-gon fan can then create a zero-area triangle at a cut. Flip its
    # longest diagonal into the neighbouring face of the same colour.
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY')
    bm.normal_update()
    for _ in range(5):
        changed=0
        for f in list(bm.faces):
            if not f.is_valid or len(f.verts)!=3:continue
            e=max(f.edges,key=lambda e:e.calc_length())
            length=e.calc_length()
            if length<.002 or f.calc_area()>.000025*length:continue
            if not e.is_manifold:continue
            other=next(face for face in e.link_faces if face!=f)
            if other[layer]!=f[layer] or len(other.verts)!=3:continue
            loop=next(l for l in other.loops if l.edge==e)
            a,c=loop.vert,loop.link_loop_next.vert
            b=next(v for v in f.verts if v not in (a,c))
            d=next(v for v in other.verts if v not in (a,c))
            if b==d or bm.edges.get((b,d)):continue
            n=(c.co-a.co).cross(d.co-a.co)
            if n.length<.000001:continue
            n.normalize()
            if min((b.co-a.co).cross(d.co-a.co).dot(n),
                   (c.co-b.co).cross(d.co-b.co).dot(n))<.0000002:continue
            role=f[layer]
            bm.edges.remove(e)
            for tri in ((a,b,d),(b,c,d)):
                bm.faces.new(tri)[layer]=role
            changed+=1
        if not changed:break
    bm.normal_update()
    assert all(e.is_manifold for e in bm.edges)
