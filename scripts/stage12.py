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
def inside(v):return ((v>[-1.445,.30,17.595])&(v<[-.51,1.42,18.825])).all(-1)
import bpy,csv,mathutils,os
from mathutils import Matrix,Vector
out=Path.cwd()/'outputs';out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
cols={};mats={};objects={};used=set();rows=[];anim=collections.defaultdict(list)
for a in g['animations']:
 for ch in a['channels']:
  if 'node' in ch['target']:anim[ch['target']['node']].append(a['name'])
def col(k):
 if k not in cols:
  c=cols[k]=bpy.data.collections.new(k);sc.collection.children.link(c)
  if k.startswith('9'):c.hide_render=True
 return cols[k]
def material(j):
 if j in mats:return mats[j]
 z=m[j];b=z['pbrMetallicRoughness'] if 'pbrMetallicRoughness' in z else {}
 mat=mats[j]=bpy.data.materials.new(z['name']);mat.use_nodes=True;nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=b.get('roughnessFactor',.5)
 mat['source']=json.dumps(z)
 for h,tx in enumerate([b.get('baseColorTexture'),z.get('emissiveTexture')]):
  if not tx:continue
  path=(p.parent/g['images'][g['textures'][tx['index']]['source']]['uri']).resolve()
  if not path.exists():print('Missing',path);continue
  im=bpy.data.images.load(str(path),check_existing=True);t=nt.nodes.new('ShaderNodeTexImage');t.image=im;t.location=(-520,300-h*360);t.label=['Albedo','LIT • off'][h]
  nt.links.new(t.outputs[0],bs.inputs[['Base Color','Emission Color'][h]])
  if not h and z.get('alphaMode') in ('BLEND','MASK'):nt.links.new(t.outputs[1],bs.inputs['Alpha'])
 bs.inputs['Emission Strength'].default_value=0
 return mat
def add(i,mesh,k):
 x=n[i];o=bpy.data.objects.new(x['name'],mesh);col(k).objects.link(o);objects[i]=o
 o['node_id']=i;o['ASOBO_unique_id']=x.get('extensions',{}).get('ASOBO_unique_id',{}).get('id','')
 if anim[i]:o['animation_names']=' | '.join(sorted(set(anim[i])))
 if not mesh:o.empty_display_size=.001;o.hide_set(True)
 return o
def ancestors(i):
 while True:
  yield i
  if i not in par:break
  i=par[i]
for i,x in enumerate(n):
 if 'mesh' not in x:continue
 for q,v in geo(i):
  if not inside(v).any():continue
  j=q['material'];a=q['attributes'];f=acc(q['indices']).reshape(-1,3).astype(int)
  if len(v)<=f.max():print('bad',i);continue
  mask=inside(v[f].mean(axis=1))
  if i==2034:mask[:]=True
  if i==5955:
   keep=np.unique(np.sort(f,axis=1),axis=0,return_index=True)[1]
   mask &= np.isin(np.arange(len(f)),keep)
  if not mask.any():continue
  names=group(i);k='06 • Hardware'
  if j==546:k='91 • Click'
  elif j==547:k='92 • Hidden'
  elif 'cockpit_eng_' in names:k={'gauges':'03 • Gauges','panel':'01 • Panel','shell':'02 • Shell','lamps':'04 • Lamps','glass':'90 • Glass','misc':'05 • Misc'}[names.split('_')[2]]
  elif names=='cockpit_lamps_RUS':k='04 • Lamps'
  elif names=='cockpit_details':k='06 • Hardware'
  elif names=='vm15_scale':k='03 • Gauges'
  else:k='93 • Context'
  if k=='93 • Context':continue
  if i in (1497,1498,1499,1500,1501,2627,2034) or (k=='04 • Lamps' and not names.startswith('cockpit_eng')):k='94 • Peripheral'
  ids,ind=np.unique(f[mask,::-1].ravel(),return_inverse=True);faces=ind.reshape(-1,3)
  me=bpy.data.meshes.new(x['name']);me.from_pydata(acc(a['POSITION'])[ids].tolist(),[],faces.tolist());me.update()
  for key in ['TEXCOORD_0','TEXCOORD_1']:
   if key not in a:continue
   uv=acc(a[key])[ids].astype('f4');uv[:,1]=1-uv[:,1];assert np.isfinite(uv).all()
   layer=me.uv_layers.new(name=key);layer.data.foreach_set('uv',uv[ind].ravel())
  if 'NORMAL' in a:
   nor=acc(a['NORMAL'])[ids,:3].astype(float);nor/=np.maximum(1e-8,np.linalg.norm(nor,axis=1)[:,None])
   me.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool));me.normals_split_custom_set_from_vertices(nor.tolist())
  me.attributes.new('source_vertex','INT','POINT').data.foreach_set('value',ids.astype('i4'))
  me.attributes.new('source_triangle','INT','FACE').data.foreach_set('value',np.flatnonzero(mask).astype('i4'))
  me.materials.append(material(j));o=add(i,me,k);o['subset']=not mask.all()
  used.update(ancestors(i));rows.append([i,x['name'],k,j,m[j]['name'],len(ids),len(faces),len(f),len(me.uv_layers),' | '.join(sorted({s for z in ancestors(i) for s in anim[z]}))])
