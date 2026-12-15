from pathlib import Path
import bpy,math,sys,numpy as np,json
from mathutils import Vector,Matrix,Quaternion
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
ids=[1692,1694,1696]
def coords(o):
 return np.array([o.matrix_world@v.co for v in o.data.vertices])*1000
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v079'
trial=sys.argv[-1]=='trial'
exec(Path('scripts/build78.py').read_text(encoding='utf-8-sig').split('assert Path')[0])
src=Path('scripts/build78.py').read_text(encoding='utf-8-sig')
washer=bpy.data.materials['FE78 • Backplate']
dark=bpy.data.materials['FE70 • Socket']
chrome=bpy.data.materials['FE76 • Burnished steel']
steel=bpy.data.materials['FE78 • Satin grey']
exec(src[src.index('def revolve'):src.index('import json')])
def socket(g,b):
 # Stamped cup with a vertical straight-sided opening. Millimetres.
 rows=[(1.95 if b else .002,6.70,2),(-.13,6.54,2),(-2.39,6.54,2),
       (-2.39,5.67,0),(-2.23,5.47,0),(-1.85,5.28,0),
       (.05,3.54,0),(.05,3.36,0),(-.60,3.36,0),(-3.75,5.96,2),(-9.45,5.96,2)]
 m=revolve('FE83 • Socket',[(x,r,r,k) for x,r,k in rows],40)
 for j in (6,7,8):
  for k in range(40):
   v=m.vertices[40*j+k]
   a=k*math.tau/40;c=math.cos(a);t=math.sin(a)
   r=rows[j][1];h=1.69
   rho=r/abs(c) if abs(t)*r<=abs(c)*h else h*abs(t)+math.sqrt(r*r-h*h*c*c)
   v.co.y=.001*rho*c;v.co.z=.001*rho*t
   v.co.x=.001*(rows[j][0]-.61*abs(t)**3)
 m.update()
 for p in m.polygons:
  if p.index//40==5:p.use_smooth=True
 import bmesh
 bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table()
 bm.faces.new([bm.verts[j] for j in range(len(bm.verts)-40,len(bm.verts))]).material_index=2
 bm.to_mesh(m);bm.free()
 if g:
  for v in m.vertices:v.co.y/=.6;v.co.z/=.6
 return m
sockets={}
ball=revolve('FE83 • Pivot',[(3.4*math.sin(a)-5.15,3.4*math.cos(a),3.4*math.cos(a),1) for a in np.linspace(-1.49,1.51,11)],24,cap=True)
enclosed=ball.copy()
enclosed.transform(Matrix.Rotation(math.radians(-40),4,'Z'))
seen=set()
for i in ids:
 if trial and i!=1692:continue
 arm=vis(i,'lever')
 if arm.data.name not in seen:
  seen.add(arm.data.name)
  for v in arm.data.vertices[:24]:v.co.x=-.0046
  arm.data.update()
 key=(i in guards,i>=1740)
 if key not in sockets:sockets[key]=socket(*key)
 for obj,mesh in [(vis(i,'mount'),sockets[key]),(s.objects[f'FE76 • {i} sphere'],enclosed if i in guards else ball)]:
  old=obj.data;obj.data=mesh
  if not old.users:bpy.data.meshes.remove(old)
# Round steel rail, local dimensions in mm
verts=[];faces=[];slots=[]
def join(rows,mi):
 start=len(verts);n=len(rows[0])
 for j,row in enumerate(rows):
  verts.extend(row)
  if j:
   for k in range(n):
    a=start+(j-1)*n+k;b=start+(j-1)*n+(k+1)%n
    faces.append((a,b,b+n,a+n));slots.append(mi)
 faces.extend([tuple(reversed(range(start,start+n))),tuple(range(len(verts)-n,len(verts)))]);slots.extend([mi,mi])
Y=Vector((0,1,0));D=Vector((24,0,-11.65));L=D.length;D.normalize();N=D.cross(Y)
def ring(c,u,v,r,n=16):
 return [c+r*(u*math.cos(j*math.tau/n)+v*math.sin(j*math.tau/n)) for j in range(n)]
rows=[]
for sign,y in [(1,-493.4),(-1,-324.05)]:
 path=[(Y*y+D*.55,Y*sign)]
 for t in np.linspace(0,math.pi/2,9):
  path.append((Y*(y+sign*6*(1-math.cos(t)))+D*(L-6+6*math.sin(t)),Y*(sign*math.cos(t))-D*math.sin(t)))
 if sign<0:path.reverse()
 rows.extend(ring(c,u,N,1.55) for c,u in path)
join(rows,0)
for y in [-438,-387]:
 join([ring(Y*y+D*h,Y,N,1.36) for h in (1,L-.79)],0)
 join([ring(Y*y+Vector((x,0,0)),Y,Vector((0,0,1)),r,20) for x,r in [(-.1,3.62),(.72,3.62),(1.24,3.09),(1.24,2.38)]],1)
for y in [-493.4,-324.05]:
 join([ring(Y*y+Vector((x,0,0)),Y,Vector((0,0,1)),r,20) for x,r in [(.4,2.83),(.97,2.83),(1.3,2.43)]],1)
mesh=bpy.data.meshes.new('FE83 • GEN rail')
mesh.from_pydata([v*.001 for v in verts],[],faces);mesh.update();assert not mesh.validate()
for name,color,met,rough in [('Oxide',(.048,.031,.023),.57,.39),('Foot',(.019,.094,.083),.31,.42)]:
 mat=washer.copy();mat.name='FE83 • '+name
 bs=mat.node_tree.nodes['Principled BSDF']
 bs.inputs['Base Color'].default_value=(*color,1)
 bs.inputs['Metallic'].default_value=met;bs.inputs['Roughness'].default_value=rough
 mesh.materials.append(mat)
for p,k in zip(mesh.polygons,slots):
 p.use_smooth=len(p.vertices)==4;p.material_index=k
o=bpy.data.objects.new(mesh.name,mesh);d[2392].users_collection[0].objects.link(o)
o.parent=d[2392];o.matrix_basis=o.parent.matrix_world.inverted()@Matrix.Translation(Vector((-.076394,0,-.12221)))
o.hide_select=True
bpy.context.view_layer.update()
if trial:
 exec(Path('scripts/render83.py').read_text(encoding='utf-8-sig'))
else:
 dest=Path.cwd()/'outputs/Tu154M_FE_v083.blend'
 assert not dest.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
