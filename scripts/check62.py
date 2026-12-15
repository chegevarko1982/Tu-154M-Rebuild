"""Run after check61.py. Compare v061 to the three unit badges in v062."""
from pathlib import Path
import bpy,numpy as np,sys
sys.path.insert(0,str(Path.cwd()/'scripts'))
from check58 import snapshot
from mathutils.bvhtree import BVHTree
def read(n):
 a=snapshot(n)
 im=bpy.data.images[f'FE_scales{n}.png']
 assert im.packed_file
 pixels=np.empty(len(im.pixels),'f4')
 im.pixels.foreach_get(pixels)
 return a,pixels.reshape(1024,2048,4)
(a,ma,va,ia,sa,ca),old=read(61)
(b,mb,vb,ib,sb,cb),new=read(62)
assert b.keys()-a.keys()=={'FE1674 • Hz','FE1678 • A'}
assert cb['triangles']-ca['triangles']==128 and cb['nodes']==ca['nodes']==1566
assert not sa-sb and sb-sa=={'FE • Hz A V'}
for k in a:
 assert va[k]==vb[k]
 if k=='FE1702 • Cap':
  assert {p for p in a[k] if a[k][p]!=b[k][p]}=={'basis','uv'}
 else:
  assert a[k]==b[k] and ma.get(k)==mb.get(k),k
ia.pop('FE_scales61.png');ib.pop('FE_scales62.png')
assert ia==ib
assert np.array_equal(old[512:],new[512:]) and np.array_equal(old[:512,:512],new[:512,:512])
s=bpy.context.scene;d={o.get('node_id'):o for o in s.objects}
def tree(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
for i,name in [(1674,'Hz'),(1678,'A'),(1702,'Cap')]:
 cap=s.objects[f'FE{i} • {name}'];needle=d[i];g=s.objects[f'FE{i} • Glass']
 assert cap.active_material.name=='FE • Hz A V'
 assert cap.parent==s.objects['V115 • V'].parent
 disk=tree(cap)
 for o in [needle,g,s.objects[f'FE{i} • Dial screw 1'],s.objects[f'FE{i} • Dial screw 2']]:
  assert not disk.overlap(tree(o)),o.name
 c=needle.matrix_world.translation
 def xx(o):return [(o.matrix_world@v.co-c).x*1000 for v in o.data.vertices]
 dn=min(xx(cap))-max(xx(needle));dg=min(xx(g))-max(xx(cap))
 assert dn>.49 and dg>2.59
 print(name,round(dn,3),round(dg,3))
print('PASS: all scales pixel-identical to v061, original bindings and transforms preserved, disks clear')
