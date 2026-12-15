import numpy as np,shapely as sh,json
from pathlib import Path
c,v,f=json.loads(Path('work/face76.json').read_text())
a=np.array(v)[f]
for mode in ('trial','all'):
 holes=sh.union_all([sh.Point(z[1:]).buffer(6.7,quad_segs=10) for k,z in c.items() if mode=='all' or k=='1744'])
 out={};removed=0
 for j,t in enumerate(a):
  main=np.max(abs(t[:,0]+76.394))<.01
  if not main:
   if t[:,0].max()<-75.4 or t[:,0].max()>-74.4:continue
   if not any((mode=='all' or k=='1744') and min(np.linalg.norm(t[:,1:]-z[1:],axis=1))<6.7 for k,z in list(c.items())[-4:]):continue
   if t[:,0].min()<-75.5:
    out[j]=[]
    continue
  p=sh.Polygon(t[:,1:])
  if not p.intersects(holes):continue
  q=p.difference(holes)
  triangles=sh.constrained_delaunay_triangles(q)
  assert abs(q.area-triangles.area)<1e-6
  if main:removed+=p.area-q.area
  inv=np.linalg.inv(np.c_[t[:,1:],np.ones(3)])
  out[j]=[]
  for tri in triangles.geoms:
   coords=np.array(sh.orient_polygons(tri).exterior.coords)[:3]
   weights=np.c_[coords,np.ones(3)]@inv
   assert weights.min()>-1e-6
   out[j].append(weights.tolist())
 assert abs(removed-holes.area)<.001
 print(mode,len(out),sum(map(len,out.values())),removed)
 Path('work/cut76_'+mode+'.json').write_text(json.dumps(out))
