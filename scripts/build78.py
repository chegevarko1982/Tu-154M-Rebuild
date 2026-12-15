from pathlib import Path
import math,bpy,numpy as np,sys
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
ids=[1680,1682,1692,1694,1696,1698,1706,1708,1710,1712,1714,1732,1736,1738,1740,1742,1744,1746,1700,1716,1718,1734].copy()[:-4]
guards={1698,1712,1714,1732}
def vis(i,t):return s.objects[f'FE70 • {i} {t}']
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v075'
trial=sys.argv[-1]=='trial'
steel=bpy.data.materials['FE70 • Lever satin']
chrome=bpy.data.materials['FE70 • Polished ends']
washer=bpy.data.materials['FE70 • Mount']
dark=bpy.data.materials['FE70 • Socket']
def revolve(name,rows,n,guard=False,cap=False):
 v=[];f=[];ids=[]
 for k,(x,y,z,mi) in enumerate(rows):
  for j in range(n):
   a=math.tau*j/n
   lat=y*math.cos(a);up=z*math.sin(a)
   if guard:
    lat=max(-4.22,min(4.22,lat))/.6;up=up/.6
   v.append((x*.001,lat*.001,up*.001))
   if k:
    a=(k-1)*n+j;b=(k-1)*n+(j+1)%n;f.append((a,b,b+n,a+n));ids.append(mi)
 if cap:f.append(tuple(range(len(v)-n,len(v))));ids.append(mi)
 m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update();assert not m.validate()
 for mat in ([steel,chrome] if cap else [washer,chrome,dark]):m.materials.append(mat)
 for p,idx in zip(m.polygons,ids):
  k=p.index//n;p.material_index=idx
  p.use_smooth=len(p.vertices)==4 and abs(rows[k][0]-rows[k+1][0])>.01
 return m

import json
from mathutils import Vector
mode='trial' if trial else 'all'
panel=d[2392];src=panel.data
cuts=json.loads(Path('work/cut76_'+mode+'.json').read_text())
assert len(src.polygons)==1984 and not panel.modifiers
coords=[];faces=[];uvs={u.name:[] for u in src.uv_layers};lookup={};sources=[]
for key,rows in cuts.items():
 p=src.polygons[int(key)]
 points=np.array([src.vertices[j].co[:] for j in p.vertices])
 corners={u.name:np.array([u.data[k].uv[:] for k in p.loop_indices]) for u in src.uv_layers}
 for w in rows:
  face=[]
  for point in np.array(w)@points:
   k=tuple(point.round(8))
   if k not in lookup:lookup[k]=len(coords);coords.append(point)
   face.append(lookup[k])
  faces.append(face);sources.append(src.attributes['source_triangle'].data[p.index].value)
  for name in uvs:uvs[name].extend(np.array(w)@corners[name])
m=bpy.data.meshes.new('FE76 • Drilled panel')
m.from_pydata(coords,[],faces);m.update();assert not m.validate()
m.materials.append(panel.active_material)
for name,uv in uvs.items():
 layer=m.uv_layers.new(name=name)
 layer.data.foreach_set('uv',np.array(uv,dtype='f').ravel())
 layer.active_render=src.uv_layers[name].active_render
