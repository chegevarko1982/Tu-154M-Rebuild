"""Refine only the 27 V instruments from the two supplied photographs."""
from pathlib import Path
import math,bpy
from mathutils import Vector
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v058'
dark=bpy.data.materials['FE • Cap enamel']
dark.diffuse_color=(.0036,.0039,.0042,1)
pr=dark.node_tree.nodes['Principled BSDF']
pr.inputs['Base Color'].default_value=dark.diffuse_color
pr.inputs['Roughness'].default_value=.53
head=s.objects['V115 • Screw 2']
metal=dark.copy();metal.name='FE • Recessed fasteners'
metal.diffuse_color=(.025,.024,.022,1)
pr=metal.node_tree.nodes['Principled BSDF']
pr.inputs['Base Color'].default_value=metal.diffuse_color
pr.inputs['Roughness'].default_value=.51;pr.inputs['Metallic'].default_value=.68;pr.inputs['IOR'].default_value=1.46
for idx in (1720,1722,1724):
 s.objects[f'FE{idx} • Cap'].scale=(1,6.40/7.28,6.40/7.28)
for idx,marks in [(1674,[(51,194,61),(189,195,82)]),(1676,[(53,195,66),(190,195,78)]),(1678,[(53,194,61),(191,194,82)]),(1702,[(54,194,61),(190,194,82)]),(1720,[(79.5,168,26),(176,128,80)]),(1722,[(79,163,32),(172,137,15)]),(1724,[(79,163,32),(172,137,15)])]:
 for k,(u,v,angle) in enumerate(marks,1):
  o=bpy.data.objects.new(f'FE{idx} • Dial screw {k}',head.data)
  head.users_collection[0].objects.link(o);o.parent=head.parent
  # Atlas right is negative local Z, down is negative local Y.
  loc=Vector((-.000746,(122-v)/6450,(122-u)/6450))
  if idx<1720:
   factor=.01518/math.hypot(loc.y,loc.z)
   loc.y*=factor;loc.z*=factor
  o.location=o.parent.matrix_world.inverted()@d[idx].matrix_world.translation+loc
  o.rotation_euler.x=math.radians(angle);o.scale=(.245,.48,.48)
  o.material_slots[0].link='OBJECT';o.material_slots[0].material=metal
  assert .0080<math.hypot(loc.y,loc.z)<.01520
bpy.context.view_layer.update()
for i in [1674,1676,1678,1702,1720,1722,1724]:
 c=d[i].matrix_world.translation
 needle=min((d[i].matrix_world@v.co-c).x for v in d[i].data.vertices)
 for k in [1,2]:
  o=s.objects[f'FE{i} • Dial screw {k}']
  x=[(o.matrix_world@v.co-c).x for v in o.data.vertices]
  assert min(x)<-.00071<max(x) and needle-max(x)>.0003
  print(i,k,'needle gap mm',round(1000*(needle-max(x)),3))
assert head.active_material.name=='V115 • Painted steel'
out=Path.cwd()/'outputs/Tu154M_FE_v059.blend'
assert not out.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
