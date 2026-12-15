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
bpy.ops.wm.open_mainfile(filepath=str(out/'Tu154M_FE_v033_recovered.blend'))
now=snapshot();print('QA',len(now[0]),sum(x[6] for x in now[0].values() if len(x)>6),base[2],now[2],len(now[1]),set(now[1])-set(base[1]))
assert base[0]==now[0] and base[2]==now[2] and all(now[1][k]==v for k,v in base[1].items())
mat=bpy.data.materials['cockpit_eng_shell_M_RUS_lit']
bs=mat.node_tree.nodes.get('Principled BSDF')
assert next(t for t in mat.node_tree.nodes if t.label.startswith('115 V')).image.colorspace_settings.name=='Non-Color'
print('QA PASS',flush=True)
assert now[1]['FE_115_v032_Roughness.png']==hashlib.sha256((out/'FE_115_v032_Roughness.png').read_bytes()).hexdigest()

print('MAP PASS',bpy.context.scene.cycles.device)
