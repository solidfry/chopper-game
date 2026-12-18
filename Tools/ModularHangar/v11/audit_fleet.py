"""Apply the PartForge 15 mm island test to assembled modular aircraft in Unity space."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import bpy
import bmesh
from mathutils import Matrix

HERE = Path(__file__).resolve().parent
SCENES = HERE.parent/'v12' if '--v12' in sys.argv else HERE
sys.path.insert(0,str(HERE.parents[1]/'PartForge'))
sys.dont_write_bytecode=True
from partforge import audit

# The modular authoring files have Blender axes (-forward, right, up).
TO_UNITY = Matrix(((0,1,0,0),(0,0,1,0),(-1,0,0,0),(0,0,0,1)))
results = {}
for cls in ('scout','gunship','assault','lifter'):
    kit = json.loads((HERE/'kits'/cls/'manifest.json').read_text())
    bpy.ops.wm.open_mainfile(filepath=str(SCENES/(cls+'.blend')),load_ui=False)
    bpy.context.view_layer.update()
    for row,preset in enumerate(p for p in kit['presets'] if p['group']=='Factory'):
        group = bpy.data.collections[preset['name']]
        for variant in (['factory','glass'] if row==2 else ['factory']):
            parts = dict(preset['build'])
            if variant=='glass':
                parts['cab']=kit['slots'][1]['parts'][4]['id']
            mesh=bmesh.new()
            for obj in group.objects:
                if obj.type!='MESH' or obj.get('partId') not in parts.values():
                    continue
                start=len(mesh.verts)
                mesh.from_mesh(obj.data)
                # Hidden alternate cabs do not get an evaluated matrix_world.
                world=obj.parent.matrix_world @ obj.matrix_parent_inverse @ obj.matrix_basis
                matrix=TO_UNITY @ Matrix.Translation((0,-18*row,0)) @ world
                bmesh.ops.transform(mesh,matrix=matrix,verts=mesh.verts[start:])
            mesh.normal_update()
            model=SimpleNamespace(builder=SimpleNamespace(bm=mesh),kind='module')
            problems=audit.check(model)
            mesh.free()
            label=preset['name']+' '+variant
            results[label]=problems
            print(label,len(problems),'disconnected groups',flush=True)
            for line in problems[:6]:
                print(line,flush=True)
(SCENES/'fit.json').write_text(json.dumps(results,indent=2)+'\n')
assert len(results)==20 and not any(results.values()),'See fit.json for disconnected components'
