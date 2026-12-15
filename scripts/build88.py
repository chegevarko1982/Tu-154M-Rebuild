"""Final assembly on a copy of FE v087. Keep the 83 source and its click proxies intact."""
from pathlib import Path
import bpy,sys
s=bpy.context.scene
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v087'
root=Path.cwd()/'outputs'
mat=bpy.data.materials['FE84 • Electrical panel']
nt=mat.node_tree
for t in nt.nodes:
 if t.type!='TEX_IMAGE':continue
 old=t.image
 assert old.name.startswith('FE_panel_v087_') and old.users==1
 f=root/old.name.replace('v087','v088')
 im=bpy.data.images.load(str(f))
 im.colorspace_settings.name=old.colorspace_settings.name
 assert im.size[:]==(4096,4096)
 im.pack()
 assert len(im.packed_file.data)==f.stat().st_size
 t.image=im
 assert not old.users
 bpy.data.images.remove(old)
nt.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.265
mat['finish']='RAL 6033 / EP-140 satin / white substrate'
# The belt on each cap shares the panel atlas. Only the upper five faces
# are mapped. Local +Z points left, -Y towards the lip. The side faces
# retain the original wrapping and material. Never touch the animation node.
for i,x,y in [(1700,129,471),(1716,329,655),(1718,477,655),(1734,633,655)]:
 o=s.objects[f'FE70 • {i} cover']
 m=o.data
 assert m.users==1 and len(m.materials)==1
 m.materials.append(mat)
 src=m.uv_layers.active
 lay=m.uv_layers.new(name='FE84_Panel',do_init=True)
 m.uv_layers.active=src;src.active_render=True
 top=[p for p in m.polygons if p.normal.x>.90]
 assert len(top)==5
 coords=[m.vertices[j].co for p in top for j in p.vertices]
 y0=min(v.y for v in coords);y1=max(v.y for v in coords)
 z0=min(v.z for v in coords);z1=max(v.z for v in coords)
 for p in top:
  p.material_index=1
  for j in p.loop_indices:
   a=m.vertices[m.loops[j].vertex_index].co
   u=x+40*((z1-a.z)/(z1-z0)-.5)
   v=y+78*((y1-a.y)/(y1-y0)-.5)
   lay.data[j].uv=((23+u*3920/840)/4096,1-(23+v*4050/1152)/4096)
 m.update()
# The two RC-39 battery inserts are slightly wavy around the punched holes.
# Keep the measured vertices and aperture radii. Use a single front shading
# normal on the replacement sheet to remove diagonal specular discontinuities.
sheet=s.objects['FE76 • Drilled panel'].data
assert all(p.normal.x>.99 for p in sheet.polygons)
sheet.normals_split_custom_set([(1.,0.,0.)]*len(sheet.loops))
sheet.update()
for script in ('rotary88','hinge88'):
 exec(Path(f'scripts/{script}.py').read_text(encoding='utf-8-sig'),{})
bpy.context.view_layer.update()
if sys.argv[-1]=='preview':
 exec(Path('scripts/render88.py').read_text(encoding='utf-8-sig'))
else:
 dest=root/'Tu154M_FE_v088.blend'
 assert not dest.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