print('COUNTS',collections.Counter(r[2] for r in rows),len(used),flush=True)
for i in sorted(used):
 if i not in objects:add(i,None,'89 • Pivots')
base=Matrix(((1,0,0,.79),(0,0,-1,18.205),(0,1,0,-.84),(0,0,0,1)))
for i,o in objects.items():
 if i in par:o.parent=objects[par[i]]
 o.matrix_basis=Matrix(local(n[i]).tolist()) if i in par else base@Matrix(local(n[i]).tolist())
bpy.context.view_layer.update()
print('ERR',max(np.abs(np.array(o.matrix_world)-np.array(base)@world(i)).max() for i,o in objects.items()))
for j,path in enumerate(sorted((root/'Референсы').glob('*.jpg'))):
 ref=bpy.data.objects.new('REF '+str(j+1)+' '+path.stem,None);ref.empty_display_type='IMAGE';ref.data=bpy.data.images.load(str(path));ref.empty_display_size=1.18
 ref.location=(-.7,1.35-(j%3)*1.35,1.55+(j//3)*1.05);ref.rotation_euler=Vector((1,0,0)).to_track_quat('Z','Y').to_euler()
 col('95 • References').objects.link(ref)
for key,c in cols.items():
 if key.startswith('9'):c.hide_viewport=True
for im in bpy.data.images:
 if im.source=='FILE':im.pack()
with (out/'nodes.csv').open('w',encoding='utf-8-sig',newline='') as fp:
 w=csv.writer(fp,delimiter=';');w.writerow(['node','name','collection','material_id','material','vertices','triangles','original_triangles','UV','animations']);w.writerows(rows)
cam=bpy.data.objects.new('Panel • Front',bpy.data.cameras.new('Ortho'));col('89 • Pivots').objects.link(cam);sc.camera=cam;cam.hide_set(True);cam.data.type='ORTHO';cam.data.ortho_scale=1.44;cam.location=(3,0,-.46);cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.use_denoising=False;sc.render.resolution_x=2160;sc.render.resolution_y=1800;sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new('Studio');sc.world.use_nodes=True;sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.85,.85,.85,1)
sc.view_settings.view_transform='Standard';sc.render.film_transparent=True
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  s=area.spaces.active;s.overlay.show_overlays=True;s.overlay.show_floor=False;s.overlay.show_axis_x=False;s.overlay.show_axis_y=False;s.overlay.show_relationship_lines=False;s.overlay.show_cursor=False;s.shading.color_type='TEXTURE';s.shading.light='FLAT';r=s.region_3d;r.view_rotation=cam.rotation_euler.to_quaternion();r.view_distance=1.4;r.view_perspective='ORTHO';s.clip_start=.001
for c in cols.values():
 if 'Pivots' in c.name:continue
 for o in c.objects:
  if o.type=='MESH' and o.data.materials[0].use_nodes:
   nt=o.data.materials[0].node_tree
   for t in nt.nodes:
    if t.label=='Albedo':nt.nodes.active=t
sc.render.filepath='//preview.png'
bpy.context.preferences.filepaths.save_version=0
sc.cycles.samples=24
sc.cycles.use_denoising=True
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Tu154M_FE_RC39.blend'),compress=True)

for mat in bpy.data.materials:
 nt=mat.node_tree
 if not nt:continue
 for t in list(nt.nodes):
  if t.label=='Albedo':
   e=nt.nodes.new('ShaderNodeEmission');nt.links.new(t.outputs[0],e.inputs[0]);nt.links.new(e.outputs[0],nt.nodes.get('Material Output').inputs[0])
sc.render.filepath=str(out/'FE_RC39.png')
sc.cycles.samples=10;sc.cycles.use_denoising=False
sc.render.film_transparent=False
sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.018,.027,.039,1)
bpy.ops.render.render(write_still=True)
