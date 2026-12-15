from pathlib import Path
import sys,bpy,numpy as np
sys.path.insert(0,str(Path.cwd()/'scripts'))
from check58 import snapshot
def get(version):
 a,slots,vis,images,mats,counts=snapshot(version)
 graph=bpy.context.evaluated_depsgraph_get()
 d={o.get('node_id'):o for o in bpy.context.scene.objects}
 for o in bpy.context.scene.objects:
  a[o.name]['world']=tuple(tuple(row) for row in o.matrix_world)
 host=d[2155].evaluated_get(graph).data
 ids={v.value for v in host.attributes['source_triangle'].data}
 assert len(ids)==len(host.polygons)
 return a,slots,vis,images,mats,counts,ids,len(host.loop_triangles)
a,m,v,im,mat,c,ids,t=get(63)
b,n,w,im2,mat2,c2,ids2,t2=get(64)
s=bpy.context.scene;d={o.get('node_id'):o for o in s.objects}
assert c['nodes']==c2['nodes']==1566
assert set(b)-set(a)=={f'GEN{i} • Barrel' for i in [1,2,3]}
cuts=[(1395,1556),(3886,3989),(5520,5541),(5573,5594),(5683,5696)]
assert ids2==ids-{j for start,end in cuts for j in range(start,end+1)}
assert t-t2==324
assert mat2-mat=={'FE • Satin barrel'} and not mat-mat2
assert im2.keys()-im.keys()=={'FE_gen64.png'}
for key,data in im.items():assert im2[key]==data
assert bpy.data.images['FE_gen64.png'].packed_file
for name,base in a.items():
 new=b[name]
 if base.get('node_id') in (2264,2263,2262):
  new['uv'].pop('FE_Gen64')
  base.pop('smooth');new.pop('smooth')
 assert new==base,(name,[k for k in base if base[k]!=new[k]])
 assert v[name]==w[name] and m.get(name)==n.get(name)
graph=bpy.context.evaluated_depsgraph_get()
delta=t2-t
for j,i in enumerate((2264,2263,2262),1):
 o=d[i];ev=o.evaluated_get(graph);case=s.objects[f'GEN{j} • Barrel']
 assert o.parent==case.parent and o.active_material.users==1 and f'gen_fail_{j}_' in o.active_material.name
 nt=o.active_material.node_tree
 pr=nt.nodes['Principled BSDF']
 assert pr.inputs['Emission Strength'].default_value==0
 for socket in ['Base Color','Emission Color']:
  assert pr.inputs[socket].links[0].from_node.image.name=='FE_gen64.png'
 a0=np.array([(ev.matrix_world@v.co-case.matrix_world.translation)[:] for v in ev.data.vertices])*1000
 r=np.linalg.norm(a0[:,1:],axis=1)
 assert r.max()<5.2 and a0[:,0].max()>.65
 assert ev.data.uv_layers['TEXCOORD_0'].active_render
 delta+=len(ev.data.loop_triangles)-len(o.data.loop_triangles)+len(case.data.loop_triangles)
 print(j,'lens tris',len(ev.data.loop_triangles),'housing tris',len(case.data.loop_triangles),'radius',round(r.max(),3))
print('PASS: net added triangles',delta,'original IDs, source UVs and outside faces preserved')

