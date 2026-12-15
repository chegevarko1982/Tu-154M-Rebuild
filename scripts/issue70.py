from pathlib import Path
exec(Path('scripts/render70.py').read_text(encoding='utf-8-sig').split('\npose()')[0])
from mathutils.bvhtree import BVHTree
from mathutils import geometry
import numpy as np
pose()
o=d[1700];h=s.objects['SLM61 • 2265']
def tri(ob):
 ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.data
 v=[ev.matrix_world@x.co for x in m.vertices]
 f=[p.vertices[:] for p in m.loop_triangles]
 return BVHTree.FromPolygons(v,f,all_triangles=True),[[v[i] for i in t] for t in f]
def setangle(a):
 o.parent.rotation_quaternion=Quaternion((0,0,1),math.radians(a));bpy.context.view_layer.update()
def hit():
 a,u=tri(o);b,v=tri(h);p=[]
 for i,j in a.overlap(b):
  for f,g in ((u[i],v[j]),(v[j],u[i])):
   for k in range(3):
    ray=f[k]-f[k-1]
    point=geometry.intersect_ray_tri(*g,ray,f[k-1],True)
    if point is not None and (point-f[k-1]).length<ray.length+.0000001:p.append(point)
 return p
setangle(70);pts=hit();assert len(pts)>0
center=sum(pts,Vector())/len(pts)
print('Contact, mm',np.array(center)*1000,'span',np.ptp(np.array(pts),0)*1000,flush=True)
setangle(60);assert not hit()
cam.data.type='ORTHO';cam.data.ortho_scale=.059
r.resolution_x=660;r.resolution_y=720
cam.data.clip_start=.0005
s.cycles.samples=6
def mark(name,color):
 m=bpy.data.materials.new(name);m.use_nodes=True
 nt=m.node_tree;em=nt.nodes.new('ShaderNodeEmission');em.inputs['Color'].default_value=(*color,1);em.inputs['Strength'].default_value=2
 nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
 return m
red=mark('circle',(1,.004,.001));green=mark('clear',(.002,.85,.39))
for side,vec in [('side',(.53,-.85,.10)),('front',(.96,-.34,.14))]:
 aim=Vector((-.058,-.511,-.104))
 cam.location=aim+Vector(vec)*.106
 cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
 bpy.context.view_layer.update()
 local=cam.matrix_world.inverted()@center
 bpy.ops.mesh.primitive_torus_add(major_radius=.0049,minor_radius=.000155,major_segments=128,minor_segments=8)
 ring=bpy.context.object;ring.matrix_world=cam.matrix_world.copy()
 ring.location=cam.matrix_world@Vector((local.x,local.y,-.014))
 ring.visible_shadow=False;ring.visible_glossy=False;ring.visible_diffuse=False
 ring.data.materials.append(red)
 for angle in [70,60]:
  setangle(angle);ring.data.materials[0]=red if angle==70 else green
  r.filepath=str(Path.cwd()/f'work/emergency_{side}_{angle}.png')
  bpy.ops.render.render(write_still=True)
 ring.hide_render=True

