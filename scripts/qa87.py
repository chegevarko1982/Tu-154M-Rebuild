from pathlib import Path
src=Path('scripts/qa78.py').read_text(encoding='utf-8-sig')
exec(src.split('a,m,v,im,mat,c=')[0])
import hashlib,bmesh
a,m,v,im,mat,c=snapshot(83);old=identity()
b,n,w,im2,mat2,c2=snapshot(87)
now=identity()
assert old.items()<=now.items() and v.items()<=w.items() and im.items()<=im2.items() and mat<=mat2 and c2['nodes']==c['nodes']==1566
assert c2['materials']==c['materials']+1 and c2['images']==c['images']+3 and c2['objects']==c['objects']+2
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
drill=s.objects['FE76 • Drilled panel']
orig=[s.objects[f'{label} • Screw {k}'] for label in ('V115','FE1674','FE1678','FE1702','FE1720','FE1722','FE1724') for k in range(1,5)]
new=[s.objects['FE84 • Fasteners '+str(i)] for i in [2392,2352]]
changed={o.name for o in orig+[d[2392],drill,d[2352]]}
for k in a:
 if k not in changed:
  assert a[k]==b[k] and m.get(k)==n.get(k),k
 else:
  assert {x:y for x,y in a[k].items() if x!='uv'}=={x:y for x,y in b[k].items() if x!='uv'},k
  assert a[k]['uv'].items()<=b[k]['uv'].items(),k
for k in [2392,2352]:
 faces=range(552,652) if k==2392 else range(1057,1137)
 assert {p.index for p in d[k].data.polygons if p.material_index}==set(faces)
 assert m[d[k].name][0]==n[d[k].name][0][:1]
for tag,space in [('ALBD','sRGB'),('COMP','Non-Color'),('NORM_DX','Non-Color')]:
 k='FE_panel_v087_'+tag+'.png'
 assert im2[k][0]==hashlib.sha256((Path('outputs')/k).read_bytes()).digest()
 assert im2[k][1]==space and bpy.data.images[k].size[:]==(4096,4096)
assert all(p.material_index==1 for p in drill.data.polygons)
assert all(o.get('FE84_tile')==j for j,o in enumerate(orig))
occupied=set()
for o in orig+new+[drill,d[2392]]:
 mesh=o.data
 tex=mesh.uv_layers['FE84_Panel'].data
 for p in mesh.polygons:
  if mesh.materials[p.material_index].name!='FE84 • Electrical panel':continue
  pts=[tex[j].uv for j in p.loop_indices]
  assert all(0<u.x<1 and 0<u.y<1 for u in pts)
  if o in orig+new:
   assert all(3976<u.x*4096<4080 for u in pts)
   tiles={int(((1-u.y)*4096-20)//104) for u in pts}
   assert len(tiles)==1
   occupied.update(tiles)
  else:assert all(u.x*4096<3943 for u in pts)
assert occupied==set(range(39))
for o in new:
 bm=bmesh.new();bm.from_mesh(o.data)
 assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
 assert all(f.calc_area()>1.e-14 for f in bm.faces)
 bm.free()
assert sum(o['heads'] for o in new)==11
assert sum(len(o.data.loop_triangles) for o in new)==c2['triangles']-c['triangles']==3148
print('PASS UV containment, topology, assignments, 39 head tiles, 3 packed textures and all 1566 original nodes')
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

pose()
bolt=[tree(o) for o in new]
for t in bolt:
 assert not t.overlap(g)
for i in [1692,1694,1696]:
 for ang in range(-20,21):
  d[i].parent.rotation_quaternion=Quaternion((0,0,1),math.radians(ang));bpy.context.view_layer.update()
  for o in (vis(i,'lever'),d[i]):
   assert not any(t.overlap(tree(o)) for t in bolt)
   for vtx in o.data.vertices:
    p=o.matrix_world@vtx.co
    for e in (p+Vector((1,0,0)),eye):
     assert all(t.ray_cast(e,(p-e).normalized(),(p-e).length)[0] is None for t in bolt)
print('PASS fasteners versus GEN controls')

