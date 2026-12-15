import bpy,sys
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
cam=s.camera;r=s.render
r.resolution_percentage=100;r.use_border=False
r.image_settings.file_format='PNG'
s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.seed=39;s.cycles.use_adaptive_sampling=False
s.cycles.max_bounces=2;s.cycles.transparent_max_bounces=5;s.cycles.use_denoising=True
cam.data.clip_start=.002
mode=sys.argv[-1]
def shoot(label,pos,lens,c,size):
 r.resolution_x,r.resolution_y=size
 cam.location=Vector(pos) if label=='seat' else c+Vector(pos)
 cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=lens
 r.filepath=str(Path.cwd()/'work'/('v27_'+mode+'_'+label+'.png'))
 bpy.ops.render.render(write_still=True)
center=d[1720].matrix_world.translation.copy()
def face(label):shoot(label,(.11,.002,.001),65,center,(590,545))
face('day')
if mode!='test':
 shoot('seat',(.79+1.610*.3048-.478,18.205-63.592*.3048+1.194,2.4*.3048+.028-.84),144,center,(640,300))
 light=bpy.data.objects['Window'];loc=light.location.copy();rot=light.rotation_euler.copy()
 light.location=center+Vector((.22,-.69,.13));light.rotation_euler=(center-light.location).to_track_quat('-Z','Y').to_euler()
 shoot('edge',(.129,.066,.028),72,center,(590,490))
 light.location=loc;light.rotation_euler=rot;light.data.energy=1.5;light.data.color=(1,.72,.44)
 s.world.node_tree.nodes.get('Background').inputs[1].default_value=.06
 for m in bpy.data.materials:
  if m.node_tree:
   pr=m.node_tree.nodes.get('Principled BSDF')
   if pr and pr.inputs['Emission Color'].is_linked:pr.inputs['Emission Strength'].default_value=.6
 face('night')
