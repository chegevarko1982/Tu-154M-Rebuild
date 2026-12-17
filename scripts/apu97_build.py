"""Tu-154M Flight Engineer APU Panel (Панель ВСУ) Rebuild — v097.
Blender 5.3 headless CPU (-t 2), source: outputs/Tu154M_FE_v096.blend -> outputs/Tu154M_FE_v097.blend.
Strictly non-destructive to electrical panel (v096) and all original RC-39 node_ids, pivots, axes,
animations, clickzones, and source_triangle attributes.

Usage:
  blender -b outputs/Tu154M_FE_v096.blend -t 2 --disable-autoexec --python-exit-code 1 -P scripts/apu97_build.py
  Add `-- --dry-run` to validate geometry without saving .blend.
  Add `-- --overwrite` only during active v097 iteration before final freeze.
"""
from pathlib import Path
import bpy, bmesh, math, json, sys
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.geometry import tessellate_polygon

# --- Parameterized dimensions (easy 1-line tuning if user provides oblique well photo) ---
WELL_DEPTH_MM = 14.0          # START/STOP protective finger-well depth (mm, along -N_front)
WELL_RADIUS_MM = 11.5         # Inner radius of START/STOP circular well (Ø23.0 mm)
WELL_CHAMFER_MM = 0.75        # Bare-aluminum chamfered rim width (outer Ø24.5 mm)
EGT_CAP_RADIUS_MM = 10.7      # ТВГ-1 central black cap (~40% of Ø53.3 mm dial)

# --- Exact APU faceplate plane from 2392:688..759 (mm in FE world coords) ---
TL_MM = Vector((-76.394, -585.842, -326.343))
PANEL_W_MM = 269.088          # Y: -585.842 -> -316.754
PANEL_H_MM = 193.306          # slant height along tilted faceplate
U_RIGHT = Vector((0.0, 1.0, 0.0))
V_DOWN = Vector((33.997, 0.0, -190.293)).normalized()    # (+0.175871, 0, -0.984413)
V_UP = -V_DOWN
N_FRONT = U_RIGHT.cross(V_UP).normalized()               # (+0.984413, 0, +0.175871)

# Local-to-world rotation matrix for panel-aligned parts (local +X = N_FRONT, +Y = U_RIGHT, +Z = V_UP)
PANEL_ROT3 = Matrix((
    (N_FRONT.x, U_RIGHT.x, V_UP.x),
    (N_FRONT.y, U_RIGHT.y, V_UP.y),
    (N_FRONT.z, U_RIGHT.z, V_UP.z),
))

def panel_to_world_m(u_mm, v_mm, d_mm=0.0):
    p_mm = TL_MM + U_RIGHT * u_mm + V_DOWN * v_mm + N_FRONT * d_mm
    return p_mm * 0.001

def world_m_to_panel_mm(p_m):
    delta = p_m * 1000.0 - TL_MM
    return (delta.dot(U_RIGHT), delta.dot(V_DOWN), delta.dot(N_FRONT))

def panel_frame_matrix(u_mm, v_mm, d_mm=0.0):
    M = PANEL_ROT3.to_4x4()
    M.translation = panel_to_world_m(u_mm, v_mm, d_mm)
    return M

# --- Main build ---
dry_run = '--dry-run' in sys.argv
allow_overwrite = '--overwrite' in sys.argv
assert Path(bpy.data.filepath).stem == 'Tu154M_FE_v096', f"Expected Tu154M_FE_v096.blend, got {bpy.data.filepath}"

REPO = Path.cwd()
OUT_DIR = REPO / 'outputs'
WORK_DIR = REPO / 'work'
TARGET_BLEND = OUT_DIR / 'Tu154M_FE_v097.blend'
if not dry_run and not allow_overwrite:
    assert not TARGET_BLEND.exists(), f"{TARGET_BLEND} already exists (pass --overwrite to rebuild v097)"

s = bpy.context.scene
d = {o.get('node_id'): o for o in s.objects if o.get('node_id') is not None}

# Create dedicated APU collection
col_apu = bpy.data.collections.get('08 • APU')
if col_apu is None:
    col_apu = bpy.data.collections.new('08 • APU')
    s.collection.children.link(col_apu)

def link_apu(obj, parent=None, world_mat=None):
    col_apu.objects.link(obj)
    if parent is not None:
        obj.parent = parent
        if world_mat is not None:
            obj.matrix_basis = parent.matrix_world.inverted() @ world_mat
    elif world_mat is not None:
        obj.matrix_world = world_mat
    return obj

# --- 1. Load UV/Texture Metadata from @texture-artist (if present) ---
uv_panel_path = WORK_DIR / 'apu97_panel_uv.json'
uv_panel_spec = json.loads(uv_panel_path.read_text(encoding='utf-8')) if uv_panel_path.exists() else None
uv_scales_path = WORK_DIR / 'apu97_scales_uv.json'
uv_scales_spec = json.loads(uv_scales_path.read_text(encoding='utf-8')) if uv_scales_path.exists() else None

def panel_uv_from_mm(u_mm, v_mm):
    """Map faceplate (u_mm, v_mm) to Blender UV (0..1, V=0 bottom, V=1 top)."""
    if uv_panel_spec and 'faceplate_projection' in uv_panel_spec:
        fp = uv_panel_spec['faceplate_projection']
        return (fp['u_offset'] + u_mm * fp['u_scale'], fp['v_offset'] + v_mm * fp['v_scale'])
    m = 0.02
    U = m + (u_mm / PANEL_W_MM) * (1.0 - 2.0 * m)
    V = 1.0 - (m + (v_mm / PANEL_H_MM) * (1.0 - 2.0 * m))
    return (U, V)

# --- 2. Non-Destructive Geometry Nodes Hiding on Shared RC-39 Meshes ---
def add_gn_hide_by_source_tris(obj, attr_name, mod_name, src_tri_set):
    mesh = obj.data
    src_attr = mesh.attributes['source_triangle']
    flag = mesh.attributes.get(attr_name) or mesh.attributes.new(attr_name, 'BOOLEAN', 'FACE')
    matched = 0
    for p in mesh.polygons:
        if src_attr.data[p.index].value in src_tri_set:
            flag.data[p.index].value = True
            matched += 1
    assert matched == len(src_tri_set), f"{obj.name}: expected {len(src_tri_set)} source_tris, matched {matched}"
    ng_name = f"APU97 • Delete {attr_name}"
    ng = bpy.data.node_groups.get(ng_name)
    if ng is None:
        ng = bpy.data.node_groups.new(ng_name, 'GeometryNodeTree')
        for io in ('INPUT', 'OUTPUT'):
            ng.interface.new_socket(name='Geometry', in_out=io, socket_type='NodeSocketGeometry')
        inp = ng.nodes.new('NodeGroupInput'); inp.location = (-360, 120)
        attr = ng.nodes.new('GeometryNodeInputNamedAttribute'); attr.data_type = 'BOOLEAN'
        attr.inputs['Name'].default_value = attr_name; attr.location = (-360, -80)
        dele = ng.nodes.new('GeometryNodeDeleteGeometry'); dele.domain = 'FACE'; dele.location = (-40, 40)
        out = ng.nodes.new('NodeGroupOutput'); out.location = (220, 40)
        ng.links.new(inp.outputs[0], dele.inputs[0])
        ng.links.new(attr.outputs[0], dele.inputs[1])
        ng.links.new(dele.outputs[0], out.inputs[0])
    mod = obj.modifiers.new(mod_name, 'NODES')
    mod.node_group = ng
    print(f"GN HIDE: {obj.name} ({mod_name}) -> {matched} source triangles hidden")
    return matched

# 2a. 2392: APU main sheet (688..759) + START well (760..795) + STOP well (796..831).
# Keep top seam (832..833, 995..996) & right lip (1241..1244) visible to close border gaps cleanly.
add_gn_hide_by_source_tris(d[2392], 'apu97_cut', 'APU97 • Hide old APU panel', set(range(688, 832)))

# 2b. 2122: all 3 APU gauges (RPM bezel+dial, Oil Temp all, EGT bezel+dial) = 570 triangles
apu_2122_tris = (
    {0}
    | set(range(1465, 1534))
    | set(range(1702, 1800))
    | set(range(1896, 2298))
)
add_gn_hide_by_source_tris(d[2122], 'apu97_hide', 'APU97 • Hide old APU gauges', apu_2122_tris)

# 2c. 2345: old EGT center cap (100..123) = 24 triangles
add_gn_hide_by_source_tris(d[2345], 'apu97_hide', 'APU97 • Hide old EGT cap', set(range(100, 124)))

# 2d. 2155: 5 old dual ТС-5М annunciator housings = 510 triangles
apu_2155_tris = set(range(4862, 4958)) | set(range(5066, 5480))
add_gn_hide_by_source_tris(d[2155], 'apu97_hide', 'APU97 • Hide old TS5M housings', apu_2155_tris)

# 2e. 2124 (APU-exclusive 3 old collars) + 9 original animated meshes: hide in render & viewport only
for nid in [2124, 1748, 1750, 1752, 1754, 1756, 1598, 1758, 1760, 1762]:
    d[nid].hide_render = True
    d[nid].hide_viewport = True

# --- 3. Materials ---
def load_packed_image(path: Path, colorspace: str):
    im = bpy.data.images.load(str(path), check_existing=True)
    im.colorspace_settings.name = colorspace
    im.pack()
    return im

