import bpy,numpy as np,math,sys,json
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
ids=[1684,1686,1688,1690,1704,1726,1728,1730]
def local(o):return np.array([o.matrix_local@v.co for v in o.data.vertices])*1000

assert Path(bpy.data.filepath).stem=='Tu154M_FE_v072'
trial=sys.argv[-1]=='trial'
def resin(name,col,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*col,1)
 nt=m.node_tree;p=nt.nodes['Principled BSDF']
 p.inputs['Base Color'].default_value=m.diffuse_color
 p.inputs['Roughness'].default_value=rough
 p.inputs['Coat Weight'].default_value=.21
 p.inputs['Coat Roughness'].default_value=.23
 return m
body=resin('FE73 • Black phenolic',(.009,.010,.012),.36)
grip=resin('FE73 • Polished ridge',(.011,.0115,.013),.285)
mark=resin('FE73 • Index',(.36,.34,.30),.46)
mount=bpy.data.materials['FE70 • Mount']
steel=bpy.data.materials['FE70 • Polished ends']
def join(start,n,length,rev=False):
 for k in range(length-1):
  for j in range(n):
   a=start+k*n+j;b=start+k*n+(j+1)%n
   f=(a,b,b+n,a+n)
   faces.append(f[::-1] if rev else f)
def lathe(profile,n):
 start=len(vs)
 for x,r,idx in profile:
  for j in range(n):
   a=math.tau*j/n
   vs.append((x,r*math.cos(a),r*math.sin(a)))
 join(start,n,len(profile))
 for k in range(1,len(profile)):mi.extend([profile[k][2]]*n)
 faces.append(tuple(range(len(vs)-n,len(vs))));mi.append(profile[-1][2])
def mesh(name):
 m=bpy.data.meshes.new('FE73 • '+name)
 m.from_pydata(np.array(vs)*.001,[],faces);m.update();assert not m.validate()
 for mat in [body,grip,mark,mount,steel]:m.materials.append(mat)
 for p,idx in zip(m.polygons,mi):
  p.use_smooth=len(p.vertices)==4
  p.material_index=idx
 return m
vs=[];faces=[];mi=[]
lathe([(-.32,8.25,3),(.55,8.25,3),(.81,7.99,3),(.82,6.35,3),(1.2,6.15,4),(1.82,5.84,4),(1.92,4.6,4),(2.09,4.29,0),(7.7,4.29,0)],32)
base=mesh('Escutcheon')
vs=[];faces=[];mi=[]
# Rounded skirt and tapered centre moulding. Origin is the rear face of the selector.
lathe([(-.15,4.05,0),(-.15,11.67,0),(0,12.02,0),(.38,12.19,0),(.98,12.19,0),(1.53,12.03,0),(2.05,11.62,0),(5.95,8.13,0),(7.98,6.78,0),(10.9,5.38,0),(12.32,4.7,0),(12.93,4.15,0),(13.14,3.12,0)],48)
# y, rear x, crown x, base and crown half-width
rows=[(-16.49,.62,13.25,2.7,2.13),(-16.36,.19,14.01,3.17,2.65),(-15.96,.06,14.64,3.52,2.94),(-15.28,.02,15.02,3.62,3.06),(-12,.02,15.52,3.8,3.21),(-5,.02,16.06,4.05,3.42),(0,.02,16.2,4.1,3.43),(4,.02,16.05,3.73,2.96),(8,.02,15.57,3.31,2.31),(10,.02,15.15,3.1,1.98),(12,.02,14.61,2.8,1.72),(14,.02,13.67,2.45,1.49),(16,.02,12.42,2.03,1.23),(18,.02,10.38,1.58,.95),(19,.02,8.77,1.28,.73),(19.8,.02,6.98,.89,.53),(20.22,.07,5.07,.59,.38),(20.42,.18,2.87,.28,.16)]
start=len(vs)
for y,back,x,r,t in rows:
 h=x-back
 section=[(back,-.81*r),(back+.12,-.94*r),(back+.42,-r),(back+.36*h,-r*.97),(x-.22*h,-t*.99),(x-.085*h,-t*.86),(x-.033*h,-t*.64),(x-.009*h,-t*.37),(x-.0016*h,-min(.31,t*.27)),(x,0)]
 for xx,z in section+[(xx,-z) for xx,z in section[-2::-1]]:vs.append((xx,y,z))
n=19
join(start,n,len(rows),True)
for k in range(len(rows)-1):
 mi.extend([2 if 8<=k<16 and j in (8,9) else int(4<=j<=13) for j in range(n)])
faces.extend([tuple(range(start,start+n)),tuple(reversed(range(len(vs)-n,len(vs))))]);mi.extend([0,0])
# Inlaid index faces share the crown vertices.
knob=mesh('Selector')
for i in ids:
 if trial and i!=1688:continue
 o=d[i];p=o.parent;assert p==d[i+1] and not o.modifiers
 v=local(o);lo=v.min(0);hi=v.max(0)
 for tag,m in [('handle',knob),('base',base)]:
  b=bpy.data.objects.new(f'FE73 • {i} {tag}',m);o.users_collection[0].objects.link(b);b['visual_for']=i
  if tag=='handle':
   b.parent=p
   b.location=(lo[0]*.001,(hi[1]-20.42)*.001,0)
  else:
   b.parent=p.parent
   b.matrix_basis=p.parent.matrix_world.inverted()@Matrix.Translation(p.matrix_world.translation)
   b.scale.x=(lo[0]-.06)/7.7
 o.hide_set(True);o.hide_render=True
bpy.context.view_layer.update()
if trial:exec(Path('scripts/render73.py').read_text(encoding='utf-8-sig'))
else:
 dest=Path.cwd()/'outputs/Tu154M_FE_v073.blend'
 assert not dest.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
