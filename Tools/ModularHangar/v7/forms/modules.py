"""Assemble removable rotor heads in the continuous skin coordinate system."""
from mathutils import Vector
from .geo import rot_y
from . import mechanical

def add_heads(b,arc,decks):
    for y,z,count,radius,chord,angle in decks:
        head=mechanical.rotor('',[],count,radius,chord,'neon_cyan' if arc else 'hazard')
        remap={v:b.bm.verts.new(rot_y(angle)@v.co + Vector((0,y,z))) for v in head.bm.verts}
        for f in head.bm.faces:b._face([remap[v] for v in f.verts],f[head.swatch])
        head.bm.free()
    return b
