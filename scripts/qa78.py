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
a,m,v,im,mat,c=snapshot(75);old=identity();span=lengths()
b,n,w,im2,mat2,c2=snapshot(78)
now=identity()
for k in old:
 if k not in [vis(i,'mount').name for i in targets]:assert old[k]==now[k],k
assert v.items()<=w.items() and im==im2 and (mat-mat2)<={"FE70 • Lever satin","FE70 • Mount"} and c2['nodes']==c['nodes']==1566
assert np.array_equal(span[:,1],lengths()[:,1])
changed={vis(i,t).name for i in targets for t in ('lever','mount')}
for k in a:
 if k in [vis(i,'cover').name for i in [1700,1716,1718,1734]]:
  assert {x:y for x,y in a[k].items() if x!='vertices'}=={x:y for x,y in b[k].items() if x!='vertices'}
 elif k not in changed:assert a[k]==b[k] and m.get(k)==n.get(k),k
 else:assert a[k]['parent']==b[k]['parent']
for i in targets:
 assert abs(vis(i,'lever').data.vertices[24].co.y*2000-5)<.00001
print('PASS identity, 18 lengths, diameter, delta triangles',c2['triangles']-c['triangles']-181)
exec(Path('scripts/render70.py').read_text(encoding='utf-8-sig').split('\npose()')[0])
from mathutils.bvhtree import BVHTree
def tree(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return BVHTree.FromPolygons([ev.matrix_world@v.co for v in ev.data.vertices],[p.vertices[:] for p in ev.data.polygons])
def vis(i,t):return s.objects[f'FE70 • {i} {t}']
targets=[1680,1682,1692,1694,1696,1698,1706,1708,1710,1712,1714,1732,1736,1738,1740,1742,1744,1746,1700,1716,1718,1734].copy()[:-4]
pose()
dg=bpy.context.evaluated_depsgraph_get()
p=d[2392];part=s.objects['FE76 • Drilled panel']
assert p.data.uv_layers.keys()==part.data.uv_layers.keys()
assert len(p.evaluated_get(dg).data.polygons)==1984-181
print('uv',part.data.uv_layers.active.name,[l.active_render for l in part.data.uv_layers])
for i in targets:
 center=vis(i,'mount').matrix_world.translation.copy()
 for radius in (0,5,7.15):
  for a in range(0,360,15):
   x=center+Vector((.004,radius*.001*math.cos(math.radians(a)),radius*.001*math.sin(math.radians(a))))
   hits=[]
   for obj in [p,part]:
    inv=obj.matrix_world.inverted()
    hit,pos,*_=obj.ray_cast(inv@x,inv.to_3x3()@Vector((-1,0,0)),distance=.005)
    if hit:hits.append(pos)
   assert bool(hits)==(radius>6.70),(i,radius,a,len(hits))
print('PASS panel rays')
fails={}
for i in targets:
 a=vis(i,'lever');b=vis(i,'mount');tb=tree(b)
 center=40 if i in (1698,1712,1714,1732) else 0
 for ang in range(-20,21):
  d[i].parent.rotation_quaternion=Quaternion((0,0,1),math.radians(ang+center));bpy.context.view_layer.update()
  if tree(a).overlap(tb) or tree(s.objects[f'FE76 • {i} sphere']).overlap(tb):fails.setdefault(i,[]).append(ang)
assert not fails,fails;print('PASS socket sweep')
exec(Path('scripts/sweep71.py').read_text(encoding='utf-8-sig').replace("('lever',stick)","('lever',stick),('ball',tree(s.objects[f'FE76 • {tog} sphere']))"))
