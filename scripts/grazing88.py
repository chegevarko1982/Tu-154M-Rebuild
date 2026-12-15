"""Paired v083/v088 raking light test. Do not save scene poses."""
from pathlib import Path
exec(Path('scripts/render84.py').read_text(encoding='utf-8-sig').split("shot('gen'")[0])
d[2152].hide_render=True
s.cycles.samples=12
light=bpy.data.objects['Window']
light.data.shape='RECTANGLE'
light.data.size=.093
light.data.size_y=.047
light.data.energy=2.25
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.17
for tag,y,z,w in [('rub',-448,-302,108),('arc',-532,-56,107)]:
 t=Vector((-.076394,.001*y,.001*z))
 light.location=t+Vector((.135,-.185,.018))
 light.rotation_euler=(t-light.location).to_track_quat('-Z','Y').to_euler()
 shot(tag,y,z,w,920,462,.82)

