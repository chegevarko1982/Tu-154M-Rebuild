from pathlib import Path
import math,bpy,numpy as np,sys
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
ids=[1680,1682,1692,1694,1696,1698,1706,1708,1710,1712,1714,1732,1736,1738,1740,1742,1744,1746,1700,1716,1718,1734].copy()[:-4]
guards={1698,1712,1714,1732}
def vis(i,t):return s.objects[f'FE70 • {i} {t}']
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v075'
trial=sys.argv[-1]=='trial'
import json
o=d[2392];m=o.data
v=np.array([o.matrix_world@x.co for x in m.vertices])*1000
centers={i:list(vis(i,'mount').matrix_world.translation*1000) for i in ids}
for i in [1740,1744,1736,1692]:
 a=v-centers[i];a=a[(abs(a[:,0])<8)&(np.linalg.norm(a[:,1:],axis=1)<10)]
 print(i,len(a),np.unique(a.round(1),axis=0)[:20])
print('mat',o.active_material.name)
for f in [624,865,955]:
 p=m.polygons[f];print(f,v[list(p.vertices)],p.normal,p.use_smooth)
Path('work/face76.json').write_text(json.dumps([centers,v.tolist(),[list(p.vertices) for p in m.polygons]]))
