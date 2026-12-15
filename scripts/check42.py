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
bpy.ops.wm.open_mainfile(filepath=str(out/'Tu154M_FE_v042.blend'))
now=snapshot();print('QA',len(now[0]),sum(x[6] for x in now[0].values() if len(x)>6),base[2],now[2],len(now[1]),set(now[1])-set(base[1]))
import bpy,numpy as np,math,collections
from pathlib import Path
from mathutils import Vector
D=Path.cwd();sc=bpy.context.scene
o=next(o for o in sc.objects if o.get('node_id')==1684)
assert o.parent['node_id']==1685
sc.render.threads_mode='FIXED';sc.render.threads=2;sc.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
cam=sc.camera
def aim(obj,p,t):
 obj.location=p;obj.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
targets=[1686,1688,1690,1704,1726,1728,1730]
objs={a['node_id']:a for a in sc.objects if 'node_id' in a}
resin=objs[1684].data.materials[0]
from mathutils.bvhtree import BVHTree

assert set(now[0])==set(base[0]) and base[1:]==now[1:]
assert sorted(i for i in base[0] if base[0][i]!=now[0][i])==targets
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

from mathutils import Quaternion,Matrix
xml=(p.parent/'TU154M_2024_interior.xml').read_text(encoding="utf-8-sig")
def tree(o,M):
 return BVHTree.FromPolygons([M@v.co for v in o.data.vertices],[x.vertices[:] for x in o.data.polygons],all_triangles=True)
checks=0
for i in targets:
 assert now[0][i][:5]==base[0][i][:5] and now[0][i][5]==now[0][1684][5]
 o=objs[i];me=o.data;assert not me.validate()
 q,_=next(geo(i));f=acc(q['indices']).reshape(-1,3)
 def values(name):return np.array([a.value for a in me.attributes[name].data])
 tri=values('source_triangle');idx=np.stack([values('parent_v'+str(j)) for j in range(3)],axis=1)
 assert np.array_equal(idx,f[tri,::-1])
 weight=np.stack([values('bary2_'+str(j)) for j in range(3)],axis=1).reshape(-1,3,3)*.5
 for l in me.uv_layers:
  u=acc(q['attributes'][l.name]).astype(float);u[:,1]=1-u[:,1]
  assert np.max(abs(weight@u[idx]-np.array([v.uv[:] for v in l.data]).reshape(-1,3,2)))<1e-6
 anim=[(an['name'],acc(an['samplers'][ch['sampler']]['output'])) for an in g['animations'] for ch in an['channels'] if ch['target'].get('node')==par[i] and ch['target']['path']=='rotation']
 assert len(anim)==1 and anim[0][0] in xml and anim[0][0] in o.parent['animation_names']
 inv=o.parent.parent.matrix_world.inverted()
 other={j:tree(objs[j],inv@objs[j].matrix_world) for j in [2392,2123,1684]+targets if j!=i}
 hits=collections.Counter()
 for x,y,z,w in anim[0][1]:
  M=Matrix.Translation(o.parent.location)@Quaternion((w,x,y,z)).to_matrix().to_4x4()
  b=tree(o,M);checks+=1
  for j,oth in other.items():
   if b.overlap(oth):hits[j]+=1
 print(i,len(anim[0][1]),'overlap',hits)
print('PASS',checks,flush=True)

