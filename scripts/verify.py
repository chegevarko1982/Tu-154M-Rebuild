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
import bpy
sc=bpy.context.scene
for c in bpy.data.collections:c.hide_viewport=False
for o in sc.objects:o.hide_set(False)
bpy.context.view_layer.update()
base=np.array([[1,0,0,.79],[0,0,-1,18.205],[0,1,0,-.84],[0,0,0,1]])
err=[];uvd=[];bad=[];count=0
for o in sc.objects:
 if 'node_id' not in o:continue
 i=o['node_id'];err.append((np.abs(np.array(o.matrix_world)-base@world(i)).max().item(),i))
 if o.type!='MESH':continue
 count+=1;me=o.data;q=ms[n[i]['mesh']]['primitives'][0];ids=np.array([v.value for v in me.attributes['source_vertex'].data]);idx=np.array([v.vertex_index for v in me.loops]);f=np.array([v.value for v in me.attributes['source_triangle'].data])
 assert np.array_equal(ids[idx],acc(q['indices']).reshape(-1,3)[f,::-1].ravel())
 for u in me.uv_layers:
  uv=acc(q['attributes'][u.name])[ids[idx]].astype('f4');uv[:,1]=1-uv[:,1];data=np.zeros(len(idx)*2,'f4');u.data.foreach_get('uv',data);uvd.append(abs(data.reshape(-1,2)-uv).max().item())
 if me.validate():bad.append(i)
print('RESULT',count,len(err),max(err),len(uvd),max(uvd),bad[:20],len(bad),len(bpy.data.images),[im.name for im in bpy.data.images if not im.packed_file])

