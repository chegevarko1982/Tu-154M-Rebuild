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

b=bpy.data.objects['V115 • Screw 1']
m=b.data.materials[0];assert m.name=='V115 • Painted steel'
assert len([a for a in sc.objects if a.type=='MESH' and m in a.data.materials[:]])==4
b['slot_wear']=1.0
nt=m.node_tree;link=nt.links.new;pr=nt.nodes.get('Principled BSDF')
def node(k,x,y):
 n=nt.nodes.new('ShaderNode'+k);n.location=(x,y);return n
tc=node('TexCoord',-1830,50);sep=node('SeparateXYZ',-1630,50);link(tc.outputs['Object'],sep.inputs[0])
xy=node('CombineXYZ',-1430,50)
for i in range(2):link(sep.outputs[i+1],xy.inputs[i])
mp=node('VectorMath',-1240,50);mp.operation='MULTIPLY_ADD';mp.inputs[1].default_value=(156.25,156.25,1);mp.inputs[2].default_value=(.5,.5,0);link(xy.outputs[0],mp.inputs[0])
tex=node('TexImage',-1050,50);link(mp.outputs[0],tex.inputs[0])
im=bpy.data.images.load(str(D/'work'/'Slot54.png'));im.colorspace_settings.name='Non-Color';im.pack();tex.image=im
attr=node('Attribute',-990,-340);attr.attribute_type='OBJECT';attr.attribute_name='slot_wear'
height=node('MapRange',-1220,-240);height.inputs[1].default_value=.00089;height.inputs[2].default_value=.00115;link(sep.outputs[0],height.inputs[0])
mask=tex.outputs[0]
for j,e in enumerate([height.outputs[0],attr.outputs['Fac']]):
 mul=node('Math',-730+j*190,-15);mul.operation='MULTIPLY';link(mask,mul.inputs[0]);link(e,mul.inputs[1]);mask=mul.outputs[0]
for i,(k,end) in enumerate([('Base Color',(.41,.405,.38,1)),('Metallic',.94),('Roughness',.315)]):
 sock=pr.inputs[k];a=node('MixRGB',-320,290-240*i)
 a.inputs[1].default_value=sock.default_value if not i else (sock.default_value,)*4
 a.inputs[2].default_value=end if not i else (end,)*4;link(mask,a.inputs[0]);link(a.outputs[0],sock)
sc.render.filepath='//V115_054.png'
bpy.ops.wm.save_as_mainfile(filepath=str(D/'outputs'/'Tu154M_FE_v054.blend'),compress=True)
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

def macro(k,s):
 b=bpy.data.objects['V115 • Screw 1']
 c=b.matrix_world.translation.copy();c.x+=.001
 aim(cam,c+Vector((.068,-.016,.009)),c);cam.data.lens=189;cam.data.clip_start=.002
 sc.render.resolution_percentage=100;sc.render.resolution_x=560;sc.render.resolution_y=390;sc.render.use_border=False
 sc.cycles.use_denoising=False;sc.cycles.samples=12;sc.cycles.max_bounces=1;sc.cycles.transparent_max_bounces=5;sc.cycles.seed=39;sc.cycles.use_adaptive_sampling=False
 if k=='Grazing':
  l=bpy.data.objects['Window'];aim(l,c+Vector((.101,-.29,.108)),c);l.data.energy=5
 sc.render.filepath=str(D/'work'/(k+s+'.png'));bpy.ops.render.render(write_still=True)
macro('Screw','3')
macro('Grazing','3')
bpy.ops.wm.open_mainfile(filepath=str(D/'outputs'/'Tu154M_FE_v054.blend'))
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

def macro(k,s):
 b=bpy.data.objects['V115 • Screw 1']
 c=b.matrix_world.translation.copy();c.x+=.001
 aim(cam,c+Vector((.068,-.016,.009)),c);cam.data.lens=189;cam.data.clip_start=.002
 sc.render.resolution_percentage=100;sc.render.resolution_x=560;sc.render.resolution_y=390;sc.render.use_border=False
 sc.cycles.use_denoising=False;sc.cycles.samples=12;sc.cycles.max_bounces=1;sc.cycles.transparent_max_bounces=5;sc.cycles.seed=39;sc.cycles.use_adaptive_sampling=False
 if k=='Grazing':
  l=bpy.data.objects['Window'];aim(l,c+Vector((.101,-.29,.108)),c);l.data.energy=5
 sc.render.filepath=str(D/'work'/(k+s+'.png'));bpy.ops.render.render(write_still=True)
macro('Screw','4')
macro('Grazing','4')
