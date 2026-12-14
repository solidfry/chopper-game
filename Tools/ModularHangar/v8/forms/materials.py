"""Part-local material roles and manufacturer defaults."""
import bpy

FORMS={
    'Corvid':dict(corner_segments=1,loft_smooth=1,edge_radius=.019,sharp_angle=31,
                  box_rounding=.14,box_min=.08),
    'Vanta':dict(corner_segments=4,loft_smooth=2,curve_detail=1.5,edge_radius=.026,
                 sharp_angle=36,box_rounding=.28,box_min=.08),
    'Arcus':dict(corner_segments=5,loft_smooth=3,edge_radius=.025,sharp_angle=40,
                 box_rounding=.4,box_min=.05,skin_half=2/3,skin_tolerance=2),
    'Switchyard':dict(corner_segments=1,loft_smooth=1,edge_radius=.014,sharp_angle=32,
                      box_rounding=.12,box_min=.09,curve_detail=1.15,skin_half=4/3)
}

# Basecoat, lower armour, signature line and glass are kept separate.
COATS={'Corvid':['657260','293537','ffc153','133237'],
       'Vanta':['303641','161e26','edbc55','0b1a20'],'Arcus':['d4ddea','1e2446','78edff','151834'],
       'Switchyard':['515d55','30393a','bc905e','101e22']}
ROLES=dict(hull='shell',hull_dark='dark',steel='metal',bare='metal',gunmetal='trim',
           carbon='joint',rubber='rubber',glass='glass',neon_cyan='paint',sodium='hot',
           warning='red',neon_green='green',primer='primer',exhaust='black',soot='black',hazard='paint')
COLORS=dict(shell='dde3f0',dark='202638',paint='78edff',glass='141a29',
            rubber='0e141d',joint='181f26',trim='3b444b',metal='818b92',black='070b0d',
            hot='ffc883',red='ff4437',green='61edca',primer='834f39')
NAMES=list(COLORS)


def C(name):
    return NAMES.index(ROLES.get(name,name))


def materials(brand):
    result=[]
    colors=dict(COLORS)
    colors.update(zip(['shell','dark','paint','glass'],COATS[brand]))
    for name,hexcode in colors.items():
        m=bpy.data.materials.new(brand+'_'+name)
        m['role']=name
        m.diffuse_color=[(v/255)**2.2 for v in bytes.fromhex(hexcode)]+[1]
        m.metallic={'metal':.8,'trim':.52,'glass':.24,'rubber':0}.get(name,.2)
        m.roughness={'metal':.32,'glass':.16,'trim':.41,'rubber':.89}.get(name,.54 if brand=='Arcus' else .67)
        result.append(m)
    return result

