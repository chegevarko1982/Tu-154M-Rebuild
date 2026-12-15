"""Run in Blender from project root, check paired scenes and the packed atlas."""
from pathlib import Path
import bpy,numpy as np
from mathutils.bvhtree import BVHTree
import sys
sys.path.insert(0,str(Path.cwd()/'scripts'))
from check58 import snapshot
def get(version):
 a=snapshot(version)
 im=bpy.data.images['FE_scales58.png' if version==59 else 'FE_scales60.png']
 assert im.packed_file
 pixels=np.empty(len(im.pixels),'f4')
 im.pixels.foreach_get(pixels)
 return a,pixels.reshape(1024,2048,4)
(a,ma,va,ia,sa,ca),old=get(59)
(b,mb,vb,ib,sb,cb),new=get(60)
assert set(a)==set(b) and va==vb
assert ca['triangles']==cb['triangles'] and ca['nodes']==cb['nodes']==1566
assert [k for k in a if a[k]!=b[k]]==['FE1720 • Cap']
assert [k for k in a['FE1720 • Cap'] if a['FE1720 • Cap'][k]!=b['FE1720 • Cap'][k]]==['basis']
assert {k for k in ma if ma[k]!=mb[k]}=={'FE1720 • Glass','V27 • Bezel 72'}
assert sa<=sb and len(sb-sa)==2
ia.pop('FE_scales58.png');ib.pop('FE_scales60.png')
assert ia==ib
assert np.array_equal(old[:512],new[:512]) and np.array_equal(old[:, :1536],new[:, :1536])
assert np.any(old!=new)
s=bpy.context.scene
def tree(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
cap=tree(s.objects['FE1720 • Cap'])
for o in s.objects:
 if (o.name.startswith('FE1720 •') and o.name!='FE1720 • Cap') or o.get('node_id')==1720 or o.name=='V27 • Bezel 72':
  assert not cap.overlap(tree(o)),o.name
print('PASS: V27 static clearance, unchanged source geometry, UV and bindings, other atlas tiles identical')
