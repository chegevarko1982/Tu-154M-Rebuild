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
bpy.ops.wm.open_mainfile(filepath=str(out/'Tu154M_FE_v033.blend'))
now=snapshot();print('QA',len(now[0]),sum(x[6] for x in now[0].values() if len(x)>6),base[2],now[2],len(now[1]),set(now[1])-set(base[1]))
assert base[0]==now[0] and base[2]==now[2] and all(now[1][k]==v for k,v in base[1].items())
mat=bpy.data.materials['cockpit_eng_shell_M_RUS_lit']
bs=mat.node_tree.nodes.get('Principled BSDF')
assert next(t for t in mat.node_tree.nodes if t.label.startswith('115 V')).image.colorspace_settings.name=='Non-Color'
print('QA PASS',flush=True)
assert now[1]['FE_115_v032_Roughness.png']==hashlib.sha256((out/'FE_115_v032_Roughness.png').read_bytes()).hexdigest()
sc=bpy.context.scene
sc.cycles.samples=2;sc.cycles.max_bounces=0;sc.cycles.use_denoising=False
sc.world.node_tree.nodes.get('Background').inputs[1].default_value=0
bpy.data.lights['Window'].energy=.32
from mathutils import Vector
cam=sc.camera;cam.location=(.365,-.416,.045);cam.rotation_euler=(Vector((-.076,-.451,-.049))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=49
sc.render.resolution_percentage=60
for z in bpy.data.materials:
 if z.node_tree:
  shader=z.node_tree.nodes.get('Principled BSDF')
  if shader and shader.inputs['Emission Color'].is_linked:shader.inputs['Emission Strength'].default_value=1.5
for j in [1,0]:
 if not j:mat.node_tree.links.remove(bs.inputs['Roughness'].links[0])
 sc.render.filepath=str(Path.cwd()/'work'/f'DNight{j}.png');bpy.ops.render.render(write_still=True)
