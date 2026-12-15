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
lathe([(-.32,8.25,3),(.55,8.25,3),(.81,7.99,3),(.82,6.35,3),(1.2,6.15,4),(1.82,5.84,4),(1.92,4.6,4),(2.09,4.29,0),(7.7,4.29,0),(7.7,3.46,0),(-.32,3.46,0)],32)
faces.pop();mi.pop()
base=mesh('Escutcheon')
vs=[];faces=[];mi=[]
# Rounded skirt and tapered centre moulding. Origin is the rear face of the selector.
lathe([(-.15,4.05,0),(-.15,11.67,0),(0,12.02,0),(.38,12.19,0),(.98,12.19,0),(1.53,12.03,0),(2.05,11.62,0),(5.95,8.13,0),(7.98,6.78,0),(10.9,5.38,0),(12.32,4.7,0),(12.93,4.15,0),(13.14,3.12,0)],48)
# y, rear x, crown x, base and crown half-width
rows=[(-16.49,.62,13.25,2.7,2.13),(-16.36,.19,14.01,3.17,2.65),(-15.96,.06,14.64,3.52,2.94),(-15.28,.02,15.02,3.62,3.06),(-12,.02,15.52,3.8,3.21),(-5,.02,16.06,4.05,3.42),(0,.02,16.2,4.1,3.43),(4,.02,16.05,3.73,2.96),(8,.02,15.57,3.31,2.31),(10,.02,15.15,3.1,1.98),(12,.02,14.61,2.8,1.72),(14,.02,13.67,2.45,1.49),(16,.02,12.42,2.03,1.23),(18,.02,10.38,1.58,.95),(19,.02,8.77,1.28,.73),(19.8,.02,6.98,.89,.53),(20.22,.07,5.07,.59,.38),(20.42,.18,2.87,.28,.16)]
start=len(vs)
for y,back,x,r,t in rows:
 if -5<=y<=4:back=9.0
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
# Eight deterministic tracks on one packed linear mask. UV islands follow arc length.
size=512
atlas=np.zeros((256,size),dtype='f')
for slot,i in enumerate(ids):
 rng=np.random.default_rng(85663+i)
 y,x=np.mgrid[:32,:size];y=(y-15.5)/12;x=x/511
 def field(nx,ny):
  arr=rng.standard_normal((ny,nx))
  xx=np.array([np.interp(x[0],np.linspace(0,1,nx),r) for r in arr])
  return np.stack([np.interp(y[:,0],np.linspace(y.min(),y.max(),ny),v) for v in xx.T],axis=1)
 wav=field(11,3)*.10+field(49,6)*.09+field(240,14)*.09+field(512,32)*.055
 edge=np.abs(y+.08*field(20,1))
 wear=.96-edge+wav
 for _ in range(7):
  cx,cy=rng.uniform(.015,.99),rng.uniform(-1,1)
  wear-=rng.uniform(.24,1.32)*np.exp(-((x-cx)/rng.uniform(.009,.051))**2-((y-cy)/rng.uniform(.24,.77))**2)
 cx=[.85,.13,.47,.68,.26,.95,.54,.31][slot]
 wear-=.78*np.exp(-((x-cx)/.092)**2)
 opacity=np.clip((wear+.05)*5,0,1)*np.clip(.83+.13*field(13,2)+.06*field(152,12),.41,1.)
 atlas[slot*32:(slot+1)*32]=opacity
img=bpy.data.images.new('FE74_IndexWear',512,256,alpha=False)
img.colorspace_settings.name='Non-Color'
img.pixels.foreach_set(np.stack((atlas,atlas,atlas,np.ones_like(atlas)),axis=2).astype('f').ravel())
img.update();img.pack()
nt=mark.node_tree;pr=nt.nodes['Principled BSDF']
tex=nt.nodes.new('ShaderNodeTexImage');tex.image=img;tex.location=(-700,310)
mix=nt.nodes.new('ShaderNodeMixRGB');mix.location=(-420,310)
mix.inputs[1].default_value=(.011,.0115,.013,1);mix.inputs[2].default_value=(.46,.425,.354,1)
nt.links.new(tex.outputs['Color'],mix.inputs[0]);nt.links.new(mix.outputs[0],pr.inputs['Base Color'])
rs=nt.nodes.new('ShaderNodeMapRange');rs.location=(-430,-60);rs.inputs[3].default_value=.285;rs.inputs[4].default_value=.47
nt.links.new(tex.outputs['Color'],rs.inputs[0]);nt.links.new(rs.outputs[0],pr.inputs['Roughness'])
arc=np.array([(r[0],r[2]) for r in rows[8:17]])
dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(arc,axis=0),axis=1))]
def striped(i):
 m=knob.copy();m.name=f'FE74 • Selector {i}'
 uv=m.uv_layers.new(name='TEXCOORD_0')
 for p in m.polygons:
  if p.material_index!=2:continue
  for li in p.loop_indices:
   k,j=divmod(m.loops[li].vertex_index-start,n)
   uv.data[li].uv=((6+500*dist[k-8]/dist[-1])/512,(32*ids.index(i)+16+12*(j-9))/256)
 return m
for i in ids:
 if trial and i!=1688:continue
 o=d[i];p=o.parent;assert p==d[i+1] and not o.modifiers
 v=local(o);lo=v.min(0);hi=v.max(0)
 for tag,m in [('handle',striped(i)),('base',base)]:
  b=bpy.data.objects.new(f'FE73 • {i} {tag}',m);o.users_collection[0].objects.link(b);b['visual_for']=i
  if tag=='handle':
   b.parent=p
   b.location=(lo[0]*.001,(hi[1]-20.42)*.001,0)
  else:
   b.parent=p.parent
   b.matrix_basis=p.parent.matrix_world.inverted()@Matrix.Translation(p.matrix_world.translation)
   b.scale.x=(lo[0]-.06)/7.7
 o.hide_set(True);o.hide_render=True
bpy.data.meshes.remove(knob)
bpy.context.view_layer.update()
if trial:exec(Path('scripts/render74.py').read_text(encoding='utf-8-sig'))
else:
 dest=Path.cwd()/'outputs/Tu154M_FE_v074.blend'
 assert not dest.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
