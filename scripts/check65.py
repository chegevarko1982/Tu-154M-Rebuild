import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'scripts'))
from check58 import snapshot
a,m,v,im,mat,c=snapshot(64)
b,n,w,im2,mat2,c2=snapshot(65)
assert a==b and v==w
assert {i for i in m if m[i]!=n[i]}=={f'GEN{i} • Barrel' for i in (1,2,3)}
assert mat2-mat=={'GEN • Exposed rim'} and not mat-mat2
assert c2['triangles']==c['triangles'] and c2['nodes']==c['nodes']==1566
im.pop('FE_gen64.png');im2.pop('FE_gen65.png');assert im==im2
atlas=bpy.data.images['FE_gen65.png']
assert atlas.users==6 and atlas.packed_file
d={o.get('node_id'):o for o in bpy.context.scene.objects}
for j,i in enumerate((2264,2263,2262),1):
 mat=d[i].active_material
 assert mat.users==1 and f'gen_fail_{j}_' in mat.name
 nt=mat.node_tree;pr=nt.nodes['Principled BSDF']
 assert pr.inputs['Emission Strength'].default_value==0
 assert pr.inputs['Emission Color'].links[0].from_node.inputs[0].links[0].from_node.image==atlas
 assert pr.inputs['Base Color'].links[0].from_node.image==atlas
 print(j,mat.name)
print('PASS: geometry, UV, transforms, bindings and three independent materials')
