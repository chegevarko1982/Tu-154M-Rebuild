import bpy
from pathlib import Path
out=Path.cwd()/'outputs'
bpy.context.preferences.filepaths.save_version=0
cap=bpy.data.objects['V115 • V']
cap.location.x-=.00309
cap.location.y-=.00039
cap.location.z-=.00015
for vertex in cap.data.vertices:
 vertex.co.y*=7.28/7.72
 vertex.co.z*=7.28/7.72
cap['test_depth_mm']=.70
cap.data.update()
bpy.context.scene.render.filepath='//V115_051.png'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Tu154M_FE_v051.blend'),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(out/'Tu154M_FE_v042.blend'))
import bpy,json,hashlib,numpy as np
from pathlib import Path
out=Path.cwd()/'outputs'
def digest(ar):return hashlib.sha256(ar.tobytes()).hexdigest()
def snapshot():
 d={}
 for o in bpy.context.scene.objects:
  if 'node_id' not in o:continue
  t=[o.name,o.get('ASOBO_unique_id'),o.get('animation_names'),o.parent.name if o.parent else None, np.array(o.matrix_basis).round(5).tolist()]
  if o.type=='MESH':
   m=o.data;t.extend([m.materials[0].name,len(m.polygons)])
   for data,k,s,dt in [(m.vertices,'co',3,'f4'),(m.loops,'vertex_index',1,'i4'),(m.attributes['source_triangle'].data,'value',1,'i4'),(m.attributes['source_vertex'].data,'value',1,'i4')]+[(l.data,'uv',2,'f4') for l in m.uv_layers]:
    ar=np.empty(len(data)*s,dt);data.foreach_get(k,ar);t.append(digest(ar))
  d[o['node_id']]=t
 imgs={im.name:hashlib.sha256(im.packed_file.data).hexdigest() for im in bpy.data.images if im.packed_file}
 return d,imgs,len(bpy.data.materials)
base=snapshot()
bpy.ops.wm.open_mainfile(filepath=str(out/'Tu154M_FE_v051.blend'))
now=snapshot();print('QA',len(now[0]),sum(x[6] for x in now[0].values() if len(x)>6),base[2],now[2],len(now[1]),set(now[1])-set(base[1]))

