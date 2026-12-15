"""Run from project root: blender -b --factory-startup --python-exit-code 1 -P scripts/check56.py"""
import hashlib
from pathlib import Path

import bpy
import numpy as np


def digest(items, key, width=1, dtype="i4"):
    data = np.empty(len(items) * width, dtype)
    if len(items):
        items.foreach_get(key, data)
    return hashlib.sha256(data).digest()


def transform(matrix):
    return tuple(np.asarray(matrix).round(5).flat)


def snapshot(version):
    path = Path.cwd() / "outputs" / f"Tu154M_FE_v{version:03d}.blend"
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    objects, slots, visibility, images = {}, {}, {}, {}
    triangles = nodes = 0
    for obj in bpy.context.scene.objects:
        nodes += int("node_id" in obj)
        obj_data = objects[obj.name] = {
            "type": obj.type,
            "parent": (obj.parent.name if obj.parent else None, obj.parent_type, obj.parent_bone),
            "basis": transform(obj.matrix_basis),
            "parent_inverse": transform(obj.matrix_parent_inverse),
            "rotation_mode": obj.rotation_mode,
            **{key: obj.get(key) for key in ("node_id", "ASOBO_unique_id", "animation_names")},
        }
        visibility[obj.name] = (obj.hide_render, obj.hide_viewport, obj.display_type)
        if obj.type != "MESH":
            continue
        mesh = obj.data
        triangles += len(mesh.loop_triangles)
        slots[obj.name] = (tuple(s.material.name if s.material else None for s in obj.material_slots),
                           digest(mesh.polygons, "material_index"))
        obj_data.update(vertices=digest(mesh.vertices, "co", 3, "f4"),
                        loops=digest(mesh.loops, "vertex_index"),
                        polygons=digest(mesh.polygons, "loop_start"),
                        uv=tuple((uv.name, uv.active_render, digest(uv.data, "uv", 2, "f4"))
                                 for uv in mesh.uv_layers))
        for key in ("source_triangle", "source_vertex"):
            if key in mesh.attributes:
                obj_data[key] = digest(mesh.attributes[key].data, "value")
    for im in bpy.data.images:
        if im.source == "VIEWER":
            continue
        if im.packed_file:
            data = im.packed_file.data
        elif im.source == "FILE":
            data = Path(bpy.path.abspath(im.filepath)).read_bytes()
        else:
            raise ValueError(f"Unverified image {im.name}: {im.source}")
        if not data:
            raise ValueError(f"Empty image {im.name}")
        images[im.name] = (hashlib.sha256(data).digest(), im.colorspace_settings.name, im.alpha_mode)
    mats = set(bpy.data.materials.keys())
    counts = dict(objects=len(objects), nodes=nodes, triangles=triangles,
                  materials=len(mats), images=len(images))
    print("QA", version, counts, flush=True)
    return objects, slots, visibility, images, mats, counts


old, slots, vis, imgs, mats, counts = snapshot(55)
new, new_slots, new_vis, new_imgs, new_mats, new_counts = snapshot(57 if __import__('sys').argv[-1]=='panel' else 56)
print("Delta", {k: new_counts[k] - v for k, v in counts.items()})
for label, a, b in (("objects", old.keys(), new.keys()), ("materials", mats, new_mats),
                    ("images", imgs.keys(), new_imgs.keys())):
    print(label, "added", sorted(b - a), "removed", sorted(a - b))
for name in sorted(slots.keys() & new_slots.keys()):
    if slots[name] != new_slots[name]:
        print("Material assignment", name, slots[name][0], "->", new_slots[name][0])
for name in sorted(vis.keys() & new_vis.keys()):
    if vis[name] != new_vis[name]:
        print("Visibility", name, vis[name], "->", new_vis[name])
changed = {name: sorted(k for k in old[name].keys() | new[name].keys()
                        if old[name].get(k) != new[name].get(k))
           for name in old.keys() & new.keys() if old[name] != new[name]}
lost = sorted(name for name, value in imgs.items() if new_imgs.get(name) != value)
if changed or lost or old.keys() - new.keys() or counts["nodes"] != new_counts["nodes"]:
    raise RuntimeError(f"Source differences {changed}, missing/changed images {lost}, "
                       f"missing objects {sorted(old.keys() - new.keys())}, "
                       f"node count {counts['nodes']} -> {new_counts['nodes']}")
print("QA PASS: original geometry, UV, transforms, bindings and images preserved", flush=True)

scene=bpy.context.scene
host=next(o for o in scene.objects if o.get('node_id')==2122)
ev=host.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
starts=[1,673]+([337,505,985,1153] if len(new)-len(old)==6 else [])
removed={i for start in starts for i in range(start,start+144)}
assert {v.value for v in ev.attributes['source_triangle'].data}=={v.value for v in host.data.attributes['source_triangle'].data}-removed
assert len(ev.polygons)==len(host.data.polygons)-len(removed)
assert len({scene.objects[k].data for k in new.keys()-old.keys()})==1
assert slots=={k:new_slots[k] for k in slots} and vis=={k:new_vis[k] for k in vis}
assert mats==new_mats and imgs==new_imgs
print('Rim validation passed, net triangle change',new_counts['triangles']-counts['triangles']-len(removed))
