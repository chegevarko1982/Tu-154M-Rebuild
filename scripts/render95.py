from pathlib import Path
import bpy,math,numpy as np,sys,json
from mathutils import Vector,Matrix,Quaternion
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
ids=[1680,1682,1692,1694,1696,1698,1706,1708,1710,1712,1714,1732,1736,1738,1740,1742,1744,1746]
guards={1698,1712,1714,1732}
def parts(i):
 return (s.objects[f'FE70 • {i} lever'],s.objects[f'FE76 • {i} sphere'],s.objects[f'FE70 • {i} mount'])

exec(Path('scripts/render70.py').read_text(encoding='utf-8-sig').split('\npose()')[0].replace('fe70_', 'fe95_').replace('(60 if opened else 20)','(80 if opened else 0)').replace('(20 if opened else -20)','(40 if opened else (0 if i in (1736,1738) else -40))'))
s.cycles.samples=8;r.threads_mode='AUTO'
if mode=='before':
 # Full-cockpit part which is not included in the partial .blend.
 v,t=json.loads(Path('work/rail95.json').read_text())
 mesh=bpy.data.meshes.new('Original guard')
 mesh.from_pydata(v,[],t);mesh.materials.append(bpy.data.materials['FE83 • Foot'])
 s.collection.objects.link(bpy.data.objects.new(mesh.name,mesh))
pose()
shot('down',-402,6,63,580,403,.53)
pose(True)
shot('up',-402,6,63,580,403,.53)
shot('caps',-402,28,58,715,409,.65)
shot('bat',-397,-292,165,930,422,.4)
shot('open',-516,-287,87,580,454,.47)
shot('glass',-482,0,98,740,475,.68)
pose()
if mode!='trial':
 shot('rail',-414,-119,228,940,316,.34)
 shot('screws',-342,31,43,510,344,.49)
 eye=Vector((.79+1.610*.3048-.478,18.205-63.592*.3048+1.194,2.4*.3048+.028-.84))
 cam.location=eye;cam.rotation_euler=(Vector((-.069,-.454,-.142))-eye).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=78;r.resolution_x=860;r.resolution_y=1080
 r.filepath=str(Path.cwd()/'work'/f'fe95_{mode}_seat.png');bpy.ops.render.render(write_still=True)

 shot('hinge',-514,-277,62,650,510,.36)
 light=bpy.data.objects['Window']
 light.data.energy=3;light.data.shape='RECTANGLE';light.data.size=.11;light.data.size_y=.072
 c=Vector((-.076394,-.402,.026))
 light.location=c+Vector((.11,-.19,.06))
 light.rotation_euler=(c-light.location).to_track_quat('-Z','Y').to_euler()
 shot('rake',-402,25,66,735,440,.7)
 light.data.energy=1.6;light.data.color=(1,.72,.44)
 s.world.node_tree.nodes.get('Background').inputs[1].default_value=.028
 for i in [2154,*range(2249,2269)]:
  d[i].active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.6
 shot('night',-439,-87,244,1010,535,.21)
