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
def rake(s):
 l=bpy.data.objects['Window'];aim(l,(.065,-.955,.088),(-.066,-.546,-.059));l.data.energy=8
 render('Detail',s)
old=o.data.materials[0]
assert old.name=='cockpit_eng_gauges_M_RUS_lit' and o.data.users==1
mat=old.copy();mat.name='FE_115V_Black_Phenolic';o.data.materials[0]=mat
mat['scope']='Blender test only | glTF node 1684 | original material 44'
mat.diffuse_color=(.009,.010,.011,1)
nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');base=bs.inputs['Base Color'];tex=base.links[0].from_node
def add(typ,location,label):
 n=nt.nodes.new(typ);n.location=location;n.label=label;return n
tex.location=(-1220,390)
bw=add('ShaderNodeRGBToBW',(-890,370),'Atlas luminance')
nt.links.new(tex.outputs['Color'],bw.inputs[0])
tone=add('ShaderNodeMapRange',(-650,420),'Black resin • retain grain')
for j,v in enumerate([.003,.064,.010,.021],1):tone.inputs[j].default_value=v
nt.links.new(bw.outputs[0],tone.inputs[0])
mask=add('ShaderNodeMapRange',(-650,90),'Pointer • original paint')
mask.inputs[1].default_value=.072;mask.inputs[2].default_value=.25
nt.links.new(bw.outputs[0],mask.inputs[0])
mix=add('ShaderNodeMixRGB',(-300,350),'Preserve pointer')
nt.links.new(mask.outputs[0],mix.inputs[0]);tint=add('ShaderNodeMixRGB',(-420,680),'Neutral graphite');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1;tint.inputs[2].default_value=(.92,.97,1.,1)
nt.links.new(tone.outputs[0],tint.inputs[1]);nt.links.new(tint.outputs[0],mix.inputs[1]);nt.links.new(tex.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],base)
rs=add('ShaderNodeMapRange',(-300,-40),'Satin finish / paint')
rs.inputs[3].default_value=.435;rs.inputs[4].default_value=.60;nt.links.new(mask.outputs[0],rs.inputs[0]);nt.links.new(rs.outputs[0],bs.inputs['Roughness'])
bs.inputs['IOR'].default_value=1.5;bs.inputs['Metallic'].default_value=0
nt.nodes.active=tex
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':a.spaces.active.shading.color_type='MATERIAL' if False else 'TEXTURE'

sc.render.filepath='//FE_041.png'
bpy.ops.wm.save_as_mainfile(filepath=str(D/'outputs'/'Tu154M_FE_v041.blend'),compress=True)
for k in ['Detail','Seat','Side']:render(k,'Black')
rake('ObliqueBlack')
o.data.materials[0]=old
rake('ObliqueOld')

