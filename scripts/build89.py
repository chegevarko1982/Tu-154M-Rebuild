"""FE v089, add local UVs to visual meshes only. Keep the donor and all moving pivots."""
from pathlib import Path
import bpy,sys,math
from mathutils import Vector
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
root=Path.cwd()/'outputs'
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v088'
def packed(f,space):
 im=bpy.data.images.load(str(root/f));im.colorspace_settings.name=space;im.pack()
 assert len(im.packed_file.data)==(root/f).stat().st_size
 return im
for n in bpy.data.materials['FE84 • Electrical panel'].node_tree.nodes:
 if n.type=='TEX_IMAGE' and n.label in ('ALBD','COMP'):
  old=n.image
  n.image=packed(old.name.replace('v088','v089'),old.colorspace_settings.name)
  assert not old.users
  bpy.data.images.remove(old)
im=packed('FE_controls_v089.png','Non-Color')
key='FE89_Wear'
seen=set()
def rect(x,y,w,h,u,v):
 return ((x+12+(w-24)*max(0,min(1,u)))/2048,1-(y+12+(h-24)*max(0,min(1,v)))/2048)
def local(m,p,i,x,y,z):
 # Dominant plane projection only on small non-cylindrical surfaces.
 n=p.normal
 u,v=(y,z) if abs(n.x)>.58 else (x,z) if abs(n.y)>.58 else (x,y)
 return rect(1536,1664,512,384,.5+u/74,.5+v/74)
def project(m,fn):
 if m in seen:return
 seen.add(m)
 src=m.uv_layers.active
 lay=m.uv_layers.new(name=key,do_init=False)
 if src:m.uv_layers.active=src;src.active_render=True
 for p in m.polygons:
  for j in p.loop_indices:
   i=m.loops[j].vertex_index
   lay.data[j].uv=fn(m,p,i,*(m.vertices[i].co*1000))
 m.update()
