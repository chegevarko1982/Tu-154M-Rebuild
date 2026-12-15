"""Run from the root with blender -b --factory-startup --python-exit-code 1 -P scripts/check61.py."""
from pathlib import Path
import sys

import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path.cwd() / "scripts"))
from check58 import digest, snapshot

RIMS = {"V115 • Bezel 96"} | {
    f"{label} • Bezel 72" for label in ("Hz115", "A115", "V36", "A27 L", "A27 R")
}
PANES = {f"FE{node} • Glass" for node in (1674, 1678, 1702, 1722, 1724)}
REPLACEMENTS = {"FE_scales60.png": "FE_scales61.png", "V115_v052.png": "V115_v061.png"}


def socket_value(socket):
    value = getattr(socket, "default_value", None)
    if isinstance(value, bpy.types.ID):
        return value.name
    return tuple(value) if hasattr(value, "__iter__") and not isinstance(value, str) else value


def graph(material):
    tree = material.node_tree
    if not tree:
        return tuple(material.diffuse_color), material.roughness, material.metallic
    nodes = {}
    for node in tree.nodes:
        image = node.image.name if getattr(node, "image", None) else None
        ramp = getattr(node, "color_ramp", None)
        nodes[node.name] = (
            node.bl_idname, node.mute, REPLACEMENTS.get(image, image),
            tuple(socket_value(s) for s in node.inputs),
            tuple(socket_value(s) for s in node.outputs),
            tuple((e.position, tuple(e.color)) for e in ramp.elements) if ramp else None,
            tuple(getattr(node, k, None) for k in ("operation", "blend_type", "uv_map", "interpolation")),
        )
    links = sorted((l.from_node.name, l.from_socket.identifier, l.to_node.name, l.to_socket.identifier)
                   for l in tree.links)
    return nodes, links


def read(version):
    objects, slots, vis, images, mats, counts = snapshot(version)
    for obj in bpy.context.scene.objects:
        # check58 deliberately excludes the six dial faces from its LayoutPreview comparison.
        if obj.get("node_id") == 2122:
            objects[obj.name]["preview_full"] = digest(obj.data.uv_layers["LayoutPreview"].data, "uv", 2, "f4")
    atlas, dial = REPLACEMENTS.keys() if version == 60 else REPLACEMENTS.values()
    for name, users, size in ((atlas, 1, (2048, 1024)), (dial, 2, (1024, 1024))):
        im = bpy.data.images[name]
        assert im.packed_file and im.users == users and tuple(im.size) == size, name
    pixels = np.empty(2048 * 1024 * 4, dtype=np.float32)
    bpy.data.images[atlas].pixels.foreach_get(pixels)
    # Blender pixels start at the lower left. V27 is the top-right tile.
    tile = pixels.reshape(1024, 2048, 4)[512:, 1536:].copy()
    return objects, slots, vis, images, {m: graph(bpy.data.materials[m]) for m in mats}, counts, tile


a, ma, va, ia, sa, ca, old = read(60)
b, mb, vb, ib, sb, cb, new = read(61)
assert a.keys() == b.keys(), a.keys() ^ b.keys()
assert a == b, {k: [f for f in a[k] if a[k][f] != b[k][f]] for k in a if a[k] != b[k]}
assert va == vb and ma.keys() == mb.keys()
assert ca["nodes"] == cb["nodes"] == 1566 and ca["triangles"] == cb["triangles"]
changed = {k for k in ma if ma[k] != mb[k]}
assert changed == RIMS | PANES, changed ^ (RIMS | PANES)
for name in changed:
    assert ma[name][1:] == mb[name][1:] and ma[name][0] != mb[name][0], name
    assert len(mb[name][0]) == 1 and mb[name][0][0] in sb, name
assert sa.keys() - sb.keys() <= {ma[k][0][0] for k in changed}
assert sb.keys() - sa.keys() <= {mb[k][0][0] for k in changed}
modified = sorted(k for k in sa.keys() & sb.keys() if sa[k] != sb[k])
assert not modified, modified
for source, target in REPLACEMENTS.items():
    before, after = ia.pop(source), ib.pop(target)
    assert before[0] != after[0] and before[1:] == after[1:], target
assert ia == ib, "Unexpected image changes"
assert np.array_equal(old, new), f"V27 changed components: {np.count_nonzero(old != new)}"
print("Delta", {k: cb[k] - ca[k] for k in ca})
print("QA PASS: 6 rims, 5 panes, two packed replacements, V27 512x512 RGBA identical")
