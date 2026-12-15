"""Blender 5.3.1, open v057 and run after extract58.py and vector58.py."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v057'
trial=sys.argv[-1]=='trial'
info=json.loads(Path('work/dials58.json').read_text())
targets=[1674] if trial else [1674,1678,1702,1720,1722,1724]
exec(compile(Path('scripts/screws58.py').read_text(encoding='utf-8-sig'),'screws58.py','exec'),{'screw_targets':targets})
m=d[2122].data
mat=bpy.data.materials['V115 • Printed scale'].copy();mat.name='FE • Electrical scales'
nt=mat.node_tree;tex=nt.nodes['Image Texture']
tex.image=bpy.data.images.load(str(Path.cwd()/'outputs/FE_scales58.png'));tex.image.pack()
nt.nodes.remove(nt.nodes['Vector Math'])
uv=nt.nodes['UV Map'];uv.uv_map='FE_Scales';nt.links.new(uv.outputs[0],tex.inputs[0]);nt.nodes.active=tex
m.materials.append(mat)
preview=m.uv_layers['LayoutPreview']
layer=m.uv_layers.new(name='FE_Scales',do_init=False)
preview=m.uv_layers['LayoutPreview']
for j,i in enumerate(targets):
 start,M=info[str(i)];x,y=map(round,M[2])
 tile=min(j,4)
 faces=[p for p,t in zip(m.polygons,m.attributes['source_triangle'].data) if start<=t.value<start+24]
 assert len(faces)==24
 for p in faces:
  p.material_index=len(m.materials)-1
  for k in p.loop_indices:
   u,v=m.uv_layers['TEXCOORD_0'].data[k].uv
   a=(u*4096-x+122)/244;b=((1-v)*4096-y+122)/244
   assert 0<a<1 and 0<b<1
   preview.data[k].uv=layer.data[k].uv=((tile%4+a)/4,1-(tile//4+b)/2)
preview.active=True;m.uv_layers['TEXCOORD_0'].active_render=True;m.update()
ref=bpy.data.objects['V115 • Glass']
coll=ref.users_collection[0]
def copy_at(src,i,name):
 obj=src.copy();obj.name=f'FE{i} • {name}';coll.objects.link(obj)
 obj.location=src.location+src.parent.matrix_world.inverted().to_3x3()@(d[i].matrix_world.translation-d[1676].matrix_world.translation)
 if 'replaces' in obj:del obj['replaces']
 return obj
# Share clean optical properties, leave the original fingerprint unique.
glass=ref.data.copy();glass.name='FE • Lens'
clean=glass.materials[0].copy();clean.name='FE • Clear optical glass';glass.materials[0]=clean
for node in list(clean.node_tree.nodes):
 if node.type not in ('OUTPUT_MATERIAL','ADD_SHADER','BSDF_TRANSPARENT','BSDF_GLOSSY','BSDF_ANISOTROPIC'):
  clean.node_tree.nodes.remove(node)
for i in targets:
 lens=copy_at(ref,i,'Glass');lens.data=glass
if not trial:
 # Keep four original 24-sided caps intact in the source mesh but out of the evaluated scene.
 host=d[2345];assert not host.modifiers
 ng=bpy.data.node_groups.new('FE • Hide legacy caps','GeometryNodeTree')
 for io in ['INPUT','OUTPUT']:ng.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 def node(kind,x,y):
  n=ng.nodes.new(kind);n.location=(x,y);return n
 link=ng.links.new
 attr=node('GeometryNodeInputNamedAttribute',-540,0);attr.data_type='INT';attr.inputs['Name'].default_value='source_triangle'
 both=node('FunctionNodeBooleanMath',-100,0);both.operation='AND'
 for j,(op,value) in enumerate([('GREATER_EQUAL',4),('LESS_THAN',100)]):
  t=node('FunctionNodeCompare',-320,-215*j);t.data_type='INT';t.operation=op
  link(attr.outputs[0],t.inputs['A']);t.inputs['B'].default_value=value;link(t.outputs[0],both.inputs[j])
 delete=node('GeometryNodeDeleteGeometry',110,170);delete.domain='FACE';delete.mode='ALL'
 link(node('NodeGroupInput',-100,180).outputs[0],delete.inputs[0]);link(both.outputs[0],delete.inputs[1]);link(delete.outputs[0],node('NodeGroupOutput',330,170).inputs[0])
 host.modifiers.new('FE • Hide original caps','NODES').node_group=ng
 badge=bpy.data.objects['V115 • V']
 blank=badge.data.copy();blank.name='FE • Unmarked cap'
 for uv in list(blank.uv_layers):blank.uv_layers.remove(uv)
 dark=bpy.data.materials.new('FE • Cap enamel');dark.use_nodes=True
 pr=dark.node_tree.nodes['Principled BSDF']
 dark.diffuse_color=(.01298,.01298,.01298,1);pr.inputs['Base Color'].default_value=dark.diffuse_color
 pr.inputs['Roughness'].default_value=.62;pr.inputs['IOR'].default_value=1.28
 blank.materials[0]=dark
 for j,i in enumerate(targets[2:]):
  obj=copy_at(badge,i,'Cap')
  if j:obj.data=blank
  obj['replaces']=f'2345:{4+j*24}-{27+j*24}'
 # V x10 photograph: short brass boss and radiused black cover behind the lens.
 import math
 cap=s.objects['FE1720 • Cap']
 cap.location=cap.parent.matrix_world.inverted()@d[1720].matrix_world.translation
 profile=[(.38,6.54),(.99,6.54),(1.05,6.68),(1.05,7.14),(1.16,7.28),(1.86,7.28),(2.09,7.17),(2.21,6.88),(2.26,6.42)]
 n=64
 verts=[(.001*x,.001*r*math.cos(j*math.tau/n),.001*r*math.sin(j*math.tau/n)) for x,r in profile for j in range(n)]
 faces=[]
 for k in range(len(profile)-1):
  for j in range(n):
   a=k*n+j;b=k*n+(j+1)%n;faces.append((a,b,b+n,a+n))
 faces.append(tuple(range(len(verts)-n,len(verts))))
 mesh=bpy.data.meshes.new('V27 • Cap and collar');mesh.from_pydata(verts,[],faces);mesh.update();assert not mesh.validate()
 brass=bpy.data.materials.new('V27 • Brass');brass.use_nodes=True
 pr=brass.node_tree.nodes['Principled BSDF']
 brass.diffuse_color=(.42,.235,.056,1);pr.inputs['Base Color'].default_value=brass.diffuse_color
 pr.inputs['Metallic'].default_value=.94;pr.inputs['Roughness'].default_value=.39
 mesh.materials.append(dark);mesh.materials.append(brass)
 for p in mesh.polygons:
  p.material_index=int(p.index<2*n);p.use_smooth=p.index<len(faces)-1
 cap.data=mesh;cap['test_depth_mm']=2.26
bpy.context.view_layer.update()
for i in targets:
 obj=s.objects[f'FE{i} • Glass']
 c=d[i].matrix_world.translation
 def depth(o):return ((o.matrix_world@o.data.vertices[0].co).x-c.x)*1000
 print(i,'lens',depth(obj),'mm')
 assert 3.29<depth(obj)<3.33
 if i==1720:assert .36<depth(s.objects['FE1720 • Cap'])<.40
 elif i>=1702:assert .68<depth(s.objects[f'FE{i} • Cap'])<.72
if not trial:
 out=Path.cwd()/'outputs/Tu154M_FE_v058.blend'
 assert not out.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
