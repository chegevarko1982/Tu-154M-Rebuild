import bpy,sys
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
cam=s.camera;r=s.render
r.resolution_percentage=100;r.use_border=False
r.image_settings.file_format='PNG'
s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.seed=39;s.cycles.use_adaptive_sampling=False
s.cycles.max_bounces=2;s.cycles.transparent_max_bounces=5;s.cycles.use_denoising=True
cam.data.clip_start=.002
mode=sys.argv[-1]
def shoot(label,pos,lens,c,size):
 r.resolution_x,r.resolution_y=size
 cam.location=Vector(pos) if label=='seat' else c+Vector(pos)
 cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=lens
 r.filepath=str(Path.cwd()/'work'/('fe62_'+mode+'_'+label+'.png'))
 bpy.ops.render.render(write_still=True)
top=d[1676].matrix_world.translation.copy()
bottom=(d[1702].matrix_world.translation+d[1724].matrix_world.translation)*.5
center=(d[1674].matrix_world.translation+d[1724].matrix_world.translation)*.5
if mode=='before':
 light=bpy.data.objects['Window']
 light.location=center+Vector((.22,-.69,.13));light.rotation_euler=(center-light.location).to_track_quat('-Z','Y').to_euler()
 shoot('edge',(.118,.042,.016),64,d[1678].matrix_world.translation.copy(),(720,520))
elif mode=='trial':
 shoot('top',(.24,.014,.008),55,top,(1080,430))
else:
 shoot('115',(.24,.014,.008),55,top,(1080,430))
 shoot('low',(.34,.012,.003),54,bottom,(1080,580))
 shoot('seat',(.79+1.610*.3048-.478,18.205-63.592*.3048+1.194,2.4*.3048+.028-.84),95,center,(810,850))
 light=bpy.data.objects['Window'];loc=light.location.copy();rot=light.rotation_euler.copy()
 light.location=center+Vector((.22,-.69,.13));light.rotation_euler=(center-light.location).to_track_quat('-Z','Y').to_euler()
 shoot('edge',(.118,.042,.016),64,d[1678].matrix_world.translation.copy(),(720,520))
 light.location=loc;light.rotation_euler=rot;light.data.energy=1.5;light.data.color=(1,.72,.44)
 s.world.node_tree.nodes.get('Background').inputs[1].default_value=.06
 for m in bpy.data.materials:
  if m.node_tree:
   pr=m.node_tree.nodes.get('Principled BSDF')
   if pr and pr.inputs['Emission Color'].is_linked:pr.inputs['Emission Strength'].default_value=.6
 shoot('night',(.42,.016,.009),60,center,(880,900))
