"""Run from the project root. Optional argument: v095 extraction JSON to verify."""
from pathlib import Path
import sys

# Only the stock glTF reader, before Blender imports and any writes.
reader = Path("scripts/extract91.py").read_text(encoding="utf-8-sig")
assert "\nimport bpy" in reader
exec(reader.split("\nimport bpy")[0])
assert len(n) == 6913
source = Path(sys.argv[1] if len(sys.argv) > 1 else "work/fe91.json")
drops, _, replace = json.loads(source.read_bytes())
targets = {1415: (856, 8571, 9163), 1076: (551, 15726, 15870),
           2352: (n[2352]["mesh"], 5399, 5479)}

# Native RC-39 hinge and rail envelopes in the coordinate system of oldcap95.py.
caps = {1700: (-511.9, -105.8), 1716: (-502.75, -285.8),
        1718: (-525.55, -285.8), 1734: (-350.1, -209.3)}
boxes = [([-80, y-10.5, z-32], [-66, y+10.5, z+8]) for y, z in caps.values()]
boxes.append(([-80, -499, -135], [-42, -318, -107]))
switches = {1692, 1694, 1696, 1698, 1712, 1714, 1732}


def components(tris):
    """Weld UV/normal splits at 1 micron for the connectivity test."""
    xyz, idx = np.unique(tris.reshape(-1, 3).round(3), axis=0, return_inverse=True)
    idx = idx.reshape(-1, 3)
    group = np.arange(len(xyz))
    for tri in idx:
        group[np.isin(group, group[tri])] = group[tri[0]]
    return sorted(np.unique(group[idx[:, 0]], return_counts=True)[1].tolist())


def check_source(i, q, f, selected):
    mesh, lo, hi = targets[i]
    assert n[i]["mesh"] == mesh and len(g["meshes"][mesh]["primitives"]) == 1
    assert [k for k, node in enumerate(n) if node.get("mesh") == mesh] == [i]
    assert [k for k, m in enumerate(g["meshes"]) for r in m["primitives"]
            if q["indices"] == r["indices"] or
            q["attributes"]["POSITION"] == r["attributes"]["POSITION"]] == [mesh]
    assert not any(c["target"].get("node") == i for a in g["animations"] for c in a["channels"])
    assert np.array_equal(np.flatnonzero(selected), np.arange(lo, hi)), i
    assert not np.intersect1d(f[selected], f[~selected]).size
    v = points(i)
    assert not set(map(tuple, v[f[selected]].reshape(-1, 3).round(3))).intersection(
        map(tuple, v[f[~selected]].reshape(-1, 3).round(3)))
    assert i not in replace
    if i == 2352 or len(sys.argv) > 1 or str(i) in drops:
        assert sorted(drops[str(i)]) == list(range(lo, hi)), i
    print(f"PASS node {i} mesh {mesh} [{lo},{hi}) {hi-lo} triangles, isolated")


seen = set()
for i, node in enumerate(n):
    if "mesh" not in node:
        continue
    for j, q in enumerate(g["meshes"][node["mesh"]]["primitives"]):
        if g["materials"][q["material"]]["name"] in ("TU154_CLICK", "TU154_HIDDEN"):
            continue
        t = world(i)
        p3 = acc(q["attributes"]["POSITION"]) @ t[:3, :3].T + t[:3, 3]
        v = (p3[:, [0, 2, 1]] * [1, -1, 1] + [.79, 18.205, -.84]) * 1000
        if (v.min(0) > [-42, -318, -97]).any() or (v.max(0) < [-80, -537, -318]).any():
            continue
        f = acc(q["indices"]).reshape(-1, 3)
        low, high = v[f].min(1), v[f].max(1)
        hits = [((low < hi) & (high > lo)).all(1) for lo, hi in boxes]
        selected = np.logical_or.reduce(hits)
        if not selected.any():
            continue
        assert j == 0, (i, j)
        seen.add(i)
        if i in targets:
            check_source(i, q, f, selected)
        if i == 1415:
            for key, mask in zip(caps, hits):
                assert components(v[f[mask]]) == [22, 22, 104], key
        elif i == 1076:
            assert components(v[f[selected]]) == [12, 12, 120]
        elif i == 2352:
            assert components(v[f[selected]]) == [40, 40]
        elif i == 2392:  # surrounding panel face, not another mounting bracket
            assert np.ptp(v[f[selected], 0]) < .01
        elif i in caps:
            assert hits[list(caps).index(i)].any()

expected = set(targets) | set(caps) | switches | {2392}
assert seen == expected, seen ^ expected
assert (switches | set(caps)).issubset(replace)
print("PASS 4 x (104+22+22) hinges, 120+12+12 rail, 2 x 40 end plates already in drops")
print("PASS all native visible primitives checked, adjacent nodes are panel, 4 covers, 7 switches")
