"""Blender 5.3, source v083. Keep the donor atlas, source triangles and TEXCOORD_0 intact."""
from pathlib import Path
import bpy,math,sys,numpy as np,json
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v083'
trial=sys.argv[-1]=='trial'
base=Path.cwd()/'outputs'
mint='v087' in sys.argv
ral=mint or 'v086' in sys.argv
tuned=ral or 'v085' in sys.argv
prefix=('FE_panel_v087' if mint else 'FE_panel_v086' if ral else 'FE_panel_v085' if tuned else 'FE_panel_v084')+('_trial' if trial else '')
key='FE84_Panel'
mat=bpy.data.materials.new('FE84 • Electrical panel')
mat.use_nodes=True
mat.diffuse_color=(.006,.14,.13,1)
nt=mat.node_tree;link=nt.links.new
def add(typ,x,y,name):
 n=nt.nodes.new('ShaderNode'+typ);n.location=(x,y);n.label=name
 return n
bs=nt.nodes['Principled BSDF'];bs.location=(500,320)
nt.nodes['Material Output'].location=(850,320)
uv=add('UVMap',-950,85,'FE • 115 / 36 / 27');uv.uv_map=key
def tex(k,y):
 f=base/(prefix+'_'+k+'.png')
 im=bpy.data.images.load(str(f));im.colorspace_settings.name='sRGB' if k=='ALBD' else 'Non-Color'
 assert im.size[:]==(4096,4096)
 im.pack()
 assert len(im.packed_file.data)==f.stat().st_size
 t=add('TexImage',-710,y,k);t.image=im;t.extension='EXTEND'
 link(uv.outputs[0],t.inputs[0])
 return t.outputs[0]
color=tex('ALBD',560)
comp=tex('COMP',205)
normal=tex('NORM_DX',-160)
split=add('SeparateXYZ',-350,115,'R AO • G roughness • B metal');link(comp,split.inputs[0])
mul=add('MixRGB',20,460,'Micro AO');mul.blend_type='MULTIPLY'
mul.inputs[0].default_value=1;link(color,mul.inputs[1]);link(split.outputs[0],mul.inputs[2])
link(mul.outputs[0],bs.inputs['Base Color'])
link(split.outputs[1],bs.inputs['Roughness']);link(split.outputs[2],bs.inputs['Metallic'])
inv=add('VectorMath',-340,-210,'DX to Blender');inv.operation='MULTIPLY_ADD'
inv.inputs[1].default_value=(1,-1,1);inv.inputs[2].default_value=(0,1,0)
link(normal,inv.inputs[0])
nm=add('NormalMap',15,-192,'Tangent');nm.uv_map=key
link(inv.outputs[0],nm.inputs['Color']);link(nm.outputs[0],bs.inputs['Normal'])
nt.nodes.active=next(n for n in nt.nodes if n.label=='ALBD')
def assign(o,faces):
 m=o.data
 assert m.users==1 and len(m.materials)==1
 m.materials.append(mat)
 src=m.uv_layers.active
 lay=m.uv_layers.new(name=key,do_init=True)
 m.uv_layers.active=src;src.active_render=True
 v=np.array([o.matrix_world@v.co for v in m.vertices])*1000
 a=(v[:,1:]-[-585.84,43.36])*[3.072,-3.072]+[7.4,10.]
 uv=(a*[3920/840,4050/1152]+23)/4096
 uv[:,1]=1-uv[:,1]
 for k in faces:
  p=m.polygons[k]
  p.material_index=1
  for j in p.loop_indices:
   u=uv[m.loops[j].vertex_index]
   assert np.all((u>.005)&(u<.995)),(o.name,k,u)
   lay.data[j].uv=u
 m.update()
 print(o.name,len(faces),'panel faces')
shell=d[2392];drill=s.objects['FE76 • Drilled panel']
assign(shell,range(552,652))
assert all(shell.data.attributes['fe76_cut'].data[j].value for j in range(844,902))
assign(drill,range(len(drill.data.polygons)))
# Four original screw paintings on the end supports are in another atlas.
rail=d[2352];m=rail.data
assert m.users==1 and len(m.materials)==1
m.materials.append(bpy.data.materials['FE83 • Foot'])
for j in range(1057,1137):
 assert m.attributes['source_triangle'].data[j].value==5399+j-1057
 m.polygons[j].material_index=1
def tile_uv(m,idx,r,h,old=False):
 # Use head-local coordinates. Slot flanks and floor map to the dark
 # mid-strip, while the top faces keep their own polished lip patterns.
 layer=m.uv_layers.new(name=key)
 for p in m.polygons:
  for j in p.loop_indices:
   x,y,z=m.vertices[m.loops[j].vertex_index].co*1000
   depth=x/h;u=y/r;v=z/r
   if (old and p.index in (49,99)) or (not old and p.material_index==2 and len(p.vertices) in (10,12)):
    v=math.copysign(.012+.088*depth,z)
   elif (old and p.index==102) or (not old and p.material_index==2 and len(p.vertices)==4):v*=.35
   elif abs(p.normal.y)>.99 and not p.use_smooth:
    u=math.copysign(.99+.11*depth,y);v*=.45
   else:
    # Preserve the width of the cylinder wall in UVs.
    scale=1+.088*max(0.,1-depth*2.5)
    u*=scale;v*=scale
   layer.data[j].uv=((4028+42*u)/4096,1-(72+104*idx-42*v)/4096)
 m.update()
