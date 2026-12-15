from pathlib import Path
import bpy,sys,numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path.cwd()/'scripts'))
from check58 import snapshot
class Version(int):
 def __format__(self,fmt):return '067'
a,m,v,im,mat,c=snapshot(65)
for letter,diameter in [('SLM61',15)]:
 b,n,w,im2,mat2,c2=snapshot(Version(67))
 assert a.keys()==b.keys() and v==w and im.items() <= im2.items() and set(im2)-set(im)=={"SLM61_Knurl_N"} and mat==mat2 and c2['nodes']==1566
 for name in a:
  if name.startswith('GEN') and name.endswith('• Barrel'):
   assert a[name]['basis']==b[name]['basis'] and a[name]['parent']==b[name]['parent']
   continue
  if a[name].get('node_id') in (2264,2263,2262):
   assert a[name]['vertices']!=b[name]['vertices']
   b[name]['vertices']=a[name]['vertices']
  assert a[name]==b[name] and m.get(name)==n.get(name),name
 s=bpy.context.scene
 d={o.get('node_id'):o for o in s.objects}
 graph=bpy.context.evaluated_depsgraph_get()
 def points(o):
  ob=o.evaluated_get(graph)
  return [ob.matrix_world@v.co for v in ob.data.vertices]
 def tree(o):
  return BVHTree.FromPolygons(points(o),[p.vertices[:] for p in o.evaluated_get(graph).data.polygons])
 for j,i in enumerate((2264,2263,2262),1):
  o=s.objects[f'GEN{j} • Barrel'];verts=np.array(points(o))*1000
  assert abs(np.ptp(verts[:,1])-diameter)<.01
  assert d[i].active_material.users==1 and f'gen_fail_{j}_' in d[i].active_material.name
  ev=tree(o)
  for other in (1692,1694,1696,2155):
   assert not ev.overlap(tree(d[other])),(j,other)
  lens=np.array(points(d[i]))*1000
  center=np.array(o.matrix_world.translation)*1000
  assert np.linalg.norm((lens.max(0)[1:]+lens.min(0)[1:])/2-center[1:])<.1
  print(letter,j,'diameter, projection, lens OD',np.round([np.ptp(verts[:,1]),lens[:,0].max()+76.394,np.ptp(lens[:,1])],3))
 print('PASS',letter,c2['triangles']-c['triangles'],'extra tris')


