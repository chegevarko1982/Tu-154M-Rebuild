"""Blender comparison on v085 using the specified sRGB swatches, same camera.
Preserve existing plate wear, acrylic substrate and small fastener tiles."""
from pathlib import Path
exec(Path("scripts/render84.py").read_text(encoding="utf-8-sig").split("shot('gen'")[0])
m=bpy.data.materials['FE84 • Electrical panel']
nt=m.node_tree;bs=nt.nodes['Principled BSDF']
s.cycles.samples=4
mode='refit'
def lin(x):return ((x/255+.055)/1.055)**2.4 if x>10 else x/3294.6
src=next(n for n in nt.nodes if n.label=='ALBD')
uv=nt.nodes.get('UV Map') or next(n for n in nt.nodes if n.type=='UVMAP')
def node(k):return nt.nodes.new('ShaderNode'+k)
def attach(a,b):nt.links.new(a,b)
old=src.outputs[0]
inp=old.links[0].to_socket
sep=node('SeparateXYZ');attach(old,sep.inputs[0])
sel=node('MapRange')
sel.inputs[1].default_value=lin(8);sel.inputs[2].default_value=lin(234)
sel.inputs[3].default_value=1;sel.inputs[4].default_value=0
attach(sep.outputs[0],sel.inputs[0])
uvsep=node('SeparateXYZ');attach(uv.outputs[0],uvsep.inputs[0])
keep=node('Math');keep.operation='LESS_THAN';keep.inputs[1].default_value=.965
attach(uvsep.outputs[0],keep.inputs[0])
mask=node('Math');mask.operation='MULTIPLY'
attach(keep.outputs[0],mask.inputs[0]);attach(sel.outputs[0],mask.inputs[1])
mix=node('MixRGB');mix.blend_type='ADD'
attach(mask.outputs[0],mix.inputs[0]);attach(old,mix.inputs[1]);attach(mix.outputs[0],inp)
for mode,c in [('6033',[71,138,132]),('6027',[129,192,187]),('6034',[127,176,178]),('5018',[33,136,143])]:
 mix.inputs[2].default_value=(*[lin(x)-lin(b) for x,b in zip(c,[5,125,129])],1)
 panelshot('panel',-451,-142,284,665,900)

