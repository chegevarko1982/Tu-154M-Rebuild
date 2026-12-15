"""Visible SLC-77 trial cap only. Size A follows RC-39 diameter, B follows the sheet."""
from pathlib import Path
import bpy,sys,numpy as np,math
from mathutils import Vector
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
mode=sys.argv[-1]
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v065' and mode in ('A','B')
scale=13.2/21 if mode=='A' else 1.
barrels=[s.objects[f'GEN{j} • Barrel'] for j in range(1,4)]
original=barrels[0].data
assert original.users==3
# Front of shell found by raycast on 2392. x is distance forward from the panel in mm.
panel=-.076394
origin=barrels[0].matrix_world.translation.x
# Twelve low longitudinal ribs approximated from the supplied photo. One shared mesh.
profile=[(-.45,9.78,0),(.72,9.78,0),(.96,9.53,0),(.96,8.7,0),(2.65,8.7,0),(2.65,9.5,0),(3.10,9.88,.18),(3.65,9.88,.62),(15.88,9.88,.62),(16.57,9.88,.15),(16.93,9.63,0),(17.10,9.23,0),(17.10,8.05,0),(17.49,7.7,0),(18.83,6.98,0),(19.09,6.68,0),(19.12,6.18,0),(19.00,6.02,0),(18.35,6.02,0)]
ang=[(0,1),(3,.89),(5,.1),(8,0),(22,0),(25,.1),(27,.89)]
n=12*len(ang);verts=[];faces=[]
for xx,r,h in profile:
 for k in range(12):
  for deg,amount in ang:
   theta=math.radians(30*k+deg)
   rad=(r+h*amount)*scale*.001
   verts.append((panel-origin+xx*scale*.001,rad*math.cos(theta),rad*math.sin(theta)))
for j in range(len(profile)-1):
 for k in range(n):
  a=j*n+k;b=j*n+(k+1)%n;faces.append((a,b,b+n,a+n))
mesh=bpy.data.meshes.new(f'GEN • Ribbed {mode}')
mesh.from_pydata(verts,[],faces);mesh.update();assert not mesh.validate()
for mat in original.materials:mesh.materials.append(mat)
for p in mesh.polygons:
 k=p.index//n;p.material_index=int(k in (0,1,2,15,16,17));p.use_smooth=k not in (2,4,11)
for o,i in zip(barrels,(2264,2263,2262)):
 assert abs(o.matrix_world.translation.x-origin)<.000001
 o.data=mesh
 lens=d[i];inv=lens.matrix_world.inverted()
 center=o.matrix_world.translation.copy()
 for v in lens.data.vertices:
  p=lens.matrix_world@v.co;delta=p-center
  r=math.hypot(delta.y,delta.z)*1000
  z=22.70-4.04*(r/5.1)**2
  p.x=panel+z*scale*.001
  p.y=center.y+delta.y*scale*1.265
  p.z=center.z+delta.z*scale*1.265
  v.co=inv@p
 lens.data.update()
bpy.context.view_layer.update()
dest=Path.cwd()/f'outputs/Tu154M_FE_v066{mode}.blend'
assert not dest.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
