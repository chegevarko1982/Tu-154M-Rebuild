from pathlib import Path
import math,bpy,numpy as np,sys
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
ids=[1680,1682,1692,1694,1696,1698,1706,1708,1710,1712,1714,1732,1736,1738,1740,1742,1744,1746,1700,1716,1718,1734].copy()[:-4]
guards={1698,1712,1714,1732}
def vis(i,t):return s.objects[f'FE70 • {i} {t}']
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v074'
trial=sys.argv[-1]=='trial'
steel=bpy.data.materials['FE70 • Lever satin']
chrome=bpy.data.materials['FE70 • Polished ends']
washer=bpy.data.materials['FE70 • Mount']
dark=bpy.data.materials['FE70 • Socket']
def revolve(name,rows,n,guard=False,cap=False):
 v=[];f=[];ids=[]
 for k,(x,y,z,mi) in enumerate(rows):
  for j in range(n):
   a=math.tau*j/n
   lat=y*math.cos(a);up=z*math.sin(a)
   if guard:
    lat=(3.48+(y-3.48)*.198)*math.cos(a)/.6;up=(4.78+(z-4.78)*.43)*math.sin(a)/.6
   v.append((x*.001,lat*.001,up*.001))
   if k:
    a=(k-1)*n+j;b=(k-1)*n+(j+1)%n;f.append((a,b,b+n,a+n));ids.append(mi)
 if cap:f.append(tuple(range(len(v)-n,len(v))));ids.append(mi)
 m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update();assert not m.validate()
 for mat in ([steel,chrome] if cap else [washer,chrome,dark]):m.materials.append(mat)
 for p,idx in zip(m.polygons,ids):
  k=p.index//n;p.material_index=idx
  p.use_smooth=len(p.vertices)==4 and abs(rows[k][0]-rows[k+1][0])>.01
 return m
# Same length in local space as FE70, including the end chamfer.
lever=revolve('FE75 • 5 mm',[(x,r,r,m) for x,r,m in [
 (-2.2,2.38,1),(-.35,3.32,1),(1.2,3.15,1),(2.3,2.56,1),(2.55,2.42,1),(2.86,2.42,1),(3.05,2.5,0),(21.22,2.5,0),(21.46,2.45,0),(21.63,2.25,1),(21.68,2.08,1)]],24,cap=True)
protected=lever.copy();protected.name='FE75 • 5 mm eased edge'
for k,(x,r) in enumerate([(20.62,2.50),(21.03,2.37),(21.49,1.97),(21.68,1.65)],7):
 for j in range(24):
  a=j*math.tau/24
  protected.vertices[24*k+j].co=(x*.001,r*.001*math.cos(a),r*.001*math.sin(a))
protected.update()
def mount(guard):
 rows=[(-.3,7.1,7.1,0),(.38,7.1,7.1,0),(.63,6.85,6.85,0),(.63,5.97,5.97,0),(.79,5.79,5.79,0),(1.03,5.72,5.72,1),(1.13,5.56,5.56,0),(1.32,5.48,5.48,0),(2.20,4.96,5.32,0),(2.99,4.17,5.06,0),(3.34,3.70,4.98,1),(3.29,3.48,4.78,1),(2.90,3.46,4.75,2),(1.05,3.93,4.41,2),(.07,3.98,4.40,2)]
 return revolve('FE75 • Guard socket' if guard else 'FE75 • Socket',rows,28,guard)
cases={False:mount(False),True:mount(True)}
for i in ids:
 if trial and i!=1692:continue
 for tag,mesh in [('lever',protected if i in guards else lever),('mount',cases[i in guards])]:
  o=vis(i,tag);old=o.data;o.data=mesh
  if old.users==0:bpy.data.meshes.remove(old)
bpy.context.view_layer.update()
if trial:exec(Path('scripts/render75.py').read_text(encoding='utf-8-sig'))
else:
 dest=Path.cwd()/'outputs/Tu154M_FE_v075.blend'
 assert not dest.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
