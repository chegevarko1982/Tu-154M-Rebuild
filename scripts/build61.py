"""Run in Blender 5.3.1 on v060. -- trial renders a disposable A27 sample."""
from pathlib import Path
import bpy,sys
s=bpy.context.scene
out=Path.cwd()/'outputs'
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v060'
trial=sys.argv[-1]=='trial'
def replace(old,new):
 src=bpy.data.images[old]
 img=bpy.data.images.load(str(out/new));img.pack()
 assert img.size[:]==src.size[:] and img.colorspace_settings.name==src.colorspace_settings.name
 src.user_remap(img)
 assert src.users==0
replace('FE_scales60.png','FE_scales61.png')
if not trial:replace('V115_v052.png','V115_v061.png')
# Share two shaders. W varies the microstructure per instrument, without changing V27.
def variant(source,name):
 m=bpy.data.materials[source].copy();m.name=name
 nt=m.node_tree;noise=next(n for n in nt.nodes if n.type=='TEX_NOISE')
 noise.noise_dimensions='4D'
 ob=nt.nodes.new('ShaderNodeObjectInfo');ob.location=(-1330,-380)
 mul=nt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=31
 mul.location=(-1080,-380)
 nt.links.new(ob.outputs['Random'],mul.inputs[0]);nt.links.new(mul.outputs[0],noise.inputs['W'])
 return m
rim=variant('V27 • Worn black enamel','FE • Textured bezel enamel')
glass=variant('V27 • Optical glass','FE • Optical glass')
def assign(name,m):
 slot=s.objects[name].material_slots[0];slot.link='OBJECT';slot.material=m
for label,i in [('A27 L',1722),('A27 R',1724),('Hz115',1674),('A115',1678),('V36',1702)]:
 assign(label+' • Bezel 72',rim)
 assign(f'FE{i} • Glass',glass)
 if trial:break
if not trial:
 assign('V115 • Bezel 96',rim)
 dest=out/'Tu154M_FE_v061.blend'
 assert not dest.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
