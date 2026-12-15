"""Shared visible SLM-61 assembly. Load v067. -- trial tests NPK in memory."""
import bpy,numpy as np,sys
from mathutils import Vector
from pathlib import Path
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v067'
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
trial=sys.argv[-1]=='trial'
targets=[2266,2267] if trial else [2154,*range(2249,2262),*range(2265,2269)]
host=d[2155];mesh=host.data
def coords(o):
 return np.array([o.matrix_world@v.co for v in o.data.vertices],float)*1000
f=np.array([p.vertices[:] for p in mesh.polygons])
ids=np.array([t.value for t in mesh.attributes['source_triangle'].data])
positions=coords(host)[f]
def evaluated_ids():
 ev=host.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 return {t.value for t in ev.attributes['source_triangle'].data}
before=evaluated_ids();exclude=set()
master=s.objects['GEN1 • Barrel']
def housing(guard):
 import math
 n=32
 # Sample the original v067 profile. Recess rear sides below the four guard brackets.
 profile=[0,1,2,3,5,6,7,8,9,10,12,13,15,16,17,19]
 if guard:profile.insert(6,6.8)
 verts=[];faces=[]
 for k in profile:
  x,r,_=master.data.vertices[int(k)*48].co
  if k==6.8:x+=.00385
  for j in range(n):
   a=math.tau*j/n
   z=r*math.sin(a)
   if guard and k<7:z=max(-.00427,min(.00427,z))
   verts.append((x,r*math.cos(a),z))
 for k in range(len(profile)-1):
  for j in range(n):
   a=k*n+j;b=k*n+(j+1)%n;faces.append((a,b,b+n,a+n))
 m=bpy.data.meshes.new('SLM61 • Guard relief' if guard else 'SLM61 • Panel')
 m.from_pydata(verts,[],faces);m.update();assert not m.validate()
 for mat in master.data.materials:m.materials.append(mat)
 uv=m.uv_layers.new(name='TEXCOORD_0')
 for p in m.polygons:
  k,j=divmod(p.index,n);q=profile[k]
  p.material_index=int(q in (15,16,17));p.use_smooth=q not in (2,8,16)
  for li,(a,b) in zip(p.loop_indices,[(0,0),(1,0),(1,1),(0,1)]):
   uv.data[li].uv=((j+a)*12/n,.125+.75*(profile[k+b]-6)) if 6<=q<7 else ((j+a)/n,.015+.05*(k+b)/20)
 return m
cases=[housing(False),housing(True)]
for i in targets:
 o=d[i];v=coords(o);c=(v.min(0)+v.max(0))/2
 assert o.parent==host.parent and o.data.users==1 and o.active_material.users==1 and not o.modifiers
 b=positions-c
 mask=(np.linalg.norm(b[:,:,1:],axis=2)<9).all(1)&(abs(b[:,:,0])<27).all(1)
 keep=set(ids[mask])
 assert 98<=len(keep)<=130 and keep<=before and not keep&exclude
 assert not set(f[mask].flat)&set(f[~mask].flat)
 exclude.update(keep)
 obj=bpy.data.objects.new(f'SLM61 • {i}',cases[i in (2251,2252,2261,2265)]);host.users_collection[0].objects.link(obj)
 obj.parent=master.parent;obj.matrix_basis=master.matrix_basis.copy()
 obj.location=obj.parent.matrix_world.inverted()@Vector((master.matrix_world.translation.x,c[1]*.001,c[2]*.001))
 obj['lamp_node']=i
 inv=o.matrix_world.inverted()
 for vertex,p in zip(o.data.vertices,v):
  yz=p[1:]-c[1:]
  z=23.55-4.98*(np.linalg.norm(yz)/5.1)**2
  vertex.co=inv@Vector(((-76.394+z)*.001,*((c[1:]+yz*1.193)*.001)))
 for p in o.data.polygons:p.use_smooth=True
 o.data.update()
 weld=o.modifiers.new('SLM61 • Join split vertices','WELD');weld.merge_threshold=.00001
 sub=o.modifiers.new('SLM61 • Lens curvature','SUBSURF')
 sub.levels=1;sub.render_levels=1;sub.uv_smooth='PRESERVE_BOUNDARIES'
 pr=o.active_material.node_tree.nodes['Principled BSDF']
 pr.inputs['Roughness'].default_value=.183;pr.inputs['IOR'].default_value=1.48
# One boolean mask on original housing faces, independent of generator modifier.
attr=mesh.attributes.new('slm61_replaced','BOOLEAN','FACE')
attr.data.foreach_set('value',np.isin(ids,list(exclude)))
ng=bpy.data.node_groups.new('FE • Exclude replaced SLM61 housings','GeometryNodeTree')
for io in ['INPUT','OUTPUT']:ng.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
src=ng.nodes.new('NodeGroupInput');src.location=(-400,200)
flag=ng.nodes.new('GeometryNodeInputNamedAttribute');flag.data_type='BOOLEAN';flag.inputs['Name'].default_value=attr.name;flag.location=(-400,0)
delete=ng.nodes.new('GeometryNodeDeleteGeometry');delete.domain='FACE';delete.mode='ALL'
out=ng.nodes.new('NodeGroupOutput');out.location=(220,0)
ng.links.new(src.outputs[0],delete.inputs[0]);ng.links.new(flag.outputs[0],delete.inputs[1]);ng.links.new(delete.outputs[0],out.inputs[0])
host.modifiers.new('SLM61 • Hide old housings','NODES').node_group=ng
bpy.context.view_layer.update()
assert evaluated_ids()==before-exclude
print('EXCLUDED',len(exclude),targets)
if trial:exec(Path('scripts/render68.py').read_text(encoding='utf-8-sig'))
else:
 dest=Path.cwd()/'outputs/Tu154M_FE_v069.blend'
 assert not dest.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
