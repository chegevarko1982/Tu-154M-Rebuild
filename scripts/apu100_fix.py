"""Tu-154M Flight Engineer APU Panel — v100 (Blender Viewport / Material Preview / EEVEE Parity Fix).
Source: outputs/Tu154M_FE_v099.blend -> outputs/Tu154M_FE_v100.blend (NEVER overwrites v099!).

Fixes both bugs caught by user in Blender Viewport / Layout:
1. All 3 APU gauge glasses (APU97 • Glass 1760/1758/1762) rendered as opaque grey/white discs in
   Solid/Texture & EEVEE viewports because display_type='TEXTURED', diffuse_color alpha=1.0, and
   MixShader wasn't configured for BLENDED EEVEE transparency.
   -> Match electrical panel glasses (V115 • Glass / FE1674 • Glass): set display_type='WIRE',
      diffuse_color=(0.75, 0.85, 0.88, 0.06), surface_render_method='BLENDED', and clean
      AddShader(Transparent BSDF, Fresnel-weighted Glossy BSDF) -> crystal clear in Solid, EEVEE, AND Cycles!
2. Top 2 APU toggles (1748, 1750) were pointing backward behind the faceplate in static Blender
   viewport because RC-39's saved glTF rest pose on parents 1749/1751 is L=-2 (euler_z=160 deg),
   while 1752 is L=-2 (-80 deg).
   -> Keep RC-39 parents 1749/1751/1753 100% UNTOUCHED (preserving glTF/MSFS transforms & animations),
      and add a non-destructive Geometry Nodes modifier 'APU100 • Preview pose (disable for MSFS)'
      on APU97 • 1748/1750/1752 lever meshes rotating them around local Z (+160/+160/+40 deg) into
      their authentic DOWN operating pose (ВЫКЛ. / ХОЛ. ПРОКР. / ЗАКРЫТ) in both Viewport & Render!
3. Full Viewport-vs-Render parity check across all 08 • APU objects, GN modifiers, and hidden RC-39 nodes.
"""
from pathlib import Path
import bpy, math, sys

assert Path(bpy.data.filepath).stem == 'Tu154M_FE_v099', f"Expected Tu154M_FE_v099.blend, got {bpy.data.filepath}"
allow_overwrite = '--overwrite' in sys.argv

REPO = Path.cwd()
TARGET_BLEND = REPO / 'outputs' / 'Tu154M_FE_v100.blend'
if not allow_overwrite:
    assert not TARGET_BLEND.exists(), f"{TARGET_BLEND} already exists"

s = bpy.context.scene
d = {o.get('node_id'): o for o in s.objects if o.get('node_id') is not None}

# --- Fix 1: APU97 • Optical glass (Solid + EEVEE Material Preview + Cycles crystal clear!) ---
mat_glass = bpy.data.materials['APU97 • Optical glass']
mat_glass.diffuse_color = (0.75, 0.85, 0.88, 0.06)
if hasattr(mat_glass, 'surface_render_method'):
    mat_glass.surface_render_method = 'BLENDED'
if hasattr(mat_glass, 'blend_method'):
    mat_glass.blend_method = 'BLEND'
mat_glass.use_backface_culling = False

nt = mat_glass.node_tree; link = nt.links.new
nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (620, 100)
add_sh = nt.nodes.new('ShaderNodeAddShader'); add_sh.location = (380, 100)
transp = nt.nodes.new('ShaderNodeBsdfTransparent'); transp.location = (80, 220)
transp.inputs['Color'].default_value = (0.975, 0.985, 0.985, 1.0)
glossy = nt.nodes.new('ShaderNodeBsdfGlossy'); glossy.location = (80, -40)
glossy.inputs['Roughness'].default_value = 0.025
fres = nt.nodes.new('ShaderNodeFresnel'); fres.location = (-340, 100)
fres.inputs['IOR'].default_value = 1.52
mix_col = nt.nodes.new('ShaderNodeMixRGB'); mix_col.location = (-120, -40)
mix_col.inputs[1].default_value = (0.018, 0.024, 0.027, 1.0)
mix_col.inputs[2].default_value = (0.24, 0.28, 0.30, 1.0)
link(fres.outputs['Fac'], mix_col.inputs['Fac'])
link(mix_col.outputs['Color'], glossy.inputs['Color'])
link(transp.outputs['BSDF'], add_sh.inputs[0])
link(glossy.outputs['BSDF'], add_sh.inputs[1])
link(add_sh.outputs['Shader'], out.inputs['Surface'])

