from pathlib import Path
exec(Path('scripts/render90.py').read_text(encoding='utf-8-sig').split("if mode!='try90'")[0])
light=bpy.data.objects['Window']
light.data.energy=1.6;light.data.color=(1,.72,.44)
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.028
power(.6)
shot('inv',-510,-99,77,560,418,.24)
shot('bus',-350,-185,77,560,418,.24)
power(0)
for i in [2254,2258,2259,2249,2252,2257]:
 d[i].active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.6
shot('split',-452,-268,276,1270,486,.14)

