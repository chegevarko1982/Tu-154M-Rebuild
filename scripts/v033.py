import bpy,math,sys
from pathlib import Path
from mathutils import Vector
D=Path.cwd();out=D/'outputs';sc=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
ob=next(o for o in sc.objects if o.get('node_id')==2392)
mat=ob.data.materials[0];nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');rough=bs.inputs['Roughness'];print(mat.name,rough.default_value,flush=True)
assert mat.name=='cockpit_eng_shell_M_RUS_lit'
cam=sc.camera;cam.data.type='PERSP';cam.data.sensor_width=36;cam.data.clip_start=.006
def aim(o,pos,target):
 o.location=pos;o.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
def view(k):
 if k=='Seat':aim(cam,(.79+1.610*.3048-.478,18.205-63.592*.3048+1.194,2.4*.3048+.028-.84),(-.076,.016,-.077));cam.data.lens=25
 else:aim(cam,(.365,-.416,.045),(-.076,-.451,-.049));cam.data.lens=49
sc.render.resolution_x=1200;sc.render.resolution_y=800;sc.render.resolution_percentage=100
sc.cycles.samples=5;sc.cycles.max_bounces=0;sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=False;sc.cycles.seed=39
sc.render.film_transparent=False;sc.view_settings.view_transform='AgX';sc.view_settings.exposure=-.25
bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.68,.78,.9,1);bg.inputs[1].default_value=.23
lamp=bpy.data.lights.new('Window','AREA');lamp.shape='RECTANGLE';lamp.size=.52;lamp.size_y=.28
light=bpy.data.objects.new('Window',lamp);sc.collection.objects.link(light)
def setup(k):
 view(k)
 if k=='Grazing':
  aim(light,(.16,-.95,.125),(-.076,-.45,-.04));lamp.energy=11
 else:
  aim(light,(.72,-.83,.24),(-.076,-.4,-.08));lamp.energy=17
 lamp.color=(1,.965,.91)
def render(k,s):
 setup(k);sc.render.filepath=str(D/'work'/('D'+k+s+'.png'));bpy.ops.render.render(write_still=True)

im=bpy.data.images.load(str(out/'FE_115_v032_Roughness.png'));im.colorspace_settings.name='Non-Color';assert im.size[0]==1024;im.pack();assert len(im.packed_file.data)>10000
def node(typ,x,y):
 z=nt.nodes.new(typ);z.location=(x,y);return z
uv=node('ShaderNodeUVMap',-1250,-500);uv.uv_map='TEXCOORD_0'
ma=node('ShaderNodeVectorMath',-1000,-500);ma.operation='MULTIPLY_ADD';ma.inputs[1].default_value=(4,4,1);ma.inputs[2].default_value=(0,-.75,0)
t=node('ShaderNodeTexImage',-530,-500);t.image=im;t.extension='EXTEND';t.label='115 V • Roughness'
nt.links.new(uv.outputs[0],ma.inputs[0]);nt.links.new(ma.outputs[0],t.inputs[0]);nt.links.new(t.outputs[0],rough)
# Clamp the effect to the original island even if filtered mip levels bleed.
sub=node('ShaderNodeVectorMath',-1000,-850);sub.operation='SUBTRACT';sub.inputs[1].default_value=(420/4096,1-2642/4096,0)
ab=node('ShaderNodeVectorMath',-800,-850);ab.operation='ABSOLUTE'
div=node('ShaderNodeVectorMath',-600,-850);div.operation='DIVIDE';div.inputs[1].default_value=(409/4096,269/4096,1)
sep=node('ShaderNodeSeparateXYZ',-400,-850)
mx=node('ShaderNodeMath',-200,-850);mx.operation='MAXIMUM'
ramp=node('ShaderNodeMapRange',10,-850);ramp.inputs[1].default_value=.976;ramp.inputs[2].default_value=1;ramp.inputs[3].default_value=1;ramp.inputs[4].default_value=0;ramp.clamp=True
mix=node('ShaderNodeMixRGB',210,-450);mix.inputs[1].default_value=(.6,.6,.6,1)
for z,w in [(uv,sub),(sub,ab),(ab,div),(div,sep),(sep,mx),(mx,ramp),(ramp,mix)]:nt.links.new(z.outputs[0],w.inputs[0])
nt.links.new(sep.outputs[1],mx.inputs[1]);nt.links.new(t.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],rough)
bs.location=(510,210);nt.nodes.get('Material Output').location=(890,210)
nt.nodes.active=next(z for z in nt.nodes if z.label=='Albedo')
setup('Seat');sc.render.filepath='//FE_Seat.png';sc.cycles.samples=32;sc.cycles.use_denoising=True
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  s=area.spaces.active;s.region_3d.view_perspective='CAMERA';s.overlay.show_overlays=False
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Tu154M_FE_v033.blend'),compress=True)
sc.cycles.samples=5;sc.cycles.use_denoising=False
for k in ('Close','Grazing','Seat'):render(k,'1')

