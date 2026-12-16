from pathlib import Path
import bpy,math,numpy as np,sys,json
from mathutils import Vector,Matrix,Quaternion
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
ids=[1680,1682,1692,1694,1696,1698,1706,1708,1710,1712,1714,1732,1736,1738,1740,1742,1744,1746]
guards={1698,1712,1714,1732}
def parts(i):
 return (s.objects[f'FE70 • {i} lever'],s.objects[f'FE76 • {i} sphere'],s.objects[f'FE70 • {i} mount'])

assert Path(bpy.data.filepath).stem=='Tu154M_FE_v093'
trial=sys.argv[-1]=='trial'
# Preserve raised plates. Use the same satin enamel on their returns.
shell=d[2392].data
for j in (842,902,904,936,966,990,992,1002):
 for p in shell.polygons[j:j+2]:
  assert not shell.attributes['fe76_cut'].data[p.index].value and p.material_index==0
  p.material_index=1
  for k in p.loop_indices:
   x,y,z=(d[2392].matrix_world@shell.vertices[shell.loops[k].vertex_index].co)*1000
   assert -77<x<-74 and -461<y<-329 and -316<z<-273
   # Use a clean painted strip inside each plate, avoid wrapping labels round the edge.
   u=(-456 if y<-400 else -376)+(x+76.6)
   v=-309.2+.06*(y+459)+.11*(z+314)
   shell.uv_layers['FE84_Panel'].data[k].uv=((23+(3.072*(u+585.84)+7.4)*3920/840)/4096,1-(23+(3.072*(43.36-v)+10)*4050/1152)/4096)
for i in [2154,2268]:
 cap=s.objects[f'SLM61 • {i}'];lens=d[i]
 offset=Vector((0,0,.004))
 assert lens.data.users==1
 cap.location+=cap.parent.matrix_world.to_3x3().inverted()@offset
 lens.data.transform(Matrix.Translation(lens.matrix_world.to_3x3().inverted()@offset))
ref=parts(1680)[1].data
seen=set()
for i in ids[:2] if trial else ids:
 l,b,m=parts(i)
 # Align shaft with original rotation axis, retaining tip centre and total length.
 if l.data.name not in seen:
  seen.add(l.data.name)
  for v in l.data.vertices[:24]:
   v.co.x=-.00352;v.co.y*=.69;v.co.z*=.69
 R=l.matrix_basis.to_3x3()
 tip=l.location+R@Vector((.02168,0,0))
 angle=math.atan2(tip.y,tip.x)
 l.rotation_mode='QUATERNION'
 l.rotation_quaternion=Quaternion((0,0,1),angle)
 l.location=tip-l.rotation_quaternion@Vector((.02168,0,0))
 # The ball is rotationally symmetric. Its centre belongs to the socket.
 b.parent=m.parent;b.data=ref
 b.matrix_basis=m.parent.matrix_world.inverted()@Matrix.Translation(m.matrix_world.translation+Vector((.00103,0,0)))
bpy.context.view_layer.update()
for k in ('ALBD','COMP'):
 old=bpy.data.images['FE_panel_v089_'+k+'.png']
 img=bpy.data.images.load(str(Path.cwd()/('outputs/FE_panel_v095_'+k+'.png')))
 img.colorspace_settings.name=old.colorspace_settings.name;img.pack();old.user_remap(img)
 if not old.users:bpy.data.images.remove(old)
for name,metal,gloss in [('FE76 • Burnished steel',.92,.8),('GEN • Exposed rim',.98,.77),('FE78 • Satin grey',.64,.94),('FE83 • Oxide',.66,.86),('FE70 • Mount',.87,.78)]:
 nt=bpy.data.materials[name].node_tree;bs=nt.nodes['Principled BSDF']
 bs.inputs['Metallic'].default_value=metal
 r=bs.inputs['Roughness'];mul=nt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY'
 mul.inputs[1].default_value=gloss
 nt.links.new(r.links[0].from_socket,mul.inputs[0]);nt.links.new(mul.outputs[0],r)
bs=bpy.data.materials['FE78 • Backplate'].node_tree.nodes['Principled BSDF']
bs.inputs['Metallic'].default_value=.84;bs.inputs['Roughness'].default_value=.34
for module in ['optics95','caps95']:
 exec(Path('scripts/'+module+'.py').read_text(encoding='utf-8-sig'))
if trial:exec(Path('scripts/render95.py').read_text(encoding='utf-8-sig'))
else:
 target=Path.cwd()/'outputs/Tu154M_FE_v095.blend'
 assert not target.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
