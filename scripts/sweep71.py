exec(open('scripts/render70.py',encoding='utf-8-sig').read().split('\npose()')[0])
from mathutils.bvhtree import BVHTree
def tree(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return BVHTree.FromPolygons([ev.matrix_world@v.co for v in ev.data.vertices],[p.vertices[:] for p in ev.data.polygons])
def vis(i,t):return s.objects[f'FE70 • {i} {t}']

pose()
for cap,lamp,tog in [(1700,2265,1698),(1716,2252,1714),(1718,2251,1712),(1734,2261,1732)]:
 h=tree(s.objects[f'SLM61 • {lamp}']);lens=tree(d[lamp]);w=tree(vis(tog,'mount'));stick=tree(vis(tog,'lever'))
 hits=[];last=0
 for a in range(0,81):
  d[cap].parent.rotation_quaternion=Quaternion((0,0,1),math.radians(a));bpy.context.view_layer.update()
  t=tree(vis(cap,'cover'));last=round(math.degrees(d[cap].parent.matrix_local.to_quaternion().angle),3)
  for part,bvh in [('lamp',h),('lens',lens),('mount',w),('lever',stick)]:
   if t.overlap(bvh):hits.append((a,part))
 print('cover',cap,'peak',last,'hits',hits[:6])
 assert last==(65 if cap==1700 else 80) and not hits
 for angle in range(20,61):
  d[tog].parent.rotation_quaternion=Quaternion((0,0,1),math.radians(angle));bpy.context.view_layer.update()
  assert not t.overlap(tree(vis(tog,'lever'))),(cap,angle)
print('PASS sweep')
