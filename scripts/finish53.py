import bpy,numpy as np,math,collections
from pathlib import Path
from mathutils import Vector
D=Path.cwd();sc=bpy.context.scene
o=next(o for o in sc.objects if o.get('node_id')==1676)
assert o.parent['node_id']==1677
sc.render.threads_mode='FIXED';sc.render.threads=2;sc.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
cam=sc.camera
def aim(obj,p,t):
 obj.location=p;obj.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def render(k,s):
 sc.cycles.use_denoising=False;sc.cycles.samples=10;sc.cycles.max_bounces=1;sc.cycles.transparent_max_bounces=5;sc.cycles.seed=39;sc.cycles.use_adaptive_sampling=False
 sc.render.resolution_percentage=100;sc.render.resolution_x=760;sc.render.resolution_y=550
 sc.render.use_border=False
 cam.data.clip_start=.002
 if k=='Seat':
  aim(cam,(.79+1.610*.3048-.478,18.205-63.592*.3048+1.194,2.4*.3048+.028-.84),(-.076,.016,-.077));cam.data.lens=25
  sc.render.resolution_x=3000;sc.render.resolution_y=2000;sc.render.use_border=True;sc.render.use_crop_to_border=True
  sc.render.border_min_x=.007;sc.render.border_max_x=.287;sc.render.border_min_y=.5;sc.render.border_max_y=.8
 else:
  c=o.matrix_world.translation.copy();c.x+=.003
  aim(cam,c+Vector((.112,.007,.004) if k=='Detail' else (.096,-.068,.022)),c)
  cam.data.lens=65
 sc.render.filepath=str(D/'work'/(k+s+'.png'));bpy.ops.render.render(write_still=True)

def night():
 l=bpy.data.objects['Window'];l.data.energy=1.5;l.data.color=(1,.72,.44)
 sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.06
 for m in bpy.data.materials:
  if m.node_tree:
   pr=m.node_tree.nodes.get('Principled BSDF')
   if pr and pr.inputs['Emission Color'].is_linked:pr.inputs['Emission Strength'].default_value=.6

m=bpy.data.materials['V115 • Glass']
nt=m.node_tree
def node(k,x,y):
 n=nt.nodes.new('ShaderNode'+k);n.location=(x,y);return n
link=nt.links.new
g=next(n for n in nt.nodes if n.type in ('BSDF_ANISOTROPIC','BSDF_GLOSSY'))
tr=next(n for n in nt.nodes if n.type=='BSDF_TRANSPARENT')
tc=node('TexCoord',-1600,0)
sep=node('SeparateXYZ',-1400,0);link(tc.outputs['Generated'],sep.inputs[0])
xy=node('CombineXYZ',-1200,0)
for i in [0,1]:link(sep.outputs[i+1],xy.inputs[i])
tex=node('TexImage',-1000,0);link(xy.outputs[0],tex.inputs[0])
im=bpy.data.images.load(str(D/'work'/'V115_wear53.png'));im.colorspace_settings.name='Non-Color';im.pack();tex.image=im
for i,(sock,end) in enumerate([(tr.inputs[0],(.885,.906,.9,1)),(g.inputs['Color'],(.077,.086,.092,1)),(g.inputs['Roughness'],(.52,)*4)]):
 a=node('MixRGB',-650,260-240*i)
 a.inputs[1].default_value=sock.default_value if i!=2 else (sock.default_value,)*4
 a.inputs[2].default_value=end;link(tex.outputs[0],a.inputs[0]);link(a.outputs[0],sock)
sc.render.filepath='//V115_053.png'
bpy.ops.wm.save_as_mainfile(filepath=str(D/'outputs'/'Tu154M_FE_v053.blend'),compress=True)

