"""Run from project root: blender -b --factory-startup --python-exit-code 1 -P scripts/check58.py"""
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


TARGET = {2122, 2345}
DIALS = {i for start in (145, 817, 481, 649, 1129, 1297) for i in range(start, start + 24)}
RIMS = {i for start in (1, 337, 505, 673, 985, 1153) for i in range(start, start + 144)}


def geometry(mesh):
    result = dict(vertices=digest(mesh.vertices, "co", 3, "f4"),
                  edges=digest(mesh.edges, "vertices", 2),
                  loops=digest(mesh.loops, "vertex_index"),
                  polygons=digest(mesh.polygons, "loop_start"),
                  smooth=digest(mesh.polygons, "use_smooth", 1, "?"),
                  uv={uv.name: (uv.active_render, digest(uv.data, "uv", 2, "f4"))
                      for uv in mesh.uv_layers})
    for key in ("source_triangle", "source_vertex"):
        if key in mesh.attributes:
            attr = mesh.attributes[key]
            result[key] = (attr.domain, attr.data_type, digest(attr.data, "value"))
    return result


def assignments(mesh, materials):
    # Compare assignments by material name per original triangle, even after reordering slots.
    return {t.value: materials[p.material_index] for p, t in
            zip(mesh.polygons, mesh.attributes["source_triangle"].data)}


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
        obj_data.update(geometry(mesh))
        if obj.get("node_id") in TARGET:
            slots[obj.name] += (assignments(mesh, slots[obj.name][0]),)
            evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
            if obj["node_id"] == 2122:
                obj_data["evaluated"] = geometry(evaluated)
                for data, geo in ((mesh, obj_data), (evaluated, obj_data["evaluated"])):
                    uv = data.uv_layers["LayoutPreview"]
                    if uv.active_render or not data.uv_layers["TEXCOORD_0"].active_render:
                        raise ValueError("Unexpected render UV")
                    geo["uv"]["LayoutPreview"] = tuple(
                        tuple(uv.data[j].uv)
                        for p, t in zip(data.polygons, data.attributes["source_triangle"].data)
                        if t.value not in DIALS for j in p.loop_indices
                    )
                source = slots[obj.name][2]
                result = assignments(evaluated, tuple(m.name for m in evaluated.materials))
                if (len(source) != len(mesh.polygons) or len(result) != len(evaluated.polygons)
                        or source.keys() - result.keys() != RIMS
                        or result != {k: v for k, v in source.items() if k not in RIMS}):
                    raise RuntimeError("Unexpected evaluated faces or materials on node 2122")
                print("2122 evaluated", len(result), "excluded", len(RIMS))
            else:
                removed = set(range(4, 100)) if version >= 58 else set()
                source = slots[obj.name][2]
                result = assignments(evaluated, tuple(m.name for m in evaluated.materials))
                if (len(source) != len(mesh.polygons) or len(result) != len(evaluated.polygons)
                        or source.keys() - result.keys() != removed
                        or result != {k: v for k, v in source.items() if k not in removed}):
                    raise RuntimeError("Unexpected evaluated faces or materials on node 2345")
                print("2345 evaluated", len(result), "excluded", len(removed))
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


if __name__ == '__main__':
    import sys
    final=59 if sys.argv[-1]=='final' else 58
    old, slots, vis, imgs, mats, counts = snapshot(57)
    new, new_slots, new_vis, new_imgs, new_mats, new_counts = snapshot(final)
    print("Delta", {k: new_counts[k] - v for k, v in counts.items()})
    for label, a, b in (("objects", old.keys(), new.keys()), ("materials", mats, new_mats),
                        ("images", imgs.keys(), new_imgs.keys())):
        print(label, "added", sorted(b - a), "removed", sorted(a - b))
    errors = []
    for name in old.keys() & new.keys():
        if old[name]["node_id"] == 2122:
            for a, b in ((old[name], new[name]), (old[name]["evaluated"], new[name]["evaluated"])):
                for layer in b["uv"].keys() - a["uv"].keys():
                    print(name, "new UV", layer)
                    del b["uv"][layer]
            before, after = slots[name][2], new_slots[name][2]
            changed = {k for k in before if before[k] != after.get(k)}
            print("Reassigned dials", len(changed), "materials", {after.get(k) for k in changed})
            if changed != DIALS:
                errors.append(("Unexpected dial assignments", sorted(changed ^ DIALS)))
        elif slots.get(name) != new_slots.get(name):
            errors.append(("Material assignment", name))
        if vis[name] != new_vis[name]:
            errors.append(("Visibility", name))
        if old[name] != new[name]:
            errors.append((name, [k for k in old[name].keys() | new[name].keys()
                                  if old[name].get(k) != new[name].get(k)]))
    lost = sorted(name for name, value in imgs.items() if new_imgs.get(name) != value)
    if errors or lost or old.keys() - new.keys() or mats - new_mats or counts["nodes"] != new_counts["nodes"]:
        raise RuntimeError(f"Source differences {errors}, missing/changed images {lost}, "
                           f"missing objects {sorted(old.keys() - new.keys())}, missing materials {mats - new_mats}, "
                           f"node count {counts['nodes']} -> {new_counts['nodes']}")
    print("QA PASS: original geometry, UV, transforms, bindings and images preserved", flush=True)
    
    
    if final==59:
        from mathutils.bvhtree import BVHTree
        scene=bpy.context.scene
        objs={o.get('node_id'):o for o in scene.objects}
        def tree(o):
            return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
        for idx in [1674,1676,1678,1702,1720,1722,1724]:
            center=objs[idx].matrix_world.translation
            label='V115' if idx==1676 else 'FE'+str(idx)
            lens=scene.objects[label+' • Glass']
            assert not lens.hide_render and lens.display_type=='WIRE'
            heads=[scene.objects[f'{label} • Screw {k}'] for k in range(1,5)]
            screws=[scene.objects[f'FE{idx} • Dial screw {k}'] for k in range(1,3)]
            assert all(o.active_material.name=='V115 • Painted steel' for o in heads)
            assert all(o.active_material.name=='FE • Recessed fasteners' for o in screws)
            cap=scene.objects.get('V115 • V' if idx==1676 else label+' • Cap')
            parts=[objs[idx],lens,*heads,*screws]+([cap] if cap else [])
            trees=[tree(o) for o in parts]
            for j,t in enumerate(trees):
                for k in range(j):
                    assert not t.overlap(trees[k]),(parts[j].name,parts[k].name)
            print(idx,'4 mounting screws, 2 dial screws, static clearance OK')
        assert bpy.data.images['FE_scales58.png'].packed_file
        print('Net triangle delta',new_counts['triangles']-counts['triangles']-96)
    
