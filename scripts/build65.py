from pathlib import Path
import bpy,sys
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
out=Path.cwd()/'outputs'
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v064'
src=bpy.data.images['FE_gen64.png']
assert src.users==6
new=bpy.data.images.load(str(out/'FE_gen65.png'));new.pack()
src.user_remap(new)
for j,i in enumerate((2264,2263,2262),1):
 mat=d[i].active_material
 assert mat.users==1 and f'gen_fail_{j}_' in mat.name
 nt=mat.node_tree;pr=nt.nodes['Principled BSDF']
 pr.inputs['Roughness'].default_value=.183
 lit=pr.inputs['Emission Color'].links[0].from_node
 gain=nt.nodes.new('ShaderNodeVectorMath');gain.operation='SCALE'
 gain.location=lit.location.copy();lit.location.x-=220
 gain.inputs['Scale'].default_value=14.0
 nt.links.new(lit.outputs['Color'],gain.inputs[0]);nt.links.new(gain.outputs[0],pr.inputs['Emission Color'])
 assert pr.inputs['Emission Strength'].default_value==0
case=s.objects['GEN1 • Barrel'].data
assert case.users==3 and len(case.polygons)==400
metal=case.materials[0].copy();metal.name='GEN • Exposed rim'
pr=metal.node_tree.nodes['Principled BSDF']
metal.diffuse_color=(.29,.255,.206,1)
pr.inputs['Base Color'].default_value=metal.diffuse_color;pr.inputs['Metallic'].default_value=.87;pr.inputs['Roughness'].default_value=.32
case.materials.append(metal)
for p in case.polygons:
 if 6<=p.index//40<=8:p.material_index=1
if sys.argv[-1]!='trial':
 dest=out/'Tu154M_FE_v065.blend'
 assert not dest.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
