import json,struct,pathlib,numpy as np
from pathlib import Path
src=Path('outputs/zzzz-tu154m-fe-preview-v094/SimObjects/Airplanes/TU154M_NATIVE/common/model')
p=src/'x0_TU154M_2024_interior.gltf'
g=json.loads(p.read_text(encoding="utf-8-sig"))
bb=p.with_suffix('.bin').read_bytes()

n=g['nodes'];buf=bb
exec('def acc('+Path('scripts/build.py').read_text(encoding='utf-8-sig').split('def acc(')[1].split('def group(')[0])
def prim(i):return g['meshes'][n[i]['mesh']]['primitives'][0]
def points(i):
 q=prim(i);v=acc(q['attributes']['POSITION']);t=world(i)
 return ((v@t[:3,:3].T+t[:3,3])[:,[0,2,1]]*[1,-1,1]+[.79,18.205,-.84])*1000


q=prim(1076);v=points(1076);f=acc(q['indices']).reshape(-1,3)
ok=((v>[-81,-508,-144])&(v<[-36,-316,-105])).all(1)
assert np.array_equal(np.flatnonzero(ok[f].any(1)),np.arange(15726,15870))
assert np.array_equal(ok[f].all(1),ok[f].any(1))
ix,t=np.unique(f[15726:15870,::-1],return_inverse=True)
Path('work/rail95.json').write_text(json.dumps([(v[ix]/1000).tolist(),t.reshape(-1,3).tolist()]))
