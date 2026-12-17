"""QA verification suite for Tu154M_FE_v098.blend against Tu154M_FE_v097.blend.
Verifies:
1. Exact zero delta in evaluated triangles (234,087) and material names (286).
2. All 1,566 RC-39 nodes (transforms, parents, names, ASOBO IDs, source_triangle/vertex, TEXCOORD_0) 100% intact.
3. All 44 v097 packed images untouched + APU_lamps_v098_LIT.png packed & SHA-256 matched against disk.
4. All 10 APU annunciators (2172..2181) have APU98_Lit UV matching outputs/APU_lamps_v098.json,
   Emission Color wired to APU_lamps_v098_LIT.png, and unlinked Emission Strength=0.0.
"""
from pathlib import Path
import bpy, json, hashlib
import numpy as np

REPO = Path.cwd()
spec = json.loads((REPO / 'outputs' / 'APU_lamps_v098.json').read_text(encoding='utf-8'))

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

n97, t97, im97, mat97 = capture(REPO / 'outputs' / 'Tu154M_FE_v097.blend')
n98, t98, im98, mat98 = capture(REPO / 'outputs' / 'Tu154M_FE_v098.blend')

print(f"EVALUATED TRIS: v097={t97} -> v098={t98} (delta {t98 - t97:+d})")
print(f"MATERIALS: v097={len(mat97)} -> v098={len(mat98)}")
print(f"IMAGES: v097={len(im97)} -> v098={len(im98)} | added={sorted(im98.keys() - im97.keys())}")

assert t97 == t98, f"Triangle count changed: {t97} vs {t98}"
assert mat97 == mat98, f"Material set changed: {mat98 ^ mat97}"
assert len(n97) == len(n98) == 1566
for nid, r97 in n97.items():
    assert n98[nid] == r97, f"RC-39 node {nid} altered!"
print("PASS 1: 0 triangle/material change; all 1,566 RC-39 nodes & electrical panel 100% intact!")

for k, v97 in im97.items():
    assert k in im98 and im98[k] == v97, f"Existing packed image changed: {k}"
assert im98.keys() - im97.keys() == {'APU_lamps_v098_LIT.png'}
disk_sha = hashlib.sha256((REPO / 'outputs' / 'APU_lamps_v098_LIT.png').read_bytes()).digest()
assert im98['APU_lamps_v098_LIT.png'][0] == disk_sha
print("PASS 2: All 44 v097 packed images intact + APU_lamps_v098_LIT.png verified by SHA-256!")

s = bpy.context.scene
d = {o.get('node_id'): o for o in s.objects if o.get('node_id') is not None}
for nid_str, tile in spec['tiles'].items():
    nid = int(nid_str)
    o = d[nid]
    m = o.data
    assert 'APU98_Lit' in m.uv_layers and m.uv_layers['TEXCOORD_0'].active_render
    lay = m.uv_layers['APU98_Lit']
    us = [u.uv[0] for u in lay.data]; vs = [u.uv[1] for u in lay.data]
    box = tile['uv_box_blender']
    assert abs(min(us) - box['u_min']) < 1e-4 and abs(max(us) - box['u_max']) < 1e-4
    assert abs(min(vs) - box['v_min']) < 1e-4 and abs(max(vs) - box['v_max']) < 1e-4
    bs = o.active_material.node_tree.nodes['Principled BSDF']
    assert not bs.inputs['Emission Strength'].is_linked and abs(bs.inputs['Emission Strength'].default_value) < 1e-6
    src_node = bs.inputs['Emission Color'].links[0].from_node
    assert src_node.type == 'TEX_IMAGE' and src_node.image.name == 'APU_lamps_v098_LIT.png'
print("PASS 3: All 10 APU annunciators (2172..2181) UV boxes & LIT shader bindings verified!")
print("=== ALL APU v098 QA CHECKS PASSED ===")
