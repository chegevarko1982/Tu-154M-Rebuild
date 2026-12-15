from pathlib import Path
ids=[1684,1686,1688,1690,1704,1726,1728,1730]
exec(Path('scripts/render72.py').read_text(encoding='utf-8-sig').split('\npose()')[0].replace('fe72_', 'fe73_'))
pose()
r.threads_mode='AUTO'
s.cycles.samples=6
ks=json.loads(Path('work/keys73.json').read_text())
def aim73():
 for i,a in zip(ids,[107,82,141,120,71,38,103,103]):
  n,name,rot,t=ks[str(i)];p=d[i+1]
  assert n['name']==p.name and name==p.get('animation_names') and n['extensions']['ASOBO_unique_id']['id']==p.get('ASOBO_unique_id')
  assert (Vector(n['translation'])-p.location).length<.00001
  q=max(rot,key=lambda v:abs(Quaternion((v[3],*v[:3])).dot(Quaternion((1,0,0),math.radians(a-90)))))
  p.rotation_mode='QUATERNION';p.rotation_quaternion=Quaternion((q[3],*q[:3]))
 bpy.context.view_layer.update()
aim73()
shot('detail',-421.6,-59,65,568,435,.45)
if mode!='trial':
 shot('ac',-452,-56,256,1080,313,.10)
 shot('dc',-467,-199,226,930,462,.10)
 if mode=='after':
  cam.location=Vector((.79+1.610*.3048-.478,18.205-63.592*.3048+1.194,2.4*.3048+.028-.84))
  cam.rotation_euler=(Vector((-.065,-.457,-.144))-cam.location).to_track_quat('-Z','Y').to_euler()
  cam.data.lens=60
  r.resolution_x=850;r.resolution_y=970
  r.filepath=str(Path.cwd()/'work/fe73_seat.png')
  bpy.ops.render.render(write_still=True)
