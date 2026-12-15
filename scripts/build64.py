"""Blender 5.3.1 from v063. -- trial modifies only GEN1 in memory."""
import bpy,sys,math,numpy as np
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
out=Path.cwd()/'outputs'
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v063'
trial=sys.argv[-1]=='trial'
atlas=bpy.data.images.load(str(out/'FE_gen64.png'));atlas.pack()
host=d[2155];mesh=host.data
assert not host.modifiers
# Relative to the original optical centre in mm, nominal outside radius 6.6.
profile=[(-20,6.6),(-2.87,6.6),(-2.58,6.56),(-1.63,6.10),(-1.48,5.91),(-1.27,5.32),(-1.10,5.17),(-.78,4.97),(-.74,4.87),(-.81,4.74),(-1.45,4.74)]
n=40
v=[(.001*x,.001*r*math.cos(j*math.tau/n),.001*r*math.sin(j*math.tau/n)) for x,r in profile for j in range(n)]
faces=[]
for k in range(len(profile)-1):
 for j in range(n):
  a=k*n+j;b=k*n+(j+1)%n;faces.append((a,b,b+n,a+n))
case=bpy.data.meshes.new('FE • Annunciator barrel')
case.from_pydata(v,[],faces);case.update();assert not case.validate()
for p in case.polygons:p.use_smooth=True
mat=bpy.data.materials.new('FE • Satin barrel');mat.use_nodes=True
pr=mat.node_tree.nodes['Principled BSDF']
mat.diffuse_color=(.019,.021,.022,1);pr.inputs['Base Color'].default_value=mat.diffuse_color
pr.inputs['Metallic'].default_value=.31;pr.inputs['Roughness'].default_value=.43
case.materials.append(mat)
def coords(o):
 return np.array([o.matrix_world@v.co for v in o.data.vertices],float)*1000
positions=coords(host)
f=np.array([p.vertices[:] for p in mesh.polygons])
ids=np.array([t.value for t in mesh.attributes['source_triangle'].data])
ranges=[[(1395,1451),(3886,3936)],[(1452,1504),(3937,3989)],[(1505,1556),(5520,5541),(5573,5594),(5683,5696)]]
exclude=set()
for j,idx in enumerate((2264,2263,2262),1):
 o=d[idx];m=o.data;material=o.active_material
 assert material.users==1 and f'gen_fail_{j}_' in material.name
 assert host.parent==o.parent and host.matrix_world==o.matrix_world
 a=coords(o);center=(a.min(0)+a.max(0))/2
 arr=positions[f]-center
 mask=(np.linalg.norm(arr[:,:,1:],axis=2)<10).all(1)&(abs(arr[:,:,0])<24).all(1)
 keep=set(ids[mask]);assert keep=={q for lo,hi in ranges[j-1] for q in range(lo,hi+1)}
 assert not (set(f[mask].flat)&set(f[~mask].flat))
 exclude.update(keep)
 obj=bpy.data.objects.new(f'GEN{j} • Barrel',case);host.users_collection[0].objects.link(obj)
 obj.parent=host.parent;obj.matrix_basis=host.matrix_basis.copy()
 obj.location=host.parent.matrix_world.inverted()@Vector(center*.001)
 obj['replaces']='2155:'+str(ranges[j-1])
 # Preserve the source UV layers and shader names. One common daytime tile and three emission tiles.
 uv=m.uv_layers.new(name='FE_Gen64',do_init=False)
 for l in m.loops:
  u,v=m.uv_layers['TEXCOORD_0'].data[l.index].uv
  x,y=[(.845965,.971244),(.83699,.472048),(.837096,.528615)][j-1]
  uv.data[l.index].uv=(.25+(u-x)*4096/408,.75+(v-y)*4096/408)
 uv.active=True;m.uv_layers['TEXCOORD_0'].active_render=True
 for p in m.polygons:p.use_smooth=True
 sub=o.modifiers.new('GEN • Lens curvature','SUBSURF')
 sub.levels=1;sub.render_levels=1;sub.uv_smooth='PRESERVE_BOUNDARIES'
 nt=material.node_tree;bs=nt.nodes['Principled BSDF']
 bs.inputs['Roughness'].default_value=.245;bs.inputs['IOR'].default_value=1.48
 tex=bs.inputs['Base Color'].links[0].from_node;lit=bs.inputs['Emission Color'].links[0].from_node
 tex.image=atlas;lit.image=atlas
 src=nt.nodes.new('ShaderNodeUVMap');src.uv_map=uv.name;src.location=(-1080,110)
 add=nt.nodes.new('ShaderNodeVectorMath');add.operation='ADD';add.location=(-835,-200)
 add.inputs[1].default_value=(.5*(j%2),-.5*(j//2),0)
 nt.links.new(src.outputs[0],tex.inputs[0]);nt.links.new(src.outputs[0],add.inputs[0]);nt.links.new(add.outputs[0],lit.inputs[0]);nt.nodes.active=tex
 if trial:break
# Non-destructive face exclusion on the common housing mesh.
ng=bpy.data.node_groups.new('FE • Exclude original GEN barrels','GeometryNodeTree')
for io in ['INPUT','OUTPUT']:ng.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
def node(kind,x,y):
 n=ng.nodes.new(kind);n.location=(x,y);return n
link=ng.links.new
geo=node('NodeGroupInput',-240,250).outputs[0]
attr=node('GeometryNodeInputNamedAttribute',-800,0);attr.data_type='INT';attr.inputs['Name'].default_value='source_triangle'
blocks=np.split(sorted(exclude),np.where(np.diff(sorted(exclude))!=1)[0]+1)
for i,block in enumerate(blocks):
 both=node('FunctionNodeBooleanMath',-210,-425*i);both.operation='AND'
 for j,(op,value) in enumerate([('GREATER_EQUAL',min(block)),('LESS_EQUAL',max(block))]):
  t=node('FunctionNodeCompare',-560+170*j,-425*i-170*j)
  t.data_type='INT';t.operation=op
  link(attr.outputs[0],t.inputs['A']);t.inputs['B'].default_value=int(value);link(t.outputs[0],both.inputs[j])
 delete=node('GeometryNodeDeleteGeometry',190*i,250);delete.domain='FACE';delete.mode='ALL'
 link(geo,delete.inputs[0]);link(both.outputs[0],delete.inputs[1]);geo=delete.outputs[0]
link(geo,node('NodeGroupOutput',200*len(blocks),250).inputs[0])
host.modifiers.new('GEN • Hide old housings','NODES').node_group=ng
bpy.context.view_layer.update()
ev=host.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
assert {t.value for t in ev.attributes['source_triangle'].data}==set(ids)-exclude
print('Excluded source faces',len(exclude))
if not trial:
 dest=out/'Tu154M_FE_v064.blend'
 assert not dest.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
