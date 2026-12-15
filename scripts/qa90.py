from pathlib import Path
src=Path('scripts/qa78.py').read_text(encoding='utf-8-sig')
exec(src.split('a,m,v,im,mat,c=')[0])
import hashlib,json
meta=json.loads(Path('outputs/FE_SLM61_v090.json').read_text(encoding='utf-8'))
def read():
 s=bpy.context.scene
 d={str(o.get('node_id')):o for o in s.objects}
 data={}
 for k in meta:
  o=d[k];m=o.active_material;nt=m.node_tree
  bs=nt.nodes['Principled BSDF']
  p=bs.inputs['Emission Strength']
  assert p.default_value==0 and not p.is_linked and m.users==1
  data[k]=(o.name,o['ASOBO_unique_id'],m.name,tuple((a.name,str(a.default_value[:]) if a.type in ['RGBA','VECTOR'] else str(a.default_value)) for a in bs.inputs if a.name!='Emission Color' and hasattr(a,'default_value')),tuple((j.from_node.name,j.from_socket.name,j.to_socket.name)for j in nt.links if j.to_node==bs and j.to_socket.name!='Emission Color'),nt.nodes['Image Texture'].image.name)
 return data
a,m,v,im,mat,c=snapshot(89);old=identity();params=read()
b,n,w,im2,mat2,c2=snapshot(90)
assert params==read() and a==b and m==n and old==identity() and v==w and mat==mat2
assert c2=={**c,'images':c['images']+1} and im.items()<=im2.items()
file='FE_SLM61_v090_LIT.png'
assert im2[file][0]==hashlib.sha256((Path('outputs')/file).read_bytes()).digest()
assert im2[file][1]=='sRGB' and bpy.data.images[file].users==21
assert im['cockpit_eng_lamps_M_RUS_LIT.png'][0]==hashlib.sha256(Path('work/cockpit_eng_lamps_M_RUS_LIT.png').read_bytes()).digest()
print('PASS geometry, UV, transforms, ASOBO IDs, slots, animation bindings and source image hash')
d={str(o.get('node_id')):o for o in bpy.context.scene.objects}
dg=bpy.context.evaluated_depsgraph_get()
strength={};tiles=set();margin=128
for k,row in meta.items():
 o=d[k];mat=o.active_material
 assert mat.name==row['name'] and o.name==row['object']
 bs=mat.node_tree.nodes['Principled BSDF'];strength[k]=bs.inputs['Emission Strength']
 gain=bs.inputs['Emission Color'].links[0].from_node
 tex=gain.inputs[0].links[0].from_node
 affine=tex.inputs[0].links[0].from_node
 uv=affine.inputs[0].links[0].from_node
 assert gain.operation=='SCALE' and gain.inputs['Scale'].default_value==14
 assert tex.image.name==file and uv.uv_map=='TEXCOORD_0'
 ev=o.evaluated_get(dg)
 xy=np.array([v.uv[:] for v in ev.data.uv_layers[uv.uv_map].data])
 mapped=xy*np.array(affine.inputs[1].default_value[:2])+np.array(affine.inputs[2].default_value[:2])
 tile=tuple(row['tile'])
 assert tile not in tiles
 tiles.add(tile)
 px=mapped*[1024,-512]+[0,512]-128*np.array(tile)
 margin=min(margin,px.min(),128-px.max())
 assert np.ptp(px,axis=0).min()>94,(k,np.ptp(px,axis=0))
assert margin>7.5
print('PASS',len(tiles),'atlas regions. Min evaluated gutter',round(margin,2))
for k,p in strength.items():
 p.default_value=.6
 assert [i for i,q in strength.items() if q.default_value>0]==[k]
 p.default_value=0.
assert all(q.default_value==0 for q in strength.values())
print('PASS 21 independent material inputs, off by default')

