from pathlib import Path
import bpy,sys,numpy as np
sys.path.insert(0,str(Path.cwd()/'scripts'))
from check58 import snapshot
def count():
 dg=bpy.context.evaluated_depsgraph_get()
 return sum(len(o.evaluated_get(dg).data.loop_triangles) for o in bpy.context.scene.objects if o.type=='MESH' and not o.hide_render)
a,m,v,im,mat,c=snapshot(90);start=count()
b,n,w,im2,mat2,c2=snapshot(93)
print(c,c2,start,count(),count()-start)
assert mat==mat2 and im==im2 and v.items()<=w.items()
from pathlib import Path
import bpy,sys,json,numpy as np
from mathutils import Vector
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
ids=[1676,1674,1678,1702,1720,1722,1724]
shell=d[2392];drill=s.objects['FE76 • Drilled panel']
def heads(i):return [s.objects[('V115' if i==1676 else 'FE'+str(i))+f' • Screw {k}']for k in range(1,5)]
def loc(o):return np.array(o.matrix_world.translation)*1000

hs={o.name for i in ids for o in heads(i)}
for k in a:
 if k not in hs:assert a[k]==b[k] and m.get(k)==n.get(k),k
 else:
  assert abs(loc(s.objects[k])[0]+77.394)<.003
  assert a[k]['parent']==b[k]['parent'] and m[k][0]==n[k][0]
  obj=s.objects[k];coords=np.array([v.co[:] for v in obj.data.vertices])*1000
  assert abs(coords[:,0].max()-1.64)<.001 and abs(np.linalg.norm(coords[:,1:],axis=1).max()-2.8)<.001
  assert np.isfinite(np.array([u.uv[:]for u in obj.data.uv_layers['FE84_Panel'].data])).all()
o=s.objects['FE92 • Instrument seats']
x=np.array([o.matrix_world@v.co for v in o.data.vertices])*1000
assert abs(x[:,0].min()+77.394)<.003 and abs(x[:,0].max()+76.394)<.003
dg=bpy.context.evaluated_depsgraph_get()
for obj in [shell,drill]:
 mm=obj.data
 assert sum(not v.value for v in mm.attributes['fe76_cut'].data)==len(obj.evaluated_get(dg).data.polygons)
print('PASS 28 seats, depth',np.ptp(x[:,0]),'nodes, matrices, UV, slots, materials, texture hashes, masks')
