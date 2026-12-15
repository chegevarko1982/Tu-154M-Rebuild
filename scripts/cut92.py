import numpy as np,shapely as sh,json
from pathlib import Path
c,groups=json.loads(Path('work/face92.json').read_text())
ps=[{k:sh.Polygon(np.array(v)[:,1:]) for k,v in group.items()}for group in groups]
surface=sh.union_all([p for g in ps for p in g.values()])

from shapely.geometry import LineString,Polygon
for mode in ('trial','all'):
 rings=[]
 for i,(a,b) in c.items():
  if mode=='trial' and i!='1676':continue
  p=np.array(a[1:])
  shape=sh.Point(p).buffer(20.55,quad_segs=24)
  for head in b:
   w=np.array(head[1:])-p
   shape=shape.union(LineString([p+.72*w,p+w]).buffer(4.05,quad_segs=6))
  shape=sh.orient_polygons(shape.buffer(1.05,quad_segs=4).buffer(-1.05,quad_segs=4).simplify(.018))
  assert shape.is_valid and not shape.interiors
  q=np.array(shape.exterior.coords)[:-1]
  sides=np.roll(q,-1,axis=0)-q
  inward=np.column_stack([-sides[:,1],sides[:,0]])/np.linalg.norm(sides,axis=1)[:,None]
  v=inward+np.roll(inward,1,axis=0);v/=np.sum(v*inward,axis=1)[:,None]
  inner=q+.32*v
  assert Polygon(inner).is_valid and all(Polygon(inner).exterior.distance(sh.Point(h[1:]))>3.5 for h in b)
  floor=Polygon(inner).difference(sh.Point(p).buffer(19.72,quad_segs=16))
  rings.append([i,q.tolist(),inner.tolist(),[np.array(sh.orient_polygons(f).exterior.coords)[:3].tolist() for f in sh.constrained_delaunay_triangles(floor).geoms]])
 holes=sh.union_all([Polygon(x[1]) for x in rings])
 out=[]
 for g in ps:
  res={}
  for k,tri in g.items():
   if not holes.intersects(tri):continue
   rest=tri.difference(holes)
   ts=sh.constrained_delaunay_triangles(rest)
   assert abs(ts.area-rest.area)<1e-5
   inv=np.linalg.inv(np.c_[np.array(tri.exterior.coords)[:3],np.ones(3)])
   res[k]=[(np.c_[np.array(sh.orient_polygons(t).exterior.coords)[:3],np.ones(3)]@inv).tolist() for t in ts.geoms]
  out.append(res)
 print(mode,[len(g) for g in out],[len(t[1]) for t in rings])
 Path('work/cut92_'+mode+'.json').write_text(json.dumps([out,rings]))
