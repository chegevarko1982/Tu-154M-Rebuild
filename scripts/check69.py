from pathlib import Path
import bpy,sys,numpy as np
sys.path.insert(0,str(Path.cwd()/'scripts'))
from check58 import snapshot
targets={2154,*range(2249,2262),*range(2265,2269)}
def stats():
 dg=bpy.context.evaluated_depsgraph_get()
 d={o.get('node_id'):o for o in bpy.context.scene.objects}
 def ev(o):return o.evaluated_get(dg).data
 ids={v.value for v in ev(d[2155]).attributes['source_triangle'].data}
 tris=sum(len(ev(o).loop_triangles) for o in bpy.context.scene.objects if o.type=='MESH' and (o.get('node_id') in targets|{2155} or o.get('lamp_node')))
 def state(i):
  nt=d[i].active_material.node_tree;pr=nt.nodes['Principled BSDF']
  return (pr.inputs['Emission Strength'].default_value,tuple((n.name,n.image.name) for n in nt.nodes if n.type=='TEX_IMAGE'),tuple((l.from_node.name,l.to_node.name,l.to_socket.name) for l in nt.links))
 return ids,tris,{i:state(i) for i in targets|{2262,2263,2264}}
a,m,v,im,mat,c=snapshot(67);old,t,sh=stats()
b,n,w,im2,mat2,c2=snapshot(69);new,u,sh2=stats()
assert im==im2 and mat==mat2 and sh==sh2 and m.items()<=n.items() and v.items()<=w.items() and c2['nodes']==1566
assert new<old and len(old-new)==1934
assert len(b)-len(a)==18
for name in a:
 if a[name].get('node_id') in targets:
  for key in ['vertices','smooth']:b[name][key]=a[name][key]
 assert a[name]==b[name],name
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
dg=bpy.context.evaluated_depsgraph_get()
assert {o.get('lamp_node') for o in s.objects if o.get('lamp_node')}==targets
for i in sorted(targets):
 o=d[i].evaluated_get(dg);mesh=o.data
 pts=np.array([o.matrix_world@v.co for v in mesh.vertices])*1000
 assert 22.5<pts[:,0].max()+76.394<23.1
 assert all(len(p.vertices)>=3 and p.area>0 for p in mesh.polygons)
 print(i,len(pts),np.ptp(pts,0).round(2))
print('PASS evaluated triangle delta',u-t)
exec(Path('scripts/coll68.py').read_text(encoding='utf-8-sig'))