def make_panel_material():
    mat = bpy.data.materials.new('APU97 • Panel enamel')
    mat.use_nodes = True
    mat.diffuse_color = (0.063, 0.254, 0.231, 1.0)
    nt = mat.node_tree; link = nt.links.new
    bs = nt.nodes['Principled BSDF']; bs.location = (500, 320)
    nt.nodes['Material Output'].location = (850, 320)
    bs.inputs['Specular IOR Level'].default_value = 0.18  # Exact match to FE84/v088/v095

    albd_p = OUT_DIR / 'APU_panel_v097_ALBD.png'
    comp_p = OUT_DIR / 'APU_panel_v097_COMP.png'
    norm_p = OUT_DIR / 'APU_panel_v097_NORM_DX.png'

    if albd_p.exists() and comp_p.exists() and norm_p.exists():
        uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'APU_Panel'; uv.location = (-950, 85)
        def add_tex(p, cs, y, label):
            t = nt.nodes.new('ShaderNodeTexImage'); t.label = label; t.location = (-710, y)
            t.image = load_packed_image(p, cs); t.extension = 'EXTEND'
            link(uv.outputs[0], t.inputs[0])
            return t
        t_albd = add_tex(albd_p, 'sRGB', 560, 'ALBD')
        t_comp = add_tex(comp_p, 'Non-Color', 205, 'COMP')
        t_norm = add_tex(norm_p, 'Non-Color', -160, 'NORM_DX')

        split = nt.nodes.new('ShaderNodeSeparateXYZ'); split.location = (-350, 115)
        link(t_comp.outputs[0], split.inputs[0])
        mul = nt.nodes.new('ShaderNodeMixRGB'); mul.blend_type = 'MULTIPLY'; mul.location = (20, 460)
        mul.inputs[0].default_value = 1.0
        link(t_albd.outputs[0], mul.inputs[1]); link(split.outputs[0], mul.inputs[2])
        link(mul.outputs[0], bs.inputs['Base Color'])
        link(split.outputs[1], bs.inputs['Roughness'])
        link(split.outputs[2], bs.inputs['Metallic'])

        inv = nt.nodes.new('ShaderNodeVectorMath'); inv.operation = 'MULTIPLY_ADD'; inv.location = (-340, -210)
        inv.inputs[1].default_value = (1.0, -1.0, 1.0); inv.inputs[2].default_value = (0.0, 1.0, 0.0)
        link(t_norm.outputs[0], inv.inputs[0])
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.uv_map = 'APU_Panel'; nm.location = (15, -192)
        link(inv.outputs[0], nm.inputs['Color']); link(nm.outputs[0], bs.inputs['Normal'])
        nt.nodes.active = t_albd
        print("WIRED PBR PANEL TEXTURES: APU_panel_v097_{ALBD,COMP,NORM_DX}.png")
    else:
        # Fallback RAL 6033 satin enamel for --dry-run geometry tests
        bs.inputs['Base Color'].default_value = (0.063, 0.254, 0.231, 1.0)
        bs.inputs['Roughness'].default_value = 0.42
        bs.inputs['Metallic'].default_value = 0.03
        print("DRY-RUN FALLBACK PANEL MATERIAL (APU_panel_v097_*.png not yet present)")
    return mat

def make_scales_material():
    mat = bpy.data.materials.new('APU97 • Gauge scales')
    mat.use_nodes = True
    nt = mat.node_tree; link = nt.links.new
    bs = nt.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value = 0.68
    bs.inputs['Specular IOR Level'].default_value = 0.16
    bs.inputs['Metallic'].default_value = 0.0
    scales_p = OUT_DIR / 'APU_scales97.png'
    if scales_p.exists():
        uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'APU_Scales'; uv.location = (-520, 120)
        t = nt.nodes.new('ShaderNodeTexImage'); t.location = (-280, 120)
        t.image = load_packed_image(scales_p, 'sRGB'); t.extension = 'EXTEND'
        link(uv.outputs[0], t.inputs[0])
        link(t.outputs[0], bs.inputs['Base Color'])
        print("WIRED GAUGE SCALES TEXTURE: APU_scales97.png")
    else:
        bs.inputs['Base Color'].default_value = (0.015, 0.015, 0.016, 1.0)
        print("DRY-RUN FALLBACK SCALES MATERIAL (APU_scales97.png not yet present)")
    return mat

def make_simple_pbr(name, color, metallic, roughness, coat=0.0, coat_rough=0.1, spec=0.5, noise_bump=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*color, 1.0)
    nt = mat.node_tree; link = nt.links.new
    bs = nt.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*color, 1.0)
    bs.inputs['Metallic'].default_value = metallic
    bs.inputs['Roughness'].default_value = roughness
    bs.inputs['Specular IOR Level'].default_value = spec
    if coat > 0.0:
        bs.inputs['Coat Weight'].default_value = coat
        bs.inputs['Coat Roughness'].default_value = coat_rough
    if noise_bump > 0.0:
        tc = nt.nodes.new('ShaderNodeTexCoord'); tc.location = (-720, -180)
        ns = nt.nodes.new('ShaderNodeTexNoise'); ns.location = (-500, -180)
        ns.inputs['Scale'].default_value = 950.0; ns.inputs['Detail'].default_value = 6.0; ns.inputs['Roughness'].default_value = 0.65
        bp = nt.nodes.new('ShaderNodeBump'); bp.location = (-240, -180)
        bp.inputs['Strength'].default_value = noise_bump; bp.inputs['Distance'].default_value = 0.00015
        link(tc.outputs['Object'], ns.inputs['Vector'])
        link(ns.outputs['Fac'], bp.inputs['Height'])
        link(bp.outputs['Normal'], bs.inputs['Normal'])
    return mat

mat_panel = make_panel_material()
mat_scales = make_scales_material()
mat_bezel_black = make_simple_pbr('APU97 • Bezel black enamel', (0.018, 0.019, 0.021), 0.14, 0.34, coat=0.15, coat_rough=0.22, spec=0.42, noise_bump=0.18)
mat_mask_matte = make_simple_pbr('APU97 • Dial mask matte black', (0.013, 0.014, 0.015), 0.04, 0.56, spec=0.22, noise_bump=0.10)
mat_ts5m_black = make_simple_pbr('APU97 • TS5M housing black', (0.020, 0.021, 0.023), 0.12, 0.38, coat=0.10, coat_rough=0.28, spec=0.40, noise_bump=0.12)
mat_worn_alu = make_simple_pbr('APU97 • Worn aluminum rim', (0.58, 0.61, 0.62), 0.88, 0.24, spec=0.5)
mat_chrome = bpy.data.materials['FE76 • Burnished steel']
mat_satin_steel = bpy.data.materials['FE78 • Satin grey']
mat_backplate = bpy.data.materials['FE78 • Backplate']
mat_socket = bpy.data.materials['FE70 • Socket']
def make_clear_glass_material():
    """Crystal-clear Fresnel IOR 1.52 optical instrument glass (optics95 standard, zero milky haze)."""
    mat = bpy.data.materials.new('APU97 • Optical glass')
    mat.use_nodes = True
    nt = mat.node_tree; link = nt.links.new
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (600, 100)
    mix_sh = nt.nodes.new('ShaderNodeMixShader'); mix_sh.location = (360, 100)
    transp = nt.nodes.new('ShaderNodeBsdfTransparent'); transp.location = (80, 220)
    transp.inputs['Color'].default_value = (0.985, 0.992, 0.990, 1.0)
    glossy = nt.nodes.new('ShaderNodeBsdfGlossy'); glossy.location = (80, -40)
    glossy.inputs['Roughness'].default_value = 0.028
    fres = nt.nodes.new('ShaderNodeFresnel'); fres.location = (-280, 260)
    fres.inputs['IOR'].default_value = 1.52
    mix_col = nt.nodes.new('ShaderNodeMixRGB'); mix_col.location = (-120, -60)
    mix_col.inputs[1].default_value = (0.048, 0.060, 0.066, 1.0)
    mix_col.inputs[2].default_value = (0.48, 0.54, 0.56, 1.0)
    # Cap grazing reflection slightly so dials stay razor-legible under AgX
    fac_mul = nt.nodes.new('ShaderNodeMath'); fac_mul.operation = 'MULTIPLY'; fac_mul.location = (80, 360)
    fac_mul.inputs[1].default_value = 0.38
    link(fres.outputs['Fac'], fac_mul.inputs[0])
    link(fres.outputs['Fac'], mix_col.inputs['Fac'])
    link(mix_col.outputs['Color'], glossy.inputs['Color'])
    link(fac_mul.outputs['Value'], mix_sh.inputs['Fac'])
    link(transp.outputs['BSDF'], mix_sh.inputs[1])
    link(glossy.outputs['BSDF'], mix_sh.inputs[2])
    link(mix_sh.outputs['Shader'], out.inputs['Surface'])
    return mat

mat_glass = make_clear_glass_material()
mat_pointer = make_simple_pbr('APU97 • Pointer ivory', (0.86, 0.85, 0.79), 0.0, 0.34, spec=0.25)
mat_phenolic = bpy.data.materials.get('FE73 • Black phenolic') or make_simple_pbr('APU97 • Black phenolic', (0.017, 0.016, 0.016), 0.0, 0.26, coat=0.2, coat_rough=0.18)
mat_screw_steel = make_simple_pbr('APU97 • Fastener worn steel', (0.28, 0.31, 0.32), 0.82, 0.30, spec=0.5)
mat_screw_teal = make_simple_pbr('APU97 • Painted fastener teal', (0.055, 0.225, 0.205), 0.10, 0.42, spec=0.25)

