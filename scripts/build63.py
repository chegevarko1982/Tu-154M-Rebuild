"""Blender 5.3.1, from v062. -- trial modifies only the frequency pointer in memory."""
from pathlib import Path
import bpy,sys,math
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v062'
trial=sys.argv[-1]=='trial'
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
# Half-width at the hub, half-width and radial location at the shoulder,
# half-width at the tip, target radius. Units are mm. None retains the donor length.
profiles={
 1674:(.399,.347,14.48,.065,None),
 1676:(.424,.382,14.61,.075,None),
 1678:(.436,.395,14.46,.079,None),
 1702:(.410,.343,14.12,.068,None),
 1720:(1.02,.824,12.55,.091,15.92),
 1722:(.99,.786,12.24,.088,15.80),
 1724:(.99,.786,12.24,.088,15.80)}
donor=d[1674].active_material
paint=donor.copy();paint.name='FE • Pointer ivory'
nt=paint.node_tree;bs=nt.nodes['Principled BSDF']
base=bs.inputs['Base Color'].links[0].from_node
mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
mix.inputs[2].default_value=(1.03,.984,.774,1)
mix.location=base.location.copy();base.location.x-=300
nt.links.new(base.outputs[0],mix.inputs[1]);nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
bs.inputs['Roughness'].default_value=.57;bs.inputs['IOR'].default_value=1.38
nt.nodes.active=base
paint.diffuse_color=(.86,.81,.65,1)
for i,(root,shoulder,neck,tip,length) in profiles.items():
 o=d[i];m=o.data
 assert o.parent==d[i+1] and o.parent.get('animation_names') and m.users==1 and not o.modifiers
 assert len(m.polygons)==16 and o.active_material==donor
 # Keep the as-built centreline, including the small offsets between instruments.
 groups={}
 for v in m.vertices:groups.setdefault(round(v.co.y*1000,4),[]).append(v)
 assert len(groups)==3
 for j,(radius,verts) in enumerate(sorted(groups.items())):
  z=[v.co.z*1000 for v in verts];mid=(min(z)+max(z))*.5
  r=[radius,neck,length or radius][j]
  width=[root,shoulder,tip][j]
  for v in verts:
   v.co.y=r*.001
   v.co.z=(mid*r/radius+math.copysign(width,v.co.z*1000-mid))*.001
 m.materials[0]=paint
 m.update()
 # Only merge split edges for shading, keep all imported vertices in the source.
 weld=o.modifiers.new('Pointer • Join split seams','WELD');weld.merge_threshold=.000001
 bevel=o.modifiers.new('Pointer • Edge highlight','BEVEL')
 bevel.width=.000036 if i<1720 else .000048
 bevel.segments=2;bevel.limit_method='ANGLE';bevel.angle_limit=math.radians(26)
 bevel.use_clamp_overlap=True;bevel.harden_normals=True
 if trial:break
bpy.context.view_layer.update()
if not trial:
 out=Path.cwd()/'outputs/Tu154M_FE_v063.blend'
 assert not out.exists()
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
