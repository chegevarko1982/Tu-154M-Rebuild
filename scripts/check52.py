import bpy,json,hashlib,numpy as np
from pathlib import Path
out=Path.cwd()/'outputs'
def digest(ar):return hashlib.sha256(ar.tobytes()).hexdigest()
def snapshot():
 d={}
 for o in bpy.context.scene.objects:
  if 'node_id' not in o:continue
  t=[o.name,o.get('ASOBO_unique_id'),o.get('animation_names'),o.parent.name if o.parent else None, np.array(o.matrix_basis).round(5).tolist()]
  if o.type=='MESH':
   m=o.data;t.extend([m.materials[0].name,len(m.polygons)])
   for data,k,s,dt in [(m.vertices,'co',3,'f4'),(m.loops,'vertex_index',1,'i4'),(m.attributes['source_triangle'].data,'value',1,'i4'),(m.attributes['source_vertex'].data,'value',1,'i4')]+[(l.data,'uv',2,'f4') for l in m.uv_layers]:
    ar=np.empty(len(data)*s,dt);data.foreach_get(k,ar);t.append(digest(ar))
  d[o['node_id']]=t
 imgs={im.name:hashlib.sha256(im.packed_file.data).hexdigest() for im in bpy.data.images if im.packed_file}
 return d,imgs,len(bpy.data.materials)
base=snapshot()
bpy.ops.wm.open_mainfile(filepath=str(out/'Tu154M_FE_v052.blend'))
now=snapshot();print('QA',len(now[0]),sum(x[6] for x in now[0].values() if len(x)>6),base[2],now[2],len(now[1]),set(now[1])-set(base[1]))

assert base[0]==now[0] and all(now[1][k]==v for k,v in base[1].items())
assert now[1]['V115_v052.png']==hashlib.sha256((out/'V115_v052.png').read_bytes()).hexdigest()
from mathutils.bvhtree import BVHTree
sc=bpy.context.scene
objs={a['node_id']:a for a in sc.objects if 'node_id' in a}
host=objs[2122];me=host.data
assert [x.value for j,x in enumerate(me.attributes['source_triangle'].data) if me.polygons[j].material_index==1]==list(range(311,335))
assert me.materials[1].node_tree.nodes.get('Principled BSDF').inputs['Emission Color'].links[0].from_node.image.name=='cockpit_eng_gauges_M_RUS_LIT.png'
def tree(a):
 return BVHTree.FromPolygons([a.matrix_world@v.co for v in a.data.vertices],[x.vertices[:] for x in a.data.polygons])
bolts=[o for o in sc.objects if o.name.startswith('V115 • Screw')]
assert len(bolts)==4 and len(set(o.data.name for o in bolts))==1
for obj in bolts:
 assert not obj.data.validate()
 for b in [objs[2122],objs[1676],bpy.data.objects['V115 • Bezel 96'],bpy.data.objects['V115 • Glass']]:
  assert not tree(obj).overlap(tree(b))
print('PASS: unchanged original meshes and transforms; atlas hash, LIT, bolts, 24 faces. Tris',sum(len(o.data.loop_triangles) for o in sc.objects if o.type=='MESH'))