assert set(now[0])==set(base[0])
assert [j for j in base[0] if now[0][j]!=base[0][j]]==[2122]
assert base[0][2122][:6]==now[0][2122][:6]
assert all(now[1][k]==v for k,v in base[1].items())
from pathlib import Path
import json,collections,re
root=Path('E:/TU-154 Project')
p=root/'Tu154M-fs-RC-39-MSFS/project/PackageSources/SimObjects/Airplanes/TU154M_2024/common/model/x0_TU154M_2024_interior.gltf'
g=json.loads(p.read_bytes())
m=g['materials'];n=g['nodes'];ms=g['meshes']
import numpy as np
buf=(p.parent/g['buffers'][0]['uri']).read_bytes()
def acc(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];dt=np.dtype({5126:'f4',5123:'u2',5122:'f2',5120:'i1',5121:'u1',5125:'u4'}[a['componentType']]);k={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
 return np.ndarray((a['count'],k),dt,buf,v.get('byteOffset',0)+a.get('byteOffset',0),(v.get('byteStride',k*dt.itemsize),dt.itemsize))
from functools import lru_cache
par={j:i for i,x in enumerate(n) for j in x.get('children',[])}
def local(x):
 if 'matrix' in x:return np.array(x['matrix']).reshape(4,4).T
 a,b,c,w=x.get('rotation',[0,0,0,1]);t=np.eye(4);t[:3,3]=x.get('translation',0);t[:3,:3]=np.array([[1-2*(b*b+c*c),2*(a*b-w*c),2*(a*c+w*b)],[2*(a*b+w*c),1-2*(a*a+c*c),2*(b*c-w*a)],[2*(a*c-w*b),2*(b*c+w*a),1-2*(a*a+b*b)]])*x.get('scale',1);return t
@lru_cache(None)
def world(i):return (world(par[i]) if i in par else np.eye(4))@local(n[i])
def group(i):return re.split('_[ma][0-9]',n[i]['name'])[0]
def geo(i):
 for q in ms[n[i]['mesh']]['primitives']:
  v=acc(q['attributes']['POSITION']);t=world(i);yield q,v@t[:3,:3].T+t[:3,3]
ctr=world(1676)[:3,3]
def nearV(j):
 q,v=next(geo(j));v=(v-ctr)*1000;f=acc(q['indices']).reshape(-1,3).astype(int);sel=(np.linalg.norm(v[:,1:],axis=1)<24)&(np.abs(v[:,0])<25)
 return q,v,f,sel
from mathutils import Quaternion,Matrix
from mathutils.bvhtree import BVHTree
sc=bpy.context.scene
objs={a['node_id']:a for a in sc.objects if 'node_id' in a}
host=objs[2122];me=host.data
q,v,f,s=nearV(2122)
source=np.array([x.value for x in me.attributes['source_triangle'].data])
sv=np.array([x.value for x in me.attributes['source_vertex'].data])
original=np.flatnonzero(~(s[f].all(1)&(v[f,0].max(1)>0)))
assert np.array_equal(source,original)
assert np.array_equal(sv[np.array([p.vertices[:] for p in me.polygons])],f[source,::-1])
assert np.max(abs(acc(q['attributes']['POSITION'])[sv]-np.array([v.co[:] for v in me.vertices])))<1e-7
for l in me.uv_layers:
 u=acc(q['attributes'][l.name]).astype(float);u[:,1]=1-u[:,1]
 assert np.max(abs(u[f[source,::-1]].reshape(-1,2)-np.array([v.uv[:] for v in l.data])))<1e-6
print('SOURCE/UV PASS',len(source))
o=objs[1676]
def tree(a,M):
 return BVHTree.FromPolygons([M@v.co for v in a.data.vertices],[x.vertices[:] for x in a.data.polygons])
inv=o.parent.parent.matrix_world.inverted()
extra=list(bpy.data.collections['07 • V115'].objects)
trees={x.name:tree(x,inv@x.matrix_world) for x in extra+[host,objs[2392]]}
for part in extra:
 assert not part.data.validate()
 print(part.name,len(part.data.loop_triangles))
an=next(a for a in g['animations'] if a['name']=='XP_sim_custom_gauges_eng_bus115_volt_new')
assert an['name'] in o.parent['animation_names'] and an['name'] in (p.parent/'TU154M_2024_interior.xml').read_text(encoding='utf-8-sig')
quat=acc(an['samplers'][0]['output']);hits=collections.Counter()
for x,y,z,w in quat:
 trans=Matrix.Translation(o.parent.location)@Quaternion((w,x,y,z)).to_matrix().to_4x4()
 needle=tree(o,trans)
 for k,b in trees.items():
  if needle.overlap(b):hits[k]+=1
print('NEEDLE',len(quat),hits,'mesh tris',sum(len(obj.data.loop_triangles) for obj in sc.objects if obj.type=='MESH'),flush=True)
assert not hits
import bpy,numpy as np,math,collections
from pathlib import Path
from mathutils import Vector
D=Path.cwd();sc=bpy.context.scene
o=next(o for o in sc.objects if o.get('node_id')==1676)
assert o.parent['node_id']==1677
sc.render.threads_mode='FIXED';sc.render.threads=2;sc.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
cam=sc.camera
def aim(obj,p,t):
 obj.location=p;obj.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def render(k,s):
 sc.cycles.use_denoising=False;sc.cycles.samples=10;sc.cycles.max_bounces=1;sc.cycles.transparent_max_bounces=5;sc.cycles.seed=39;sc.cycles.use_adaptive_sampling=False
 sc.render.resolution_percentage=100;sc.render.resolution_x=760;sc.render.resolution_y=550
 sc.render.use_border=False
 cam.data.clip_start=.002
 if k=='Seat':
  aim(cam,(.79+1.610*.3048-.478,18.205-63.592*.3048+1.194,2.4*.3048+.028-.84),(-.076,.016,-.077));cam.data.lens=25
  sc.render.resolution_x=3000;sc.render.resolution_y=2000;sc.render.use_border=True;sc.render.use_crop_to_border=True
  sc.render.border_min_x=.007;sc.render.border_max_x=.287;sc.render.border_min_y=.5;sc.render.border_max_y=.8
 else:
  c=o.matrix_world.translation.copy();c.x+=.003
  aim(cam,c+Vector((.112,.007,.004) if k=='Detail' else (.096,-.068,.022)),c)
  cam.data.lens=65
 sc.render.filepath=str(D/'work'/(k+s+'.png'));bpy.ops.render.render(write_still=True)

def night():
 l=bpy.data.objects['Window'];l.data.energy=1.5;l.data.color=(1,.72,.44)
 sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.06
 for m in bpy.data.materials:
  if m.node_tree:
   pr=m.node_tree.nodes.get('Principled BSDF')
   if pr and pr.inputs['Emission Color'].is_linked:pr.inputs['Emission Strength'].default_value=.6

for k in ['Side','Detail','Seat']:render(k,'Volt2')
night();render('Detail','VoltNight2')

