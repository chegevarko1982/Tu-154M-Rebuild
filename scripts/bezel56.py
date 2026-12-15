"""Run in Blender 5.3.1 on v055. Use -- trial for frequency meter only."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
host=d[2122]
ref=bpy.data.objects['V115 • Bezel 96']
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v055' and not host.modifiers
targets=[(1674,1,'Hz115'),(1678,673,'A115')]
full=sys.argv[-1]=='panel'
if full:
 targets.extend([(1702,337,'V36'),(1720,505,'V27'),(1722,985,'A27 L'),(1724,1153,'A27 R')])
trial=sys.argv[-1]=='trial'
if trial: targets=targets[:1]
# Same cross-section as the accepted rim, sampled at 72 angular positions.
N=72
profile=[ref.data.vertices[i].co.copy() for i in range(0,len(ref.data.vertices),96)]
assert len(profile)==11
verts=[(p.x,p.y*math.cos(j*math.tau/N),p.y*math.sin(j*math.tau/N)) for p in profile for j in range(N)]
faces=[]
for k in range(len(profile)-1):
 for j in range(N):
  a=k*N+j;b=k*N+(j+1)%N
  faces.append((a,b,b+N,a+N))
mesh=bpy.data.meshes.new('FE • Rim 72')
mesh.from_pydata(verts,[],faces);mesh.update()
assert not mesh.validate()
mesh.materials.append(ref.data.materials[0])
for f in mesh.polygons:f.use_smooth=True
group=bpy.data.node_groups.new('FE • Original rims','GeometryNodeTree')
for io in ['INPUT','OUTPUT']:group.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
def node(kind,x,y):
 n=group.nodes.new(kind);n.location=(x,y);return n
link=group.links.new
geo=node('NodeGroupInput',-200,200).outputs[0]
attr=node('GeometryNodeInputNamedAttribute',-800,0)
attr.data_type='INT';attr.inputs['Name'].default_value='source_triangle'
ids=host.data.attributes['source_triangle'].data
expected={t.value for t in ids}
for i,(idx,start,label) in enumerate(targets):
 center=d[idx].matrix_world.translation
 local=ref.matrix_world.inverted()@host.matrix_world
 offset=ref.matrix_world.inverted()@center
 removed=set(range(start,start+144))
 assert removed<=expected
 for p,t in zip(host.data.polygons,ids):
  if t.value in removed:
   for j in p.vertices:
    x,y,z=local@host.data.vertices[j].co-offset
    assert .0171<math.hypot(y,z)<(.0205 if idx==1702 else .0202) and -.0008<x<.0049
 expected-=removed
 rim=bpy.data.objects.new(label+' • Bezel 72',mesh)
 ref.users_collection[0].objects.link(rim)
 rim.parent=ref.parent;rim.matrix_basis=ref.matrix_basis.copy()
 rim.location=ref.parent.matrix_world.inverted()@center
 rim['replaces']=f'2122:{start}-{start+143}'
 both=node('FunctionNodeBooleanMath',-220,-400*i);both.operation='AND'
 for j,(op,value) in enumerate([('GREATER_EQUAL',start),('LESS_THAN',start+144)]):
  test=node('FunctionNodeCompare',-520+160*j,-400*i-100*j)
  test.data_type='INT';test.operation=op
  link(attr.outputs[0],test.inputs['A']);test.inputs['B'].default_value=value
  link(test.outputs[0],both.inputs[j])
 delete=node('GeometryNodeDeleteGeometry',200*i,220);delete.domain='FACE';delete.mode='ALL'
 link(geo,delete.inputs[0]);link(both.outputs[0],delete.inputs[1]);geo=delete.outputs[0]
link(geo,node('NodeGroupOutput',200*len(targets)+60,220).inputs[0])
host.modifiers.new('FE • Hide original rims','NODES').node_group=group
bpy.context.view_layer.update()
m=host.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
assert len(m.polygons)==len(expected) and {t.value for t in m.attributes['source_triangle'].data}==expected
print('Verified remaining faces',len(expected))
if not trial:
 out=Path.cwd()/'outputs'/('Tu154M_FE_v057.blend' if full else 'Tu154M_FE_v056.blend')
 assert not out.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)