# --- 4. Exact Feature Centers in Panel (u_mm, v_mm) ---
# Compute pushbutton axes precisely from original 2124 collar centers projected to panel plane
def node_axis_uv(obj_or_pts):
    pts = obj_or_pts
    uvs = [world_m_to_panel_mm(p) for p in pts]
    u_mid = 0.5 * (min(x[0] for x in uvs) + max(x[0] for x in uvs))
    v_mid = 0.5 * (min(x[1] for x in uvs) + max(x[1] for x in uvs))
    return (u_mid, v_mid)

# Extract exact 2124 collar islands to lock button holes to exact collar centers
v24_w = [d[2124].matrix_world @ v.co for v in d[2124].data.vertices]
btn1754_uv = node_axis_uv([p for p in v24_w if p.y < -0.540])
btn1756_uv = node_axis_uv([p for p in v24_w if p.y >= -0.540 and p.z < -0.465])
btn1598_uv = node_axis_uv([p for p in v24_w if p.z >= -0.465])

# Toggle centers from exact pivots (1749, 1751, 1753)
tog_uv = {nid: world_m_to_panel_mm(d[nid].parent.matrix_world.translation)[:2] for nid in (1748, 1750, 1752)}

# Gauge centers locked to work/apu97_dials_rc39.json (sub-0.1mm match to calibrated scales)
dials_rc39_path = WORK_DIR / 'apu97_dials_rc39.json'
if dials_rc39_path.exists():
    _drc = json.loads(dials_rc39_path.read_text(encoding='utf-8'))
    rpm_uv = tuple(_drc['rpm_1760']['dial_center_panel_mm'][:2])
    oil_uv = tuple(_drc['oil_temp_1758']['dial_center_panel_mm'][:2])
    egt_uv = tuple(_drc['egt_1762']['dial_center_panel_mm'][:2])
else:
    rpm_uv = world_m_to_panel_mm(d[1760].parent.matrix_world.translation)[:2]
    oil_uv = world_m_to_panel_mm(Vector((-0.053933, -0.460501, -0.464668)))[:2]
    egt_uv = world_m_to_panel_mm(d[1762].parent.matrix_world.translation)[:2]

# Annunciator row centers from exact 2172..2181 meshes
ann_rows = [
    (2180, 2181),  # Row 1 (top)
    (2178, 2179),  # Row 2
    (2176, 2177),  # Row 3
    (2174, 2175),  # Row 4
    (2172, 2173),  # Row 5 (bottom)
]
row_centers_uvd = []
for lid, rid in ann_rows:
    pts = [d[lid].matrix_world @ v.co for v in d[lid].data.vertices] + [d[rid].matrix_world @ v.co for v in d[rid].data.vertices]
    uvds = [world_m_to_panel_mm(p) for p in pts]
    row_centers_uvd.append((
        0.5 * (min(x[0] for x in uvds) + max(x[0] for x in uvds)),
        0.5 * (min(x[1] for x in uvds) + max(x[1] for x in uvds)),
        0.5 * (min(x[2] for x in uvds) + max(x[2] for x in uvds)),
    ))

print(f"CENTERS (u,v mm): tog={tog_uv}, btns=({btn1754_uv}, {btn1756_uv}, {btn1598_uv}), gauges=(RPM={rpm_uv}, OIL={oil_uv}, EGT={egt_uv})")

# --- 5. Build Clean Flat Tilted Faceplate with 10 Holes (tessellate_polygon) ---
def circle_loop_cw(cu, cv, r, n):
    # Clockwise in (u, v_down) space for holes (outer loop is CCW in (u, v_down))
    return [Vector((cu + r * math.cos(-math.tau * j / n), cv + r * math.sin(-math.tau * j / n), 0.0)) for j in range(n)]

# Outer boundary CCW in (u, v) plane: (0,0) -> (W,0) -> (W,H) -> (0,H)
# Note: in panel plane (+u right, +v down), normal (u x v) = -N_front, so reverse winding to get +N_front!
outer_loop = [
    Vector((0.0, 0.0, 0.0)),
    Vector((0.0, PANEL_H_MM, 0.0)),
    Vector((PANEL_W_MM, PANEL_H_MM, 0.0)),
    Vector((PANEL_W_MM, 0.0, 0.0)),
]

holes = [
    circle_loop_cw(*tog_uv[1748], 6.70, 40),
    circle_loop_cw(*tog_uv[1750], 6.70, 40),
    circle_loop_cw(*tog_uv[1752], 6.70, 40),
    circle_loop_cw(*btn1754_uv, WELL_RADIUS_MM + WELL_CHAMFER_MM, 48),
    circle_loop_cw(*btn1756_uv, WELL_RADIUS_MM + WELL_CHAMFER_MM, 48),
    circle_loop_cw(*btn1598_uv, 7.20, 40),
    circle_loop_cw(*rpm_uv, 35.20, 64),
    circle_loop_cw(*oil_uv, 26.80, 64),
    circle_loop_cw(*egt_uv, 26.80, 64),
    # Rectangular aperture behind 5x TS-5M stack (strictly inside 56.2x76.6 mm outer module envelope)
    [
        Vector((73.8, 20.0, 0.0)),
        Vector((126.2, 20.0, 0.0)),
        Vector((126.2, 93.6, 0.0)),
        Vector((73.8, 93.6, 0.0)),
    ],
]

# tessellate_polygon expects 2D/3D polylines; returns list of triangle index tuples indexing concatenated polylines
all_loops = [outer_loop] + holes
flat_pts = [p for loop in all_loops for p in loop]
tris = tessellate_polygon(all_loops)
assert len(tris) > 200, f"Unexpectedly few faceplate tris: {len(tris)}"

shell_inv = d[2392].matrix_world.inverted()
fp_verts = [shell_inv @ panel_to_world_m(p.x, p.y, 0.0) for p in flat_pts]
# Verify normal direction matches +N_FRONT; flip if needed
p0, p1, p2 = [panel_to_world_m(flat_pts[k].x, flat_pts[k].y, 0.0) for k in tris[0]]
if (p1 - p0).cross(p2 - p0).dot(N_FRONT) < 0:
    tris = [(a, c, b) for (a, b, c) in tris]

# Add subtle 1.5 mm dark return lip along left & bottom edge so faceplate has physical sheet thickness
m_fp = bpy.data.meshes.new('APU97 • Faceplate')
m_fp.from_pydata(fp_verts, [], tris)
m_fp.materials.append(mat_panel)
uv_fp = m_fp.uv_layers.new(name='APU_Panel')
for poly in m_fp.polygons:
    poly.use_smooth = False
    for li in poly.loop_indices:
        vi = m_fp.loops[li].vertex_index
        uv_fp.data[li].uv = panel_uv_from_mm(flat_pts[vi].x, flat_pts[vi].y)
m_fp.update()
assert not m_fp.validate()
obj_fp = bpy.data.objects.new('APU97 • Faceplate', m_fp)
link_apu(obj_fp, parent=d[2392])
obj_fp.matrix_basis = Matrix.Identity(4)
print(f"BUILT FACEPLATE: {len(m_fp.polygons)} tris, 10 clean cutouts")

# --- 6. Helper for Revolved Solids (local +X = outward along N_FRONT) ---
def make_revolve_mesh(name, profile, mats, n=48, cap_end=False, cap_start=False, uv_panel_center=None):
    """profile: list of (d_mm, radius_mm, mat_idx, smooth_seg_flag)."""
    verts = []; faces = []; face_mats = []; face_smooth = []
    for k, (d_mm, r_mm, mi, sm) in enumerate(profile):
        for j in range(n):
            a = math.tau * j / n
            verts.append((d_mm * 0.001, r_mm * math.cos(a) * 0.001, r_mm * math.sin(a) * 0.001))
            if k > 0:
                a0 = (k - 1) * n + j
                a1 = (k - 1) * n + (j + 1) % n
                faces.append((a0, a1, a1 + n, a0 + n))
                face_mats.append(mi)
                face_smooth.append(sm)
    if cap_start:
        faces.append(tuple(reversed(range(n))))
        face_mats.append(profile[0][2]); face_smooth.append(False)
    if cap_end:
        base = (len(profile) - 1) * n
        faces.append(tuple(range(base, base + n)))
        face_mats.append(profile[-1][2]); face_smooth.append(False)
    m = bpy.data.meshes.new(name)
    m.from_pydata(verts, [], faces)
    for mat in mats:
        m.materials.append(mat)
    for p, mi, sm in zip(m.polygons, face_mats, face_smooth):
        p.material_index = mi
        p.use_smooth = sm
    if uv_panel_center is not None:
        uv_lay = m.uv_layers.new(name='APU_Panel')
        strip = uv_panel_spec.get('button_well_wall_strip', {}).get('uv_bounds_blender') if uv_panel_spec else None
        for p in m.polygons:
            for li in p.loop_indices:
                vi = m.loops[li].vertex_index
                v = m.vertices[vi].co * 1000.0
                if strip is not None:
                    # Wrap azimuth around u_min..u_max, map depth d_mm (0.3 -> -WELL_DEPTH_MM) to v_top_rim -> v_bottom_floor
                    ang_frac = (vi % n) / float(n)
                    # Fix seam wrap on last quad of ring
                    if p.index % n == n - 1 and (vi % n) == 0:
                        ang_frac = 1.0
                    depth_frac = max(0.0, min(1.0, (0.28 - v.x) / (WELL_DEPTH_MM + 0.28)))
                    U = strip['u_min'] + ang_frac * (strip['u_max'] - strip['u_min'])
                    V = strip['v_top_rim'] + depth_frac * (strip['v_bottom_floor'] - strip['v_top_rim'])
                    uv_lay.data[li].uv = (U, V)
                else:
                    uv_lay.data[li].uv = panel_uv_from_mm(152.0 + v.y * 0.25, 105.0 - v.z * 0.25)
    m.update()
    assert not m.validate()
    return m

