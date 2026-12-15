from pathlib import Path
import bpy,sys,numpy as np,math,bmesh
sys.path.insert(0,str(Path.cwd()/'scripts'))
from check58 import snapshot
caps=[1700,1716,1718,1734]
def vis(i):return bpy.context.scene.objects[f'FE70 • {i} cover']
def check():
 dg=bpy.context.evaluated_depsgraph_get()
 return {o.name:(tuple(np.array(o.matrix_basis).flat),tuple(np.array(o.matrix_parent_inverse).flat),o.hide_get(),tuple((c.name,c.type,getattr(c,'max_z',None)) for c in o.constraints)) for o in bpy.context.scene.objects},sum(len(vis(i).evaluated_get(dg).data.loop_triangles) for i in caps)
a,m,v,im,mat,c=snapshot(78);old,base=check()
b,n,w,im2,mat2,c2=snapshot(79);now,after=check()
assert old==now and v==w and im==im2 and mat==mat2 and c2['nodes']==c['nodes']==1566
for k in a:
 if k not in [vis(i).name for i in caps]:assert a[k]==b[k] and m.get(k)==n.get(k),k
 else:assert a[k]['parent']==b[k]['parent'] and m[k][0]==n[k][0] and a[k]['uv'].keys()==b[k]['uv'].keys()
print('PASS identity; evaluated triangles',base,after,after-base)
from mathutils.bvhtree import BVHTree
dg=bpy.context.evaluated_depsgraph_get()
for i in caps:
 o=vis(i)
 m=o.evaluated_get(dg).data
 bm=bmesh.new();bm.from_mesh(m)
 tree=BVHTree.FromBMesh(bm);bm.faces.ensure_lookup_table()
 overlaps=[(j,k) for j,k in tree.overlap(tree) if j<k and not set(bm.faces[j].verts)&set(bm.faces[k].verts)]
 print(i,'open',sum(not e.is_manifold for e in bm.edges),'self',len(overlaps),'zero',sum(f.calc_area()<1.e-14 for f in bm.faces),'vol',bm.calc_volume())
 assert not overlaps and all(e.is_manifold and e.is_contiguous for e in bm.edges)
 assert all(f.calc_area()>1.e-14 for f in bm.faces)
 bm.free()
exec(Path('scripts/sweep71.py').read_text(encoding='utf-8-sig').replace("('lever',stick)","('lever',stick),('ball',tree(s.objects[f'FE76 • {tog} sphere']))"))
