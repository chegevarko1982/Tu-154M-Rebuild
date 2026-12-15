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
 sc.cycles.use_denoising=False;sc.cycles.samples=10;sc.cycles.max_bounces=1;sc.cycles.transparent_max_bounces=5;sc.cycles.seed=39;sc.cycles.use_adaptive_sampling=False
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

glass=bpy.data.objects['V115 • Glass'];glass.display_type='WIRE'
for obj,mat in [(next(a for a in sc.objects if a.get('node_id')==2122),'V115 • Printed scale'),(bpy.data.objects['V115 • V'],'V115 • Badge')]:
 me=obj.data;nt=bpy.data.materials[mat].node_tree
 tex=next(n for n in nt.nodes if n.type=='TEX_IMAGE' and n.image.name=='V115_v052.png')
 nt.nodes.active=tex
 ma=tex.inputs[0].links[0].from_node
 print(mat,[(l.name,l.active,l.active_render) for l in me.uv_layers],[(n.name,n.inputs[0].is_linked) for n in nt.nodes if n.type=='TEX_IMAGE'],flush=True)
 uv=me.uv_layers.new(name='LayoutPreview',do_init=False)
 src=me.uv_layers['TEXCOORD_0']
 for p in me.polygons:
  for i in p.loop_indices:
   u,v=src.data[i].uv
   if me.materials[p.material_index].name==mat:
    u=u*ma.inputs[1].default_value[0]+ma.inputs[2].default_value[0];v=v*ma.inputs[1].default_value[1]+ma.inputs[2].default_value[1]
   uv.data[i].uv=(u,v)
 uv.active=True;src.active_render=True;me.update()
for a in bpy.data.screens['Layout'].areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active;v.overlay.show_overlays=False;h=v.shading;h.light='STUDIO';h.color_type='TEXTURE';h.show_cavity=True;h.cavity_type='WORLD';h.show_specular_highlight=False
  print(v.region_3d.view_rotation,v.region_3d.view_location,flush=True)
  v.region_3d.view_location=o.matrix_world.translation.copy();v.region_3d.view_rotation=Vector((-1,0,0)).to_track_quat('-Z','Y');v.region_3d.view_distance=.203
  v.region_3d.view_perspective='PERSP';v.lens=55
sc.render.filepath='//V115_055.png'
bpy.ops.wm.save_as_mainfile(filepath=str(D/'outputs'/'Tu154M_FE_v055.blend'),compress=True)