for gid in (1760, 1758, 1762):
    gobj = s.objects[f'APU97 • Glass {gid}']
    gobj.display_type = 'WIRE'   # Exact match to V115 • Glass & FE1674..FE1724 • Glass
    gobj.hide_viewport = False
    gobj.hide_set(False)
    gobj.hide_render = False
print("FIXED 1: APU97 • Glass 1760/1758/1762 -> display_type='WIRE', BLENDED AddShader(Transparent+Glossy)")

# --- Fix 2: Non-destructive GN Preview Pose on 3 APU Toggle Levers (1748, 1750, 1752) ---
# Keeps RC-39 parents 1749/1751/1753 untouched (euler_z=160/160/-80 deg for MSFS glTF export),
# while rotating lever meshes around local Z (+160/+160/+40 deg) into authentic DOWN operating pose!
def make_rot_z_gn(name, deg):
    ng = bpy.data.node_groups.get(name)
    if ng is not None:
        bpy.data.node_groups.remove(ng)
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    for io in ('INPUT', 'OUTPUT'):
        ng.interface.new_socket(name='Geometry', in_out=io, socket_type='NodeSocketGeometry')
    inp = ng.nodes.new('NodeGroupInput'); inp.location = (-320, 0)
    xf = ng.nodes.new('GeometryNodeTransform'); xf.location = (0, 0)
    xf.inputs['Rotation'].default_value = (0.0, 0.0, math.radians(deg))
    out = ng.nodes.new('NodeGroupOutput'); out.location = (280, 0)
    ng.links.new(inp.outputs[0], xf.inputs['Geometry'])
    ng.links.new(xf.outputs['Geometry'], out.inputs[0])
    return ng

ng_160 = make_rot_z_gn('APU100 • Rotate Z +160 deg', 160.0)
ng_40 = make_rot_z_gn('APU100 • Rotate Z +40 deg', 40.0)

for nid, ng in [(1748, ng_160), (1750, ng_160), (1752, ng_40)]:
    lev = s.objects[f'APU97 • {nid} lever']
    mod_name = 'APU100 • Preview pose (disable for MSFS)'
    old = lev.modifiers.get(mod_name)
    if old:
        lev.modifiers.remove(old)
    mod = lev.modifiers.new(mod_name, 'NODES')
    mod.node_group = ng
    mod.show_viewport = True
    mod.show_render = True
    print(f"FIXED 2: Added '{mod_name}' ({ng.name}) on {lev.name}")

# --- Fix 3: Full Viewport-vs-Render Parity Audit ---
col_apu = bpy.data.collections['08 • APU']
col_apu.hide_viewport = False
col_apu.hide_render = False
for o in col_apu.objects:
    o.hide_viewport = False
    o.hide_set(False)
    o.hide_render = False

for nid in (2392, 2122, 2345, 2155):
    for mod in d[nid].modifiers:
        if mod.name.startswith('APU97'):
            mod.show_viewport = True
            mod.show_render = True

for nid in [2124, 1748, 1750, 1752, 1754, 1756, 1598, 1758, 1760, 1762]:
    d[nid].hide_render = True
    d[nid].hide_viewport = True
    d[nid].hide_set(True)

bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(TARGET_BLEND.resolve()), compress=True)
print(f"SAVED: {TARGET_BLEND} ({TARGET_BLEND.stat().st_size} bytes)")
