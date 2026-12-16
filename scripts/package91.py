import json,struct,pathlib,numpy as np
from pathlib import Path
src=Path('F:/MSFS2024_ADDONS/tu154m-fs-native/SimObjects/Airplanes/TU154M_NATIVE/common/model')
p=src/'x0_TU154M_2024_interior.gltf'
g=json.loads(p.read_text(encoding="utf-8-sig"))
bb=p.with_suffix('.bin').read_bytes()

n=g['nodes'];buf=bb
exec('def acc('+Path('scripts/build.py').read_text(encoding='utf-8-sig').split('def acc(')[1].split('def group(')[0])
def prim(i):return g['meshes'][n[i]['mesh']]['primitives'][0]
def points(i):
 q=prim(i);v=acc(q['attributes']['POSITION']);t=world(i)
 return ((v@t[:3,:3].T+t[:3,3])[:,[0,2,1]]*[1,-1,1]+[.79,18.205,-.84])*1000

import copy,shutil,texture91
from PIL import Image
root=Path('outputs/zzzz-tu154m-fe-preview-v090')
if root.exists():
 raise FileExistsError(f'{root} already exists. Build in a clean workspace.')
common=root/'SimObjects/Airplanes/TU154M_NATIVE/common'
model=common/'model';model.mkdir(parents=True,exist_ok=True)
sourcebin=bb
original=copy.deepcopy(g)
lamps=json.loads(Path('outputs/FE_SLM61_v090.json').read_bytes())
if not Path('work/FE91_DAY.png').exists():
 day=Image.new('RGB',(1024,512))
 im=Image.open('work/cockpit_eng_lamps_M_RUS.png').convert('RGB')
 for l in lamps.values():
  x,y=l['center'];a,b=l['tile'];u,v=np.array(l['radius'])*64/55
  day.paste(im.resize((128,128),Image.Resampling.LANCZOS,(x-u,y-v,x+u,y+v)),(128*a,128*b))
 day.save('work/FE91_DAY.png')
texture91.FILES['DAY']='FE91_DAY';texture91.convert('DAY')
shutil.copytree('work/tex91',common/'texture',dirs_exist_ok=True)
tex={}
for k in texture91.FILES:
 name='FE91_'+k
 tex[k]={'index':len(g['textures'])}
 g['textures'].append({'extensions':{'MSFT_texture_dds':{'source':len(g['images'])}}})
 g['images'].append(dict(name=name,uri='..\\TEXTURE\\'+name+'.PNG.KTX2',extras='ASOBO_image_converted_meta'))