bpy.ops.wm.open_mainfile(filepath=str(D/'outputs'/'Tu154M_FE_v052.blend'))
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
def extra():
 return {o.name:(o.parent.name if o.parent else None,tuple(s.material.name if s.material else '' for s in o.material_slots),digest(np.array([v.co[:] for v in o.data.vertices])),digest(np.array([v.vertex_index for v in o.data.loops])),len(o.data.loop_triangles)) for o in bpy.context.scene.objects if o.type=='MESH' and 'node_id' not in o}
old=extra()
base=snapshot()
bpy.ops.wm.open_mainfile(filepath=str(out/'Tu154M_FE_v053.blend'))
now=snapshot();print('QA',len(now[0]),sum(x[6] for x in now[0].values() if len(x)>6),base[2],now[2],len(now[1]),set(now[1])-set(base[1]))
assert base[0]==now[0] and base[2]==now[2] and all(now[1][k]==v for k,v in base[1].items())

assert old==extra() and set(now[1])-set(base[1])=={'V115_wear53.png'}
assert bpy.data.images['V115_wear53.png'].colorspace_settings.name=='Non-Color'
print('QA PASS',sum(len(o.data.loop_triangles) for o in bpy.context.scene.objects if o.type=='MESH'),flush=True)
import bpy,numpy as np,math,collections
from pathlib import Path
from mathutils import Vector
D=Path.cwd();sc=bpy.context.scene
o=next(o for o in sc.objects if o.get('node_id')==1676)
assert o.parent['node_id']==1677
sc.render.threads_mode='FIXED';sc.render.threads=2;sc.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
cam=sc.camera
def aim(obj,p,t):
 obj.location=p;obj.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def render(k,s):
 sc.cycles.use_denoising=False;sc.cycles.samples=10;sc.cycles.max_bounces=1;sc.cycles.transparent_max_bounces=5;sc.cycles.seed=39;sc.cycles.use_adaptive_sampling=False
 sc.render.resolution_percentage=100;sc.render.resolution_x=760;sc.render.resolution_y=550
 sc.render.use_border=False
 cam.data.clip_start=.002
 if k=='Seat':
  aim(cam,(.79+1.610*.3048-.478,18.205-63.592*.3048+1.194,2.4*.3048+.028-.84),(-.076,.016,-.077));cam.data.lens=25
  sc.render.resolution_x=3000;sc.render.resolution_y=2000;sc.render.use_border=True;sc.render.use_crop_to_border=True
  sc.render.border_min_x=.007;sc.render.border_max_x=.287;sc.render.border_min_y=.5;sc.render.border_max_y=.8
 else:
  c=o.matrix_world.translation.copy();c.x+=.003
  aim(cam,c+Vector((.112,.007,.004) if k=='Detail' else (.096,-.068,.022)),c)
  cam.data.lens=65
 sc.render.filepath=str(D/'work'/(k+s+'.png'));bpy.ops.render.render(write_still=True)

def night():
 l=bpy.data.objects['Window'];l.data.energy=1.5;l.data.color=(1,.72,.44)
 sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.06
 for m in bpy.data.materials:
  if m.node_tree:
   pr=m.node_tree.nodes.get('Principled BSDF')
   if pr and pr.inputs['Emission Color'].is_linked:pr.inputs['Emission Strength'].default_value=.6

