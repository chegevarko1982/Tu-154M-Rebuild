from pathlib import Path
src=Path('scripts/qa78.py').read_text(encoding='utf-8-sig')
exec(src.split('a,m,v,im,mat,c=')[0])
import hashlib
def optics():
 d={o.get('node_id'):o for o in bpy.context.scene.objects}
 out={}
 for i in [2154,*range(2249,2269)]:
  nt=d[i].data.materials[0].node_tree
  bs=nt.nodes['Principled BSDF']
  out[i]=(tuple((n.name,n.image.name)for n in nt.nodes if n.type=='TEX_IMAGE'),tuple((n.from_node.name,n.from_socket.name,n.to_node.name,n.to_socket.name)for n in nt.links),tuple(bs.inputs['Emission Color'].default_value),bs.inputs['Emission Strength'].default_value,tuple(bs.inputs['Base Color'].default_value))
 return out
a,m,v,im,mat,c=snapshot(88);old=identity();lamps=optics()
b,n,w,im2,mat2,c2=snapshot(89)
assert old==identity() and v==w and m==n and mat==mat2 and lamps==optics()
assert c2=={**c,'images':c['images']+1}
assert im.keys()-im2.keys()=={'FE_panel_v088_'+t+'.png' for t in ['ALBD','COMP']}
assert all(im[k]==im2[k] for k in im.keys()&im2.keys())
for k in im2.keys()-im.keys():
 assert im2[k][0]==hashlib.sha256((Path('outputs')/k).read_bytes()).digest()
 assert im2[k][1]==('sRGB' if 'ALBD' in k else 'Non-Color')
 assert bpy.data.images[k].packed_file
count=0
for k in a:
 if a[k]==b[k]:continue
 assert 'node_id' in a[k] and a[k]['node_id'] is None,k
 assert {x:y for x,y in a[k].items() if x!='uv'}=={x:y for x,y in b[k].items() if x!='uv'},k
 assert a[k]['uv'].items()<=b[k]['uv'].items(),k
 assert b[k]['uv'].keys()-a[k]['uv'].keys()=={'FE89_Wear'},k
 uv=bpy.context.scene.objects[k].data.uv_layers['FE89_Wear']
 assert all(0<u.uv.x<1 and 0<u.uv.y<1 for u in uv.data),k
 count+=1
print('PASS identical original nodes, click meshes, transforms, animation bindings and material slots. UV added on',count,'visual objects. 21 emission graphs preserved.',flush=True)
s=bpy.context.scene;d={o.get('node_id'):o for o in s.objects}
new=[s.objects['FE84 • Fasteners '+str(i)] for i in (2392,2352)]
rot=s.objects['FE88 • Rotary screws'];feet=s.objects['FE88 • Hinge feet']
code=Path('scripts/qa88.py').read_text(encoding='utf-8-sig')
exec(code[code.index('exec(src[src.index("exec(Path'):].replace('PASS v088','PASS v089'))

