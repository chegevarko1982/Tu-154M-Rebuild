"""One atlas, independent lamp controls. No mesh/UV, day or animation changes."""
import bpy,sys,json
from pathlib import Path
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v089'
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
out=Path.cwd()/'outputs'
meta=json.loads((out/'FE_SLM61_v090.json').read_text(encoding='utf-8'))
assert set(map(int,meta))=={2154,*range(2249,2269)}
im=bpy.data.images.load(str(out/'FE_SLM61_v090_LIT.png'))
im.colorspace_settings.name='sRGB'
assert im.size[:]==(1024,512)
im.pack()
for k,row in meta.items():
 i=int(k);o=d[i];mat=o.active_material
 assert mat.users==1 and mat.name==row['name'] and o.name==row['object']
 assert o.data.uv_layers['TEXCOORD_0'].active_render
 nt=mat.node_tree;link=nt.links.new
 bs=nt.nodes['Principled BSDF']
 assert bs.inputs['Emission Strength'].default_value==0
 lit=nt.nodes['Image Texture.001']
 assert lit.image.name in ['cockpit_eng_lamps_M_RUS_LIT.png','FE_gen65.png']
 lit.image=im;lit.label='SLM-61 / '+k;lit.extension='EXTEND'
 prev=bs.inputs['Emission Color'].links[0].from_node
 if prev==lit:
  gain=nt.nodes.new('ShaderNodeVectorMath');gain.operation='SCALE'
  link(lit.outputs['Color'],gain.inputs[0]);link(gain.outputs[0],bs.inputs['Emission Color'])
 else:
  assert prev.operation=='SCALE' and prev.inputs[0].links[0].from_node==lit
  gain=prev
  old=lit.inputs['Vector'].links[0].from_node
  assert old.operation=='ADD' and len(old.outputs[0].links)==1
  nt.nodes.remove(old)
 gain.inputs['Scale'].default_value=14.
 gain.location=(-235,-390);lit.location=(-580,-390)
 uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='TEXCOORD_0';uv.location=(-1130,-390)
 remap=nt.nodes.new('ShaderNodeVectorMath');remap.operation='MULTIPLY_ADD'
 remap.location=(-856,-390);remap.label='RC-39 UV to SLM-61'
 a,b=row['tile'];x,y=row['center'];rx,ry=row['radius']
 sx=4096*55/rx/1024;sy=4096*55/ry/512
 remap.inputs[1].default_value=(sx,sy,1)
 remap.inputs[2].default_value=((128*a+64)/1024-x*sx/4096,1-(128*b+64)/512-(1-y/4096)*sy,0)
 link(uv.outputs[0],remap.inputs[0]);link(remap.outputs[0],lit.inputs[0])
assert im.users==21
if sys.argv[-1]=='try90':
 exec(Path('scripts/render90.py').read_text(encoding='utf-8-sig'))
else:
 dest=out/'Tu154M_FE_v090.blend'
 assert not dest.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)