# --- 7. Deep Circular Protective Pushbutton Wells (1754 START & 1756 STOP) ---
def build_pushbutton_well(nid, uv_center):
    r_out = WELL_RADIUS_MM + WELL_CHAMFER_MM   # 12.25 mm
    r_in = WELL_RADIUS_MM                      # 11.50 mm
    D = WELL_DEPTH_MM                          # 14.0 mm
    # Use mat_panel (with button_well_wall_strip PBR: bare aluminum rim at top + RAL 6033 enamel wall & floor!)
    # If strip isn't present, fallback to mat_worn_alu on rim.
    use_strip = bool(uv_panel_spec and 'button_well_wall_strip' in uv_panel_spec)
    rim_mi = 0 if use_strip else 1
    prof = [
        (0.00, r_out, rim_mi, False),
        (0.28, r_out - 0.15, rim_mi, True),
        (0.22, r_in + 0.30, rim_mi, True),
        (-0.55, r_in, rim_mi, True),
        (-0.75, r_in, 0, True),
        (-D + 0.6, r_in - 0.15, 0, True),
        (-D, r_in - 0.65, 0, True),
        (-D, 5.10, 0, False),
        (-D - 1.5, 5.10, 0, False),
    ]
    m = make_revolve_mesh(f'APU97 • Well {nid}', prof, [mat_panel, mat_worn_alu], n=48, uv_panel_center=uv_center)
    bm = bmesh.new(); bm.from_mesh(m); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(m); bm.free()
    if m.polygons[0].normal.x < 0:
        m.flip_normals()
    o = bpy.data.objects.new(f'APU97 • Well {nid}', m)
    link_apu(o, parent=d[2392], world_mat=panel_frame_matrix(*uv_center, 0.0))
    return o

build_pushbutton_well(1754, btn1754_uv)
build_pushbutton_well(1756, btn1756_uv)

# --- 8. 3 Pushbuttons (Collars + Animated Black Phenolic KNR Plungers) ---
def build_pushbutton(nid, uv_center, recessed=True):
    # Static machined chrome collar & threaded nut
    if recessed:
        z_floor = -WELL_DEPTH_MM
        collar_prof = [
            (z_floor - 0.5, 7.2, 0, False),
            (z_floor + 2.2, 7.2, 1, True),   # hex/knurled nut base
            (z_floor + 2.6, 6.8, 1, True),
            (z_floor + 2.6, 6.2, 0, False),
            (z_floor + 5.2, 6.1, 0, True),   # stepped chrome collar barrel
            (z_floor + 5.6, 5.7, 0, True),
            (z_floor + 5.6, 5.05, 0, False),
            (z_floor - 0.5, 5.05, 0, False),
        ]
        d_cap = -3.0    # Recessed 3 mm inside the 14 mm deep well; presses to -6.96 mm (clear of collar at -8.4 mm)
        d_tail = z_floor + 0.5
    else:
        # 1598 Lamp Test: thin stepped bright chrome collar nearly flush on faceplate
        collar_prof = [
            (-1.2, 7.35, 0, False),
            (1.1, 7.35, 0, True),
            (1.55, 7.05, 0, True),
            (1.80, 6.40, 0, True),
            (1.80, 5.10, 0, False),
            (-1.2, 5.10, 0, False),
        ]
        d_cap = 6.4     # Protrudes +4.6 mm beyond +1.8 mm chrome ring; presses -4.08 mm to +2.32 mm
        d_tail = -2.0

    m_col = make_revolve_mesh(f'APU97 • Collar {nid}', collar_prof, [mat_chrome, mat_satin_steel], n=36)
    bm = bmesh.new(); bm.from_mesh(m_col); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(m_col); bm.free()
    o_col = bpy.data.objects.new(f'APU97 • Collar {nid}', m_col)
    link_apu(o_col, parent=d[2392], world_mat=panel_frame_matrix(*uv_center, 0.0))

    # Animated KNR black phenolic plunger (parented to exact animated parent 1755/1757/1599!)
    plunger_prof = [
        (d_tail, 4.75, 0, True),
        (d_cap - 1.10, 4.75, 0, True),
        (d_cap - 0.50, 4.65, 0, True),
        (d_cap - 0.18, 4.20, 0, True),
        (d_cap - 0.04, 3.10, 0, True),
        (d_cap, 1.40, 0, True),
    ]
    m_pl = make_revolve_mesh(f'APU97 • Plunger {nid}', plunger_prof, [mat_phenolic], n=36, cap_end=True, cap_start=True)
    bm = bmesh.new(); bm.from_mesh(m_pl); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(m_pl); bm.free()
    o_pl = bpy.data.objects.new(f'APU97 • Plunger {nid}', m_pl)
    o_pl['visual_for'] = nid
    link_apu(o_pl, parent=d[nid].parent, world_mat=panel_frame_matrix(*uv_center, 0.0))
    return o_col, o_pl

build_pushbutton(1754, btn1754_uv, recessed=True)
build_pushbutton(1756, btn1756_uv, recessed=True)
build_pushbutton(1598, btn1598_uv, recessed=False)

# --- 9. 3 APU Gauges (1760 RPM Ø80, 1758 Oil Temp Ø60, 1762 EGT Ø60) ---
def build_bezel(name, r_out, r_in, d_back, d_front, n=96):
    # Profile inspired by V115 • Bezel 96: crisp outer step, rounded/chamfered front rim, deep inner barrel
    prof = [
        (d_back, r_in, 0, True),
        (d_back, r_out, 0, False),
        (0.0, r_out, 0, True),
        (d_front - 0.80, r_out, 0, True),
        (d_front - 0.35, r_out - 0.18, 0, True),
        (d_front - 0.08, r_out - 0.55, 0, True),
        (d_front, r_out - 1.15, 0, True),
        (d_front, r_in + 1.05, 0, False),
        (d_front - 0.15, r_in + 0.55, 0, True),
        (d_front - 0.65, r_in + 0.12, 0, True),
        (d_front - 1.40, r_in, 0, True),
        (d_back, r_in, 0, True),
    ]
    m = make_revolve_mesh(name, prof, [mat_bezel_black], n=n)
    bm = bmesh.new(); bm.from_mesh(m); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(m); bm.free()
    return m

def build_glass_disc(name, radius_mm, n=96):
    """Dual-ring beveled optical glass matching optics95.py standard."""
    verts = []
    r1 = radius_mm * 0.001
    r2 = radius_mm * 0.982 * 0.001
    for j in range(n):
        a = math.tau * j / n
        verts.append((0.0, r1 * math.cos(a), r1 * math.sin(a)))
    verts.append((0.00022, 0.0, 0.0))  # center slightly domed/beveled at index n
    for j in range(n):
        a = math.tau * j / n
        verts.append((0.00022, r2 * math.cos(a), r2 * math.sin(a)))
    faces = []
    for j in range(n):
        k = (j + 1) % n
        faces.append((j, k, n + 1 + k, n + 1 + j))
        faces.append((n, n + 1 + j, n + 1 + k))
    m = bpy.data.meshes.new(name)
    m.from_pydata(verts, [], faces)
    m.materials.append(mat_glass)
    for p in m.polygons:
        p.use_smooth = True
    # Copy FE89_Wear UV layer name (uniform smooth clear region) so existing FE • Clear optical glass shader reads cleanly!
    uv_w = m.uv_layers.new(name='FE89_Wear')
    for li in range(len(m.loops)):
        uv_w.data[li].uv = (0.5, 0.5)
    m.update()
    assert not m.validate()
    return m

def build_dial_disc(name, radius_mm, mapped_radius_mm, uv_center_xy, uv_radius_xy, n=64):
    """Flat circular dial mapped cleanly to APU_Scales UV using exact mapped_dial_radius_mm."""
    verts = [(0.0, 0.0, 0.0)]
    for j in range(n):
        a = math.tau * j / n
        # Local +Y = panel +U (right), local +Z = panel +V_up (up)
        verts.append((0.0, radius_mm * 0.001 * math.cos(a), radius_mm * 0.001 * math.sin(a)))
    faces = [(0, j + 1, (j + 1) % n + 1) for j in range(n)]
    m = bpy.data.meshes.new(name)
    m.from_pydata(verts, [], faces)
    m.materials.append(mat_scales)
    uv = m.uv_layers.new(name='APU_Scales')
    uc, vc = uv_center_xy
    ur, vr = uv_radius_xy
    for p in m.polygons:
        p.use_smooth = False
        for li in p.loop_indices:
            vi = m.loops[li].vertex_index
            if vi == 0:
                uv.data[li].uv = (uc, vc)
            else:
                v = m.vertices[vi].co
                nx = (v.y * 1000.0) / mapped_radius_mm   # +1 right, -1 left
                ny = (v.z * 1000.0) / mapped_radius_mm   # +1 up, -1 down
                uv.data[li].uv = (uc + nx * ur, vc + ny * vr)
    m.update()
    assert not m.validate()
    return m

