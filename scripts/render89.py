from pathlib import Path
exec(Path('scripts/render84.py').read_text(encoding='utf-8-sig').split("shot('gen'")[0])
d[2152].hide_render=True
s.cycles.samples=10
shot('resin',-421,-58,78,830,500,.53)
shot('metal',-411,-127,104,930,490,.32)
shot('lamp',-366,1,80,796,508,.37)
shot('glass',-500,3,95,790,510,.31)
pose(True)
shot('inner',-511,-283,84,790,490,.57)
pose()
cam.location=Vector((.79+1.610*.3048-.478,18.205-63.592*.3048+1.194,2.4*.3048+.028-.84))
cam.rotation_euler=(Vector((-.069,-.454,-.142))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=78
r.resolution_x=960;r.resolution_y=1216
r.filepath=str(Path.cwd()/'work'/f'fe84_{mode}_seat.png')
bpy.ops.render.render(write_still=True)
light=bpy.data.objects['Window']
target=Vector((-.076394,-.421,-.058))
bg=s.world.node_tree.nodes.get('Background')
bg.inputs[1].default_value=.15
light.data.shape='RECTANGLE';light.data.size=.11;light.data.size_y=.072
light.data.energy=3
def aim(v):
 light.location=target+Vector(v)
 light.rotation_euler=(target-light.location).to_track_quat('-Z','Y').to_euler()
aim((.11,-.19,.06))
shot('rake',-421,-58,86,836,508,.69)
shot('rail',-418,-133,154,1036,389,.52)
light.data.color=(1,.61,.33);light.data.energy=1.6
aim((.42,-.21,.17))
bg.inputs[1].default_value=.028
shot('night',-439,-87,244,1010,535,.21)

