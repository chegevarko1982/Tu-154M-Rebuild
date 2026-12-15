"""Light bench. Only set existing emission inputs in memory. Do not save."""
from pathlib import Path
exec(Path('scripts/render84.py').read_text(encoding='utf-8-sig').split("shot('gen'")[0])
d[2152].hide_render=True
s.cycles.samples=10
groups=[('ac',-368,11,120,882,412),('gen',-413,-100,177,916,322),('dc',-452,-268,276,1270,486)]
lamps=[2154,*range(2249,2269)]
def power(value):
 for i in lamps:
  p=d[i].active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
  assert not p.is_linked
  p.default_value=value
def rows(tag):
 for k,y,z,span,w,h in groups:shot(tag+k,y,z,span,w,h,.14)
if mode!='try90':
 rows('off')
power(.6)
if mode!='try90':
 rows('day')
light=bpy.data.objects['Window']
light.data.energy=1.6;light.data.color=(1,.72,.44)
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.028
rows('lit')
if mode!='try90':
 shot('side',-413,-99,91,790,440,.65)
 cam.location=Vector((.79+1.610*.3048-.478,18.205-63.592*.3048+1.194,2.4*.3048+.028-.84))
 cam.rotation_euler=(Vector((-.069,-.454,-.142))-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=78
 r.resolution_x=870;r.resolution_y=1100
 r.filepath=str(Path.cwd()/'work'/f'fe84_{mode}_seat.png')
 bpy.ops.render.render(write_still=True)
 power(.125)
 rows('dim')

