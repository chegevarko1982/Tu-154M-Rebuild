import bpy,math
from pathlib import Path
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v070'
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
def vis(i,t):return s.objects[f'FE70 • {i} {t}']
for cap,tog in [(1700,1698),(1716,1714),(1718,1712),(1734,1732)]:
 cover=vis(cap,'cover')
 for v in cover.data.vertices:
  if v.co.x>.008 and v.co.y<-.01:v.co.x+=.0025 if cap==1700 else .00135
 cover.data.update()
 mount=vis(tog,'mount')
 mount.scale.y*=.60;mount.scale.z*=.60

c=d[1701].constraints.new('LIMIT_ROTATION')
c.name='FE • 115V cover clearance'
c.owner_space='LOCAL';c.use_limit_z=True;c.min_z=-math.pi;c.max_z=math.radians(65)
bpy.context.view_layer.update()
dest=Path.cwd()/'outputs/Tu154M_FE_v072.blend'
assert not dest.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)

