"""Self-contained QA verification suite for Tu154M_FE_v097.blend against Tu154M_FE_v096.blend.
Checks:
1. 100% electrical panel & all 1566 original RC-39 node_id integrity (names, ASOBO_unique_id,
   parents, transforms, animation_names, source_vertex, source_triangle, TEXCOORD_0).
2. Exact GN-excluded face deltas on shared RC-39 meshes:
   - 2392: -144 (APU faceplate + START/STOP wells)
   - 2122: -570 (3 APU gauges)
   - 2345: -24  (old EGT center cap)
   - 2155: -510 (5 old dual TS-5M housings)
3. All 40 v096 packed images untouched + 4 new APU packed images match disk SHA-256.
4. All 7 APU clickzones (5756..5762) and 10 annunciators (2172..2181) LIT bindings intact.
5. Full-range BVHTree collision sweep for 3 toggles, 3 pushbuttons, and 3 gauge needles.
"""
from pathlib import Path
import bpy, math, sys, hashlib
import numpy as np
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree

REPO = Path.cwd()

def capture_state(blend_path: Path):
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    s = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    nodes = {}
    eval_polys = {}
    total_eval_tris = 0
    for o in s.objects:
        if o.type == 'MESH' and not o.hide_render:
            ev = o.evaluated_get(dg)
            ev.data.calc_loop_triangles()
            total_eval_tris += len(ev.data.loop_triangles)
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
            if nid in (2392, 2122, 2345, 2155):
                eval_polys[nid] = len(o.evaluated_get(dg).data.polygons)
        nodes[nid] = rec
    imgs = {}
    for im in bpy.data.images:
        if im.packed_file:
            imgs[im.name] = (hashlib.sha256(im.packed_file.data).digest(), tuple(im.size), im.colorspace_settings.name)
    mats = {m.name for m in bpy.data.materials}
    return nodes, eval_polys, total_eval_tris, imgs, mats

n96, ep96, t96, im96, mat96 = capture_state(REPO / 'outputs' / 'Tu154M_FE_v096.blend')
n97, ep97, t97, im97, mat97 = capture_state(REPO / 'outputs' / 'Tu154M_FE_v097.blend')

print(f"EVALUATED TRIS: v096={t96} -> v097={t97} (delta {t97 - t96:+d})")
print(f"IMAGES: v096={len(im96)} -> v097={len(im97)} | added={sorted(im97.keys() - im96.keys())}")
print(f"MATERIALS: v096={len(mat96)} -> v097={len(mat97)} | added={sorted(mat97 - mat96)}")

# 1. Verify all 1566 RC-39 nodes 100% intact
assert len(n96) == len(n97) == 1566, f"Node count mismatch: {len(n96)} vs {len(n97)}"
for nid, r96 in n96.items():
    assert n97[nid] == r96, f"RC-39 node {nid} ({r96['name']}) modified!"
print("PASS 1: All 1566 RC-39 nodes (transforms, parents, names, ASOBO IDs, source_triangle/vertex, TEXCOORD_0) 100% intact!")

# 2. Verify exact GN-excluded face deltas on shared meshes (0 unintended faces touched!)
expected_deltas = {2392: -144, 2122: -570, 2345: -24, 2155: -510}
for nid, exp_d in expected_deltas.items():
    actual_d = ep97[nid] - ep96[nid]
    print(f"  Shared mesh {nid}: {ep96[nid]} -> {ep97[nid]} (delta {actual_d}, expected {exp_d})")
    assert actual_d == exp_d, f"Unexpected GN delta on {nid}: {actual_d} != {exp_d}"
print("PASS 2: Exact GN hide deltas verified on 2392 (-144), 2122 (-570), 2345 (-24), 2155 (-510)!")

# 3. Verify packed images
for k, v96 in im96.items():
    assert k in im97 and im97[k] == v96, f"Existing v096 packed image altered: {k}"
new_imgs = sorted(im97.keys() - im96.keys())
assert set(new_imgs) == {'APU_panel_v097_ALBD.png', 'APU_panel_v097_COMP.png', 'APU_panel_v097_NORM_DX.png', 'APU_scales97.png'}, f"Unexpected new images: {new_imgs}"
for k in new_imgs:
    disk_sha = hashlib.sha256((REPO / 'outputs' / k).read_bytes()).digest()
    assert im97[k][0] == disk_sha, f"Packed SHA mismatch for {k}"
print("PASS 3: All 40 v096 packed images intact + 4 new APU packed images verified by SHA-256!")

# 4. Verify 7 APU clickzones & 10 annunciator LIT bindings
s = bpy.context.scene
d = {o.get('node_id'): o for o in s.objects if o.get('node_id') is not None}
for cid in range(5756, 5763):
    assert cid in d, f"Clickzone {cid} missing!"
for aid in range(2172, 2182):
    o = d[aid]
    assert not o.hide_render, f"Annunciator {aid} hidden!"
    bs = o.active_material.node_tree.nodes['Principled BSDF']
    assert not bs.inputs['Emission Strength'].is_linked and abs(bs.inputs['Emission Strength'].default_value) < 1e-6
    assert bs.inputs['Emission Color'].is_linked
col_apu = bpy.data.collections['08 • APU']
for o in col_apu.objects:
    if o.type == 'MESH':
        assert not o.data.validate(verbose=False), f"Invalid mesh: {o.name}"
