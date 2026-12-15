from pathlib import Path
import bpy,sys,numpy as np
sys.path.insert(0,str(Path.cwd()/'scripts'))
from check58 import snapshot
targets=[1680,1682,1692,1694,1696,1698,1706,1708,1710,1712,1714,1732,1736,1738,1740,1742,1744,1746,1700,1716,1718,1734]
def transforms():
 return {o.name:(tuple(o.matrix_basis[:][k][j] for k in range(4) for j in range(4)),tuple(o.matrix_parent_inverse[k][j] for k in range(4) for j in range(4)),o.hide_get()) for o in bpy.context.scene.objects}
a,m,v,im,mat,c=snapshot(69);old=transforms()
b,n,w,im2,mat2,c2=snapshot(72);now=transforms()
assert a.items()<=b.items() and m.items()<=n.items() and im==im2 and c2['nodes']==c['nodes']==1566
for k in a:
 assert old[k][:2]==now[k][:2],k
 if a[k].get('node_id') not in targets:assert v[k]==w[k] and old[k]==now[k],k
 else:assert w[k][0] and now[k][2],k
exec(Path('scripts/render70.py').read_text(encoding='utf-8-sig').split('\npose()')[0])
from mathutils.bvhtree import BVHTree
def tree(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return BVHTree.FromPolygons([ev.matrix_world@v.co for v in ev.data.vertices],[p.vertices[:] for p in ev.data.polygons])
def vis(i,t):return s.objects[f'FE70 • {i} {t}']
cnt=0
for i in targets:
 assert len([o for o in s.objects if o.get('visual_for')==i])==2
 ob=vis(i,'cover' if i in targets[-4:] else 'lever')
 assert ob.parent==d[i].parent
 for o in [ob,vis(i,'pivot' if i in targets[-4:] else 'mount')]:
  assert not o.hide_render and not o.hide_get()
  cnt+=len(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.loop_triangles)
 cnt-=len(d[i].data.loop_triangles)
print('PASS',cnt,'visible triangles delta',len(mat2-mat),'new materials')
assert len(d[1701].constraints)==1
for i in targets:
 assert not d[i].constraints
 if i!=1700:assert not d[i+1].constraints
exec(Path('scripts/sweep71.py').read_text(encoding='utf-8-sig'))
def clearance(a,b):
 t=tree(b);e=a.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return min(t.find_nearest(e.matrix_world@v.co)[3] for v in e.data.vertices)*1000
a=vis(1700,'cover');b=s.objects['SLM61 • 2265']
print('sampled clearance mm',min(clearance(a,b),clearance(b,a)))

