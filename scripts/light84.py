from pathlib import Path
exec(Path("scripts/render84.py").read_text(encoding="utf-8-sig").split("shot('gen'")[0])
s.cycles.samples=10
shot('screw',-348,31,43,660,481,.46)
shot('fix',-450,19,88,896,386,.26)
# Low incidence across the inscription, identical setup for A/B, mirrors in Y.
light=bpy.data.objects['Window']
target=Vector((-.076394,-.459,.0356))
bg=s.world.node_tree.nodes.get('Background')
bg.inputs[1].default_value=.085
light.data.shape='RECTANGLE';light.data.size=.11;light.data.size_y=.072
light.data.energy=4.8
for z,tag in ((-.23,'left'),(.23,'right')):
 light.location=target+Vector((.089,z,-.038))
 light.rotation_euler=(target-light.location).to_track_quat('-Z','Y').to_euler()
 shot(tag,-459,35.6,69,884,252,.16)
# Bench check in subdued amber light, preserve actual emissions.
light.data.color=(1,.61,.33)
light.data.energy=1.6
light.location=Vector((.35,-.67,.205))
light.rotation_euler=(target-light.location).to_track_quat('-Z','Y').to_euler()
bg.inputs[1].default_value=.028
shot('warm',-431,-99,254,980,528,.26)

