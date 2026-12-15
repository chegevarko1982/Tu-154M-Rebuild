from pathlib import Path
from mathutils import Matrix
exec(Path('scripts/render74.py').read_text(encoding='utf-8-sig').split("shot('detail'")[0])
r.resolution_x=456;r.resolution_y=170
cam.data.type='ORTHO';cam.data.ortho_scale=.023
for i in ids:
 o=s.objects[f'FE73 • {i} handle']
 c=o.matrix_world@Vector((.012,.013,0))
 view=Vector((.94,.5,.12)).normalized()
 up=view.cross(Vector((0,1,0))).normalized()
 right=up.cross(view)
 rot=Matrix((right,up,view)).transposed()
 cam.matrix_world=o.matrix_world@rot.to_4x4()
 cam.location=c+o.matrix_world.to_3x3()@view*.09
 r.filepath=str(Path.cwd()/f'work/index74_{i}.png')
 bpy.ops.render.render(write_still=True)
