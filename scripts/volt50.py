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
from pathlib import Path
import json,collections,re
root=Path('E:/TU-154 Project')
p=root/'Tu154M-fs-RC-39-MSFS/project/PackageSources/SimObjects/Airplanes/TU154M_2024/common/model/x0_TU154M_2024_interior.gltf'
g=json.loads(p.read_bytes())
m=g['materials'];n=g['nodes'];ms=g['meshes']
import numpy as np
buf=(p.parent/g['buffers'][0]['uri']).read_bytes()
def acc(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];dt=np.dtype({5126:'f4',5123:'u2',5122:'f2',5120:'i1',5121:'u1',5125:'u4'}[a['componentType']]);k={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
 return np.ndarray((a['count'],k),dt,buf,v.get('byteOffset',0)+a.get('byteOffset',0),(v.get('byteStride',k*dt.itemsize),dt.itemsize))
from functools import lru_cache
par={j:i for i,x in enumerate(n) for j in x.get('children',[])}
def local(x):
 if 'matrix' in x:return np.array(x['matrix']).reshape(4,4).T
 a,b,c,w=x.get('rotation',[0,0,0,1]);t=np.eye(4);t[:3,3]=x.get('translation',0);t[:3,:3]=np.array([[1-2*(b*b+c*c),2*(a*b-w*c),2*(a*c+w*b)],[2*(a*b+w*c),1-2*(a*a+c*c),2*(b*c-w*a)],[2*(a*c-w*b),2*(b*c+w*a),1-2*(a*a+b*b)]])*x.get('scale',1);return t
@lru_cache(None)
def world(i):return (world(par[i]) if i in par else np.eye(4))@local(n[i])
def group(i):return re.split('_[ma][0-9]',n[i]['name'])[0]
def geo(i):
 for q in ms[n[i]['mesh']]['primitives']:
  v=acc(q['attributes']['POSITION']);t=world(i);yield q,v@t[:3,:3].T+t[:3,3]
import bmesh
from mathutils import Matrix
objs={a['node_id']:a for a in sc.objects if 'node_id' in a}
host=objs[2122];src=host.data
assert src.users==1 and len(src.polygons)==9183
ids=np.array([v.value for v in src.attributes['source_triangle'].data])
exclude=((ids>=169)&(ids<=336)&~((ids>=311)&(ids<=334)))
assert exclude.sum()==144
keep=np.flatnonzero(~exclude)
faces=np.array([src.polygons[int(j)].vertices[:] for j in keep])
vs,fi=np.unique(faces.ravel(),return_inverse=True)
new=bpy.data.meshes.new(src.name+'_V115');new.from_pydata([src.vertices[int(j)].co[:] for j in vs],[],fi.reshape(-1,3).tolist());new.update()
new.materials.append(src.materials[0])
for uv in src.uv_layers:
 z=new.uv_layers.new(name=uv.name);arr=np.empty(len(uv.data)*2,'f4');uv.data.foreach_get('uv',arr);z.data.foreach_set('uv',arr.reshape(-1,6)[keep].ravel())
for attr,dom,arr in [('source_vertex','POINT',np.array([v.value for v in src.attributes['source_vertex'].data])[vs]),('source_triangle','FACE',ids[keep])]:
 new.attributes.new(attr,'INT',dom).data.foreach_set('value',arr.astype('i4'))
new.polygons.foreach_set('use_smooth',np.ones(len(keep),dtype=bool))
norm=acc(ms[n[2122]['mesh']]['primitives'][0]['attributes']['NORMAL'])[np.array([v.value for v in new.attributes['source_vertex'].data]),:3].astype(float)
norm/=np.maximum(1e-8,np.linalg.norm(norm,axis=1)[:,None])
new.normals_split_custom_set_from_vertices(norm.tolist())
assert not new.validate()
host.data=new
parent=host.parent
center=parent.matrix_world.inverted()@o.matrix_world.translation
coll=bpy.data.collections.new('07 • V115');sc.collection.children.link(coll)
def mat(name,c,r,metal=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1);pr=m.node_tree.nodes.get('Principled BSDF');pr.inputs['Base Color'].default_value=(*c,1);pr.inputs['Roughness'].default_value=r;pr.inputs['Metallic'].default_value=metal
 return m
rim=mat('V115 • Enamel',(.014,.016,.018),.395,.03)
def lathe(name,profile,N,m,source):
 verts=[(.001*x,.001*r*math.cos(2*math.pi*j/N),.001*r*math.sin(2*math.pi*j/N)) for x,r in profile for j in range(N)]
 faces=[]
 for k in range(len(profile)-1):
  for j in range(N):
   a=k*N+j;b=k*N+(j+1)%N
   faces.append((a,b,b+N,a+N))
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();me.materials.append(m);assert not me.validate()
 me.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
 obj=bpy.data.objects.new(name,me);coll.objects.link(obj);obj.parent=parent;obj.location=center;obj['replaces']=source
 return obj
bezel=lathe('V115 • Bezel 96',[(2.27,20.04),(4.20,20.04),(4.48,19.96),(4.71,19.74),(4.81,19.42),(4.81,18.43),(4.73,18.18),(4.20,17.41),(3.96,17.13),(3.70,17.03),(-.71,17.03)],96,rim,'2122:169-310,335-336')
def disk(name,x,r,N,m,source):
 verts=[(.001*x,.001*r*math.cos(2*math.pi*j/N),.001*r*math.sin(2*math.pi*j/N)) for j in range(N)]+[(.001*x,0,0)]
 faces=[(N,j,(j+1)%N) for j in range(N)]
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();me.materials.append(m)
 obj=bpy.data.objects.new(name,me);coll.objects.link(obj);obj.parent=parent;obj.location=center;obj['replaces']=source;return obj
capmat=mat('V115 • Badge',(.013,.014,.016),.62)
capmat.node_tree.nodes.get('Principled BSDF').inputs['IOR'].default_value=1.28
nt=capmat.node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.location=(-400,250)
tex.image=bpy.data.images.load(str(p.parent/g['images'][g['textures'][44]['source']]['uri']),check_existing=True)
if not tex.image.packed_file:tex.image.pack()
nt.links.new(tex.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
cap=disk('V115 • V',3.79,7.72,64,capmat,'2858:2546-2569');cap.location+=Vector((0,.00039,.00015))
lay=cap.data.uv_layers.new(name='TEXCOORD_0')
for l in cap.data.loops:
 x,y,z=cap.data.vertices[l.vertex_index].co
 lay.data[l.index].uv=((1964-z/.00772*61.5)/2048,1-(1631.5-y/.00772*61.5)/2048)
glass=bpy.data.materials.new('V115 • Glass');glass.use_nodes=True
nt=glass.node_tree;nt.nodes.clear()
def shader(kind,x,y):
 z=nt.nodes.new('ShaderNode'+kind);z.location=(x,y);return z
out=shader('OutputMaterial',440,0);mix=shader('AddShader',200,0);tr=shader('BsdfTransparent',-90,110);gl=shader('BsdfAnisotropic',-90,-70)
tr.inputs[0].default_value=(.955,.982,.975,1);gl.inputs['Color'].default_value=(.016,.019,.022,1);gl.inputs['Roughness'].default_value=.21
for a,b,c in [(tr,mix,0),(gl,mix,1),(mix,out,0)]:nt.links.new(a.outputs[0],b.inputs[c])
lens=disk('V115 • Glass',3.31,17.03,96,glass,'2131:22-43 • original hidden')
lens.visible_shadow=False
bpy.context.view_layer.update()
print('CENTER',center,bezel.matrix_world.translation,o.matrix_world.translation,flush=True)

sc.render.filepath='//V115.png'
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':area.spaces.active.overlay.show_overlays=False
bpy.ops.wm.save_as_mainfile(filepath=str(D/'outputs'/'Tu154M_FE_v050.blend'),compress=True)
for k in ['Detail','Side','Seat']:render(k,'Volt1')
night();render('Detail','VoltNight1')