print(f"PASS 4: 7 clickzones, 10 annunciator LIT bindings, and all {len(col_apu.objects)} meshes in '08 • APU' valid!")

# 5. BVHTree animation sweep collision checks (in memory only!)
def bvh_of(obj):
    ev = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return BVHTree.FromPolygons([ev.matrix_world @ v.co for v in ev.data.vertices], [p.vertices[:] for p in ev.data.polygons])

N_FRONT = Vector((0.984413, 0.0, 0.175871)).normalized()
fp_bvh = bvh_of(s.objects['APU97 • Faceplate'])

for nid, sweep_deg in [(1748, range(160, 241, 4)), (1750, range(160, 241, 4)), (1752, range(40, 121, 4))]:
    par = d[nid].parent
    orig_rm = par.rotation_mode; orig_q = par.rotation_quaternion.copy(); orig_e = par.rotation_euler.copy()
    R0 = orig_e.to_quaternion() if orig_rm != 'QUATERNION' else orig_q
    lev = s.objects[f'APU97 • {nid} lever']
    b_sph = bvh_of(s.objects[f'APU97 • {nid} sphere'])
    b_mnt = bvh_of(s.objects[f'APU97 • {nid} mount'])
    par.rotation_mode = 'QUATERNION'
    hits = []
    for ang in sweep_deg:
        par.rotation_quaternion = R0 @ Quaternion((0, 0, 1), math.radians(ang))
        bpy.context.view_layer.update()
        b_lev = bvh_of(lev)
        if not b_lev.overlap(b_sph): hits.append((ang, 'ball_lost'))
        if b_lev.overlap(b_mnt): hits.append((ang, 'mount_hit'))
        if b_lev.overlap(fp_bvh): hits.append((ang, 'faceplate_hit'))
    par.rotation_mode = orig_rm; par.rotation_quaternion = orig_q; par.rotation_euler = orig_e
    bpy.context.view_layer.update()
    assert not hits, f"Toggle {nid} collision: {hits[:6]}"
    print(f"  Toggle {nid} sweep ({min(sweep_deg)}..{max(sweep_deg)} deg): PASS (0 collisions, ball engaged)")

for nid, stroke_mm in [(1754, 3.96), (1756, 3.96), (1598, 4.08)]:
    par = d[nid].parent; orig_loc = par.location.copy()
    pl = s.objects[f'APU97 • Plunger {nid}']
    b_col = bvh_of(s.objects[f'APU97 • Collar {nid}'])
    b_well = bvh_of(s.objects[f'APU97 • Well {nid}']) if nid in (1754, 1756) else None
    hits = []
    for frac in (0.0, 0.5, 1.0):
        delta_w = -N_FRONT * (stroke_mm * 0.001 * frac)
        delta_l = par.parent.matrix_world.to_3x3().inverted() @ delta_w if par.parent else delta_w
        par.location = orig_loc + delta_l
        bpy.context.view_layer.update()
        b_pl = bvh_of(pl)
        if b_pl.overlap(b_col): hits.append((frac, 'collar_hit'))
        if b_well and b_pl.overlap(b_well): hits.append((frac, 'well_hit'))
    par.location = orig_loc
    bpy.context.view_layer.update()
    assert not hits, f"Pushbutton {nid} collision: {hits}"
    print(f"  Pushbutton {nid} ({stroke_mm} mm stroke): PASS (0 collisions)")

for nid, sweep_angs, blockers in [
    (1760, range(0, 360, 15), ['APU97 • Dial 1760', 'APU97 • Glass 1760', 'APU97 • Bezel 1760']),
    # Oil Temp 1758 has an eccentric pivot 5.55 mm below dial center; real operating arc is ~126 deg across top (-15..+165 from rest)
    (1758, range(-15, 166, 5), ['APU97 • Dial 1758', 'APU97 • Glass 1758', 'APU97 • Bezel 1758', 'APU97 • OilTemp Mask 1758']),
    (1762, range(0, 360, 15), ['APU97 • Dial 1762', 'APU97 • Glass 1762', 'APU97 • Bezel 1762', 'APU97 • EGT Cap 1762']),
]:
    par = d[nid].parent
    nd = s.objects[f'APU97 • Needle {nid}']
    orig_rm = par.rotation_mode; orig_q = par.rotation_quaternion.copy(); orig_e = par.rotation_euler.copy()
    R0 = orig_e.to_quaternion() if orig_rm != 'QUATERNION' else orig_q
    axis_l = (par.matrix_world.to_3x3().inverted() @ (-N_FRONT)).normalized()
    b_map = {bn: bvh_of(s.objects[bn]) for bn in blockers}
    par.rotation_mode = 'QUATERNION'
    hits = []
    for ang in sweep_angs:
        par.rotation_quaternion = R0 @ Quaternion(axis_l, math.radians(ang))
        bpy.context.view_layer.update()
        b_nd = bvh_of(nd)
        for bn, bv in b_map.items():
            if b_nd.overlap(bv): hits.append((ang, bn))
    par.rotation_mode = orig_rm; par.rotation_quaternion = orig_q; par.rotation_euler = orig_e
    bpy.context.view_layer.update()
    assert not hits, f"Needle {nid} collision: {hits[:6]}"
    print(f"  Gauge needle {nid} ({min(sweep_angs)}..{max(sweep_angs)} deg check): PASS (0 collisions)")

print("=== ALL APU v097 QA CHECKS PASSED ===")
