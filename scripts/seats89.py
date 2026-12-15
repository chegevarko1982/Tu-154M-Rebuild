"""Locate static contacts in panel space, using the original mounts only."""
import bpy,numpy as np,json
from pathlib import Path
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
seats=[]
for o in s.objects:
 if o.type!='MESH':continue
 k=o.name
 if k.startswith('SLM61 •') or k.endswith(' • Barrel') and k.startswith('GEN'):r=7.5
 elif k.startswith('FE73 •') and k.endswith(' base'):r=8.25
 elif k.startswith('FE70 •') and k.endswith(' mount'):r=6.7
 elif k.endswith(' • Bezel 72') or k.endswith(' • Bezel 96'):r=20.04
 elif ' • Screw ' in k and k.startswith(('FE1','V115')):r=3.09
 else:continue
 a=np.array([o.matrix_world@v.co for v in o.data.vertices])*1000
 y,z=((a.min(0)+a.max(0))/2)[1:]
 seats.append([k,7.4+(y+585.84)*3.072,10+(43.36-z)*3.072,r])
print(len(seats),seats[:2])
Path('work/seats89.json').write_text(json.dumps(seats,default=float))
for i in [2154,*range(2249,2269)]:
 m=d[i].data.materials[0]
 bs=m.node_tree.nodes.get('Principled BSDF')
 if bs:print(i,m.users,bs.inputs['Roughness'].default_value,bs.inputs['Coat Weight'].default_value)


