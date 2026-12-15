from pathlib import Path
import bpy,sys
from mathutils import Vector
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
cam=s.camera;r=s.render
r.resolution_percentage=100;r.use_border=False
r.image_settings.file_format='PNG'
s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.seed=39;s.cycles.use_adaptive_sampling=False
s.cycles.max_bounces=2;s.cycles.transparent_max_bounces=5;s.cycles.use_denoising=True
cam.data.clip_start=.001
mode=sys.argv[-1]
def shoot(label,pos,lens,c,size):
 r.resolution_x,r.resolution_y=size
 cam.location=Vector(pos) if label=='seat' else c+Vector(pos)
 cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=lens
 r.filepath=str(Path.cwd()/'work'/('gen65_'+mode+'_'+label+'.png'))
 bpy.ops.render.render(write_still=True)
one=Vector((-.065,-.46181,-.09794))
mid=Vector((-.068,-.4114,-.102))
def macro(label):shoot(label,(.065,.024,.011),74,one,(500,400))
def row(label):shoot(label,(.213,.009,.004),54,mid,(960,260))
if mode=='after':macro('detail')
for i in [2264,2263,2262]:d[i].active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.6
row('active')
if mode!='before':
 for i in [2264,2263,2262]:d[i].active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0
 if mode!='trial':
  row('day')
  shoot('seat',(.79+1.610*.3048-.478,18.205-63.592*.3048+1.194,2.4*.3048+.028-.84),129,mid,(800,335))
  light=bpy.data.objects['Window'];loc=light.location.copy();rot=light.rotation_euler.copy()
  light.location=mid+Vector((.22,-.69,.13));light.rotation_euler=(mid-light.location).to_track_quat('-Z','Y').to_euler()
  macro('edge')
  light.location=loc;light.rotation_euler=rot
 light=bpy.data.objects['Window'];light.data.energy=1.5;light.data.color=(1,.72,.44)
 s.world.node_tree.nodes.get('Background').inputs[1].default_value=.06
 def power(i,value):
  pr=d[i].active_material.node_tree.nodes.get('Principled BSDF')
  pr.inputs['Emission Strength'].default_value=value
 power(2264,.6)
 if mode!='trial':
  row('single')
  power(2263,.6);power(2262,.6)
  row('night')
  if mode=='after':
   for i in [2263,2262]:
    for node in [2264,2263,2262]:power(node,.6 if node==i else 0)
    row('only'+str(i))
   for node in [2264,2263,2262]:power(node,.6)
 macro('lit')
