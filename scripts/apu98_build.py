"""Tu-154M Flight Engineer APU Panel — v098 (Photo-confirmed RA-85663 LIT Annunciators).
Source: outputs/Tu154M_FE_v097.blend -> outputs/Tu154M_FE_v098.blend (NEVER overwrites v097!).
Wires outputs/APU_lamps_v098_LIT.png onto the 10 APU annunciator lenses (2172..2181) via dedicated
UV layer APU98_Lit (exact boxes from outputs/APU_lamps_v098.json), preserving TEXCOORD_0, original
node_ids, ASOBO_unique_id, material names, OFF-state surface shaders, and unlinked Emission Strength=0.0.
"""
from pathlib import Path
import bpy, json, sys
from mathutils import Vector

assert Path(bpy.data.filepath).stem == 'Tu154M_FE_v097', f"Expected Tu154M_FE_v097.blend, got {bpy.data.filepath}"
allow_overwrite = '--overwrite' in sys.argv

REPO = Path.cwd()
OUT_DIR = REPO / 'outputs'
TARGET_BLEND = OUT_DIR / 'Tu154M_FE_v098.blend'
if not allow_overwrite:
    assert not TARGET_BLEND.exists(), f"{TARGET_BLEND} already exists (pass --overwrite to rebuild)"

spec = json.loads((OUT_DIR / 'APU_lamps_v098.json').read_text(encoding='utf-8'))
lit_path = REPO / spec['texture']
assert lit_path.exists(), f"Missing LIT texture: {lit_path}"

im_lit = bpy.data.images.load(str(lit_path), check_existing=True)
im_lit.colorspace_settings.name = 'sRGB'
im_lit.pack()
assert im_lit.size[:] == tuple(spec['resolution']), f"Unexpected LIT size: {im_lit.size[:]}"

uv_name = spec['uv_layer_name']  # 'APU98_Lit'
# Tilted panel axes for exact upright projection onto each lens face
U_RIGHT = Vector((0.0, 1.0, 0.0))
V_UP = Vector((-33.997, 0.0, 190.293)).normalized()

s = bpy.context.scene
d = {o.get('node_id'): o for o in s.objects if o.get('node_id') is not None}

for nid_str, tile in spec['tiles'].items():
    nid = int(nid_str)
    o = d[nid]
    m = o.data
    assert m.users == 1, f"Node {nid} mesh is shared!"
    # Preserve TEXCOORD_0 as active & active_render
    src_uv = m.uv_layers['TEXCOORD_0']
    lay = m.uv_layers.get(uv_name) or m.uv_layers.new(name=uv_name, do_init=False)
    m.uv_layers.active = src_uv
    src_uv.active_render = True

    mw = o.matrix_world
    pts_w = [mw @ v.co for v in m.vertices]
    us = [p.dot(U_RIGHT) for p in pts_w]
    vs = [p.dot(V_UP) for p in pts_w]
    u0, u1 = min(us), max(us)
    v0, v1 = min(vs), max(vs)
    box = tile['uv_box_blender']

    for p in m.polygons:
        for li in p.loop_indices:
            vi = m.loops[li].vertex_index
            fu = (us[vi] - u0) / (u1 - u0)
            fv = (vs[vi] - v0) / (v1 - v0)
            U = box['u_min'] + fu * (box['u_max'] - box['u_min'])
            V = box['v_min'] + fv * (box['v_max'] - box['v_min'])
            lay.data[li].uv = (U, V)
    m.update()

    # Rewire ONLY Emission Color on existing material (keep exact material name, OFF Base Color, Coat, Roughness, Emission Strength=0.0!)
    mat = o.active_material
    assert mat.name == tile['rc39_material_name'], f"Material name mismatch on {nid}: {mat.name}"
    nt = mat.node_tree; link = nt.links.new
    bs = nt.nodes['Principled BSDF']
    ec = bs.inputs['Emission Color']
    for lk in list(ec.links):
        nt.links.remove(lk)
    uv_node = nt.nodes.new('ShaderNodeUVMap'); uv_node.uv_map = uv_name; uv_node.location = (-680, -260)
    tex_node = nt.nodes.new('ShaderNodeTexImage'); tex_node.image = im_lit; tex_node.extension = 'EXTEND'; tex_node.location = (-420, -260)
    tex_node.label = 'APU98_LIT'
    link(uv_node.outputs['UV'], tex_node.inputs['Vector'])
    link(tex_node.outputs['Color'], ec)
    assert not bs.inputs['Emission Strength'].is_linked and abs(bs.inputs['Emission Strength'].default_value) < 1e-6
    print(f"WIRED {nid} ({tile['role']}): {' / '.join(tile['text'])} -> {box}")

bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(TARGET_BLEND.resolve()), compress=True)
print(f"SAVED: {TARGET_BLEND} ({TARGET_BLEND.stat().st_size} bytes)")
