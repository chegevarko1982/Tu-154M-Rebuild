from pathlib import Path
src=Path('scripts/qa78.py').read_text(encoding='utf-8-sig')
exec(src.split('a,m,v,im,mat,c=')[0])
a,m,v,im,mat,c=snapshot(79);old=identity();span=lengths()
b,n,w,im2,mat2,c2=snapshot(83)
now=identity()
assert old.items()<=now.items() and v.items()<=w.items() and im==im2 and mat<=mat2 and c2['nodes']==c['nodes']==1566
assert np.array_equal(span[:,1],lengths()[:,1])
changed={vis(i,t).name for i in targets for t in ('lever','mount')}|{f'FE76 • {i} sphere' for i in targets}
for k in a:
 if k not in changed:assert a[k]==b[k] and m.get(k)==n.get(k),k
 else:assert a[k]['parent']==b[k]['parent']
print('identity OK, delta tris',c2['triangles']-c['triangles'])
exec(src[src.index("exec(Path('scripts/render70"):])
exec(Path('scripts/render70.py').read_text(encoding='utf-8-sig').split('\npose()')[0].replace('fe70_', 'fe80_'))
eye=Vector((.79+1.610*.3048-.478,18.205-63.592*.3048+1.194,2.4*.3048+.028-.84))
pose()
rail=s.objects['FE83 • GEN rail']
g=tree(rail)
print('rail',len(rail.data.loop_triangles))
for ang in range(66):
 d[1700].parent.rotation_quaternion=Quaternion((0,0,1),math.radians(ang));bpy.context.view_layer.update()
 assert not g.overlap(tree(vis(1700,'cover')))
for i in (1692,1694,1696):
 count=0;gap=10;hits=[0,0]
 for ang in range(-20,21):
  d[i].parent.rotation_quaternion=Quaternion((0,0,1),math.radians(ang));bpy.context.view_layer.update()
  arm=vis(i,'lever')
  assert tree(arm).overlap(tree(s.objects[f'FE76 • {i} sphere']))
  for o in (arm,d[i],vis(i,'mount'),s.objects[f'FE76 • {i} sphere']):
   assert not g.overlap(tree(o)),(i,ang,o.name)
   if o not in (arm,d[i]):continue
   for vtx in [v.co for v in o.data.vertices]+[p.center for p in o.data.polygons]:
    p=o.matrix_world@vtx
    gap=min(gap,g.find_nearest(p)[3])
    for j,e in enumerate((p+Vector((1,0,0)),eye)):
     count+=1
     if g.ray_cast(e,(p-e).normalized(),(p-e).length)[0] is not None:hits[j]+=1
 print(i,count,'rays',hits,'sampled gap mm',gap*1000)
 assert not any(hits)
print('PASS guard')
for i in targets:
 mount=vis(i,'mount')
 w=mount.matrix_world.to_3x3()
 for row,expected in [(0,(13.4,13.4)),(7,(6.72,10.10))]:
  p=[w@v.co for v in mount.data.vertices[row*40:(row+1)*40]]
  assert np.allclose([(p[0]-p[20]).length*1000,(p[10]-p[30]).length*1000],expected,atol=.001)
 for ang in (-20,0,20):
  d[i].parent.rotation_quaternion=Quaternion((0,0,1),math.radians(ang+(40 if i in (1698,1712,1714,1732) else 0)));bpy.context.view_layer.update()
  assert tree(vis(i,'lever')).overlap(tree(s.objects[f'FE76 • {i} sphere'])),i
print('PASS round panel, oval socket and lever contact')

depth=100
for ang in range(-20,21):
 for i in targets:d[i].parent.rotation_quaternion=Quaternion((0,0,1),math.radians(ang+(40 if i in (1698,1712,1714,1732) else 0)))
 bpy.context.view_layer.update()
 for i in targets:
  socket=vis(i,'mount');ball=s.objects[f'FE76 • {i} sphere']
  rim=min((socket.matrix_world@v.co).x for v in socket.data.vertices[280:320])
  lead=max((ball.matrix_world@v.co).x for v in ball.data.vertices)
  root=max((vis(i,'lever').matrix_world@v.co).x for v in vis(i,'lever').data.vertices[:24])
  depth=min(depth,(rim-max(lead,root))*1000)
  assert rim>max(lead,root),(i,ang,lead,rim)
print('PASS recess mm',depth)