def get_dial_uv(key, default_center, default_rad, default_mapped_r):
    if uv_scales_spec and 'dials' in uv_scales_spec and key in uv_scales_spec['dials']:
        spec = uv_scales_spec['dials'][key]
        return (tuple(spec['uv_center_blender']), tuple(spec['uv_radius_blender']), float(spec['mapped_dial_radius_mm']))
    return (default_center, default_rad, default_mapped_r)

rpm_uv_c, rpm_uv_r, rpm_map_r = get_dial_uv('rpm_1760', (0.25, 0.75), (470/2048, 470/2048), 34.936)
oil_uv_c, oil_uv_r, oil_map_r = get_dial_uv('oil_temp_1758', (0.75, 0.75), (470/2048, 470/2048), 26.672)
egt_uv_c, egt_uv_r, egt_map_r = get_dial_uv('egt_1762', (0.25, 0.25), (470/2048, 470/2048), 26.672)

# 9a. 1760 RPM (ИТЭ-1, Ø80 mm, rear-mounted, 0 corner screws)
link_apu(bpy.data.objects.new('APU97 • Bezel 1760', build_bezel('APU97 • Bezel 1760', 40.0, 34.8, -8.6, 2.8, 96)),
         parent=d[2392], world_mat=panel_frame_matrix(*rpm_uv, 0.0))
link_apu(bpy.data.objects.new('APU97 • Dial 1760', build_dial_disc('APU97 • Dial 1760', 35.1, rpm_map_r, rpm_uv_c, rpm_uv_r, 64)),
         parent=d[2392], world_mat=panel_frame_matrix(*rpm_uv, -8.0))
link_apu(bpy.data.objects.new('APU97 • Glass 1760', build_glass_disc('APU97 • Glass 1760', 35.0, 96)),
         parent=d[2392], world_mat=panel_frame_matrix(*rpm_uv, 0.5))

# 9b. 1758 Oil Temp (ТУЭ-48, Ø60 mm, 3D semicircular lower mask + 6 o'clock corrector dimple)
link_apu(bpy.data.objects.new('APU97 • Bezel 1758', build_bezel('APU97 • Bezel 1758', 30.0, 26.5, -6.8, 2.6, 96)),
         parent=d[2392], world_mat=panel_frame_matrix(*oil_uv, 0.0))
link_apu(bpy.data.objects.new('APU97 • Dial 1758', build_dial_disc('APU97 • Dial 1758', 26.8, oil_map_r, oil_uv_c, oil_uv_r, 64)),
         parent=d[2392], world_mat=panel_frame_matrix(*oil_uv, -6.2))
link_apu(bpy.data.objects.new('APU97 • Glass 1758', build_glass_disc('APU97 • Glass 1758', 26.7, 96)),
         parent=d[2392], world_mat=panel_frame_matrix(*oil_uv, 0.5))

