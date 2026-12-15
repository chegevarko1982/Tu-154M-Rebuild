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
 r.filepath=str(Path.cwd()/'work'/('fe63_'+mode+'_'+label+'.png'))
 bpy.ops.render.render(write_still=True)
top=d[1676].matrix_world.translation.copy()
bottom=(d[1702].matrix_world.translation+d[1724].matrix_world.translation)*.5
center=(d[1674].matrix_world.translation+d[1724].matrix_world.translation)*.5
from mathutils import Matrix
from math import radians
ids=[1674,1676,1678,1702,1720,1722,1724]
base={i:d[i].parent.matrix_basis.copy() for i in ids}
def pose(angles):
 for i,angle in zip(ids,angles):
  d[i].parent.matrix_basis=base[i]@Matrix.Rotation(radians(-angle-2),4,'X')
 bpy.context.view_layer.update()
if mode=='trial':
 pose([-108,0,0,0,0,0,0])
 shoot('freq',(.1,.005,.002),68,d[1674].matrix_world.translation.copy(),(540,505))
else:
 if mode!='baseline':shoot('top',(.24,.014,.008),55,top,(1080,430))
 if mode!='baseline':shoot('low',(.34,.012,.003),54,bottom,(1080,580))
 pose([-108,-95.7,-76,-90,-120,-100,65])
 shoot('test',(.24,.014,.008),55,top,(1080,430))
 shoot('dc',(.216,.012,.002),53,d[1722].matrix_world.translation.copy(),(1080,412))
 shoot('seat',(.79+1.610*.3048-.478,18.205-63.592*.3048+1.194,2.4*.3048+.028-.84),95,center,(810,850))
 light=bpy.data.objects['Window'];loc=light.location.copy();rot=light.rotation_euler.copy()
 light.location=center+Vector((.22,-.69,.13));light.rotation_euler=(center-light.location).to_track_quat('-Z','Y').to_euler()
 shoot('edge',(.112,.034,.016),67,d[1702].matrix_world.translation.copy(),(620,520))
 light.location=loc;light.rotation_euler=rot;light.data.energy=1.5;light.data.color=(1,.72,.44)
 s.world.node_tree.nodes.get('Background').inputs[1].default_value=.06
 for m in bpy.data.materials:
  if m.node_tree:
   pr=m.node_tree.nodes.get('Principled BSDF')
   if pr and pr.inputs['Emission Color'].is_linked:pr.inputs['Emission Strength'].default_value=.6
 shoot('night',(.42,.016,.009),60,center,(880,900))