def instrument_heads():
 for label in ('V115','FE1674','FE1678','FE1702','FE1720','FE1722','FE1724'):
  for k in range(1,5):yield s.objects[f'{label} • Screw {k}']
for idx,head in enumerate(instrument_heads()):
 assert head.active_material.name=='V115 • Painted steel'
 head.data=head.data.copy()
 head.data.name=f'FE84 • Instrument head {idx:02}'
 tile_uv(head.data,idx,3.09,1.20,True)
 head.data.materials[0]=mat
 head['FE84_tile']=idx

if tuned:
 # Reference fit affects the plate finish only. Keep the real lighting and
 # the colour of the markings on switch covers unchanged.
 mat.diffuse_color=(.06301,.25415,.23074,1) if mint else (.01521,.2462,.2747,1) if ral else (.0015,.205,.222,1)
 bs.inputs['Specular IOR Level'].default_value=.18
 foot=bpy.data.materials['FE83 • Foot']
 assert all(x in [rail,s.objects['FE83 • GEN rail']] for x in s.objects if x.type=='MESH' and foot in x.data.materials[:])
 foot.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.039,.182,.162,1) if mint else (.011,.174,.185,1) if ral else (.008,.158,.162,1)
 enamel=bpy.data.materials['FE70 • Enamel']
 assert {x.name for x in s.objects if x.type=='MESH' and enamel in x.data.materials[:]}=={f'FE70 • {i} cover' for i in [1700,1716,1718,1734]}
 en=enamel.node_tree
 old=en.nodes['Mix (Legacy)']
 rgb=en.nodes.new('ShaderNodeSeparateXYZ');rgb.location=(-400,-480)
 en.links.new(old.outputs[0],rgb.inputs[0])
 mask=en.nodes.new('ShaderNodeMath');mask.operation='SUBTRACT';mask.location=(-160,-510)
 en.links.new(rgb.outputs[1],mask.inputs[0]);en.links.new(rgb.outputs[0],mask.inputs[1])
 amt=en.nodes.new('ShaderNodeMapRange');amt.location=(55,-550)
 amt.inputs[1].default_value=.025;amt.inputs[2].default_value=.082
 en.links.new(mask.outputs[0],amt.inputs[0])
 mix=en.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.location=(280,-300)
 en.links.new(amt.outputs[0],mix.inputs[0]);en.links.new(old.outputs[0],mix.inputs[1])
 mix.inputs[2].default_value=(.81,1.05,1.14,1) if mint else (.33,.96,1.30,1)
 surf=en.nodes['Principled BSDF'];surf.location.x=550;en.nodes['Material Output'].location.x=900
 en.links.new(mix.outputs[0],surf.inputs['Base Color'])
ctx={}
exec(Path('scripts/screws84.py').read_text(encoding='utf-8-sig'),ctx)
# Static heads are batched by parent for the two original mounting surfaces.
for idx,(head,item) in enumerate(zip(ctx['added'],ctx['heads']),28):
 head.data=head.data.copy()
 tile_uv(head.data,idx,item[5],item[6])
for host in (shell,rail):
 objs=[x for x in ctx['added'] if x.parent==host]
 verts=[];faces=[];flags=[];mapped=[]
 for obj in objs:
  off=len(verts)
  verts.extend([obj.matrix_basis@v.co for v in obj.data.vertices])
  mapped.extend([v.uv[:] for v in obj.data.uv_layers[key].data])
  for p in obj.data.polygons:
   faces.append(tuple(off+j for j in p.vertices));flags.append((p.use_smooth,p.material_index))
 name='FE84 • Fasteners '+str(host.get('node_id'))
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces)
 mesh.materials.append(mat)
 mesh.uv_layers.new(name=key).data.foreach_set('uv',np.asarray(mapped,dtype='f').ravel())
 for p,(smooth,idx) in zip(mesh.polygons,flags):p.use_smooth=smooth;p.material_index=0
 mesh.update();assert not mesh.validate()
 obj=bpy.data.objects.new(name,mesh);host.users_collection[0].objects.link(obj)
 obj.parent=host;obj.hide_select=True;obj['heads']=len(objs)
for o in ctx['added']:
 old=o.data
 bpy.data.objects.remove(o,do_unlink=True)
 if not old.users:bpy.data.meshes.remove(old)
for old in ctx['meshes'].values():
 if old.users==0:bpy.data.meshes.remove(old)
bpy.context.view_layer.update()
if trial:
 exec(Path('scripts/render84.py').read_text(encoding='utf-8-sig'))
else:
 dest=base/('Tu154M_FE_v087.blend' if mint else 'Tu154M_FE_v086.blend' if ral else 'Tu154M_FE_v085.blend' if tuned else 'Tu154M_FE_v084.blend')
 assert not dest.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)

