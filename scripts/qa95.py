from pathlib import Path
import bpy,sys,numpy as np,hashlib
sys.path.insert(0,str(Path.cwd()/'scripts'))
from check58 import snapshot
def count():
 dg=bpy.context.evaluated_depsgraph_get()
 return sum(len(o.evaluated_get(dg).data.loop_triangles) for o in bpy.context.scene.objects if o.type=='MESH' and not o.hide_render)
a,m,v,im,mat,c=snapshot(93);start=count()
def sides():
 shell=next(o.data for o in bpy.context.scene.objects if o.get('node_id')==2392)
 return np.array([v.uv[:] for v in shell.uv_layers['FE84_Panel'].data]).reshape(-1,3,2)
old=sides()
version=96 if '--v096' in sys.argv else 95
b,n,w,im2,mat2,c2=snapshot(version)
print('evaluated triangles',start,count(),'images',im2.keys()-im.keys(),im.keys()-im2.keys(),'materials',mat2-mat,mat-mat2)
assert c['nodes']==c2['nodes']==1566 and v==w
for k in a:
 if a[k]['node_id'] is not None:
  for t in a[k]:
   if t=='uv' and a[k]['node_id']==2392:
    assert {name for name in a[k][t] if a[k][t][name]!=b[k][t][name]}=={'FE84_Panel'}
    assert set(np.flatnonzero((old!=sides()).any((1,2))))=={k+j for k in (842,902,904,936,966,990,992,1002) for j in (0,1)}
    continue
   if t=='vertices' and a[k]['node_id'] in [2154,2268]:continue
   assert a[k][t]==b[k][t],(k,t)
for k in im2.keys()-im.keys():
 assert im2[k][0]==hashlib.sha256((Path('outputs')/k).read_bytes()).digest()
for k in im.keys()&im2.keys():assert im[k]==im2[k]
print('PASS original transforms, parents, names, source attributes, packed images')
from pathlib import Path
import bpy,math,numpy as np,sys,json
from mathutils import Vector,Matrix,Quaternion
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
ids=[1680,1682,1692,1694,1696,1698,1706,1708,1710,1712,1714,1732,1736,1738,1740,1742,1744,1746]
guards={1698,1712,1714,1732}
def parts(i):
 return (s.objects[f'FE70 • {i} lever'],s.objects[f'FE76 • {i} sphere'],s.objects[f'FE70 • {i} mount'])

from mathutils.bvhtree import BVHTree
def tree(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return BVHTree.FromPolygons([ev.matrix_world@v.co for v in ev.data.vertices],[p.vertices[:] for p in ev.data.polygons])
eye=Vector((.79+1.610*.3048-.478,18.205-63.592*.3048+1.194,2.4*.3048+.028-.84))
lamps={o.name:tree(o) for o in s.objects if o.name.startswith('SLM61 •') or o.name.endswith(' • Barrel') or o.get('node_id') in [2154,*range(2249,2269)]}
lamps['rail']=tree(s.objects['FE83 • GEN rail'])
for o in s.objects:
 if o.type=='MESH' and o.name.endswith(' • Glass') and 'FE89_Wear' in o.data.uv_layers:
  print('glass normal',o.name,(o.matrix_world.to_3x3()@o.data.polygons[1].normal).x)
rays=0
for i in ids:
 l,b,m=parts(i)
 ball=tree(b);mount=tree(m);hits={};gap=100
 close={n:t for n,t in lamps.items() if t.find_nearest(m.matrix_world.translation)[3]<.031}
 for ang in range(0 if i in (1736,1738) else -40,41,1):
  d[i].parent.rotation_mode="QUATERNION"
  d[i].parent.rotation_quaternion=Quaternion((0,0,1),math.radians(ang+(40 if i in guards else 0)))
  bpy.context.view_layer.update()
  lever=tree(l)
  depth=min((m.matrix_world@v.co).x for v in m.data.vertices[280:320])-max(max((b.matrix_world@v.co).x for v in b.data.vertices),max((l.matrix_world@v.co).x for v in l.data.vertices[:24]))
  if depth<0:hits.setdefault('protrude',[]).append(ang)
  if not lever.overlap(ball):hits.setdefault('ball lost',[]).append(ang)
  if lever.overlap(mount):hits.setdefault('socket',[]).append(ang)
  if i in (1680,1682,1692,1694,1696) and ang%10==0:
   for dist in (.009,.014,.019):
    point=l.matrix_world@Vector((dist,0,0))
    for origin in (eye,point+Vector((1,0,0))):
     ray=point-origin
     t0=lever.ray_cast(origin,ray.normalized(),ray.length)[3]
     assert t0 is not None
     blocked=[k for k,t in close.items() if t.ray_cast(origin,ray.normalized(),t0)[0] is not None]
     rays+=1
     if blocked:print('occlusion',i,ang,dist,blocked)
     if version==96:assert not blocked,(i,ang,dist,blocked)
  for n,t in close.items():
   if lever.overlap(t):hits.setdefault(n,[]).append(ang)
   if i in [1680,1682,1692,1694,1696] and abs(ang)>=36:
    gap=min(gap,min(t.find_nearest(l.matrix_world@v.co)[3] for v in l.data.vertices)*1000)
 assert not hits,(i,hits)
 print('TEST',i,{k:(min(a),max(a)) for k,a in hits.items()},round(gap,3),flush=True)

print('sampled rays',rays)
for i in (1700,1716,1718,1734):
 o=s.objects[f'FE70 • {i} cover']
 par=d[i].parent;par.rotation_mode='QUATERNION'
 hits={}
 for a0 in range(81):
  par.rotation_quaternion=Quaternion((0,0,1),math.radians(a0));bpy.context.view_layer.update()
  bvh=tree(o)
  for n,t in lamps.items():
   if bvh.overlap(t):hits.setdefault(n,[]).append(a0)
 assert not hits,(i,hits)
 print('cover',i,{k:(min(a),max(a)) for k,a in hits.items()})