m.attributes.new('donor_triangle','INT','FACE').data.foreach_set('value',np.array(sources,dtype='i'))
o=bpy.data.objects.new(m.name,m);panel.users_collection[0].objects.link(o);o.parent=panel
assert all(p.normal.x>.94 for p in m.polygons)
flag=src.attributes.new('fe76_cut','BOOLEAN','FACE')
for key in cuts:flag.data[int(key)].value=True
ng=bpy.data.node_groups.new('FE76 • Panel openings','GeometryNodeTree')
for io in ['INPUT','OUTPUT']:ng.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
inp=ng.nodes.new('NodeGroupInput');inp.location=(-410,220)
attr=ng.nodes.new('GeometryNodeInputNamedAttribute');attr.data_type='BOOLEAN';attr.inputs['Name'].default_value=flag.name;attr.location=(-400,0)
delete=ng.nodes.new('GeometryNodeDeleteGeometry');delete.domain='FACE'
out=ng.nodes.new('NodeGroupOutput');out.location=(220,0)
ng.links.new(inp.outputs[0],delete.inputs[0]);ng.links.new(attr.outputs[0],delete.inputs[1]);ng.links.new(delete.outputs[0],out.inputs[0])
panel.modifiers.new('FE76 • Original panel mask','NODES').node_group=ng
steel=steel.copy();steel.name='FE78 • Satin grey'
bs=steel.node_tree.nodes['Principled BSDF']
bs.inputs['Base Color'].default_value=(.298,.317,.35,1)
bs.inputs['Metallic'].default_value=.53;bs.inputs['Roughness'].default_value=.365
washer=washer.copy();washer.name='FE78 • Backplate'
bs=washer.node_tree.nodes['Principled BSDF']
bs.inputs['Base Color'].default_value=(.28,.236,.163,1)
bs.inputs['Metallic'].default_value=.645;bs.inputs['Roughness'].default_value=.47
pol=chrome.copy();pol.name='FE76 • Burnished steel'
bs=pol.node_tree.nodes['Principled BSDF']
bs.inputs['Base Color'].default_value=(.64,.68,.73,1)
bs.inputs['Metallic'].default_value=.92;bs.inputs['Roughness'].default_value=.135
# Lower the mounting plate behind the panel and expose the edge of its bore.
def socket(guard,battery):
 rows=[(1.95 if battery else .002,6.70,2),(-.23,6.52,2),(-1.23,6.52,2),(-1.23,4.82,0),(-1.16,4.65,0),(-1.02,4.49,0),(-1.06,4.32,0),(-2.39,4.32,2)]
 m=revolve('FE76 • Recess '+str(guard),[(x,r,r,k) for x,r,k in rows],40)
 if guard:
  for v in m.vertices:v.co.y/=.6;v.co.z/=.6
 return m
sockets={(g,b):socket(g,b) for g,b in [(False,False),(False,True),(True,False)]}
ball=revolve('FE76 • Ball',[(4.22*math.sin(a),4.22*math.cos(a),4.22*math.cos(a),1) for a in np.linspace(-.63,1.51,11)],24,cap=True)
ball.materials[1]=pol
handles={}
for i in ids:
 if trial and i!=1744:continue
 mount=vis(i,'mount');arm=vis(i,'lever')
 old=mount.data;mount.data=sockets[i in guards,i>=1740]
 if old.users==0:bpy.data.meshes.remove(old)
 mount.location=mount.parent.matrix_world.inverted()@Vector((-.07639396,*mount.matrix_world.translation.yz))
 old=arm.data
 if old.name not in handles:
  end=[(20.37,2.50),(20.95,2.32),(21.39,1.89),(21.63,1.16),(21.68,.54)] if i in guards else [(20.99,2.50),(21.31,2.43),(21.53,2.21),(21.65,1.69),(21.68,.86)]
  rows=[(2.42,2.5,2.5,0),(3.10,2.5,2.5,0)]+[(x,r,r,int(j>=1)) for j,(x,r) in enumerate(end)]
  m=revolve(old.name.replace('75','76'),rows,24,cap=True)
  m.materials[1]=pol
  handles[old.name]=m
 arm.data=handles[old.name]
 if old.users==0:bpy.data.meshes.remove(old)
 obj=bpy.data.objects.new(f'FE76 • {i} sphere',ball)
 arm.users_collection[0].objects.link(obj);obj.parent=arm.parent
 obj.location=Vector((0,0,arm.location.z))
for i in [1700,1716,1718,1734]:
 cover=vis(i,'cover')
 limit=-.07639396-d[i].parent.matrix_world.translation.x+.00014
 for v in cover.data.vertices:v.co.x=max(v.co.x,limit)
 cover.data.update()
bpy.context.view_layer.update()
if trial:exec(Path('scripts/render78.py').read_text(encoding='utf-8-sig'))
else:
 dest=Path.cwd()/'outputs/Tu154M_FE_v078.blend'
 assert not dest.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
