from pathlib import Path
import bpy,sys
from mathutils import Vector
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
cam=s.camera
r=s.render
r.resolution_percentage=100
r.resolution_x=830;r.resolution_y=440;r.use_border=False
r.image_settings.file_format='PNG'
s.render.engine='CYCLES'
s.cycles.samples=8;s.cycles.seed=39;s.cycles.use_adaptive_sampling=False
s.cycles.max_bounces=2;s.cycles.transparent_max_bounces=5
s.cycles.use_denoising=True
cam.data.clip_start=.002
def shoot(label,pos,lens,target=1676):
 c=(d[1702].matrix_world.translation+d[1724].matrix_world.translation)*.5
 cam.location=Vector(pos) if label=='seat' else c+Vector(pos)
 cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=lens
 r.filepath=str(Path.cwd()/'work'/('fe57_'+sys.argv[-1]+'_'+label+'.png'))
 bpy.ops.render.render(write_still=True)
shoot('day',(.325,.014,.008),54)
if sys.argv[-1]!='trial':
 shoot('seat',(.79+1.610*.3048-.478,18.205-63.592*.3048+1.194,2.4*.3048+.028-.84),86)
 light=bpy.data.objects['Window'];loc=light.location.copy();rot=light.rotation_euler.copy()
 c=d[1674].matrix_world.translation.copy()
 light.location=c+Vector((.22,-.69,.13));light.rotation_euler=(c-light.location).to_track_quat('-Z','Y').to_euler()
 shoot('edge',(.283,-.145,.065),46,1674)
 light.location=loc;light.rotation_euler=rot;light.data.energy=1.5;light.data.color=(1,.72,.44)
 s.world.node_tree.nodes.get('Background').inputs[1].default_value=.06
 for m in bpy.data.materials:
  if m.node_tree:
   pr=m.node_tree.nodes.get('Principled BSDF')
   if pr and pr.inputs['Emission Color'].is_linked:pr.inputs['Emission Strength'].default_value=.6
 shoot('night',(.325,.014,.008),54)