drops,mats,replace=json.loads(Path('work/fe91.json').read_bytes())
items=np.load('work/fe91.npz')
materials={}
def material(k,m):
 if m=='native':
  mid=original['meshes'][n[k]['mesh']]['primitives'][0]['material']
  if str(k) in lamps:
   mat=g['materials'][mid]
   assert mat['name']==lamps[str(k)]['name']
   assert sum(q['material']==mid for h in original['meshes']for q in h['primitives'] if 'material'in q)==1
   mat['emissiveTexture']=tex['LIT'];mat['pbrMetallicRoughness']['baseColorTexture']=tex['DAY']
   mat['pbrMetallicRoughness']['roughnessFactor']=.24
  return mid
 if m in materials:return materials[m]
 c,metal,r=mats.get(m,([.29,.35,.36],0,.15))
 pb=dict(baseColorFactor=[*c,1],metallicFactor=metal,roughnessFactor=r)
 mat=dict(name='FE91_'+str(len(materials)),pbrMetallicRoughness=pb)
 if 'glass' in m.lower():mat.update(alphaMode='BLEND');pb['baseColorFactor'][3]=.055
 if m.endswith('Electrical panel'):
  pb.update(baseColorTexture=tex['ALBD'],baseColorFactor=[1]*4,metallicFactor=1,roughnessFactor=1,metallicRoughnessTexture=tex['COMP'])
  mat.update(normalTexture=tex['NORM'],occlusionTexture=tex['COMP'])
 elif m.endswith(('scales','Hz A V','Printed scale','Badge')):
  pb.update(baseColorTexture=tex['VOLT' if m.startswith('V115') else 'SCALE'],baseColorFactor=[1]*4)
 elif m.endswith('Index'):pb.update(baseColorTexture=tex['INDEX'])
 elif m.endswith(('phenolic','ridge','Satin grey','Burnished steel','Oxide','Mount','Satin barrel','Exposed rim','70 • Enamel')):
  if m.startswith('FE70 • Enamel'):pb['baseColorFactor']=[.063,.254,.231,1]
  pb.update(metallicRoughnessTexture=tex['WEAR'],roughnessFactor=1)
 if 'CAPS' in tex:
  if m in ('V115 • Enamel','FE95 • SLM61 black enamel'):
   tag='CAPS' if m.startswith('FE95') else 'RIM'
   pb.update(baseColorTexture=tex[tag],baseColorFactor=[1]*4,metallicFactor=1,roughnessFactor=1,metallicRoughnessTexture=tex[tag+'_COMP'])
   if tag=='CAPS':mat['normalTexture']=tex['CAPS_NORM']
  elif 'glass' in m.lower():
   # Standard alpha-blended PBR reflection proxy in the RC-39 material path.
   pb.update(baseColorFactor=[.48,.57,.60,.16],metallicFactor=.68,roughnessFactor=.61,metallicRoughnessTexture=tex['WEAR'])
  elif 'metallicRoughnessTexture' in pb and pb['metallicRoughnessTexture']==tex['WEAR']:
   pb['roughnessFactor']={'FE76 • Burnished steel':.80,'FE78 • Satin grey':.94,'FE70 • Mount':.78,'FE83 • Oxide':.86}.get(m,1)
   if m=='FE70 • Enamel':pb['metallicFactor']=0.
 materials[m]=len(g['materials']);g['materials'].append(mat)
 return materials[m]
views=g['bufferViews'];acs=g['accessors']
temp=copy.deepcopy(prim(2392))
extra={2588:bytearray(),2589:bytearray()}
def append(ref,offset,count,label):
 a=copy.deepcopy(acs[ref]);a.update(count=count,byteOffset=offset,name='FE91_'+str(len(acs))+'_'+label)
 acs.append(a);return len(acs)-1
def index(q,f):
 a=extra[2589];q['indices']=append(temp['indices'],views[2589]['byteLength']+len(a),f.size,'indices')
 a.extend(f.astype('<u2').tobytes());a.extend(bytes(-len(a)%4))
 q['extras']['ASOBO_primitive']['PrimitiveCount']=f.size//3
for key,discard in drops.items():
 q=prim(int(key));f=acc(q['indices']).reshape(-1,3)
 index(q,np.delete(f,discard,axis=0))
