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

import bpy,collections
s=bpy.context.scene
d={o['node_id']:o for o in s.objects if 'node_id'in o}
dg=bpy.context.evaluated_depsgraph_get()
base=np.array(((1,0,0,.79),(0,0,-1,18.205),(0,1,0,-.84),(0,0,0,1)))
lamps=json.loads(Path('outputs/FE_SLM61_v090.json').read_bytes())
shared=[2122,2155,2345,2352,2392]
replace=[*range(1674,1747,2),*map(int,lamps)]
targets={par[i]:i for i in replace if d[i].hide_render}
drops={2858:list(range(2522,2594)),2131:list(range(154))}
v95=Path(bpy.data.filepath).stem in ('Tu154M_FE_v095','Tu154M_FE_v096')
if v95:
 drops.update({1415:list(range(8571,9163)),1076:list(range(15726,15870))})
parts=collections.defaultdict(list);mats={}
for o in s.objects:
 i=o.get('node_id')
 if o.type!='MESH' or o.hide_render or i!=None and i not in shared+replace:continue
 j=i if i!=None else o.parent['node_id']
 k=targets.get(j,j) if i==None else i
 assert d[k].name==n[k]['name'],(k,d[k].name,n[k]['name'])
 err=abs(np.array(d[k].matrix_world)-base@world(k)).max()
 if err>.00002:print("DIFF",k,err,o.name)
 t=np.eye(4) if i!=None else np.array(d[k].matrix_basis.inverted()@o.matrix_local if k!=j else o.matrix_local)
 m=o.evaluated_get(dg).data
 if i in shared:
  orig={a.value for a in o.data.attributes['source_triangle'].data}
  keep={a.value for a,f in zip(m.attributes['source_triangle'].data,m.polygons) if not f.material_index}
  drops[i]=sorted(orig-keep)
  if i==2122:drops[i]+=list(range(169,311))+[335,336]
 m.calc_loop_triangles()
 v=np.array([a.co[:] for a in m.vertices]);vi=np.array([a.vertex_index for a in m.loops])
 norm=np.array([a.vector[:]for a in m.corner_normals])
 for z,ma in enumerate(m.materials):
  if i in shared and not z:continue
  ix=np.array([a.loops[:] for a in m.loop_triangles if a.material_index==z])
  if not ix.size:continue
  ix=ix[:,::-1].flatten()
  name='native' if i in replace else ma.name
  bs=next((x for x in ma.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
  if bs:mats[name]=[bs.inputs[0].default_value[:3],bs.inputs['Metallic'].default_value,bs.inputs['Roughness'].default_value]
  uvkey=next((x.uv_map for x in ma.node_tree.nodes if x.type=='UVMAP'),'TEXCOORD_0')
  if v95 and name=='V115 • Enamel':uvkey='FE95_Rim'
  if v95 and 'glass' in name.lower():uvkey='FE89_Wear'
  if name=='native':uvkey='TEXCOORD_0'
  uv=np.array([a.uv[:] for a in m.uv_layers[uvkey].data])[ix] if uvkey in m.uv_layers else np.zeros((len(ix),2))
  uv[:,1]=1-uv[:,1]
  pos=v[vi[ix]]@t[:3,:3].T+t[:3,3]
  no=norm[ix]@np.linalg.inv(t[:3,:3])
  parts[k,name].append(np.column_stack([pos,no,uv]))
print('drops',[(k,len(a))for k,a in drops.items()]);print('missing',set(replace)-{k for k,m in parts})
print('mats',set(m for k,m in parts))
print('nodes',sorted(set(k for k,m in parts)))
np.savez("work/fe91.npz",**{str(k)+'/'+m:np.concatenate(a).astype('f4') for (k,m),a in parts.items()})
Path("work/fe91.json").write_text(json.dumps([drops,mats,replace]))

