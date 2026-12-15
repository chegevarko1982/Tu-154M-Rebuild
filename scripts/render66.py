from pathlib import Path
import bpy,sys
from mathutils import Vector
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
cam=s.camera;r=s.render
r.resolution_percentage=100;r.use_border=False
r.image_settings.file_format='PNG'
s.render.engine='CYCLES';s.cycles.samples=7;s.cycles.seed=39;s.cycles.use_adaptive_sampling=False
s.cycles.max_bounces=2;s.cycles.transparent_max_bounces=5;s.cycles.use_denoising=True
cam.data.clip_start=.001
mode=sys.argv[-1]
def shoot(label,pos,lens,c,size):
 r.resolution_x,r.resolution_y=size
 cam.location=Vector(pos) if label=='seat' else c+Vector(pos)
 cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=lens
 r.filepath=str(Path.cwd()/'work'/('gen66_'+mode+'_'+label+'.png'))
 bpy.ops.render.render(write_still=True)
one=Vector((-.065,-.46181,-.09794))
mid=Vector((-.068,-.4114,-.102))
def row(label):shoot(label,(.244,.009,.004),54,mid,(900,360))
row('day')
shoot('detail',(.077,.058,.024),74,one,(590,440))
shoot('seat',(.79+1.610*.3048-.478,18.205-63.592*.3048+1.194,2.4*.3048+.028-.84),121,mid,(840,420))
for i in [2264,2263,2262]:d[i].active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.6
row('lit')
