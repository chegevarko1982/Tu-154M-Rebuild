import bpy,numpy as np,json
from pathlib import Path
d={o.get('node_id'):o for o in bpy.context.scene.objects}
rows={}
for i in [2154,*range(2249,2269)]:
 o=d[i];m=o.data;mat=o.active_material;nt=mat.node_tree
 b=nt.nodes['Principled BSDF']
 a=np.array([v.uv[:] for v in m.uv_layers['TEXCOORD_0'].data])*[4096,-4096]+[0,4096]
 v=np.array([o.matrix_world@m.vertices[l.vertex_index].co for l in m.loops])*1000
 print(i,mat.name.split('RUS_')[-1],np.round((a.min(0)+a.max(0))/2,1),np.round(a.ptp(0) if hasattr(a,'ptp') else np.ptp(a,0)),np.round(np.ptp(v,0),2),b.inputs['Emission Color'].links[0].from_node.name)
 rows[i]=[mat.name,a.tolist(),v.tolist(),o.name]
 if i in (2154,2262):
  print([(n.name,n.image.name)for n in nt.nodes if n.type=='TEX_IMAGE'],[(l.from_node.name,l.to_socket.name)for l in nt.links],m.uv_layers.keys(),list(o.keys()))
Path('work/lamps90.json').write_text(json.dumps(rows))
