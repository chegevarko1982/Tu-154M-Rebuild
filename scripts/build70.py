from pathlib import Path
import math,bpy,numpy as np,sys
from mathutils import Matrix,Vector
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v069'
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
trial=sys.argv[-1]=='trial'
def metal(name,color,met,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
 p=m.node_tree.nodes['Principled BSDF']
 p.inputs['Base Color'].default_value=m.diffuse_color
 p.inputs['Metallic'].default_value=met;p.inputs['Roughness'].default_value=rough
 return m
steel=metal('FE70 • Lever satin',(.31,.36,.38),.68,.31)
chrome=metal('FE70 • Polished ends',(.49,.52,.53),.88,.21)
washer=metal('FE70 • Mount',(.235,.198,.136),.7,.42)
dark=metal('FE70 • Socket',(.043,.047,.045),.6,.38)
def turn(name,profile,mats,n=24):
 v=[];f=[];ids=[]
 for k,(x,r,mi) in enumerate(profile):
  for j in range(n):
   a=math.tau*j/n
   v.append((x*.001,r*math.cos(a)*.001,r*math.sin(a)*.001))
   if k:
    a=(k-1)*n+j;b=(k-1)*n+(j+1)%n;f.append((a,b,b+n,a+n));ids.append(mi)
 f.append(tuple(range(len(v)-n,len(v))));ids.append(mi)
 if 'Pin' in name:f.append(tuple(reversed(range(n))));ids.append(mi)
 m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update();assert not m.validate()
 for mat in mats:m.materials.append(mat)
 for p,idx in zip(m.polygons,ids):
  p.material_index=idx;p.use_smooth=len(p.vertices)==4 and abs(profile[p.index//n][0]-profile[p.index//n+1][0])>.01
 return m
lever=turn('FE70 • Toggle',[(-2.2,2.7,1),(0,3.54,1),(1.6,3.26,1),(2.65,2.64,1),(3.1,2.37,1),(19.93,2.54,0),(20.55,2.51,0),(20.94,2.39,1),(21.33,1.98,1),(21.58,1.24,1),(21.68,.46,1)],[steel,chrome])
mount=turn('FE70 • Washer',[(-.4,7.13,0),(.56,7.13,0),(.82,6.87,0),(.84,5.08,0),(1.08,4.87,1),(1.67,4.72,1),(1.87,4.36,1),(1.78,4.08,1),(.48,3.89,2),(.46,2.52,2)],[washer,chrome,dark],32)
# Recess the socket floor so it cannot cover the moving ball.
pin=turn('FE70 • Pin',[(-8.68,1.22,0),(-8.52,1.56,0),(8.52,1.56,0),(8.75,1.32,0),(8.8,.85,0)],[washer],16)
paint=d[1716].active_material.copy();paint.name='FE70 • Enamel'
nt=paint.node_tree;pr=nt.nodes['Principled BSDF'];src=pr.inputs['Base Color'].links[0].from_socket
mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(.35,.76,.87,1)
mix.location=(-300,450);nt.links.new(src,mix.inputs[1]);nt.links.new(mix.outputs[0],pr.inputs['Base Color'])
pr.inputs['Roughness'].default_value=.47;pr.inputs['Metallic'].default_value=.17
def add(label,mesh,parent,mat):
 obj=bpy.data.objects.new('FE70 • '+str(i)+' '+label,mesh)
 o.users_collection[0].objects.link(obj);obj.parent=parent;obj.matrix_basis=mat;obj['visual_for']=i
 return obj
def orig(o):
 # Retain exact original interaction meshes. Blender visibility only.
 o.hide_render=True;o.hide_set(True)
targets=[1680,1682,1692,1694,1696,1698,1706,1708,1710,1712,1714,1732,1736,1738,1740,1742,1744,1746,1700,1716,1718,1734]
for i in targets:
 if trial and i not in (1708,1712,1718,1692):continue
 o=d[i];p=o.parent;assert p==d[i+1]
 v=np.array([o.matrix_local@x.co for x in o.data.vertices])*1000
 if i in (1700,1716,1718,1734):
  m=o.data.copy();m.name='FE70 • Cover '+str(i);m.materials[0]=paint
  cap=add('cover',m,p,o.matrix_local.copy())
  weld=cap.modifiers.new('Join seams','WELD');weld.merge_threshold=.000015
  bev=cap.modifiers.new('Folded edge','BEVEL');bev.width=.00035;bev.segments=3;bev.limit_method='ANGLE';bev.angle_limit=.49;bev.harden_normals=True
  wn=cap.modifiers.new('Face normals','WEIGHTED_NORMAL');wn.keep_sharp=True
  z=(v[:,2].max()+v[:,2].min())*.0005
  add('pivot',pin,p,Matrix.Translation((0,0,z))@Matrix.Rotation(-math.pi/2,4,'Y'))
 else:
  angle=40 if i in (1698,1712,1714,1732) else 0
  R=Matrix.Rotation(math.radians(angle),3,'Z')
  a=v@np.array(R).T
  offset=(a.min(0)+a.max(0))*.0005
  offset[0]=a[:,0].max()*.001-.02168
  add('lever',lever,p,R.inverted().to_4x4()@Matrix.Translation(Vector(offset)))
  base=p.matrix_world.translation.copy()
  base.x=-.076394 if i<1740 else -.0749
  base.y-=float(offset[2])
  add('mount',mount,p.parent,p.parent.matrix_world.inverted()@Matrix.Translation(base))
 orig(o)
bpy.context.view_layer.update()
if trial:exec(Path('scripts/render70.py').read_text(encoding='utf-8-sig'))
else:
 dest=Path.cwd()/'outputs/Tu154M_FE_v070.blend'
 assert not dest.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
