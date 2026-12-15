from pathlib import Path
import bpy,sys,json,numpy as np
from mathutils import Vector
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
ids=[1676,1674,1678,1702,1720,1722,1724]
shell=d[2392];drill=s.objects['FE76 • Drilled panel']
def heads(i):return [s.objects[('V115' if i==1676 else 'FE'+str(i))+f' • Screw {k}']for k in range(1,5)]
def loc(o):return np.array(o.matrix_world.translation)*1000

print([(i.name,bool(i.packed_file))for i in bpy.data.images if '85663'in i.name or '2513'in i.name])
c={}
for i in ids:
 a=loc(d[i]);b=np.array([loc(o) for o in heads(i)])
 print(i,a.round(2), (b-a).round(2).tolist())
 c[i]=[a.tolist(),b.tolist()]
print([o.name for o in s.objects if 'V115'in o.name])
out=[]
for o in [shell,drill]:
 m=o.data;v=np.array([o.matrix_world@x.co for x in m.vertices])*1000
 out.append({f.index:v[list(f.vertices)].tolist() for f in m.polygons if (o==drill or f.material_index==1 and not m.attributes['fe76_cut'].data[f.index].value) and abs(v[list(f.vertices),0]+76.394).max()<.01})
 print(o.name,len(out[-1]),m.uv_layers.keys(),[a.name for a in m.materials])
Path('work/face92.json').write_text(json.dumps([c,out]))
