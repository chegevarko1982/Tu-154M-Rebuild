from pathlib import Path
import math,bpy,bmesh,numpy as np,sys
s=bpy.context.scene
caps=[1700,1716,1718,1734]
def vis(i):return s.objects[f'FE70 • {i} cover']

assert Path(bpy.data.filepath).stem=='Tu154M_FE_v078'
trial=sys.argv[-1]=='trial'
def rounded(o):
 # Work on the welded visual copy only. Retain the RC-39 surfaces and texture coordinates.
 weld,bev,wn=list(o.modifiers)
 bev.show_viewport=False;wn.show_viewport=False
 bpy.context.view_layer.update()
 b=bmesh.new();b.from_mesh(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data);b.normal_update()
 assert all(e.is_manifold for e in b.edges)
 bottom=min(v.co.y for v in b.verts)
 ends=sorted([v for v in b.verts if v.co.y<bottom+.0001],key=lambda v:v.co.z)
 assert len(ends)==2
 layers=list(b.loops.layers.uv.values())
 def uv(l):return [l[k].uv.copy() for k in layers]
 def face(verts,values):
  f=b.faces.new(verts)
  for l,a in zip(f.loops,values):
   for k,x in zip(layers,a):l[k].uv=x
  return f
 rear=[f for f in b.faces if f.normal.x<-.4 and any(v in ends for v in f.verts)]
 dup={};seams=[]
 for v in ends:
  p=v.co.copy();p.x-=.00193;p.y-=.00016
  dup[v]=b.verts.new(p)
 for f in rear:
  for l in f.loops:
   a,c=l.vert,l.link_loop_next.vert
   if a not in ends and c not in ends:continue
   if all(g in rear for g in l.edge.link_faces):continue
   seams.append((a,c,uv(l),uv(l.link_loop_next)))
  face([dup.get(v,v) for v in f.verts],[uv(l) for l in f.loops])
 for f in rear:b.faces.remove(f)
 for e in list(b.edges):
  if not e.link_faces:b.edges.remove(e)
 for a,c,u,w in seams:
  verts=[a,c];values=[u,w]
  if c in ends:verts.append(dup[c]);values.append(w)
  if a in ends:verts.append(dup[a]);values.append(u)
  face(verts,values)
 b.normal_update()
 assert all(e.is_manifold and e.is_contiguous for e in b.edges)
 # Dissolve diagonals of coplanar faces where UV coordinates also agree.
 bmesh.ops.dissolve_limit(b,angle_limit=.002,verts=list(b.verts),edges=list(b.edges),delimit={'UV'})
 b.normal_update()
 assert all(e.is_manifold for e in b.edges)
 m=bpy.data.meshes.new('FE79 • '+o.name);m.materials.append(o.active_material)
 b.to_mesh(m);b.free();m.update();assert not m.validate()
 old=o.data;o.data=m
 if not old.users:bpy.data.meshes.remove(old)
 o.modifiers.remove(weld)
 bev.show_viewport=True;wn.show_viewport=True
 bev.width=.00084;bev.segments=3;bev.angle_limit=.57;bev.use_clamp_overlap=True
 bev.harden_normals=True
 clean=o.modifiers.new('Merge bevel poles','WELD');clean.merge_threshold=.000001
 o.modifiers.move(len(o.modifiers)-1,1)
 bpy.context.view_layer.update()
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 print(o.name,len(ev.vertices),len(ev.loop_triangles))
for i in ([1718] if trial else caps):rounded(vis(i))
if trial:exec(Path('scripts/render79.py').read_text(encoding='utf-8-sig'))
else:
 dest=Path.cwd()/'outputs/Tu154M_FE_v079.blend'
 assert not dest.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
