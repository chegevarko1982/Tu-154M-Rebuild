from pathlib import Path
import bpy,sys,numpy as np,math,json
from mathutils import Vector,Quaternion,Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path.cwd()/'scripts'))
from check58 import snapshot
targets=[1680,1682,1692,1694,1696,1698,1706,1708,1710,1712,1714,1732,1736,1738,1740,1742,1744,1746,1700,1716,1718,1734].copy()[:-4]
def vis(i,t):return bpy.context.scene.objects[f'FE70 • {i} {t}']
def identity():
 return {o.name:(tuple(np.array(o.matrix_basis).flat),tuple(np.array(o.matrix_parent_inverse).flat),o.hide_get(),tuple((c.name,c.type,getattr(c,'max_z',None)) for c in o.constraints)) for o in bpy.context.scene.objects}
def lengths():
 return np.array([[min(v.co.x for v in vis(i,'lever').data.vertices),max(v.co.x for v in vis(i,'lever').data.vertices)] for i in targets])
a,m,v,im,mat,c=snapshot(74);old=identity();span=lengths()
b,n,w,im2,mat2,c2=snapshot(75)
assert old==identity() and v==w and im==im2 and mat==mat2 and c2['nodes']==c['nodes']==1566
assert np.array_equal(span,lengths())
changed={vis(i,t).name for i in targets for t in ('lever','mount')}
for k in a:
 if k not in changed:assert a[k]==b[k] and m.get(k)==n.get(k),k
 else:assert a[k]['parent']==b[k]['parent']
for i in targets:
 assert abs(vis(i,'lever').data.vertices[6*24].co.y*2000-5)<.00001
print('PASS identity, 18 lengths, diameter, delta triangles',c2['triangles']-c['triangles'])
exec(Path('scripts/render70.py').read_text(encoding='utf-8-sig').split('\npose()')[0])
from mathutils.bvhtree import BVHTree
def tree(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return BVHTree.FromPolygons([ev.matrix_world@v.co for v in ev.data.vertices],[p.vertices[:] for p in ev.data.polygons])
def vis(i,t):return s.objects[f'FE70 • {i} {t}']
targets=[1680,1682,1692,1694,1696,1698,1706,1708,1710,1712,1714,1732,1736,1738,1740,1742,1744,1746,1700,1716,1718,1734].copy()[:-4]
pose()
fails={}
for i in targets:
 a=vis(i,'lever');b=vis(i,'mount');tb=tree(b)
 center=40 if i in (1698,1712,1714,1732) else 0
 for ang in range(-20,21):
  d[i].parent.rotation_quaternion=Quaternion((0,0,1),math.radians(ang+center));bpy.context.view_layer.update()
  if tree(a).overlap(tb):fails.setdefault(i,[]).append(ang)
assert not fails,fails;print('PASS socket sweep')
exec(Path('scripts/sweep71.py').read_text(encoding='utf-8-sig'))
