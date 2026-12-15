"""Run in memory on v087. Static hinge leaves estimated from RA-85663, not measured hardware."""
import math
import bpy
import bmesh
from mathutils import Vector

scene = bpy.context.scene
host = next(o for o in scene.objects if o.get("node_id") == 2392)
name = "FE88 • Hinge feet"
assert name not in bpy.data.objects
to_host = host.matrix_world.inverted()
points, polygons, finishes = [], [], []


def vertex(x, y, z):
    points.append(to_host @ (center + Vector((x, y, z)) * .001))
    return len(points) - 1


def face(indices, material=0, smooth=False):
    polygons.append(indices)
    finishes.append((material, smooth))


def bridge(a, b, smooth=False):
    for j in range(len(a)):
        face((a[j-1], a[j], b[j], b[j-1]), 0, smooth)


def foot():
    # Leave the two moving outer knuckles free. The saddle fits in the central gap.
    rings = []
    for x, inset in ((back, 0), (back+.78, 0), (back+.94, .16)):
        y = 4.77 - inset
        top, bottom = 5.78-inset, -2.94+inset
        rings.append([vertex(x, u, v) for u, v in (
            (-y+.56,bottom), (y-.56,bottom), (y,bottom+.56), (y,top-1),
            (y-1,top), (-y+1,top), (-y,top-1), (-y,bottom+.56))])
    face(rings[0])
    bridge(rings[0], rings[1])
    bridge(rings[1], rings[2])
    face(rings[2])


def ear(y):
    # A thin formed web with a rolled nose. Bore clears the FE70 pin (r=1.56 mm).
    outer = [(2.48*math.cos(j*math.pi/8),2.48*math.sin(j*math.pi/8)) for j in range(-4,5)]
    outer += [(-2.5,2.50), (back+.94,2.56), (back+.94,0),
              (back+.94,-2.56), (-2.5,-2.50)]
    rings = []
    for offset in (-.72,.72):
        a = [vertex(x,y+offset,z) for x,z in outer]
        b = [vertex(1.76*math.cos(j*math.pi/7),y+offset,1.76*math.sin(j*math.pi/7))
             for j in range(-4,10)]
        bridge(a,b)
        rings.append((a,b))
    for k in (0,1):
        a,b = rings[0][k], rings[1][k]
        for j in range(len(a)):
            face((a[j-1],a[j],b[j],b[j-1]),0,k == 1 or 1 <= j <= 8)


def screw(angle):
    # Slotted head geometry, paint on the crown and dark slot. Slot angles approximate.
    halves = []
    for sign in (-1,1):
        rows = []
        for x,r,w in ((.94,2.29,.24), (1.22,2.31,.24), (1.59,2.09,.24), (1.72,1.79,.29)):
            row = []
            t = math.asin(w/r)
            for j in range(9):
                a = t+(math.pi-2*t)*j/8+math.radians(angle)
                row.append(vertex(back+x,sign*r*math.cos(a),3.08+sign*r*math.sin(a)))
            rows.append(row)
        for a,b in zip(rows,rows[1:]):
            for j in range(8):
                face((a[j],a[j+1],b[j+1],b[j]),0,True)
        face(rows[-1])
        face([r[0] for r in rows[1:]]+[r[-1] for r in rows[:0:-1]],1)
        halves.append(rows)
    a,b = halves
    for p,q in ((a,b),(b,a)):
        face((p[0][-1],q[0][0],q[1][0],p[1][-1]))
    face((a[1][0],b[1][-1],b[1][0],a[1][-1]),1)
    face(a[0]+b[0])


for i, angle in ((1700,31), (1716,-16), (1718,-32), (1734,43)):
    center = scene.objects[f"FE70 • {i} pivot"].matrix_world.translation.copy()
    back = -76.394 - center.x*1000
    assert -6.2 < back < -6
    foot()
    for y in (-3.82,3.82):
        ear(y)
    screw(angle)

mesh = bpy.data.meshes.new(name)
mesh.from_pydata(points,[],polygons)
for material in ("FE83 • Foot","FE • Recessed fasteners"):
    mesh.materials.append(bpy.data.materials[material])
for f,(slot,smooth) in zip(mesh.polygons,finishes):
    f.material_index = slot
    f.use_smooth = smooth
bm = bmesh.new()
bm.from_mesh(mesh)
assert all(e.is_manifold for e in bm.edges)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bm.to_mesh(mesh)
bm.free()
mesh.update()
assert not mesh.validate()
obj = bpy.data.objects.new(name,mesh)
host.users_collection[0].objects.link(obj)
obj.parent = host
obj.hide_select = True
bpy.context.view_layer.update()
print(name, len(mesh.vertices), "vertices,",len(mesh.loop_triangles),"triangles")
