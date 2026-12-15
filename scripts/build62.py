"""Open v061, run from root. The upper cards are in front of the needles and behind glass."""
from pathlib import Path
import bpy,sys
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
out=Path.cwd()/'outputs'
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v061'
old=bpy.data.images['FE_scales61.png']
img=bpy.data.images.load(str(out/'FE_scales62.png'));img.pack()
old.user_remap(img)
badge=bpy.data.materials['V115 • Badge'].copy();badge.name='FE • Hz A V'
nt=badge.node_tree
tex=nt.nodes['Image Texture'];tex.image=img
nt.nodes.remove(nt.nodes['Vector Math'])
nt.nodes['UV Map'].uv_map='TEXCOORD_0'
nt.links.new(nt.nodes['UV Map'].outputs[0],tex.inputs[0]);nt.nodes.active=tex
ref=s.objects['V115 • V']
for j,(i,radius,label) in enumerate([(1674,7.53,'Hz'),(1678,7.11,'A'),(1702,7.05,'V')]):
 if i==1702:o=s.objects['FE1702 • Cap']
 else:
  o=ref.copy();o.name=f'FE{i} • {label}';ref.users_collection[0].objects.link(o)
  if 'replaces' in o:del o['replaces']
  o.location=ref.location+ref.parent.matrix_world.inverted().to_3x3()@(d[i].matrix_world.translation-d[1676].matrix_world.translation)
 o.data=ref.data.copy();m=o.data;m.name='FE • '+label+' disk';m.materials[0]=badge
 o.scale.y=o.scale.z=radius/7.28
 for layer in m.uv_layers:
  for loop in m.loops:
   x,y,z=m.vertices[loop.vertex_index].co
   layer.data[loop.index].uv=((j+1.5-z/.00728*100/220)/4,(.5+y/.00728*100/220)/2)
 m.update()
bpy.context.view_layer.update()
if sys.argv[-1]!='trial':
 dest=out/'Tu154M_FE_v062.blend'
 assert not dest.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
