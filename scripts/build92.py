from pathlib import Path
import bpy,sys,json,numpy as np
from mathutils import Vector
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
ids=[1676,1674,1678,1702,1720,1722,1724]
shell=d[2392];drill=s.objects['FE76 • Drilled panel']
def heads(i):return [s.objects[('V115' if i==1676 else 'FE'+str(i))+f' • Screw {k}']for k in range(1,5)]
def loc(o):return np.array(o.matrix_world.translation)*1000

assert Path(bpy.data.filepath).stem=='Tu154M_FE_v090'
mode=sys.argv[-1];assert mode in ('trial','all')
cuts,rings=json.loads(Path('work/cut92_'+mode+'.json').read_text())
target=Path('work/test92.blend' if mode=='trial' else 'outputs/Tu154M_FE_v092.blend')
assert mode=='trial' or not target.exists()
verts=[];faces=[];sources=[];lookup={};uvs={u.name:[] for u in shell.data.uv_layers}
def point(v):
 key=tuple(np.round(v,5))
 if key not in lookup:
  lookup[key]=len(verts)
  verts.append(shell.matrix_world.inverted()@Vector(np.array(v)*.001))
 return lookup[key]
def face(v,source=-1,uv=None):
 f=[point(x) for x in v]
 assert len(set(f))==len(f)
 faces.append(f);sources.append(source)
 for name in uvs:
  if uv is not None:uvs[name].extend(uv[name])
  else:
   a=(np.array(v)[:,1:]-[-585.84,43.36])*[3.072,-3.072]+[7.4,10.]
   b=(a*[3920/840,4050/1152]+23)/4096;b[:,1]=1-b[:,1]
   uvs[name].extend(b)
for o,cut in zip([shell,drill],cuts):
 if not cut:continue
 m=o.data
 if o==drill:
  m.attributes.new('fe76_cut','BOOLEAN','FACE')
  o.modifiers.new('FE92 • Apertures','NODES').node_group=shell.modifiers[0].node_group
 for key,tris in cut.items():
  j=int(key);p=m.polygons[j]
  assert p.material_index==1
  m.attributes['fe76_cut'].data[j].value=True
  source=m.attributes['source_triangle' if o==shell else 'donor_triangle'].data[j].value
  v=np.array([o.matrix_world@m.vertices[k].co for k in p.vertices])*1000
  corners={u.name:np.array([u.data[k].uv[:] for k in p.loop_indices]) for u in m.uv_layers}
  for w in tris:face(w@v,source,{k:w@a for k,a in corners.items()})
 m.update()
front=-76.394
for i,q,r,floor in rings:
 for o in heads(int(i)):
  o.matrix_world.translation+=Vector((-.00100,0,0))
 def ring(x,a):return [[front+x,*u] for u in a]
 top,lip,base=ring(0,q),ring(-.29,r),ring(-1.00,r)
 for a,b in [(top,lip),(lip,base)]:
  for j in range(len(a)):face([a[j-1],a[j],b[j],b[j-1]])
 for t in floor:face(ring(-1.00,t))
m=bpy.data.meshes.new('FE92 • Instrument seats')
m.from_pydata(verts,[],faces);m.update()
assert not m.validate()
m.materials.append(shell.data.materials[1])
for k,u in uvs.items():
 lay=m.uv_layers.new(name=k)
 lay.data.foreach_set('uv',np.asarray(u,dtype='f').ravel())
m.attributes.new('donor_triangle','INT','FACE').data.foreach_set('value',np.array(sources,dtype='i'))
o=bpy.data.objects.new(m.name,m);shell.users_collection[0].objects.link(o);o.parent=shell
bpy.context.view_layer.update()
for i,*_ in rings:
 for h in heads(int(i)):
  assert abs(loc(h)[0]-front+1.00)<.005
print(len(faces),len(verts),min(p.area for p in m.polygons))
bpy.ops.wm.save_as_mainfile(filepath=str(target.resolve()),compress=True)

