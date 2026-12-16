from pathlib import Path
import math,bpy,numpy as np,sys
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
saved=Path(bpy.data.filepath).stem=='Tu154M_FE_v096'
assert saved or Path(bpy.data.filepath).stem=='Tu154M_FE_v095'
rail=s.objects['FE83 • GEN rail']
src=Path('scripts/build83.py').read_text(encoding='utf-8-sig')
def set_profile(depth):
 code=src[src.index('verts=[];faces=[];slots=[]'):src.index('mesh=bpy.data.meshes.new(\'FE83')].replace('-11.65',str(-depth))
 env=dict(globals())
 exec(code,env)
 m=rail.data
 assert len(m.vertices)==len(env['verts']) and len(m.polygons)==len(env['faces'])
 for v,pos in zip(m.vertices,env['verts']):v.co=pos*.001
 m.update()
def tree(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return BVHTree.FromPolygons([ev.matrix_world@v.co for v in ev.data.vertices],[p.vertices[:] for p in ev.data.polygons])
def check(depth):
 if not saved:set_profile(depth)
 bpy.context.view_layer.update()
 g=tree(rail)
 eye=Vector((.79+1.610*.3048-.478,18.205-63.592*.3048+1.194,2.4*.3048+.028-.84))
 hits=0;distance=1
 for angle in range(-40,41):
  for i in [1692,1694,1696]:
   p=d[i].parent;p.rotation_mode='QUATERNION'
   p.rotation_quaternion=Quaternion((0,0,1),math.radians(angle))
  bpy.context.view_layer.update()
  for i in [1692,1694,1696]:
   o=s.objects[f'FE70 • {i} lever']
   arm=tree(o)
   assert not arm.overlap(g)
   if angle<=-32:
    # Observe the shaft between the sparse original rings as well as the tip.
    for j in range(24):
     a,b=o.data.vertices[24+j].co,o.data.vertices[48+j].co
     distance=min(distance,min(g.find_nearest(o.matrix_world@a.lerp(b,k/80))[3] for k in range(81)))
   for mm in [6,9,12,14,16,18,19,20,21,21.5]:
    point=o.matrix_world@Vector((mm*.001,0,0))
    for origin in [eye,point+Vector((1,0,0))]:
     ray=point-origin
     t0=arm.ray_cast(origin,ray.normalized(),ray.length)[3]
     assert t0 is not None
     hits+=g.ray_cast(origin,ray.normalized(),t0)[0] is not None
 print('profile',depth,'hits',hits,'of 4860 gap',distance*1000,flush=True)
 return hits
mode=sys.argv[-1]
if mode=='test' and not saved:
 for depth in (11.65,15,16,17,18):check(depth)
elif mode=='save':
 assert not saved
 set_profile(16.1)
 target=Path.cwd()/'outputs/Tu154M_FE_v096.blend'
 assert not target.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
else:
 assert check(16.1)==0
 exec(Path('scripts/render95.py').read_text(encoding='utf-8-sig').split('\npose()')[0])
 pose()
 shot('rail',-414,-119,228,940,316,.34)
 shot('front',-414,-119,228,940,316,0)
 eye=Vector((.79+1.610*.3048-.478,18.205-63.592*.3048+1.194,2.4*.3048+.028-.84))
 cam.location=eye;cam.rotation_euler=(Vector((-.069,-.454,-.142))-eye).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=78;r.resolution_x=860;r.resolution_y=1080
 r.filepath=str(Path.cwd()/'work'/f'fe95_{mode}_seat.png');bpy.ops.render.render(write_still=True)
