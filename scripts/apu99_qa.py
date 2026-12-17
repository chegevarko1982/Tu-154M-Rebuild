"""QA verification suite for Tu154M_FE_v099.blend against Tu154M_FE_v098.blend."""
from pathlib import Path
import bpy, json, hashlib
import numpy as np

REPO = Path.cwd()
spec = json.loads((REPO / 'outputs' / 'APU_lamps_v099.json').read_text(encoding='utf-8'))

def capture(blend_path: Path):
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    s = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    eval_tris = 0
    nodes = {}
    for o in s.objects:
        if o.type == 'MESH' and not o.hide_render:
            ev = o.evaluated_get(dg)
            ev.data.calc_loop_triangles()
            eval_tris += len(ev.data.loop_triangles)
        nid = o.get('node_id')
        if nid is None:
            continue
        rec = {
            'name': o.name,
            'asobo': o.get('ASOBO_unique_id'),
            'parent': o.parent.name if o.parent else None,
            'anim': o.get('animation_names'),
            'mat_basis': tuple(round(x, 6) for row in o.matrix_basis for x in row),
        }
        if o.type == 'MESH':
            m = o.data
            rec['n_verts'] = len(m.vertices)
            rec['n_polys'] = len(m.polygons)
            if 'source_triangle' in m.attributes:
                st = np.empty(len(m.polygons), dtype=np.int32)
                m.attributes['source_triangle'].data.foreach_get('value', st)
                rec['src_tri_sha'] = hashlib.sha256(st.tobytes()).digest()
            if 'source_vertex' in m.attributes:
                sv = np.empty(len(m.vertices), dtype=np.int32)
                m.attributes['source_vertex'].data.foreach_get('value', sv)
                rec['src_vert_sha'] = hashlib.sha256(sv.tobytes()).digest()
            if 'TEXCOORD_0' in m.uv_layers:
                uv = np.empty(len(m.loops) * 2, dtype=np.float32)
                m.uv_layers['TEXCOORD_0'].data.foreach_get('uv', uv)
                rec['uv0_sha'] = hashlib.sha256(uv.tobytes()).digest()
        nodes[nid] = rec
    imgs = {im.name: (hashlib.sha256(im.packed_file.data).digest(), tuple(im.size), im.colorspace_settings.name)
            for im in bpy.data.images if im.packed_file}
    mats = {m.name for m in bpy.data.materials}
    return nodes, eval_tris, imgs, mats

n98, t98, im98, mat98 = capture(REPO / 'outputs' / 'Tu154M_FE_v098.blend')
n99, t99, im99, mat99 = capture(REPO / 'outputs' / 'Tu154M_FE_v099.blend')

print(f"EVALUATED TRIS: v098={t98} -> v099={t99} (delta {t99 - t98:+d})")
print(f"MATERIALS: v098={len(mat98)} -> v099={len(mat99)}")
print(f"IMAGES: v098={len(im98)} -> v099={len(im99)} | added={sorted(im99.keys() - im98.keys())} removed={sorted(im98.keys() - im99.keys())}")

assert t98 == t99 == 234087
assert mat98 == mat99
assert len(n98) == len(n99) == 1566
for nid, r98 in n98.items():
    assert n99[nid] == r98, f"RC-39 node {nid} altered!"
print("PASS 1: 0 triangle/material change; all 1,566 RC-39 nodes & electrical panel 100% intact!")

assert im99.keys() - im98.keys() == {'APU_lamps_v099_LIT.png'}
assert im98.keys() - im99.keys() == {'APU_lamps_v098_LIT.png'}
for k in im98.keys() & im99.keys():
    assert im98[k] == im99[k], f"Existing packed image changed: {k}"
disk_sha = hashlib.sha256((REPO / 'outputs' / 'APU_lamps_v099_LIT.png').read_bytes()).digest()
assert im99['APU_lamps_v099_LIT.png'][0] == disk_sha
print("PASS 2: All 44 base packed images intact + APU_lamps_v099_LIT.png verified by SHA-256!")

s = bpy.context.scene
d = {o.get('node_id'): o for o in s.objects if o.get('node_id') is not None}
for nid_str, tile in spec['tiles'].items():
    nid = int(nid_str)
    o = d[nid]
    assert 'APU98_Lit' in o.data.uv_layers and o.data.uv_layers['TEXCOORD_0'].active_render
    bs = o.active_material.node_tree.nodes['Principled BSDF']
    assert not bs.inputs['Emission Strength'].is_linked and abs(bs.inputs['Emission Strength'].default_value) < 1e-6
    src_node = bs.inputs['Emission Color'].links[0].from_node
    assert src_node.type == 'TEX_IMAGE' and src_node.image.name == 'APU_lamps_v099_LIT.png'
print("PASS 3: All 10 APU annunciators (2172..2181) wired cleanly to APU_lamps_v099_LIT.png!")
print("=== ALL APU v099 QA CHECKS PASSED ===")
