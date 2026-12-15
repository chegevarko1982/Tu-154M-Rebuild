from pathlib import Path
import bpy,sys
from mathutils import Vector
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
cam=s.camera;r=s.render
r.resolution_percentage=100;r.use_border=False
r.image_settings.file_format='PNG'
s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.seed=39;s.cycles.use_adaptive_sampling=False
s.cycles.max_bounces=2;s.cycles.transparent_max_bounces=5;s.cycles.use_denoising=True
cam.data.clip_start=.001
mode=sys.argv[-1]
def shot(label,y,z,width,w,h,ang=.09):
 r.resolution_x,r.resolution_y=w,h
 c=Vector((-.063,y*.001,z*.001))
 cam.location=c+Vector((width*.0015,ang*width*.0015,width*.00013))
 cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=54*min(1,w/h)
 r.filepath=str(Path.cwd()/'work'/('fe68_'+mode+'_'+label+'.png'))
 bpy.ops.render.render(write_still=True)
if mode!='base':shot('npk',-352,3,78,500,310,.35)
if mode!='trial':
 shot('panel',-462,-142,319,740,930)
 if mode!='base':shot('dc',-450,-267,270,1150,400)
 for i in [2154,*range(2249,2262),*range(2265,2269)]:
  pr=d[i].active_material.node_tree.nodes['Principled BSDF']
  pr.inputs['Emission Strength'].default_value=.6
 shot('test',-462,-142,319,570,716)

