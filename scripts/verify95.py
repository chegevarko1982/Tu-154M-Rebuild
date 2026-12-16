"""Final package checks against the previously tested preview, without launching MSFS."""
from pathlib import Path
import numpy as np,json,copy
rel=Path('SimObjects/Airplanes/TU154M_NATIVE/common/model/x0_TU154M_2024_interior.gltf')
def preview(version):
 root=Path('outputs/zzzz-tu154m-fe-preview-v0'+str(version))
 p=root/rel;g=json.loads(p.read_bytes())
 size=0
 for row in json.loads((root/'layout.json').read_bytes())['content']:
  f=root/row['path'];assert f.stat().st_size==row['size']
  size+=row['size']
 assert int(json.loads((root/'manifest.json').read_bytes())['total_package_size'])==size
 print(version,'tris',sum(g['accessors'][t['indices']]['count']//3 for m in g['meshes']for t in m['primitives']),'nodes',len(g['nodes']),'materials',len(g['materials']),'images',len(g['images']),'bytes',size)
 return p,g
p0,old=preview(94)
import sys
p,g=preview(96 if '--v096' in sys.argv else 95)
assert old['animations']==g['animations'] and len(g['animations'])==1316
for a,b in zip(old['nodes'][:6913],g['nodes'][:6913]):
 def base(t):return dict(t,children=[i for i in t.get('children',[]) if i<6913])
 assert base(a)==base(b)
for k in ('DAY','LIT','INDEX','SCALE','VOLT','NORM'):
 f=Path('texture/FE91_'+k+'.PNG.KTX2')
 assert (p.parent.parent/f).read_bytes()==(p0.parent.parent/f).read_bytes()
for i in [2154,*range(2249,2269)]:
 def mat(g):return g['meshes'][g['nodes'][i]['mesh']]['primitives'][0]['material']
 def resolved(doc):
  m=copy.deepcopy(doc['materials'][mat(doc)])
  for t in (m['emissiveTexture'],m['pbrMetallicRoughness']['baseColorTexture']):
   t['index']=doc['images'][doc['textures'][t['index']]['extensions']['MSFT_texture_dds']['source']]['uri']
  return m
 assert mat(g)==mat(old) and resolved(g)==resolved(old)
n=g['nodes'];buf=p.with_suffix('.bin').read_bytes()
exec('def acc('+Path('scripts/build.py').read_text(encoding='utf-8-sig').split('def acc(')[1].split('def group(')[0])
glass=0;slots=set()
for mesh in g['meshes']:
 for q in mesh['primitives']:
  m=g['materials'][q.get('material',0)]
  if not m.get('name','').startswith('FE91_'):continue
  a=q['attributes'];u=acc(a['TEXCOORD_0']).astype('f')
  if m.get('alphaMode')=='BLEND':
   assert m['pbrMetallicRoughness']['baseColorFactor'][3]==.16 and np.ptp(u,axis=0).min()>.11
   glass+=len(acc(q['indices']))//3
  if 'normalTexture' in m:
   im=g['images'][g['textures'][m['normalTexture']['index']]['extensions']['MSFT_texture_dds']['source']]
   if im['name']=='FE91_CAPS_NORM':
    assert np.isfinite(u).all() and (np.linalg.norm(acc(a['TANGENT'])[:,:3].astype(float),axis=1)>125).all()
    slots.update(map(tuple,(u*[4,1024/168]).astype(int)))
assert glass==7*288 and len(slots)==21,(glass,slots)
for i,lo,hi in [(1076,15726,15870),(1415,8571,9163)]:
 def indices(doc,raw):
  q=doc['meshes'][doc['nodes'][i]['mesh']]['primitives'][0]
  a=doc['accessors'][q['indices']];j=doc['bufferViews'][a['bufferView']]['byteOffset']+a['byteOffset']
  return np.frombuffer(raw,'<u2',a['count'],j).reshape(-1,3)
 assert np.array_equal(indices(g,buf),np.delete(indices(old,p0.with_suffix('.bin').read_bytes()),np.s_[lo:hi],axis=0))
print('PASS 6913 original nodes, 1316 animations, 21 lamp materials + atlases, 21 cap tiles and tangents, 7 glasses, exact removal of 736 triangles')
