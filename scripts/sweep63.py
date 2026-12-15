"""Blender background QA only. Sweep test angles, do not persist a pose."""
from pathlib import Path
import math
from mathutils import Matrix,Vector
import bpy,numpy as np
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
ids=[1674,1676,1678,1702,1720,1722,1724]
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v063'
graph=bpy.context.evaluated_depsgraph_get()
centres={};local={};base={}
def vertices(o,c):
 obj=o.evaluated_get(graph)
 return np.array([obj.matrix_world@v.co-c for v in obj.data.vertices],float)*1000
for i,cap,rim,start in zip(ids,['FE1674 • Hz','V115 • V','FE1678 • A','FE1702 • Cap','FE1720 • Cap','FE1722 • Cap','FE1724 • Cap'],['Hz115','V115','A115','V36','V27','A27 L','A27 R'],[145,311,817,481,649,1129,1297]):
 o=d[i];p=o.parent;centres[i]=c=p.matrix_world.translation.copy()
 assert (o.matrix_world.translation-c).length<1e-7
 assert (p.matrix_world.to_3x3().col[0]-Vector((1,0,0))).length<1e-6
 base[i]=p.matrix_basis.copy()
 obj=o.evaluated_get(graph)
 local[i]=np.array([v.co[:] for v in obj.data.vertices])
 a=vertices(o,c);rad=np.linalg.norm(a[:,1:],axis=1).max()
 assert all(poly.area>1e-15 for poly in obj.data.polygons)
 label='V115' if i==1676 else 'FE'+str(i)
 front=min(vertices(s.objects[cap],c)[:,0])-max(a[:,0])
 glass=min(vertices(s.objects[label+' • Glass'],c)[:,0])-max(a[:,0])
 screw=min(a[:,0])-max(max(vertices(s.objects[f'FE{i} • Dial screw {j}'],c)[:,0]) for j in (1,2))
 host=d[2122];m=host.data
 face=max((host.matrix_world@m.vertices[k].co-c).x*1000 for f,t in zip(m.polygons,m.attributes['source_triangle'].data) if start<=t.value<start+24 for k in f.vertices)
 panel=min(a[:,0])-face
 n=96 if i==1676 else 72
 ring=vertices(s.objects[f'{rim} • Bezel {n}'],c)
 bore=np.linalg.norm(ring[:,1:],axis=1).min()*math.cos(math.pi/n)
 print(i,'radius, rim, cap, glass, internal screws, face',np.round([rad,bore-rad,front,glass,screw,panel],4))
 assert min(bore-rad,front,glass,screw,panel)>.15
 # Axial and radial separation holds continuously around the local X axis.
worst=0
for angle in range(-120,121,5):
 for i in ids:
  d[i].parent.matrix_basis=base[i]@Matrix.Rotation(math.radians(-angle-2),4,'X')
 bpy.context.view_layer.update()
 for i in ids:
  o=d[i];c=centres[i];a=vertices(o,c)
  assert (o.matrix_world.translation-c).length<1e-7
  expected=local[i]@np.array(o.matrix_world.to_3x3()).T*1000
  assert abs(a-expected).max()<.0003
  tip=a[local[i][:,1]>local[i][:,1].max()-1e-6].mean(0)
  actual=math.degrees(math.atan2(tip[1],tip[2]))
  worst=max(worst,abs(actual-angle))
assert worst<.06,worst
print('PASS: 343 poses, maximum deviation from nominal ray in degrees',round(worst,5))
