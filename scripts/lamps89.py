from pathlib import Path
exec(Path('scripts/render84.py').read_text(encoding='utf-8-sig').split("shot('gen'")[0])
s.cycles.samples=10
d[2152].hide_render=True
light=bpy.data.objects['Window']
light.data.energy=1.6;light.data.color=(1,.72,.44)
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.028
for i in [2154,*range(2249,2269)]:
 d[i].active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.6
shot('lit',-413,-100,177,916,322,.22)
shot('bat',-410,-270,187,916,363,.21)

