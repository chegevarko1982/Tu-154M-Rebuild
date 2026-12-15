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
import bmesh
from mathutils import Matrix
objs={a['node_id']:a for a in sc.objects if 'node_id' in a}
host=objs[2122];me=host.data
face=me.materials[0].copy();face.name='V115 • Printed scale'
nt=face.node_tree;bs=nt.nodes.get('Principled BSDF');tex=bs.inputs['Base Color'].links[0].from_node
tex.image=bpy.data.images.load(str(D/'outputs'/'V115_v052.png'));tex.image.pack();tex.extension='EXTEND'
uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='TEXCOORD_0';uv.location=(-1130,330)
ma=nt.nodes.new('ShaderNodeVectorMath');ma.operation='MULTIPLY_ADD';ma.location=(-907,330);ma.inputs[1].default_value=(4096/244,4096/244,1);ma.inputs[2].default_value=(-1914/244,-2230/244,0)
nt.links.new(uv.outputs[0],ma.inputs[0]);nt.links.new(ma.outputs[0],tex.inputs[0]);nt.nodes.active=tex
bs.inputs['Roughness'].default_value=.76;bs.inputs['IOR'].default_value=1.37
me.materials.append(face)
sel=[i for i,v in enumerate(me.attributes['source_triangle'].data) if 311<=v.value<=334]
assert len(sel)==24
for i in sel:me.polygons[i].material_index=len(me.materials)-1
glass=bpy.data.materials['V115 • Glass']
gl=next(n for n in glass.node_tree.nodes if n.type in ('BSDF_ANISOTROPIC','BSDF_GLOSSY'));gl.inputs['Color'].default_value=(.007,.009,.010,1)
# Shared head with recessed straight slot. mm, local X normal to panel.
V=[];F=[];flat=set()
def point(x,y,z):
 V.append((x*.001,y*.001,z*.001));return len(V)-1
def polygon(idx,smooth=True):
 if not smooth:flat.add(len(F))
 F.append(idx)
N=12
edges=[]
for side in [1,-1]:
 rings=[]
 for x,r,slot in [(0,3.09,.32),(.40,3.09,.32),(.80,2.99,.32),(1.04,2.77,.32),(1.20,2.30,.395)]:
  a=math.asin(slot/r)
  rings.append([point(x,side*r*math.cos(t),side*r*math.sin(t)) for t in np.linspace(a,math.pi-a,N+1)])
 for prev,nxt in zip(rings,rings[1:]):
  for j in range(N):polygon([prev[j],prev[j+1],nxt[j+1],nxt[j]])
 polygon(rings[-1],True)
 polygon([r[0] for r in rings[1:]]+[r[-1] for r in rings[:0:-1]],False)
 edges.append(rings)
a,b=edges
for r,s in [(a,b),(b,a)]:
 polygon([r[0][-1],s[0][0],s[1][0],r[1][-1]],False)
polygon([a[1][0],b[1][-1],b[1][0],a[1][-1]],False)
polygon((a[0]+b[0])[::-1],False)
mesh=bpy.data.meshes.new('Slot head • 6.18 mm');mesh.from_pydata(V,[],F);mesh.update();assert not mesh.validate()
for j,pl in enumerate(mesh.polygons):pl.use_smooth=j not in flat
bm=bmesh.new();bm.from_mesh(mesh)
assert all(e.is_manifold for e in bm.edges)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
paint=bpy.data.materials.new('V115 • Painted steel');paint.use_nodes=True
pb=paint.node_tree.nodes.get('Principled BSDF');pb.inputs['Base Color'].default_value=(.022,.119,.099,1);pb.inputs['Metallic'].default_value=.06;pb.inputs['Roughness'].default_value=.47
paint.diffuse_color=(.022,.119,.099,1)
mesh.materials.append(paint)
bezel=bpy.data.objects['V115 • Bezel 96'];coll=bpy.data.collections['07 • V115']
for j,(u,v,rot) in enumerate([(24,26,-8),(126,23.5,82),(26.5,127.5,39),(128.5,125.5,57)]):
 y=(77.92-v)/3.07;z=(77.845-u)/3.072
 factor=max(1,23.32/math.hypot(y,z))
 bolt=bpy.data.objects.new('V115 • Screw '+str(j+1),mesh);coll.objects.link(bolt)
 bolt.parent=bezel.parent;bolt.location=bezel.location+Vector((.003305,y*.001*factor,z*.001*factor));bolt.rotation_euler.x=math.radians(rot)
 bolt['offset_mm']=(factor-1)*math.hypot(y,z)
print('Screw tris',len(mesh.loop_triangles),'offset',bolt['offset_mm'],flush=True)
bpy.context.view_layer.update()

cn=bpy.data.materials['V115 • Badge'].node_tree
ct=next(n for n in cn.nodes if n.type=='TEX_IMAGE')
ct.image.use_fake_user=True
ct.image=tex.image
scale=17/244*2048/61.5
uv=cn.nodes.new('ShaderNodeUVMap');uv.uv_map='TEXCOORD_0';uv.location=(-1080,330)
ma=cn.nodes.new('ShaderNodeVectorMath');ma.operation='MULTIPLY_ADD';ma.location=(-830,330);ma.inputs[1].default_value=(scale,scale,1);ma.inputs[2].default_value=(18.5/244-scale*1964/2048,1-18.5/244-scale*416.5/2048,0)
cn.links.new(uv.outputs[0],ma.inputs[0]);cn.links.new(ma.outputs[0],ct.inputs[0])

sc.render.filepath='//V115_052.png'
bpy.ops.wm.save_as_mainfile(filepath=str(D/'outputs'/'Tu154M_FE_v052.blend'),compress=True)
for k in ['Detail','Side','Seat']:render(k,'Volt3')
night();render('Detail','VoltNight3')
