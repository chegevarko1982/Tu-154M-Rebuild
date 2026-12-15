from pathlib import Path
import bpy,sys,numpy as np
sys.path.insert(0,str(Path.cwd()/'scripts'))
from check58 import snapshot
targets=[1680,1682,1692,1694,1696,1698,1706,1708,1710,1712,1714,1732,1736,1738,1740,1742,1744,1746,1700,1716,1718,1734]
def transforms():
 return {o.name:(tuple(o.matrix_basis[:][k][j] for k in range(4) for j in range(4)),tuple(o.matrix_parent_inverse[k][j] for k in range(4) for j in range(4)),o.hide_get()) for o in bpy.context.scene.objects}
a,m,v,im,mat,c=snapshot(69);old=transforms()
b,n,w,im2,mat2,c2=snapshot(70);now=transforms()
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
pose()
for cap,lamp,tog in [(1700,2265,1698),(1716,2252,1714),(1718,2251,1712),(1734,2261,1732)]:
 h=tree(s.objects[f'SLM61 • {lamp}']);lens=tree(d[lamp]);first=None
 for angle in range(0,111):
  d[cap].parent.rotation_quaternion=Quaternion((0,0,1),math.radians(angle));bpy.context.view_layer.update()
  t=tree(vis(cap,'cover'))
  if t.overlap(h) or t.overlap(lens):
   first=angle;break
 print('contact',cap,first)
 for angle in (0,60,80):
  d[cap].parent.rotation_quaternion=Quaternion((0,0,1),math.radians(angle));bpy.context.view_layer.update()
  t=tree(vis(cap,'cover'))
  print(cap,angle,'lever',len(t.overlap(tree(vis(tog,'lever')))),'washer',len(t.overlap(tree(vis(tog,'mount')))))

