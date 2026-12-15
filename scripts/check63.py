"""From project root: blender -b --factory-startup --python-exit-code 1 -P scripts/check63.py"""
from pathlib import Path
import sys

import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path.cwd() / "scripts"))
from check58 import digest, geometry, snapshot

NEEDLES = {1674, 1676, 1678, 1702, 1720, 1722, 1724}


def axes(matrix):
    # Columns are transformed basis vectors. Include the origin and axis lengths as well.
    return tuple(tuple(col) for col in matrix.col)


def read(version):
    objects, slots, vis, images, mats, counts = snapshot(version)
    graph = bpy.context.evaluated_depsgraph_get()
    targets = {}
    for obj in bpy.context.scene.objects:
        key = obj.get("node_id")
        record = objects[obj.name]
        # Compare actual matrices without check58's rounding, including all ancestors.
        record["matrices"] = tuple(axes(mat) for mat in (
            obj.matrix_basis, obj.matrix_parent_inverse, obj.matrix_local, obj.matrix_world))
        record["binding_keys"] = tuple(k for k in ("node_id", "ASOBO_unique_id", "animation_names")
                                       if k in obj)
        mods = tuple((m.name, m.type, m.show_render, m.show_viewport) for m in obj.modifiers)
        if key not in NEEDLES:
            record["modifiers"] = mods
        if obj.type != "MESH":
            continue
        mesh = obj.data
        record["vertex_count"] = len(mesh.vertices)
        record["uv_active"] = mesh.uv_layers.active_index
        if key == 2122:
            # snapshot() permits LayoutPreview edits on the six dials. Here none are allowed.
            record["preview"] = digest(mesh.uv_layers["LayoutPreview"].data, "uv", 2, "f4")
        if key not in NEEDLES:
            if mods:
                record["evaluated_full"] = geometry(obj.evaluated_get(graph).data)
            continue
        assert key not in targets and obj.parent is not None, key
        assert "ASOBO_unique_id" in obj and "node_id" in obj.parent, key
        assert {"source_vertex", "source_triangle"} <= record.keys() and record["uv"], key
        assert all(m.show_render == m.show_viewport for m in obj.modifiers), (key, mods)
        evaluated = obj.evaluated_get(graph).data
        points = np.empty(3 * len(evaluated.vertices), dtype=np.float32)
        evaluated.vertices.foreach_get("co", points)
        assert len(points) and np.isfinite(points).all(), key
        targets[key] = (obj.name, len(mesh.loop_triangles), len(evaluated.loop_triangles), mods)
    assert targets.keys() == NEEDLES, targets.keys() ^ NEEDLES
    return objects, slots, vis, images, mats, counts, targets


a, ma, va, ia, sa, ca, before = read(62)
b, mb, vb, ib, sb, cb, after = read(63)
assert a.keys() == b.keys(), a.keys() ^ b.keys()
assert ca["nodes"] == cb["nodes"] == 1566 and ca["triangles"] == cb["triangles"]
assert ia == ib, "Image data or metadata changed"
assert va == vb and ma.keys() == mb.keys(), "Visibility or mesh set changed"
allowed = {before[k][0] for k in NEEDLES}
assigned = {name for name in ma if ma[name] != mb[name]}
assert assigned <= allowed, assigned - allowed
assert sb - sa <= {m for name in assigned for m in mb[name][0]}, sb - sa
assert sa - sb <= {m for name in assigned for m in ma[name][0]}, sa - sb
for name in a:
    changes = {field for field in a[name].keys() | b[name].keys()
               if a[name].get(field) != b[name].get(field)}
    if name in allowed:
        changes.discard("vertices")
    assert not changes, (name, changes)

for key in sorted(NEEDLES):
    name, base, old, mods = before[key]
    new_name, new_base, new, new_mods = after[key]
    assert (name, base) == (new_name, new_base) and new > 0, key
    print(f"{key} parent={a[name]['parent'][0]} vertices_changed={a[name]['vertices'] != b[name]['vertices']} "
          f"material_changed={name in assigned} modifiers={len(mods)}->{len(new_mods)} "
          f"evaluated_triangles={old}->{new} ({new-old:+d})")
old_total, new_total = (sum(row[2] for row in group.values()) for group in (before, after))
print(f"Needles evaluated triangles {old_total} -> {new_total} ({new_total-old_total:+d}), "
      f"materials {len(sa)} -> {len(sb)}, images {len(ia)} -> {len(ib)}")
print("QA PASS: local/world axes, parents, bindings, UV, source IDs and topology preserved")
