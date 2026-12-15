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
 sc.cycles.use_denoising=False;sc.cycles.samples=5;sc.cycles.max_bounces=1;sc.cycles.transparent_max_bounces=5;sc.cycles.seed=39;sc.cycles.use_adaptive_sampling=False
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
for k in ['Detail','Side','Seat']:render(k,'Volt0')
night();render('Detail','VoltNight0')