def build_oil_temp_mask():
    """Authentic 3D matte-black semicircular lower mask covering lower ~42% of ТУЭ-48 dial + 6 o'clock adjuster."""
    bm = bmesh.new()
    # Mask is a circle of radius 22.8 mm centered 13.5 mm BELOW dial center, clipped to dial radius 26.6 mm
    # Front face at d = -3.7 mm (safely +1.2 mm in front of needle at -4.925 mm), back at d = -4.2 mm (clears needle behind!)
    R_dial = 26.6
    R_arc = 22.5
    z_arc_ctr = -15.5  # arc crest reaches z = +7.0 - 15.5? Wait: -15.5 + 22.5 = +7.0? Lower ~42% of Ø53.2 => crest at z ≈ -4.2 mm!
    # Let's place crest at z = -4.0 mm: circle center at (0, -25.0), R_arc = 21.0 => crest at z = -4.0 mm, meets dial at y ≈ ±22.5 mm, z ≈ -14 mm!
    z_c = -25.0; r_a = 21.0
    # Compute exact intersection of y^2 + (z - z_c)^2 = r_a^2 and y^2 + z^2 = R_dial^2
    z_int = (R_dial**2 - r_a**2 + z_c**2) / (2.0 * z_c)
    y_int = math.sqrt(max(0.0, R_dial**2 - z_int**2))
    # Build 2D boundary loop in (y, z) mm: upper arc from (-y_int, z_int) to (+y_int, z_int), then lower dial arc back to (-y_int, z_int)
    a_arc0 = math.atan2(z_int - z_c, -y_int)
    a_arc1 = math.atan2(z_int - z_c, +y_int)
    pts_2d = []
    n_top = 40
    for j in range(n_top + 1):
        a = a_arc0 + (a_arc1 - a_arc0) * (j / n_top)
        pts_2d.append((r_a * math.cos(a), z_c + r_a * math.sin(a)))
    a_bot0 = math.atan2(z_int, +y_int)
    a_bot1 = math.atan2(z_int, -y_int)
    if a_bot1 > a_bot0:
        a_bot1 -= math.tau
    n_bot = 32
    for j in range(1, n_bot):
        a = a_bot0 + (a_bot1 - a_bot0) * (j / n_bot)
        pts_2d.append((R_dial * math.cos(a), R_dial * math.sin(a)))

    # Extrude cleanly: back face d=-4.25 mm, front chamfer d=-3.75 mm, front flat d=-3.55 mm
    d_back = -4.25; d_front = -3.60
    v_back = [bm.verts.new((d_back * 0.001, y * 0.001, z * 0.001)) for (y, z) in pts_2d]
    v_front = [bm.verts.new((d_front * 0.001, y * 0.001, z * 0.001)) for (y, z) in pts_2d]
    bm.faces.new(v_front)
    bm.faces.new(list(reversed(v_back)))
    N = len(pts_2d)
    for j in range(N):
        k = (j + 1) % N
        bm.faces.new((v_back[j], v_back[k], v_front[k], v_front[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # Bevel front outer arc edges for crisp light-catching rim edge
    front_edges = [e for e in bm.edges if all(abs(v.co.x - d_front * 0.001) < 1e-5 for v in e.verts)]
    bmesh.ops.bevel(bm, geom=front_edges, offset=0.00028, segments=2, affect='EDGES', clamp_overlap=True)
    m = bpy.data.meshes.new('APU97 • OilTemp Mask 1758')
    bm.to_mesh(m); bm.free()
    m.materials.append(mat_mask_matte)
    for p in m.polygons:
        p.use_smooth = (p.area < 0.0001)
    m.update()
    assert not m.validate()
    return m

link_apu(bpy.data.objects.new('APU97 • OilTemp Mask 1758', build_oil_temp_mask()),
         parent=d[2392], world_mat=panel_frame_matrix(*oil_uv, 0.0))

# Zero-corrector dimple / small recessed screw at 6 o'clock on Oil Temp mask (z = -21.5 mm)
corr_prof = [(-3.65, 2.3, 0, False), (-3.45, 2.2, 0, True), (-3.45, 1.8, 0, False), (-3.95, 1.6, 1, True), (-3.95, 0.2, 1, False)]
m_corr = make_revolve_mesh('APU97 • OilTemp Corrector 1758', corr_prof, [mat_bezel_black, mat_screw_steel], n=24, cap_end=True)
link_apu(bpy.data.objects.new('APU97 • OilTemp Corrector 1758', m_corr),
         parent=d[2392], world_mat=panel_frame_matrix(oil_uv[0], oil_uv[1] + 21.5, 0.0))

# 9c. 1762 EGT (ТВГ-1, Ø60 mm, large 3D black central hub cap ~40% dial Ø)
link_apu(bpy.data.objects.new('APU97 • Bezel 1762', build_bezel('APU97 • Bezel 1762', 30.0, 26.5, -5.2, 2.6, 96)),
         parent=d[2392], world_mat=panel_frame_matrix(*egt_uv, 0.0))
link_apu(bpy.data.objects.new('APU97 • Dial 1762', build_dial_disc('APU97 • Dial 1762', 26.8, egt_map_r, egt_uv_c, egt_uv_r, 64)),
         parent=d[2392], world_mat=panel_frame_matrix(*egt_uv, -4.75))
link_apu(bpy.data.objects.new('APU97 • Glass 1762', build_glass_disc('APU97 • Glass 1762', 26.7, 96)),
         parent=d[2392], world_mat=panel_frame_matrix(*egt_uv, 0.5))

egt_cap_prof = [
    (-2.35, EGT_CAP_RADIUS_MM, 0, False),
    (-1.05, EGT_CAP_RADIUS_MM, 0, True),
    (-0.68, EGT_CAP_RADIUS_MM - 0.35, 0, True),
    (-0.55, EGT_CAP_RADIUS_MM - 0.90, 0, True),
    (-0.52, 0.5, 0, False),
]
m_egt_cap = make_revolve_mesh('APU97 • EGT Cap 1762', egt_cap_prof, [mat_mask_matte], n=64, cap_end=True, cap_start=True)
bm = bmesh.new(); bm.from_mesh(m_egt_cap); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(m_egt_cap); bm.free()
link_apu(bpy.data.objects.new('APU97 • EGT Cap 1762', m_egt_cap),
         parent=d[2392], world_mat=panel_frame_matrix(*egt_uv, 0.0))

# --- 10. Rebuilt Crisp Needles on Original Animated Parents (1760, 1758, 1762) ---
def build_needle(nid, style):
    """Build crisp 3D needle aligned strictly to original RC-39 needle tip vector in parent local space."""
    orig = d[nid]
    par = orig.parent
    # Compute exact tip vector in world space from farthest vertex of original needle
    mw = orig.matrix_world
    piv_w = par.matrix_world.translation
    pts_w = [mw @ v.co for v in orig.data.vertices]
    # Project vertex offsets onto dial plane (perpendicular to N_FRONT)
    far_v = max(pts_w, key=lambda p: (p - piv_w - N_FRONT * (p - piv_w).dot(N_FRONT)).length)
    dir_w = (far_v - piv_w)
    dir_w = (dir_w - N_FRONT * dir_w.dot(N_FRONT)).normalized()
    perp_w = N_FRONT.cross(dir_w).normalized()
    # Needle frame in world space: +X = dir_w (along blade), +Y = perp_w (width), +Z = N_FRONT (thickness)
    M_w = Matrix((
        (dir_w.x, perp_w.x, N_FRONT.x, piv_w.x),
        (dir_w.y, perp_w.y, N_FRONT.y, piv_w.y),
        (dir_w.z, perp_w.z, N_FRONT.z, piv_w.z),
        (0.0,     0.0,      0.0,       1.0),
    ))
    bm = bmesh.new()
    if style == 'rpm':
        # Straight white blade (~2.7 mm wide), short tapered tip to 31.5 mm, rounded white hub end, NO counterweight!
        L = 31.5; hw = 1.35; L_tap = 26.5; t = 0.45
        # Outline in (x_mm, y_mm)
        outline = [
            (-3.2, -1.2), (-2.2, -1.6), (0.0, -1.75), (3.5, -hw),
            (L_tap, -hw * 0.85), (L, -0.18), (L, 0.18),
            (L_tap, hw * 0.85), (3.5, hw), (0.0, 1.75), (-2.2, 1.6), (-3.2, 1.2)
        ]
    elif style == 'oil':
        # Tapered white pointer emerging from behind lower semicircular mask (reaches ~25.0 mm)
        L = 25.0; t = 0.42
        outline = [
            (2.0, -1.25), (16.0, -0.95), (L, -0.20), (L, 0.20), (16.0, 0.95), (2.0, 1.25)
        ]
    else:  # egt
        # Short tapered white pointer emerging from behind Ø21.4 mm central black cap (reaches ~24.2 mm)
        L = 24.2; t = 0.42
        outline = [
            (0.0, -1.40), (16.5, -1.00), (L, -0.22), (L, 0.22), (16.5, 1.00), (0.0, 1.40)
        ]
    v_bot = [bm.verts.new((x * 0.001, y * 0.001, -0.15 * 0.001)) for (x, y) in outline]
    v_top = [bm.verts.new((x * 0.001, y * 0.001, t * 0.001)) for (x, y) in outline]
    bm.faces.new(v_top)
    bm.faces.new(list(reversed(v_bot)))
    N = len(outline)
    for j in range(N):
        k = (j + 1) % N
        bm.faces.new((v_bot[j], v_bot[k], v_top[k], v_top[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(f'APU97 • Needle {nid}')
    bm.to_mesh(m); bm.free()
    m.materials.append(mat_pointer)
    if style == 'rpm':
        # Add black center shaft pin right over pivot
        m.materials.append(mat_bezel_black)
        bm2 = bmesh.new(); bm2.from_mesh(m)
        ret = bmesh.ops.create_cone(bm2, cap_ends=True, cap_tris=False, segments=24, radius1=0.0015, radius2=0.0013, depth=0.0012, matrix=Matrix.Translation((0, 0, 0.0005)))
        for f in set(f for v in ret['verts'] for f in v.link_faces):
            f.material_index = 1
        bm2.to_mesh(m); bm2.free()
    m.update()
    assert not m.validate()
    o = bpy.data.objects.new(f'APU97 • Needle {nid}', m)
    o['visual_for'] = nid
    link_apu(o, parent=par, world_mat=M_w)
    return o

build_needle(1760, 'rpm')
build_needle(1758, 'oil')
build_needle(1762, 'egt')

# --- 11. 3 APU Toggles (1748, 1750, 1752) — Reuse v078/v095 ППГ-15К Geometry & Materials ---
def build_toggle_socket_mesh():
    # Exact FE76/FE78 recessed bore Ø13.4 mm + bronze/cadmium backplate + dark socket floor
    rows = [
        (0.02, 6.70, 2, False),
        (-0.23, 6.52, 2, True),
        (-1.23, 6.52, 2, True),
        (-1.23, 4.82, 0, False),
        (-1.16, 4.65, 0, True),
        (-1.02, 4.49, 0, True),
        (-1.06, 4.32, 0, True),
        (-2.60, 4.32, 2, True),
    ]
    m = make_revolve_mesh('APU97 • Toggle socket', rows, [mat_backplate, mat_chrome, mat_socket], n=40)
    bm = bmesh.new(); bm.from_mesh(m); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(m); bm.free()
    return m

def build_toggle_ball_mesh():
    rows = [(4.22 * math.sin(a), 4.22 * math.cos(a), 0, True) for a in np.linspace(-0.63, 1.51, 11)]
    m = make_revolve_mesh('APU97 • Toggle ball', rows, [mat_chrome], n=24, cap_end=True)
    bm = bmesh.new(); bm.from_mesh(m); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(m); bm.free()
    return m

def build_toggle_lever_mesh():
    # Exact v078/v095 satin-grey shaft with burnished-steel domed tip, total length 21.68 mm
    end = [(20.99, 2.50), (21.31, 2.43), (21.53, 2.21), (21.65, 1.69), (21.68, 0.86)]
    rows = [(-3.52, 1.72, 0, True), (2.42, 2.50, 0, True), (3.10, 2.50, 0, True)] + [(x, r, int(j >= 1), True) for j, (x, r) in enumerate(end)]
    m = make_revolve_mesh('APU97 • Toggle lever', rows, [mat_satin_steel, mat_chrome], n=24, cap_end=True)
    bm = bmesh.new(); bm.from_mesh(m); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(m); bm.free()
    return m

m_tog_sock = build_toggle_socket_mesh()
m_tog_ball = build_toggle_ball_mesh()
m_tog_lev = build_toggle_lever_mesh()

for nid in (1748, 1750, 1752):
    orig = d[nid]; par = orig.parent
    uv = tog_uv[nid]
    # Static recessed mount & burnished pivot ball aligned to tilted panel normal N_FRONT
    o_mnt = bpy.data.objects.new(f'APU97 • {nid} mount', m_tog_sock)
    link_apu(o_mnt, parent=d[2392], world_mat=panel_frame_matrix(*uv, 0.0))
    o_ball = bpy.data.objects.new(f'APU97 • {nid} sphere', m_tog_ball)
    link_apu(o_ball, parent=d[2392], world_mat=panel_frame_matrix(*uv, -1.0))

    # Align animated lever to exact tip centerline of original RC-39 toggle vertices in parent local space!
    tip_pts = [v.co for v in orig.data.vertices if v.co.x > 0.018]
    tip_avg = sum(tip_pts, Vector((0, 0, 0))) / len(tip_pts)
    ang_local = math.atan2(tip_avg.y, tip_avg.x)
    o_lev = bpy.data.objects.new(f'APU97 • {nid} lever', m_tog_lev)
    o_lev['visual_for'] = nid
    col_apu.objects.link(o_lev)
    o_lev.parent = par
    o_lev.rotation_mode = 'QUATERNION'
    o_lev.rotation_quaternion = Quaternion((0.0, 0.0, 1.0), ang_local)
    o_lev.location = Vector((0.0, 0.0, float(tip_avg.z)))
    print(f"TOGGLE {nid}: local tip={tuple(round(x*1000,2) for x in tip_avg)} mm, align_ang={math.degrees(ang_local):.2f} deg")

# --- 12. 5 Stacked Dual ТС-5М Annunciator Housings + Central Thumbscrews + Side Screws ---
def build_slotted_screw_mesh(name, radius_mm, height_mm, mat_body, mat_slot=None, n=28, slot_w_ratio=0.22):
    """Real 3D domed pan-head slotted screw aligned with +X outward."""
    if mat_slot is None:
        mat_slot = mat_socket
    bm = bmesh.new()
    # Create stepped dome head via rings, then carve clean central slot along local Y
    r = radius_mm * 0.001; h = height_mm * 0.001
    # Build smooth pan head as 2 halves split by slot of half-width sw
    sw = r * slot_w_ratio
    sd = h * 0.52  # slot floor height
    rings = [
        (0.0, 1.00), (0.28, 1.00), (0.58, 0.94), (0.82, 0.80), (0.95, 0.56), (1.00, 0.25)
    ]
    # Simpler super-clean approach: revolved pan head + physical slot indentation via 2 side domes + slot floor quad!
    # Actually construct two D-shaped domed halves (y >= +sw and y <= -sw) + recessed slot channel!
    def build_half(sign):
        # 12 angular steps along outer arc from asin(sw/r) to pi - asin(sw/r)
        na = 14
        ring_verts = []
        for (fh, fr) in rings:
            rr = r * fr
            x = h * fh
            if rr <= sw * 1.05:
                continue
            a0 = math.asin(min(0.99, sw / rr))
            row = []
            for j in range(na + 1):
                a = a0 + (math.pi - 2 * a0) * (j / na)
                y = rr * math.cos(a)
                z = sign * rr * math.sin(a)
                row.append(bm.verts.new((x, y, z)))
            ring_verts.append(row)
        # Side quads between rings
        for ri in range(len(ring_verts) - 1):
            r0, r1 = ring_verts[ri], ring_verts[ri + 1]
            for j in range(na):
                f = bm.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]) if sign > 0 else (r0[j + 1], r0[j], r1[j], r1[j + 1]))
                f.smooth = True; f.material_index = 0
        # Top cap of half
        top = ring_verts[-1]
        if len(top) >= 3:
            f = bm.faces.new(top if sign > 0 else list(reversed(top)))
            f.smooth = False; f.material_index = 0
        # Inner slot wall (flat along z = sign*sw down to slot floor x = sd)
        wall_top = [row[0] for row in ring_verts] + list(reversed([row[-1] for row in ring_verts]))
        # Better: explicit vertical slot flank at z = sign*sw from x=sd up to dome top
        flank_top = []
        flank_bot = []
        for j in range(na + 1):
            t = -1.0 + 2.0 * (j / na)
            y = t * math.sqrt(max(1e-12, r * r - sw * sw))
            rad_pt = math.hypot(y, sw) / r
            # Dome height profile at rad_pt
            x_top = h * (1.0 - 0.55 * (rad_pt ** 2.2))
            flank_top.append(bm.verts.new((x_top, y, sign * sw)))
            flank_bot.append(bm.verts.new((sd, y, sign * sw)))
        for j in range(na):
            f = bm.faces.new((flank_bot[j], flank_bot[j + 1], flank_top[j + 1], flank_top[j]) if sign < 0 else (flank_bot[j + 1], flank_bot[j], flank_top[j], flank_top[j + 1]))
            f.material_index = 1
        return flank_bot

    fb_pos = build_half(+1)
    fb_neg = build_half(-1)
    # Slot floor connecting fb_neg and fb_pos
    for j in range(len(fb_pos) - 1):
        f = bm.faces.new((fb_neg[j], fb_neg[j + 1], fb_pos[j + 1], fb_pos[j]))
        f.material_index = 1
    # Close thin cylindrical base skirt from x=0 to x=sd so no gap at slot ends
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=28, radius1=r, radius2=r * 0.99, depth=sd, matrix=Matrix.Translation((sd * 0.5, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m); bm.free()
    m.materials.append(mat_body)
    m.materials.append(mat_slot)
    m.update()
    assert not m.validate()
    return m

def build_ts5m_module_mesh(name):
    """Single dual-window ТС-5М / Т-4У2 black chamfered frame (56.2 x 14.95 mm, d=-0.8..+5.2 mm)
    with 2 chamfered recessed lens windows matching 2172..2181 exact positions!"""
    # Local coords: +X = N_FRONT, +Y = U_RIGHT, +Z = V_UP
    W = 56.2; H = 14.95; hw = W / 2.0; hh = H / 2.0
    # Left window center y = -13.75, right window center y = +13.75; aperture 21.1 x 9.7 mm
    # Lens planes sit at d = +3.5 mm; bezel front at d = +5.2 mm; chamfered inner bevel meets lens at d = +3.45 mm
    d_back = -0.8; d_front = 5.2; d_lens = 3.45
    # Build clean front face with 2 rectangular cutouts via tessellate_polygon
    def rect_loop(y0, y1, z0, z1, ccw=True):
        pts = [Vector((y0, z0, 0.0)), Vector((y1, z0, 0.0)), Vector((y1, z1, 0.0)), Vector((y0, z1, 0.0))]
        return pts if ccw else list(reversed(pts))

    def rounded_rect_loop(y0, y1, z0, z1, r, n_arc=4, ccw=True):
        corners = [(y1 - r, z1 - r, 0.0), (y0 + r, z1 - r, math.pi/2), (y0 + r, z0 + r, math.pi), (y1 - r, z0 + r, 1.5*math.pi)]
        pts = []
        for (cy, cz, a0) in corners:
            for j in range(n_arc + 1):
                a = a0 + (math.pi / 2) * (j / n_arc)
                pts.append(Vector((cy + r * math.cos(a), cz + r * math.sin(a), 0.0)))
        return pts if ccw else list(reversed(pts))

    outer_f = rounded_rect_loop(-hw + 0.45, hw - 0.45, -hh + 0.45, hh - 0.45, 0.9, 3, ccw=True)
    outer_b = rounded_rect_loop(-hw, hw, -hh, hh, 1.1, 3, ccw=True)
    # Two window openings at front face (slightly larger for chamfer) and at lens plane
    win_l_f = rounded_rect_loop(-24.65, -2.85, -5.20, 5.20, 0.55, 2, ccw=False)
    win_r_f = rounded_rect_loop(2.85, 24.65, -5.20, 5.20, 0.55, 2, ccw=False)
    win_l_i = rounded_rect_loop(-24.25, -3.25, -4.80, 4.80, 0.40, 2, ccw=False)
    win_r_i = rounded_rect_loop(3.25, 24.25, -4.80, 4.80, 0.40, 2, ccw=False)

    bm = bmesh.new()
    # Front face
    front_loops = [outer_f, win_l_f, win_r_f]
    front_pts = [p for lp in front_loops for p in lp]
    front_tris = tessellate_polygon(front_loops)
    vf = [bm.verts.new((d_front * 0.001, p.x * 0.001, p.y * 0.001)) for p in front_pts]
    for a, b, c in front_tris:
        bm.faces.new((vf[a], vf[b], vf[c]))

    # Outer bevel (d_front -> d_front-0.55) and outer walls (d_front-0.55 -> d_back)
    n_out = len(outer_f)
    vo_mid = [bm.verts.new(((d_front - 0.55) * 0.001, p.x * 0.001, p.y * 0.001)) for p in outer_b]
    vo_bak = [bm.verts.new((d_back * 0.001, p.x * 0.001, p.y * 0.001)) for p in outer_b]
    for j in range(n_out):
        k = (j + 1) % n_out
        bm.faces.new((vf[j], vo_mid[j], vo_mid[k], vf[k]))
        bm.faces.new((vo_mid[j], vo_bak[j], vo_bak[k], vo_mid[k]))

    # Inner window chamfered bevels (d_front -> d_lens -> d_back)
    off_l = n_out
    off_r = n_out + len(win_l_f)
    for off, w_in in [(off_l, win_l_i), (off_r, win_r_i)]:
        nw = len(w_in)
        vi_l = [bm.verts.new((d_lens * 0.001, p.x * 0.001, p.y * 0.001)) for p in w_in]
        vi_b = [bm.verts.new((d_back * 0.001, p.x * 0.001, p.y * 0.001)) for p in w_in]
        for j in range(nw):
            k = (j + 1) % nw
            bm.faces.new((vf[off + j], vf[off + k], vi_l[k], vi_l[j]))
            bm.faces.new((vi_l[j], vi_l[k], vi_b[k], vi_b[j]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m); bm.free()
    m.materials.append(mat_ts5m_black)
    for p in m.polygons:
        p.use_smooth = False
    m.update()
    assert not m.validate()
    return m

def build_ts5m_thumbscrew_mesh():
    """Prominent central projecting slotted thumbscrew / lamp-holder stud (Ø5.8 mm, d=+5.2..+12.2 mm)."""
    # Turned barrel from d=5.0 to d=11.0 mm + slotted domed head from d=11.0 to d=12.4 mm
    prof = [
        (5.0, 2.95, 1, False),
        (5.5, 2.95, 1, True),
        (5.8, 2.75, 0, True),
        (10.4, 2.75, 0, True),
        (10.8, 2.95, 0, True),
        (11.3, 2.95, 0, True),
    ]
    m_bar = make_revolve_mesh('APU97 • TS5M stud barrel', prof, [mat_chrome, mat_satin_steel], n=32)
    m_head = build_slotted_screw_mesh('APU97 • TS5M stud head', 2.95, 1.35, mat_chrome, mat_socket, n=28, slot_w_ratio=0.24)
    # Merge barrel + head cleanly
    bm = bmesh.new()
    bm.from_mesh(m_bar)
    bm2 = bmesh.new(); bm2.from_mesh(m_head)
    bmesh.ops.translate(bm2, verts=bm2.verts, vec=(0.0112, 0.0, 0.0))
    # Map material indices: 0=chrome, 1=satin_steel, 2=socket
    for f in bm2.faces:
        f.material_index = 2 if f.material_index == 1 else 0
    m_tmp = bpy.data.meshes.new('tmp_stud')
    bm2.to_mesh(m_tmp); bm2.free()
    bm.from_mesh(m_tmp)
    bpy.data.meshes.remove(m_tmp); bpy.data.meshes.remove(m_bar); bpy.data.meshes.remove(m_head)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new('APU97 • TS5M thumbscrew')
    bm.to_mesh(m); bm.free()
    for mat in (mat_chrome, mat_satin_steel, mat_socket):
        m.materials.append(mat)
    m.update()
    assert not m.validate()
    return m

m_ts5m_mod = build_ts5m_module_mesh('APU97 • TS5M Module')
m_ts5m_stud = build_ts5m_thumbscrew_mesh()
m_ts5m_side_scr = build_slotted_screw_mesh('APU97 • TS5M side screw', 1.18, 0.60, mat_satin_steel, mat_socket, n=20)

stud_angles_deg = [28, -42, 65, -18, 52]  # realistic varied screwdriver slot orientations
for idx, (cu, cv, cd) in enumerate(row_centers_uvd):
    M_row = panel_frame_matrix(cu, cv, 0.0)
    o_mod = bpy.data.objects.new(f'APU97 • TS5M Row {idx + 1}', m_ts5m_mod)
    link_apu(o_mod, parent=d[2392], world_mat=M_row)

    # Central thumbscrew rotated around local X (N_FRONT)
    M_stud = M_row @ Matrix.Rotation(math.radians(stud_angles_deg[idx]), 4, 'X')
    o_st = bpy.data.objects.new(f'APU97 • TS5M Stud {idx + 1}', m_ts5m_stud)
    link_apu(o_st, parent=d[2392], world_mat=M_stud)

    # 2 tiny side retaining screws at y = ±26.3 mm, d = +5.2 mm
    for side, sy in (('L', -26.35), ('R', 26.35)):
        M_s = panel_frame_matrix(cu + sy, cv, 5.15) @ Matrix.Rotation(math.radians(35 * idx + (15 if side == 'L' else -50)), 4, 'X')
        o_ss = bpy.data.objects.new(f'APU97 • TS5M Screw {idx + 1}{side}', m_ts5m_side_scr)
        link_apu(o_ss, parent=d[2392], world_mat=M_s)

# Dark shadow backing plate directly behind the 5 TS-5M modules (eliminates any sky light leak in hairline row gaps)
bm_bak = bmesh.new()
b_pts = [(72.5, 18.8), (127.5, 18.8), (127.5, 94.8), (72.5, 94.8)]
b_verts = [bm_bak.verts.new(shell_inv @ panel_to_world_m(u, v, -0.75)) for (u, v) in b_pts]
bm_bak.faces.new(b_verts)
bmesh.ops.recalc_face_normals(bm_bak, faces=bm_bak.faces)
m_bak = bpy.data.meshes.new('APU97 • TS5M Backing')
bm_bak.to_mesh(m_bak); bm_bak.free()
m_bak.materials.append(mat_mask_matte)
m_bak.update()
o_bak = bpy.data.objects.new('APU97 • TS5M Backing', m_bak)
link_apu(o_bak, parent=d[2392])
o_bak.matrix_basis = Matrix.Identity(4)

# --- 13. Upgrade 10 Annunciator Lenses (2172..2181) Shaders Non-Destructively ---
# Preserves exact object, mesh, UV, material name, and untouched LIT Emission Color / Emission Strength!
ann_off_colors = {
    # Left column: 5 deep dark ruby red (fixes 2178 washed-out pink!)
    2180: (0.048, 0.005, 0.004, 1.0),
    2178: (0.048, 0.005, 0.004, 1.0),
    2176: (0.048, 0.005, 0.004, 1.0),
    2175: (0.048, 0.005, 0.004, 1.0),
    2172: (0.048, 0.005, 0.004, 1.0),
    # Right column rows 1..4: 4 deep dark emerald green
    2181: (0.005, 0.036, 0.011, 1.0),
    2179: (0.005, 0.036, 0.011, 1.0),
    2177: (0.005, 0.036, 0.011, 1.0),
    2174: (0.005, 0.036, 0.011, 1.0),
    # Right column row 5: deep dark amber (ЗАПУСТИ ВСУ)
    2173: (0.056, 0.032, 0.004, 1.0),
}
for nid, off_rgba in ann_off_colors.items():
    o = d[nid]
    mat = o.active_material
    nt = mat.node_tree
    bs = nt.nodes['Principled BSDF']
    # Replace Base Color link with deep translucent acrylic filter color (unlit lettering stays invisible like real photo!)
    # Keep Emission Color & Emission Strength 100% untouched!
    bc = bs.inputs['Base Color']
    for lk in list(bc.links):
        nt.links.remove(lk)
    bc.default_value = off_rgba
    bs.inputs['Roughness'].default_value = 0.14
    bs.inputs['Specular IOR Level'].default_value = 0.55
    bs.inputs['IOR'].default_value = 1.49
    bs.inputs['Coat Weight'].default_value = 0.72
    bs.inputs['Coat Roughness'].default_value = 0.06
print("UPGRADED 10 ANNUNCIATOR LENS SHADERS (2172..2181): calibrated OFF colors + glossy acrylic coat, LIT chain untouched")

# --- 14. 3D Slotted Panel Fasteners (confirmed on RA-85663, UV-mapped to hardware_screw_tiles!) ---
screw_tiles = uv_panel_spec.get('hardware_screw_tiles', {}).get('tiles') if uv_panel_spec else None

def make_tiled_screw(name, radius_mm, height_mm, tile_idx, fallback_body_mat):
    m = build_slotted_screw_mesh(name, radius_mm, height_mm, mat_panel if screw_tiles else fallback_body_mat, mat_panel if screw_tiles else mat_socket, n=24)
    if screw_tiles and tile_idx < len(screw_tiles):
        t = screw_tiles[tile_idx]
        uc, vc = t['center_uv_blender']
        ur = t['radius_uv']
        lay = m.uv_layers.new(name='APU_Panel')
        r_m = radius_mm * 0.001
        for p in m.polygons:
            p.material_index = 0
            for li in p.loop_indices:
                v = m.vertices[m.loops[li].vertex_index].co
                u_norm = max(-1.0, min(1.0, v.y / r_m))
                v_norm = max(-1.0, min(1.0, v.z / r_m))
                lay.data[li].uv = (uc + u_norm * ur * 0.94, vc + v_norm * ur * 0.94)
        m.update()
    return m

# Dial micro-screws on 1760 RPM dial (~9:20 and ~2:40, R = 16.5 mm)
m_scr_dial = build_slotted_screw_mesh('APU97 • Dial screw', 1.35, 0.35, mat_bezel_black, mat_socket, n=20)
for idx, (dy, dv) in enumerate([(-16.5, 2.0), (16.5, 2.0)]):
    link_apu(bpy.data.objects.new(f'APU97 • RPM Dial Screw {idx+1}', m_scr_dial),
             parent=d[2392], world_mat=panel_frame_matrix(rpm_uv[0] + dy, rpm_uv[1] + dv, -8.0) @ Matrix.Rotation(math.radians(30 + 75 * idx), 4, 'X'))

# Gauge 4-corner screws on Oil Temp (1758, tiles 0..3) & EGT (1762, tiles 4..7) ONLY (0 on rear-mounted RPM 1760!)
scr_idx = 0
for label, (gu, gv) in [('Oil', oil_uv), ('EGT', egt_uv)]:
    for k, ang in enumerate((45, 135, 225, 315)):
        su = gu + 34.0 * math.cos(math.radians(ang))
        sv = gv + 34.0 * math.sin(math.radians(ang))
        rot = 22 + 41 * scr_idx
        ms = make_tiled_screw(f'APU97 • {label} Screw {k+1}', 2.80, 1.45, scr_idx, mat_screw_teal)
        link_apu(bpy.data.objects.new(f'APU97 • {label} Screw {k+1}', ms),
                 parent=d[2392], world_mat=panel_frame_matrix(su, sv, 0.0) @ Matrix.Rotation(math.radians(rot), 4, 'X'))
        scr_idx += 1

# Panel structural screws per RA-85663 (tiles 8..11 corners, 12..13 large bottom, 14 center)
panel_screws = [
    ('CornerTL', 9.0, 14.0, 2.40, 1.20, 8, mat_screw_teal, 15),
    ('CornerTR', 260.0, 14.0, 2.40, 1.20, 9, mat_screw_teal, -55),
    ('CornerBL', 9.0, 183.0, 2.40, 1.20, 10, mat_screw_teal, 72),
    ('CornerBR', 260.0, 183.0, 2.40, 1.20, 11, mat_screw_teal, -18),
    ('BotLargeL', 30.5, 181.5, 4.40, 2.20, 12, mat_screw_steel, -32),
    ('BotLargeR', 167.5, 180.5, 4.40, 2.20, 13, mat_screw_steel, 64),
    ('Mid', 140.5, 57.0, 2.70, 1.40, 14, mat_screw_steel, 48),
]
for name, su, sv, sr, sh, tidx, fb_mat, rot in panel_screws:
    ms = make_tiled_screw(f'APU97 • Screw {name}', sr, sh, tidx, fb_mat)
    link_apu(bpy.data.objects.new(f'APU97 • Screw {name}', ms),
             parent=d[2392], world_mat=panel_frame_matrix(su, sv, 0.0) @ Matrix.Rotation(math.radians(rot), 4, 'X'))

bpy.context.view_layer.update()

# Count evaluated triangles
dg = bpy.context.evaluated_depsgraph_get()
total_tris = sum(len(o.evaluated_get(dg).data.loop_triangles) for o in s.objects if o.type == 'MESH' and not o.hide_render)
apu_tris = sum(len(o.evaluated_get(dg).data.loop_triangles) for o in col_apu.objects if o.type == 'MESH' and not o.hide_render)
print(f"SUMMARY: 08 • APU objects={len(col_apu.objects)}, APU tris={apu_tris}, scene evaluated tris={total_tris}")

if dry_run:
    print("DRY-RUN PASSED CLEANLY (no .blend saved).")
else:
    bpy.ops.wm.save_as_mainfile(filepath=str(TARGET_BLEND.resolve()), compress=True)
    print(f"SAVED: {TARGET_BLEND} ({TARGET_BLEND.stat().st_size} bytes)")
