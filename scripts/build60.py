"""Blender 5.3.1 v059. Local edits on V27 only, shared mesh stays intact."""
import bpy,sys
from pathlib import Path
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v059'
out=Path.cwd()/'outputs'
s=bpy.context.scene
cap=s.objects['FE1720 • Cap']
cap.scale.y=cap.scale.z=7.40/7.28
tex=bpy.data.materials['FE • Electrical scales'].node_tree.nodes['Image Texture']
original=tex.image
assert original.name=='FE_scales58.png' and original.users==1
tex.image=bpy.data.images.load(str(out/'FE_scales60.png'));tex.image.pack()
def local(name,title):
 o=s.objects[name];slot=o.material_slots[0];m=slot.material.copy()
 slot.link='OBJECT';slot.material=m;m.name=title
 return m.node_tree
def grain(nt,size,detail):
 coord=nt.nodes.new('ShaderNodeTexCoord');coord.location=(-1100,0)
 n=nt.nodes.new('ShaderNodeTexNoise');n.location=(-860,0)
 n.inputs['Scale'].default_value=size;n.inputs['Detail'].default_value=detail
 nt.links.new(coord.outputs['Object'],n.inputs['Vector']);return n.outputs[0]
def ramp(nt,signal,y,points):
 r=nt.nodes.new('ShaderNodeValToRGB');r.location=(-570,y)
 nt.links.new(signal,r.inputs[0]);e=r.color_ramp.elements
 for i,(p,c) in enumerate(points):
  q=e[i] if i<2 else e.new(p);q.position=p;q.color=(*c,1)
 return r.outputs[0]
nt=local('V27 • Bezel 72','V27 • Worn black enamel')
bs=nt.nodes['Principled BSDF']
f=grain(nt,1720,3.8)
nt.links.new(ramp(nt,f,420,[(.27,(.006,.007,.008)),(.76,(.046,.048,.052)),(.52,(.015,.016,.018))]),bs.inputs['Base Color'])
nt.links.new(ramp(nt,f,120,[(.3,(.51,)*3),(.72,(.295,)*3)]),bs.inputs['Roughness'])
bs.inputs['Metallic'].default_value=.21
b=nt.nodes.new('ShaderNodeBump');b.location=(-270,-225)
b.inputs['Strength'].default_value=.24;b.inputs['Distance'].default_value=.000045
nt.links.new(f,b.inputs['Height']);nt.links.new(b.outputs[0],bs.inputs['Normal'])
# Sparse reflection scatter confined to this pane.
nt=local('FE1720 • Glass','V27 • Optical glass')
f=grain(nt,4600,1.3)
gl=nt.nodes['Glossy BSDF']
nt.links.new(ramp(nt,f,30,[(.714,(.007,.009,.010)),(.79,(.123,.125,.129))]),gl.inputs['Color'])
nt.links.new(ramp(nt,f,-250,[(.71,(.21,)*3),(.79,(.46,)*3)]),gl.inputs['Roughness'])
bpy.context.view_layer.update()
if sys.argv[-1]!='test':
 dest=out/'Tu154M_FE_v060.blend'
 assert not dest.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
