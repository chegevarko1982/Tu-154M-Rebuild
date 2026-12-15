from pathlib import Path
import bpy,sys,numpy as np,math,json
from mathutils import Vector,Quaternion,Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path.cwd()/'scripts'))
from check58 import snapshot
targets=[1684,1686,1688,1690,1704,1726,1728,1730]
def identity():
 return {o.name:(tuple(np.array(o.matrix_basis).flat),tuple(np.array(o.matrix_parent_inverse).flat),o.hide_get(),tuple((c.name,c.type,getattr(c,'max_z',None)) for c in o.constraints)) for o in bpy.context.scene.objects}
a,m,v,im,mat,c=snapshot(72);old=identity()
b,n,w,im2,mat2,c2=snapshot(74);now=identity()
assert a.items()<=b.items() and m.items()<=n.items() and im.items()<=im2.items() and set(im2)-set(im)=={'FE74_IndexWear'} and c2['nodes']==c['nodes']==1566
for k in a:
 assert old[k][:2]==now[k][:2] and old[k][3]==now[k][3],k
 if a[k].get('node_id') not in targets:assert v[k]==w[k] and old[k]==now[k],k
 else:assert w[k][0] and now[k][2],k
exec(Path('scripts/render72.py').read_text(encoding='utf-8-sig').split('\npose()')[0])
pose()
ks=json.loads(Path('work/keys73.json').read_text())
dg=bpy.context.evaluated_depsgraph_get()
others={}
for o in s.objects:
 if o.type!='MESH' or o.hide_render or o.hide_get() or o.get('visual_for') in targets:continue
 pts=np.array([o.matrix_world@Vector(v) for v in o.bound_box])
 others[o]=(pts.min(0),pts.max(0))
def tree(o):
 ev=o.evaluated_get(dg)
 return BVHTree.FromPolygons([ev.matrix_world@v.co for v in ev.data.vertices],[p.vertices[:] for p in ev.data.polygons])
def local(o):return np.array([o.matrix_local@v.co for v in o.data.vertices])*1000
cache={};radii={};cnt=0;hits=set();errors=[]
for i in targets:
 p=d[i+1];o=d[i]
 h=s.objects[f'FE73 • {i} handle'];base=s.objects[f'FE73 • {i} base']
 assert h.parent==p==o.parent and base.parent==p.parent
 assert not h.hide_render and not h.hide_get() and not base.hide_get()
 assert abs(h.matrix_world.to_3x3().col[0].dot(p.matrix_world.to_3x3().col[0])-1)<1e-5
 n0,name,rot,t=ks[str(i)]
 assert n0['name']==p.name and name==p.get('animation_names') and n0['extensions']['ASOBO_unique_id']['id']==p.get('ASOBO_unique_id')
 assert (Vector(n0['translation'])-p.location).length<.00001
 orig=local(o);vis=local(h)
 radii[i]=np.linalg.norm(vis[:,1:],axis=1).max()
 origin=np.array(p.matrix_world.translation)
 sel=[e for e,(lo,hi) in others.items() if not ((lo>origin+.025).any() or (hi<origin-.025).any())]
 for e in sel:
  if e not in cache:cache[e]=tree(e)
 fs=[list(f.vertices) for f in h.data.polygons]
 for q in rot:
  assert max(abs(q[1]),abs(q[2]))<.0001
  R=Quaternion((q[3],*q[:3])).to_matrix()
  M=np.array(p.parent.matrix_world.to_3x3()@R)
  u=vis@M.T*.001+origin
  bvh=BVHTree.FromPolygons(u.tolist(),fs)
  for e in sel:
   if bvh.overlap(cache[e]):hits.add((i,e.name))
  # RC-39 has a single rearmost point. Match it to the centre of the new tip's rear edge,
  # not to the centroid of the entire rounded end surface.
  tip=vis[vis[:,1]==vis[:,1].max()]
  edge=tip[tip[:,0]==tip[:,0].min()].mean(0)
  diff=(orig[orig[:,1].argmax()]-edge)@M.T
  axis=M[:,0]
  assert np.linalg.norm(diff-axis*np.dot(diff,axis))<.02
  errors.append(np.linalg.norm(diff))
  cnt+=1
 print(i,len(rot),round(radii[i],3))
for i in targets:
 for j in targets:
  if i<j:assert (d[i+1].matrix_world.translation-d[j+1].matrix_world.translation).length*1000>radii[i]+radii[j]
print('samples',cnt,'tip delta mm',max(errors),'overlaps',hits)
assert not hits and max(errors)<.2
print('PASS visible triangle delta',c2['triangles']-c['triangles']-sum(len(d[i].data.loop_triangles) for i in targets),'materials',len(mat2-mat))
