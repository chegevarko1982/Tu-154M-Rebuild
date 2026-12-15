from pathlib import Path
import bpy,math,sys,numpy as np,json
from mathutils import Vector,Matrix,Quaternion
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
ids=[1692,1694,1696]
def coords(o):
 return np.array([o.matrix_world@v.co for v in o.data.vertices])*1000
exec(Path('scripts/render70.py').read_text(encoding='utf-8-sig').split('\npose()')[0].replace('fe70_', 'fe80_'))
eye=Vector((.79+1.610*.3048-.478,18.205-63.592*.3048+1.194,2.4*.3048+.028-.84))
pose()
r.threads_mode='AUTO';s.cycles.samples=6
if mode not in ('trial','before'):shot('front',-412,-119,206,1080,350,.09)
cam.location=eye
cam.rotation_euler=(Vector((-.063,-.412,-.119))-eye).to_track_quat('-Z','Y').to_euler()
cam.data.lens=145
r.filepath=str(Path.cwd()/'work'/f'fe80_{mode}_seat.png')
if mode not in ('trial','before'):bpy.ops.render.render(write_still=True)
pose(True)
shot('hinge',-463,-121,32,490,470,-.43)
if mode not in ('trial','before'):shot('detail',-480,-122,85,580,400,.68)
