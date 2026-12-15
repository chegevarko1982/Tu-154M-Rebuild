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
for k in ['Detail','Seat','Side']:render(k,'Orig')