render('Detail','Volt4')
render('Seat','Volt4')
render('Side','Volt4')
night();render('Detail','VoltNight4')
bpy.ops.wm.open_mainfile(filepath=str(D/'outputs'/'Tu154M_FE_v053.blend'))
import bpy,numpy as np,math,collections
from pathlib import Path
from mathutils import Vector
D=Path.cwd();sc=bpy.context.scene
o=next(o for o in sc.objects if o.get('node_id')==1676)
assert o.parent['node_id']==1677
sc.render.threads_mode='FIXED';sc.render.threads=2;sc.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
cam=sc.camera
def aim(obj,p,t):
 obj.location=p;obj.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def render(k,s):
 sc.cycles.use_denoising=False;sc.cycles.samples=10;sc.cycles.max_bounces=1;sc.cycles.transparent_max_bounces=5;sc.cycles.seed=39;sc.cycles.use_adaptive_sampling=False
 sc.render.resolution_percentage=100;sc.render.resolution_x=760;sc.render.resolution_y=550
 sc.render.use_border=False
 cam.data.clip_start=.002
 if k=='Seat':
  aim(cam,(.79+1.610*.3048-.478,18.205-63.592*.3048+1.194,2.4*.3048+.028-.84),(-.076,.016,-.077));cam.data.lens=25
  sc.render.resolution_x=3000;sc.render.resolution_y=2000;sc.render.use_border=True;sc.render.use_crop_to_border=True
  sc.render.border_min_x=.007;sc.render.border_max_x=.287;sc.render.border_min_y=.5;sc.render.border_max_y=.8
 else:
  c=o.matrix_world.translation.copy();c.x+=.003
  aim(cam,c+Vector((.112,.007,.004) if k=='Detail' else (.096,-.068,.022)),c)
  cam.data.lens=65
 sc.render.filepath=str(D/'work'/(k+s+'.png'));bpy.ops.render.render(write_still=True)

def night():
 l=bpy.data.objects['Window'];l.data.energy=1.5;l.data.color=(1,.72,.44)
 sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.06
 for m in bpy.data.materials:
  if m.node_tree:
   pr=m.node_tree.nodes.get('Principled BSDF')
   if pr and pr.inputs['Emission Color'].is_linked:pr.inputs['Emission Strength'].default_value=.6

l=bpy.data.objects['Window'];aim(l,(.09,-.85,.115),(-.0797,-.4978,.0031));l.data.energy=6
render('Detail','Rake4')
bpy.ops.wm.open_mainfile(filepath=str(D/'outputs'/'Tu154M_FE_v052.blend'))
import bpy,numpy as np,math,collections
from pathlib import Path
from mathutils import Vector
D=Path.cwd();sc=bpy.context.scene
o=next(o for o in sc.objects if o.get('node_id')==1676)
assert o.parent['node_id']==1677
sc.render.threads_mode='FIXED';sc.render.threads=2;sc.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
cam=sc.camera
def aim(obj,p,t):
 obj.location=p;obj.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def render(k,s):
 sc.cycles.use_denoising=False;sc.cycles.samples=10;sc.cycles.max_bounces=1;sc.cycles.transparent_max_bounces=5;sc.cycles.seed=39;sc.cycles.use_adaptive_sampling=False
 sc.render.resolution_percentage=100;sc.render.resolution_x=760;sc.render.resolution_y=550
 sc.render.use_border=False
 cam.data.clip_start=.002
 if k=='Seat':
  aim(cam,(.79+1.610*.3048-.478,18.205-63.592*.3048+1.194,2.4*.3048+.028-.84),(-.076,.016,-.077));cam.data.lens=25
  sc.render.resolution_x=3000;sc.render.resolution_y=2000;sc.render.use_border=True;sc.render.use_crop_to_border=True
  sc.render.border_min_x=.007;sc.render.border_max_x=.287;sc.render.border_min_y=.5;sc.render.border_max_y=.8
 else:
  c=o.matrix_world.translation.copy();c.x+=.003
  aim(cam,c+Vector((.112,.007,.004) if k=='Detail' else (.096,-.068,.022)),c)
  cam.data.lens=65
 sc.render.filepath=str(D/'work'/(k+s+'.png'));bpy.ops.render.render(write_still=True)

def night():
 l=bpy.data.objects['Window'];l.data.energy=1.5;l.data.color=(1,.72,.44)
 sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.06
 for m in bpy.data.materials:
  if m.node_tree:
   pr=m.node_tree.nodes.get('Principled BSDF')
   if pr and pr.inputs['Emission Color'].is_linked:pr.inputs['Emission Strength'].default_value=.6

l=bpy.data.objects['Window'];aim(l,(.09,-.85,.115),(-.0797,-.4978,.0031));l.data.energy=6
render('Detail','Rake3')
