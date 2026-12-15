import bpy,numpy as np,json
from pathlib import Path
s=bpy.context.scene;d={o.get('node_id'):o for o in s.objects}
targets=[1674,1678,1702,1720,1722,1724]
for im in bpy.data.images:
 if 'gauges_M_RUS' in im.name:
  print(im.name,im.size[:]);Path('work/'+im.name).write_bytes(im.packed_file.data)
m=d[2122].data
data={}
for i,start in zip(targets,[145,817,481,649,1129,1297]):
 rows=[]
 for t,p in zip(m.attributes['source_triangle'].data,m.polygons):
  if start<=t.value<start+24:
   for j in p.loop_indices:
    u,v=m.uv_layers['TEXCOORD_0'].data[j].uv
    x,y,z=d[2122].matrix_world@m.vertices[m.loops[j].vertex_index].co-d[i].matrix_world.translation
    rows.append([y*1000,z*1000,1,u*4096,(1-v)*4096])
 a=np.array(rows)
 M=np.linalg.lstsq(a[:,:3],a[:,3:],rcond=None)[0]
 print(i,M.round(3).flatten(),np.max(abs(a[:,:3]@M-a[:,3:])))
 data[i]=[start,M.tolist()]
Path('work/dials58.json').write_text(json.dumps(data))

