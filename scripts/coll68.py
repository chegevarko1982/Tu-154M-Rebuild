import bpy,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
s=bpy.context.scene;graph=bpy.context.evaluated_depsgraph_get()
def tree(o):
 ev=o.evaluated_get(graph)
 return BVHTree.FromPolygons([ev.matrix_world@v.co for v in ev.data.vertices],[p.vertices[:] for p in ev.data.polygons])
bounds={}
for o in s.objects:
 if o.type!='MESH' or o.hide_render: continue
 pts=np.array([o.matrix_world@Vector(v) for v in o.bound_box])
 bounds[o]=(pts.min(0),pts.max(0))
for o in s.objects:
 if not o.get('lamp_node'):continue
 lo,hi=bounds[o];t=tree(o)
 for e,(a,b) in bounds.items():
  if e==o or e.get('node_id') in (o['lamp_node'],2392) or (lo>b).any() or (hi<a).any():continue
  if t.overlap(tree(e)):print('HIT',o.name,e.name,e.get('node_id'))
print('Checked',len(bounds))
