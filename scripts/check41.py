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
bpy.ops.wm.open_mainfile(filepath=str(out/'Tu154M_FE_v041.blend'))
now=snapshot();print('QA',len(now[0]),sum(x[6] for x in now[0].values() if len(x)>6),base[2],now[2],len(now[1]),set(now[1])-set(base[1]))
assert base[1]==now[1] and base[2]+1==now[2] and set(base[0])==set(now[0])
assert [i for i in base[0] if base[0][i]!=now[0][i]]==[1684]
assert now[0][1684][:5]+now[0][1684][6:]==base[0][1684][:5]+base[0][1684][6:]
import bpy,numpy as np,math,collections
from pathlib import Path
from mathutils import Vector
D=Path.cwd();sc=bpy.context.scene
o=next(o for o in sc.objects if o.get('node_id')==1684)
assert o.parent['node_id']==1685
sc.render.threads_mode='FIXED';sc.render.threads=2;sc.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
cam=sc.camera
def aim(obj,p,t):
 obj.location=p;obj.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def render(k,s):
 sc.cycles.use_denoising=False;sc.cycles.samples=6;sc.cycles.max_bounces=0;sc.cycles.seed=39;sc.cycles.use_adaptive_sampling=False
 sc.render.resolution_percentage=100;sc.render.resolution_x=840;sc.render.resolution_y=600
 sc.render.use_border=False
 cam.data.clip_start=.002
 if k=='Seat':
  aim(cam,(.79+1.610*.3048-.478,18.205-63.592*.3048+1.194,2.4*.3048+.028-.84),(-.076,.016,-.077));cam.data.lens=25
  sc.render.resolution_x=3000;sc.render.resolution_y=2000;sc.render.use_border=True;sc.render.use_crop_to_border=True
  sc.render.border_min_x=.007;sc.render.border_max_x=.287;sc.render.border_min_y=.37;sc.render.border_max_y=.67
 else:
  c=o.matrix_world.translation.copy();c.x+=.011
  aim(cam,c+Vector((.135,.045,.033) if k=='Detail' else (.116,-.081,.036)),c)
  cam.data.lens=71
 sc.render.filepath=str(D/'work'/(k+s+'.png'));bpy.ops.render.render(write_still=True)

mat=o.data.materials[0];old=bpy.data.materials[base[0][1684][5]]
assert mat.users==1 and mat.name=='FE_115V_Black_Phenolic'
def check(m):
 nodes=m.node_tree.nodes;bs=nodes.get('Principled BSDF')
 return sorted([(n.image.name,n.image.colorspace_settings.name) for n in nodes if n.type=='TEX_IMAGE']),bs.inputs['Emission Color'].links[0].from_node.image.name,bs.inputs['Emission Strength'].default_value
assert check(mat)==check(old)
print('PASS: only 1684 material changed',check(mat),flush=True)
l=bpy.data.objects['Window'];l.data.energy=.6;l.data.color=(1,.56,.29)
sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.024
for m in bpy.data.materials:
 if m.node_tree:
  pr=m.node_tree.nodes.get('Principled BSDF')
  if pr and pr.inputs['Emission Color'].is_linked:pr.inputs['Emission Strength'].default_value=.8
render('Detail','DarkBlack')
o.data.materials[0]=old
render('Detail','DarkOld')

