from pathlib import Path
import numpy as np,json,struct,collections
base=Path('F:/MSFS2024_ADDONS/tu154m-fs-native')
prev=Path('outputs/zzzz-tu154m-fe-preview-v090')
rel=Path('SimObjects/Airplanes/TU154M_NATIVE/common/model/x0_TU154M_2024_interior.gltf')
import copy,shutil
root=Path('outputs/zzzz-tu154m-fe-preview-v094')
def read(d):
 return json.loads((d/rel).read_bytes()),(d/rel.with_suffix('.bin')).read_bytes()
native,nb=read(base);old,ob=read(prev)
g=copy.deepcopy(old);ms=g['meshes'];nodes=g['nodes']
assert len(native['nodes'])==len(nodes)==6913 and native['animations']==old['animations']
ac=g['accessors']=copy.deepcopy(native['accessors'])
vs=g['bufferViews']=copy.deepcopy(native['bufferViews'])
V,I=2588,2589
attrs=['POSITION','TANGENT','NORMAL','TEXCOORD_0','TEXCOORD_1','COLOR_0']
def payload(doc,blob,q):
 def data(idx,view,step):
  a=doc['accessors'][idx];assert a['bufferView']==view
  start=doc['bufferViews'][view]['byteOffset']+a.get('byteOffset',0)
  return blob[start:start+step*a['count']]
 return data(q['attributes']['POSITION'],V,36),data(q['indices'],I,2)
def pairs(doc):
 return {q['indices']:q for m in doc['meshes']for q in m['primitives'] if doc['accessors'][q['indices']]['bufferView']==I}
# Keep original node and accessor IDs. Each additional draw gets a dedicated child.
original=pairs(native)
groups={};source={}
for i,node in enumerate(nodes[:]):
 if 'mesh' not in node:continue
 mi=node['mesh'];m=ms[mi];qs=m['primitives']
 if mi<len(native['meshes']) and m==native['meshes'][mi]:continue
 assert sum(t.get('mesh')==mi for t in nodes)==1
 m['primitives']=qs[:1]
 for j,q in enumerate(qs):
  if j:
   name='FE94_part_%d_%d'%(i,j)
   node.setdefault('children',[]).append(len(nodes))
   nodes.append(dict(name=name,extensions={'ASOBO_unique_id':dict(id='x0_'+name)},mesh=len(ms)))
   ms.append(dict(name=name,primitives=[q]))
  else:name=m['name']
  if not j and mi<len(native['meshes']):
   key=native['meshes'][mi]['primitives'][0]['indices'];assert key in original
  else:
   ac.extend([None]*7);key=len(ac)-1
  assert key not in groups
  groups[key]=(q,name)
  source[key]=copy.deepcopy(q)
# Rebuild the two optimized streams in accessor order, without inter-triangle padding.
vb=bytearray();ib=bytearray()
for key in sorted(set(original)|set(groups)):
 if key in groups:
  q,name=groups[key];src=source[key]
  vertices,indices=payload(old,ob,src)
  for j,attr in enumerate(attrs+['indices']):
   index=key-6+j
   prev_id=src['indices'] if j==6 else src['attributes'][attr]
   a=ac[index]=copy.deepcopy(old['accessors'][prev_id])
   a['name']=name+('_indices#0' if j==6 else '_vertices#0_'+attr)
   if j<6:q['attributes'][attr]=index
   else:q['indices']=index
 else:vertices,indices=payload(native,nb,original[key])
 for j,off in enumerate([0,12,16,20,24,28]):
  ac[key-6+j]['byteOffset']=len(vb)+off
 ac[key]['byteOffset']=len(ib)
 vb.extend(vertices);ib.extend(indices)
assert len(ib)%6==0 and len(vb)%36==0
x=vs[V]['byteOffset'];y=vs[I]['byteOffset']+vs[I]['byteLength']
assert x+vs[V]['byteLength']==vs[I]['byteOffset']
end=x+len(vb)+len(ib)
pad=bytes(-end%4)
blob=nb[:x]+vb+ib+pad+nb[y:]
vs[V]['byteLength']=len(vb);vs[I].update(byteOffset=x+len(vb),byteLength=len(ib))
for z,v in enumerate(vs):
 if z not in (V,I) and v.get('byteOffset',0)>=y:v['byteOffset']+=len(blob)-len(nb)
g['buffers'][0]['byteLength']=len(blob)
assert not root.exists()
dest=root/rel;dest.parent.mkdir(parents=True)
shutil.copytree((prev/rel).parent.parent/'texture',dest.parent.parent/'texture')
dest.write_text(json.dumps(g,separators=(',',':'),allow_nan=False),encoding='utf8')
dest.with_suffix('.bin').write_bytes(blob)
doc,b=read(root)
assert b==blob and doc['animations']==native['animations']
for i,t in enumerate(native['nodes']):
 new=doc['nodes'][i]
 for k,v in t.items():
  if k=='children':assert new[k][:len(v)]==v
  else:assert new[k]==v
for j,(v,w) in enumerate(zip(native['bufferViews'],doc['bufferViews'])):
 if j in [V,I]:continue
 a1,a2=v.get('byteOffset',0),w.get('byteOffset',0);size=v['byteLength']
 assert not a2%4 and nb[a1:a1+size]==b[a2:a2+size]
k0=k1=0
for k,q in sorted(pairs(doc).items()):
 assert q['attributes']==dict(zip(attrs,range(k-6,k)))
 assert ac[k]['byteOffset']==k1 and ac[k-6]['byteOffset']==k0
 va,ia=payload(doc,b,q)
 assert (va,ia)==(payload(old,ob,source[k]) if k in groups else payload(native,nb,original[k]))
 assert not len(ia)%6 and not len(va)%36
 assert np.frombuffer(ia,'<u2').max()<len(va)//36
 k0+=len(va);k1+=len(ia)
assert k0==len(vb) and k1==len(ib)
for i,m in enumerate(ms):
 if len(m['primitives'])>1:assert m==native['meshes'][i]
files=[dict(path=f.relative_to(root).as_posix(),size=f.stat().st_size,date=f.stat().st_mtime_ns//100+116444736000000000)for f in sorted((root/'SimObjects').rglob('*')) if f.is_file()]
manifest=json.loads((prev/'manifest.json').read_bytes())
manifest.update(title='Tu-154M FE v094 loading fix candidate',package_version='0.9.4',total_package_size=str(sum(f['size']for f in files)).zfill(20))
for name,obj in [('layout',dict(content=files)),('manifest',manifest)]:
 (root/(name+'.json')).write_text(json.dumps(obj,indent=2),encoding='utf8')
print('PASS',len(groups),len(pairs(doc)),len(nodes),len(ac),len(files),len(b))

