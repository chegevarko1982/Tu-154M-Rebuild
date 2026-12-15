from pathlib import Path
import bpy,sys
from mathutils import Vector
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
cam=s.camera;r=s.render
r.resolution_percentage=100;r.use_border=False
r.image_settings.file_format='PNG'
s.render.engine='CYCLES';s.cycles.samples=5;s.cycles.seed=39;s.cycles.use_adaptive_sampling=False
s.cycles.max_bounces=2;s.cycles.transparent_max_bounces=5;s.cycles.use_denoising=True
cam.data.clip_start=.001
mode=sys.argv[-1]
def shot(label,y,z,width,w,h,ang=.09):
 r.resolution_x,r.resolution_y=w,h
 c=Vector((-.063,y*.001,z*.001))
 cam.location=c+Vector((width*.0015,ang*width*.0015,width*.00013))
 cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=54*min(1,w/h)
 r.filepath=str(Path.cwd()/'work'/('fe72_'+mode+'_'+label+'.png'))
 bpy.ops.render.render(write_still=True)

import math,json
from mathutils import Quaternion
keys=json.loads(Path('work/keys70.json').read_text())
def pose(opened=False):
 for k,(n,name,r,t) in keys.items():
  i=int(k);o=d[i].parent
  assert n['name']==o.name and name==o.get('animation_names') and n['extensions']['ASOBO_unique_id']['id']==o.get('ASOBO_unique_id')
  assert (Vector(n['translation'])-o.location).length<.00001
  a=(80 if opened else 0) if i in (1700,1716,1718,1734) else (60 if opened else 20) if i in (1698,1712,1714,1732) else (20 if opened else -20)
  q=min(r,key=lambda q:abs(math.degrees(2*math.atan2(q[2],q[3]))-a))
  o.rotation_mode='QUATERNION';o.rotation_quaternion=Quaternion((q[3],*q[:3]))
 bpy.context.view_layer.update()
pose()
shot('pair',-516,-292,79,560,450,.35)
shot('gen',-411,-120,155,720,240,.12)
pose(True)
cam.data.type='ORTHO';cam.data.ortho_scale=.059
r.resolution_x=660;r.resolution_y=720
aim=Vector((-.058,-.511,-.104))
cam.location=aim+Vector((.53,-.85,.1))*.106
cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
r.filepath=str(Path.cwd()/'work/fe72_clear.png')
bpy.ops.render.render(write_still=True)
cam.data.type='PERSP'
shot('open',-516,-287,95,540,435,.45)
if mode!='trial':
 pose()
 shot('full',-458,-144,322,760,932,.11)

