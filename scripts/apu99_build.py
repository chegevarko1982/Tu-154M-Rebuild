"""Tu-154M Flight Engineer APU Panel — v099 (Macro-verified optical LIT annunciators).
Source: outputs/Tu154M_FE_v098.blend -> outputs/Tu154M_FE_v099.blend (NEVER overwrites v098!).
Swaps outputs/APU_lamps_v099_LIT.png (1024x1024 sRGB, 1:1 drop-in UV compatibility with APU98_Lit)
onto the 10 APU annunciator materials (2172..2181), preserving TEXCOORD_0, APU98_Lit, OFF-state
acrylic shaders, material names, node_ids, and unlinked Emission Strength=0.0.
"""
from pathlib import Path
import bpy, json, sys

assert Path(bpy.data.filepath).stem == 'Tu154M_FE_v098', f"Expected Tu154M_FE_v098.blend, got {bpy.data.filepath}"
allow_overwrite = '--overwrite' in sys.argv

REPO = Path.cwd()
OUT_DIR = REPO / 'outputs'
TARGET_BLEND = OUT_DIR / 'Tu154M_FE_v099.blend'
if not allow_overwrite:
    assert not TARGET_BLEND.exists(), f"{TARGET_BLEND} already exists"

spec = json.loads((OUT_DIR / 'APU_lamps_v099.json').read_text(encoding='utf-8'))
lit_path = REPO / spec['texture']
assert lit_path.exists(), f"Missing LIT texture: {lit_path}"

im_lit = bpy.data.images.load(str(lit_path), check_existing=True)
im_lit.colorspace_settings.name = 'sRGB'
im_lit.pack()
assert im_lit.size[:] == tuple(spec['resolution']), f"Unexpected LIT size: {im_lit.size[:]}"

s = bpy.context.scene
d = {o.get('node_id'): o for o in s.objects if o.get('node_id') is not None}

for nid_str, tile in spec['tiles'].items():
    nid = int(nid_str)
    o = d[nid]
    mat = o.active_material
    assert mat.name == tile['rc39_material_name'], f"Material name mismatch on {nid}: {mat.name}"
    nt = mat.node_tree
    bs = nt.nodes['Principled BSDF']
    assert not bs.inputs['Emission Strength'].is_linked and abs(bs.inputs['Emission Strength'].default_value) < 1e-6
    tex_node = bs.inputs['Emission Color'].links[0].from_node
    assert tex_node.type == 'TEX_IMAGE', f"Expected TEX_IMAGE on {nid}"
    tex_node.image = im_lit
    tex_node.label = 'APU99_LIT'
    print(f"SWAPPED {nid} ({tile['role']}): {' / '.join(tile['text'])} -> {im_lit.name}")

# Remove now-unused v098 LIT image so packed image count stays lean (45 images)
old_im = bpy.data.images.get('APU_lamps_v098_LIT.png')
if old_im is not None and old_im.users == 0:
    bpy.data.images.remove(old_im)

bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(TARGET_BLEND.resolve()), compress=True)
print(f"SAVED: {TARGET_BLEND} ({TARGET_BLEND.stat().st_size} bytes)")