def mesh(i):return g['meshes'][n[i]['mesh']]
for i in replace:mesh(i)['primitives']=[]
dtype=np.dtype([('POSITION','<f4',3),('TANGENT','i1',4),('NORMAL','i1',4),('TEXCOORD_0','<f2',2),('TEXCOORD_1','<f2',2),('COLOR_0','<f2',4)])
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-12)
for key in items.files:
 i,m=key.split('/');i=int(i)
 if 'mesh' not in n[i]:
  n[i]['mesh']=len(g['meshes']);g['meshes'].append(dict(name='FE91_'+str(i),primitives=[]))
 q=copy.deepcopy(temp);q['material']=material(i,m)
 data=items[key];pos=data[:,:3];no=unit(data[:,3:6]);uv=data[:,6:]
 if str(i) in lamps:
  l=lamps[str(i)];uv=(128*np.array(l['tile'])+64+(uv*4096-l['center'])*55/l['radius'])/[1024,512]
  assert (abs(uv*[1024,512]-128*np.array(l['tile'])-64)<64).all()
 if m.startswith('V115') and m.endswith(('Badge','Printed scale')):
  sc,x,y=(2.32013869,-2.14915705,.452335745) if m.endswith('Badge') else (16.7868843,-7.84426212,-9.13934422)
  uv=uv*sc+[x,1-sc-y]
 a,b=pos[1::3]-pos[::3],pos[2::3]-pos[::3]
 u,v=uv[1::3]-uv[::3],uv[2::3]-uv[::3]
 det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
 tan=np.repeat(unit((a*v[:,1:]-b*u[:,1:])*np.sign(det[:,None])),3,axis=0)
 tan-=no*(no*tan).sum(1)[:,None]
 bad=np.linalg.norm(tan,axis=1)<.01
 tan[bad]=np.cross(no[bad],np.eye(3)[np.argmin(abs(no[bad]),axis=1)])
 vert=np.ones(len(pos),dtype=dtype)
 vert['POSITION']=pos;vert['NORMAL'][:,:3]=np.rint(no*127);vert['NORMAL'][:,3]=127
 vert['TANGENT'][:,:3]=np.rint(unit(tan)*127);vert['TANGENT'][:,3]=np.repeat(np.where(det>0,-127,127),3)
 vert['TEXCOORD_0']=vert['TEXCOORD_1']=uv
 vert,idx=np.unique(vert,return_inverse=True)
 assert len(vert)<65536
 q['extras']['ASOBO_primitive']['VertexCount']=len(vert)
 for name,ref in temp['attributes'].items():
  z=append(ref,views[2588]['byteLength']+len(extra[2588])+dtype.fields[name][1],len(vert),name)
  if name=='POSITION':acs[z].update(min=pos.min(0).tolist(),max=pos.max(0).tolist())
  q['attributes'][name]=z
 extra[2588].extend(vert.tobytes());index(q,idx)
 mesh(i)['primitives'].append(q)
for z in [2589,2588]:
 v=views[z];end=v['byteOffset']+v['byteLength'];chunk=extra[z]
 bb=bb[:end]+chunk+bb[end:];v['byteLength']+=len(chunk)
 for w in views:
  if w.get('byteOffset',0)>=end:w['byteOffset']+=len(chunk)
g['buffers'][0]['byteLength']=len(bb)
dest=model/p.name
dest.write_text(json.dumps(g,separators=(',',':')),encoding='utf8')
dest.with_suffix('.bin').write_bytes(bb)

g=json.loads(dest.read_bytes());buf=dest.with_suffix('.bin').read_bytes()
assert g['animations']==original['animations']
for i,node in enumerate(original['nodes']):
 assert node=={k:v for k,v in g['nodes'][i].items() if k in node}
for a,b in zip(original['bufferViews'],g['bufferViews']):
 x=a.get('byteOffset',0);y=b.get('byteOffset',0);size=a['byteLength']
 assert p.is_file() and sourcebin[x:x+size]==buf[y:y+size]
for i in set(replace+[2130,2344,*map(int,drops)]):
 for q in mesh(i)['primitives']:
  t=acc(q['indices']);v=acc(q['attributes']['POSITION'])
  assert t.max()<len(v) and t.size==3*q['extras']['ASOBO_primitive']['PrimitiveCount']
  assert np.isfinite(v).all() and np.isfinite(acc(q['attributes']['TEXCOORD_0'])).all()
files=[dict(path=f.relative_to(root).as_posix(),size=f.stat().st_size,date=f.stat().st_mtime_ns//100+116444736000000000) for f in sorted(common.rglob('*')) if f.is_file()]
manifest=dict(dependencies=[dict(name='tu154m-fs-native',package_version='0.10.0')],content_type='MISC',title='Tu-154M FE electrical panel v090 preview',manufacturer='Tupolev',creator='Local preview',package_version='0.9.0',minimum_game_version='1.9.24',minimum_compatibility_version='9.35.0.265',export_type='Community',package_order_hint='CUSTOM_SIMOBJECTS_PATCH',total_package_size=str(sum(f['size'] for f in files)).zfill(20))
for name,obj in [('layout',dict(content=files)),('manifest',manifest)]:
 (root/(name+'.json')).write_text(json.dumps(obj,indent=2),encoding='utf8')
print(len(files),manifest['total_package_size'],len(n),len(g['animations']),len(views))

