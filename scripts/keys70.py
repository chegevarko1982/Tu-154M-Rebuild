import json,struct,pathlib
root=pathlib.Path(r'F:/MSFS2024_ADDONS/tu154m-fs-native/SimObjects/Airplanes/TU154M_NATIVE/common/model')
p=root/'x0_TU154M_2024_interior.gltf'
g=json.loads(p.read_text(encoding='utf-8-sig'))
bin=p.with_suffix('.bin').read_bytes()
def acc(idx):
 a=g['accessors'][idx];v=g['bufferViews'][a['bufferView']];off=v.get('byteOffset',0)+a.get('byteOffset',0)
 n={'VEC4':4,'SCALAR':1}[a['type']]
 return [struct.unpack_from('<'+'f'*n,bin,off+k*v.get('byteStride',4*n)) for k in range(a['count'])]
out={}
for i in [1680,1682,1692,1694,1696,1698,1706,1708,1710,1712,1714,1732,1736,1738,1740,1742,1744,1746,1700,1716,1718,1734]:
 n=g['nodes'][i+1];a=next(a for a in g['animations'] if a['channels'][0]['target']['node']==i+1)
 sm=a['samplers'][0];rot=acc(sm['output'])
 print(i,n['name'][-6:],len(rot),[tuple(round(x,3) for x in t) for t in (rot[0],rot[len(rot)//2],rot[-1])])
 out[i]=[n,a['name'],rot,acc(sm['input'])]
pathlib.Path('work/keys70.json').write_text(json.dumps(out))
