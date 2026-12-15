from pathlib import Path
import numpy as np,json,struct,collections
base=Path('F:/MSFS2024_ADDONS/tu154m-fs-native')
prev=Path('outputs/zzzz-tu154m-fe-preview-v090')
rel=Path('SimObjects/Airplanes/TU154M_NATIVE/common/model/x0_TU154M_2024_interior.gltf')

for root in (base,prev,Path('outputs/zzzz-tu154m-fe-preview-v094')):
 g=json.loads((root/rel).read_bytes());vs=g['bufferViews'];ac=g['accessors']
 print(root,len(g['nodes']),len(g['animations']),len(g['meshes']))
 print('bad index align',sum(a.get('byteOffset',0)%6!=0 for a in ac if a['bufferView']==2589),'excess',vs[2589]['byteLength']-sum(a['count']*2 for a in ac if a['bufferView']==2589))
 ids=[x.get('extensions',{}).get('ASOBO_unique_id',{}).get('id') for x in g['nodes']]
 print('dupe new ids',[k for k in ids[6913:] if ids.count(k)>1])
 for i in g['images']:assert any((d/rel.parent/i['uri']).exists() for d in [base,root])
 if root!=base:
  for row in json.loads((root/'layout.json').read_bytes())['content']:
   f=root/row['path'];assert f.stat().st_size==row['size']
   if f.suffix=='.KTX2':
    b=f.read_bytes();hdr=struct.unpack_from('<13I2Q',b,12)
    for k in range(hdr[7]):
     off,size,_=struct.unpack_from('<3Q',b,80+k*24)
     assert off+size<=len(b) and size==((max(1,hdr[2]>>k)+3)//4)*((max(1,hdr[3]>>k)+3)//4)*(8 if hdr[0]==133 else 16)
 print('OK')

