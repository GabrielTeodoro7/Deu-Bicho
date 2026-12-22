"""blender -b -P Art/check_models.py -- /path/to/exports"""
import bpy as b
import sys
from pathlib import Path
from math import isfinite
out=Path(sys.argv[-1])
files=list(out.glob('*.glb'))
assert len(files)==28
for f in sorted(files):
    dims=[]
    for ext in ['glb','fbx']:
        b.ops.wm.read_factory_settings(use_empty=True)
        p=str(f.with_suffix('.'+ext))
        if ext=='glb': b.ops.import_scene.gltf(filepath=p,disable_bone_shape=True)
        else:b.ops.import_scene.fbx(filepath=p)
        objects=list(b.context.scene.objects)
        mesh,=[o for o in objects if o.type=='MESH']
        assert mesh.data.polygons and mesh.data.materials
        assert all(isfinite(a) and a>0 for a in mesh.dimensions)
        dims.append(mesh.dimensions.copy())
        if f.stem in ['Guaxinim','Fiscal','Socorrista','Tecnico','Batedor']:
            rig,=[o for o in objects if o.type=='ARMATURE']
            assert len(rig.data.bones)>=13 and rig.animation_data
            assert all(v.groups for v in mesh.data.vertices)
            def position(frame):
                b.context.scene.frame_set(frame)
                return rig.pose.bones['head'].matrix.copy()
            assert position(1)!=position(19)
    print('CHECK',f.stem,*[tuple(round(x,3) for x in a) for a in dims],flush=True)
    assert (dims[0]-dims[1]).length<.02
print('PASS')
