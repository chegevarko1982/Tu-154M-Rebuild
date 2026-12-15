"""Mount linked V115 screw heads on the electrical instruments of v057.
Exec in Blender; optional screw_targets=(1674,) restricts to the trial.
No material, original mesh or atlas edits. Does not save the scene.
"""
import bpy
import math
from mathutils import Vector

# RC-39 cockpit_eng_shell_M_RUS.png, 4096². Top-left pixel coordinates
# (u, v) and estimated slot orientation from vertical, counterclockwise on image.
# Positive rotation around the panel normal sends up to the viewer's left;
# the values below use Blender's rotation convention.
anchors = {
    1674: [(76.5, 2444.5, 33), (178,2441,-58), (78.5,2544.5,53), (180,2542.5,-84)],
    1678: [(379.5,2443.5,50), (481,2440.5,-68), (381.5,2545,18), (483,2542.5,-27)],
    1702: [(76.5,2783.5,4), (178,2781,-43), (78,2885,41), (180,2882.5,-70)],
    1720: [(274,2963.5,-42), (376,2961,1), (276,3065,35), (378,3063,2)],
    1722: [(426,2963,-68), (528,2962,-46), (428,3065,71), (530,3063,-3)],
    1724: [(582,2963,40), (683.5,2961,76), (584.5,3065.5,77), (686,3063,-72)],
}
scene = bpy.context.scene
d = {o.get('node_id'): o for o in scene.objects}
shell = scene.objects['cockpit_eng_shell_M_RUS_m000']
ref = scene.objects['V115 • Bezel 96']
head = scene.objects['V115 • Screw 2']
uv = shell.data.uv_layers['TEXCOORD_0']
assert shell.data.materials[0].node_tree.nodes['Image Texture'].image.name == 'cockpit_eng_shell_M_RUS.png'
assert not head.get('slot_wear')
inverse = shell.matrix_world.inverted()
to_shell = inverse @ ref.matrix_world
direction = to_shell.to_3x3() @ Vector((-1,0,0))
radius = max(math.hypot(v.co.y,v.co.z) for v in head.data.vertices)*1000
rim_radius = max(math.hypot(v.co.y,v.co.z) for v in ref.data.vertices)*1000
distance = radius + rim_radius + .19

def atlas(center, y, z):
    p = center + Vector((.012,y/1000,z/1000))
    hit, point, normal, index = shell.ray_cast(to_shell @ p, direction)
    assert hit
    face = shell.data.polygons[index]
    from mathutils.geometry import barycentric_transform
    verts = [shell.data.vertices[j].co for j in face.vertices]
    coords = [uv.data[k].uv.to_3d() for k in face.loop_indices]
    u,v,_ = barycentric_transform(point,*verts,*coords)
    return 4096*u,4096*(1-v)

positions = []
for idx in globals().get('screw_targets',tuple(anchors)):
    center = ref.matrix_world.inverted() @ d[idx].matrix_world.translation
    for j,(u,v,rot) in enumerate(anchors[idx],1):
        # Invert the local atlas mapping separately on each triangle.
        y = 16.5 if j<=2 else -16.5
        z = 16.5 if j%2 else -16.5
        for _ in range(5):
            U,V = atlas(center,y,z)
            y += (V-v)/3.07
            z += (U-u)/3.07
        assert abs(U-u)+abs(V-v)<.12, (idx,j,U-u,V-v)
        offset = max(0, distance - math.hypot(y,z))
        factor = 1 + offset / math.hypot(y,z)
        bolt = bpy.data.objects.new(f'FE{idx} • Screw {j}',head.data)
        head.users_collection[0].objects.link(bolt)
        bolt.parent = ref.parent
        bolt.location = ref.parent.matrix_world.inverted() @ d[idx].matrix_world.translation
        bolt.location += Vector((.003305,y*.001*factor,z*.001*factor))
        bolt.rotation_euler.x = math.radians(rot)
        bolt['offset_mm'] = offset
        bolt['slot_wear'] = 0.0
        positions.append(bolt)
bpy.context.view_layer.update()
rims = [d[i].matrix_world.translation for i in [*anchors,1676]]
all_heads = positions + [scene.objects[f'V115 • Screw {j}'] for j in range(1,5)]
def gap(a,b):
    v = a-b
    return math.hypot(v.y,v.z)*1000
r_gap = min(gap(a.matrix_world.translation,b) for a in positions for b in rims) - radius - rim_radius
h_gap = min(gap(a.matrix_world.translation,b.matrix_world.translation)
            for a in positions for b in all_heads if a != b) - 2*radius
print('Screw count',len(positions),'added tris',len(positions)*len(head.data.loop_triangles),
      'rim & head clearance mm',round(r_gap,3),round(h_gap,3),
      'max shift mm',round(max(a['offset_mm'] for a in positions),3))
assert r_gap>.17 and h_gap>.1

