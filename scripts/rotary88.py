"""Four visible heads around FE73 selectors. Execute in Blender on the v087 scene."""
import math
import bpy
from mathutils import Matrix, Vector

scene = bpy.context.scene
nodes = {obj.get('node_id'): obj for obj in scene.objects}
shell = nodes[2392]
src = scene.objects['FE84 • Fasteners 2392']
assert src.parent == shell and src.data.materials[0].name == 'FE84 • Electrical panel'
name = 'FE88 • Rotary screws'
assert scene.objects.get(name) is None
# The photograph has perspective and parallax. Offsets in panel plane (mm) are
# estimates from a homography using the two top heads, five edge heads and four
# rail screws. Pixel positions in work/ref84.png: (525,418), (742,396),
# (1000,416), (258,868). No symmetric guesses behind the other handles.
# selector, lateral, vertical, head radius, slot angle from +Z, donor, donor angle
mounts = [(1686,13.7,9.6,2.01,28,540,34), (1688,7.0,15.0,1.98,54,408,-74),
          (1690,9.6,9.9,2.03,25,408,-74), (1704,-8.0,8.3,1.84,52,540,34)]
vertices, polys, uvs, shading = [], [], [], []
mesh = src.data
uv = mesh.uv_layers['FE84_Panel'].data
for idx,dy,dz,radius,angle,start,old_angle in mounts:
    center = nodes[idx+1].matrix_world.translation.copy()
    center.y += dy*.001
    center.z += dz*.001
    # Slightly countersunk, cap protrusion ~0.40 mm.
    center.x = -.076394-.00014
    orig = [src.matrix_world @ q.co for q in mesh.vertices[start:start+132]]
    pivot = Vector((min(v.x for v in orig),
                    (min(v.y for v in orig)+max(v.y for v in orig))*.5,
                    (min(v.z for v in orig)+max(v.z for v in orig))*.5))
    assert abs(max(v.x for v in orig)-pivot.x-.00079)<.00001
    rot = Matrix.Rotation(math.radians(angle-old_angle),3,'X')
    base = len(vertices)
    inv = shell.matrix_world.inverted()
    for v in orig:
        delta = rot @ (v-pivot)
        delta *= radius/2.6
        delta.x *= .90
        vertices.append(inv @ (center+delta))
    for p in mesh.polygons:
        if start<=p.vertices[0]<start+132:
            assert all(start<=j<start+132 for j in p.vertices)
            polys.append([base+j-start for j in p.vertices])
            uvs.extend(uv[j].uv[:] for j in p.loop_indices)
            shading.append(p.use_smooth)
new = bpy.data.meshes.new(name)
new.from_pydata(vertices,[],polys)
new.materials.append(mesh.materials[0])
layer = new.uv_layers.new(name='FE84_Panel')
assert len(layer.data) == len(uvs)
for i,coord in enumerate(uvs):
    layer.data[i].uv = coord
for p,flag in zip(new.polygons,shading):
    p.use_smooth = flag
new.update()
assert not new.validate()
obj = bpy.data.objects.new(name,new)
src.users_collection[0].objects.link(obj)
obj.parent = shell
obj.hide_select = True
obj['heads'] = len(mounts)
bpy.context.view_layer.update()
print(name, len(new.loop_triangles),'triangles')