def grip(m,p,i,x,y,z):
 if i<624:return rect(idx*256,1024,256,256,.5+y/24.4,.5+z/24.4)
 k=(i-624)%19
 if len(p.vertices)!=4:return rect(idx*256,1024,256,256,x/16,.5+z/12)
 if k==0 and (p.index-577)%19==18:k=19
 return rect(512*(idx%4),512*(idx//4),512,512,k/19,(y+16.49)/36.91)
for idx,i in enumerate((1684,1686,1688,1690,1704,1726,1728,1730)):
 project(s.objects[f'FE73 • {i} handle'].data,grip)
 project(s.objects[f'FE73 • {i} base'].data,lambda m,p,i,x,y,z:rect(0,1024,256,256,.5+y/18,.5+z/18))
def stick(m,p,i,x,y,z):
 k=i%24
 if p.material_index==1:return rect(1024+offset,1280,512,256,.5+y/5.05,.5+z/5.05)
 if k==0 and p.index%24==23:k=24
 return rect(offset,1280,512,256,(x+4.6)/25.59,k/24)
def ball(m,p,i,x,y,z):return rect(1024,1280,512,256,.5+y/16,.5+z/16)
def bar(m,p,i,x,y,z):
 if p.material_index==1:return rect(1536,1664,512,384,(y+497)/177,.5+z/10)
 if i>=320 or p.index>=304:
  return rect(0,1536,2048,128,.035+x*.002,.5+z/29)
 k=i%16
 # The front of the centre section lies on +D, sample at mid-strip.
 if p.index%16==15 and k==0:k=16
 return rect(0,1536,2048,128,.5+(y+408.725)/183,.5+(k-8)/18)
project(s.objects['FE83 • GEN rail'].data,bar)
for i in [1680,1682,1692,1694,1696,1698,1706,1708,1710,1712,1714,1732,1736,1738,1740,1742,1744,1746]:
 offset=512 if i in (1698,1712,1714,1732) else 0
 project(s.objects[f'FE70 • {i} lever'].data,stick)
 project(s.objects[f'FE76 • {i} sphere'].data,ball)
 project(s.objects[f'FE70 • {i} mount'].data,ball)
for i in (1700,1716,1718,1734):project(s.objects[f'FE70 • {i} cover'].data,local)
for i in (1700,1716,1718,1734):
 project(s.objects[f'FE70 • {i} pivot'].data,lambda m,p,i,x,y,z:rect(1536,1664,512,384,.5+x/19,.5+(i%16-8)/18))
for o in s.objects:
 if o.type!='MESH':continue
 if o.name.endswith(' • Glass') and any(t.name in ['V115 • Glass','FE • Clear optical glass'] for t in o.data.materials):
  # Each glass uses one of four rotated wipe patterns, without touching the optical mix.
  j=sum(1 for m in seen if m.name.startswith('FE89 glass'))
  if o.data.users>1:o.data=o.data.copy()
  o.data.name='FE89 glass '+o.name
  project(o.data,lambda m,p,i,x,y,z:rect(384*(j%4),1664,384,384,.5+y/34.1,.5+z/34.1))
 if o.name.startswith('SLM61 •') or (o.name.startswith('GEN') and o.name.endswith(' • Barrel')):project(o.data,local)
def finish(name,bright=None,depth=.006,scale=1):
 mat=bpy.data.materials[name]
 assert all(o.data in seen for o in s.objects if o.type=='MESH' and mat in o.data.materials[:]),name
 nt=mat.node_tree;link=nt.links.new
 def add(t,x,y):
  n=nt.nodes.new('ShaderNode'+t);n.location=(x,y);return n
 bs=next(n for n in nt.nodes if n.type in ('BSDF_PRINCIPLED','BSDF_GLOSSY'))
 uv=add('UVMap',-1280,-520);uv.uv_map=key
 tex=add('TexImage',-1050,-520);tex.image=im;tex.label='FE89 • Wear / Roughness / Relief'
 link(uv.outputs[0],tex.inputs[0])
 sep=add('SeparateXYZ',-720,-520);link(tex.outputs[0],sep.inputs[0])
 rough=sep.outputs[1]
 if scale!=1:
  w=add('Math',-500,-645);w.operation='MULTIPLY';w.inputs[1].default_value=scale
  link(rough,w.inputs[0]);rough=w.outputs[0]
 link(rough,bs.inputs['Roughness'])
 if bright:
  inp=bs.inputs['Base Color']
  mix=add('MixRGB',-230,-315)
  link(sep.outputs[0],mix.inputs[0])
  if inp.is_linked:link(inp.links[0].from_socket,mix.inputs[1])
  else:mix.inputs[1].default_value=inp.default_value
  mix.inputs[2].default_value=(*bright,1)
  link(mix.outputs[0],inp)
 if depth:
  bump=add('Bump',-217,-720);bump.inputs['Distance'].default_value=depth*.001
  link(sep.outputs[2],bump.inputs['Height'])
  if bs.inputs['Normal'].is_linked:link(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
  link(bump.outputs[0],bs.inputs['Normal'])
finish('FE73 • Black phenolic',(.034,.031,.026),.009)
finish('FE73 • Polished ridge',(.038,.035,.03),.008)
finish('FE78 • Satin grey',(.55,.53,.49),.007)
finish('FE76 • Burnished steel',(.53,.48,.4),.0026)
finish('FE83 • Oxide',(.26,.225,.18),.006)
finish('FE70 • Mount',(.058,.046,.031),.005,.9)
finish('FE70 • Enamel',(.039,.099,.085),.009)
finish('FE • Satin barrel',(.065,.055,.047),.003,.79)
finish('GEN • Exposed rim',(.47,.44,.38),.003,.73)
for name in ['V115 • Glass','FE • Clear optical glass']:finish(name,depth=0)
for i in [2154,*range(2249,2269)]:
 mat=d[i].data.materials[0]
 assert mat.users==1
 bs=mat.node_tree.nodes['Principled BSDF']
 bs.inputs['Coat Weight'].default_value=.17
 bs.inputs['Coat Roughness'].default_value=.135
print(len(seen),'wear meshes')
bpy.context.view_layer.update()
if sys.argv[-1]=='test89':
 exec(Path('scripts/render89.py').read_text(encoding='utf-8-sig').split("shot('glass'")[0])
else:
 dest=root/'Tu154M_FE_v089.blend'
 assert not dest.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)

