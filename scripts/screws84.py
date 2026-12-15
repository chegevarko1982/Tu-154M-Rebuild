"""Electrical panel fasteners, RC-39 positions on v083. Run in memory from Blender."""
import math
import bpy
import bmesh
from mathutils import Matrix, Vector

scene = bpy.context.scene
nodes = {obj.get('node_id'): obj for obj in scene.objects}
assert not any(obj.name.startswith('FE84 • Screw ') for obj in scene.objects)
shell, brackets = nodes[2392], nodes[2352]
materials = [bpy.data.materials[name] for name in
             ('FE83 • Foot', 'FE78 • Satin grey', 'FE • Recessed fasteners')]
# u,v in original 4096² atlases (shell crop starts at 2358), source triangle,
# radius, height, rotation from +Z towards -Y, finish. Angles are estimated
# from RA-85663 and the baked slot where the photograph lacks detail.
heads = [
    ('Upper L', shell, 99,2396,578,5.08,1.46,-80,'steel'),
    ('Upper R', shell, 742.5,2394,647,5.08,1.46,-78,'partial'),
    ('Edge TL',shell,35,2400.5,553,2.60,.79,-74,'steel'),
    ('Edge TR',shell,805,2401,649,2.60,.79,34,'steel'),
    ('Edge ML',shell,34,2887,643,2.60,.79,-34,'paint'),
    ('Edge BL',shell,34,3472,624,2.60,.79,66,'paint'),
    ('Edge BR',shell,804,3472,618,2.60,.79,3,'steel'),
    ('Rail LT',brackets,227.5,880,5424,2.81,1.10,73,'steel'),
    ('Rail LB',brackets,227.5,922,5432,2.81,1.10,50,'paint'),
    ('Rail RT',brackets,361.2,880,5455,2.81,1.10,69,'paint'),
    ('Rail RB',brackets,361.2,922,5463,2.81,1.10,-56,'paint'),
]

def origin(host, u, v, tri):
    m = host.data
    p, = [f for f, source in zip(m.polygons, m.attributes['source_triangle'].data)
          if source.value == tri]
    uv = m.uv_layers['TEXCOORD_0'].data
    a = Matrix([(4096*uv[i].uv.x, 4096*(1-uv[i].uv.y), 1) for i in p.loop_indices])
    weights = a.transposed().inverted() @ Vector((u, v, 1))
    assert min(weights) >= -1e-4
    center = sum(((host.matrix_world @ m.vertices[i].co)*w
                  for i,w in zip(p.vertices, weights)), Vector())
    x = -.076394 if host == shell else -.075875
    assert abs(center.x-x) < .00002
    center.x = x-.000016
    return center

meshes = {}
def model(radius, height, finish):
    key = radius, height, finish
    if key in meshes:
        return meshes[key]
    n = 16 if radius>4 else 10
    vertices, faces, slots, smooth = [], [], [], []
    def add(indices, material, curved=False):
        faces.append(indices)
        slots.append(material)
        smooth.append(curved)
    def ring(x,r,w,side):
        row=[]
        a=math.asin(w/r)
        for j in range(n+1):
            t=a+(math.pi-2*a)*j/n
            row.append(len(vertices))
            vertices.append((x*height*.001,side*r*math.cos(t)*radius*.001,
                             side*r*math.sin(t)*radius*.001))
        return row
    halves=[]
    for side in (1,-1):
        rings=[ring(x,r,w,side) for x,r,w in [
            (0,.985,.096),(.34,1,.096),(.64,.976,.096),
            (.875,.899,.096),(.96,.805,.102),(1,.703,.129)]]
        for k,(a,b) in enumerate(zip(rings,rings[1:])):
            for j in range(n):
                mat=int(finish!='paint')
                if finish=='partial' and side==1 and k>=2 and j>=n//2:
                    mat=0
                add((a[j],a[j+1],b[j+1],b[j]),mat,True)
        add(rings[-1], int(finish=='steel' or (finish=='partial' and side<0)))
        add([r[0] for r in rings[1:]]+[r[-1] for r in rings[:0:-1]],2)
        halves.append(rings)
    a,b=halves
    for p,q in ((a,b),(b,a)):
        add((p[0][-1],q[0][0],q[1][0],p[1][-1]),int(finish!='paint'))
    add((a[1][0],b[1][-1],b[1][0],a[1][-1]),2)
    add((a[0]+b[0])[::-1],2)
    mesh=bpy.data.meshes.new(f'FE84 • Screw {radius*2:.2f} {finish}')
    mesh.from_pydata(vertices,[],faces)
    for m in materials:
        mesh.materials.append(m)
    for p,mat,rounding in zip(mesh.polygons,slots,smooth):
        p.material_index=mat
        p.use_smooth=rounding
    bm=bmesh.new()
    bm.from_mesh(mesh)
    assert all(e.is_manifold for e in bm.edges)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    assert not mesh.validate()
    meshes[key]=mesh
    return mesh

added=[]
for label,host,u,v,tri,r,h,angle,finish in heads:
    pos=origin(host,u,v,tri)
    obj=bpy.data.objects.new('FE84 • Screw '+label,model(r,h,finish))
    host.users_collection[0].objects.link(obj)
    obj.parent=host
    # This head's slot runs along local Y, while the reference angles start at Z.
    obj.matrix_basis=host.matrix_world.inverted() @ Matrix.Translation(pos) @ Matrix.Rotation(math.radians(angle+90),4,'X')
    obj.hide_select=True
    added.append(obj)
bpy.context.view_layer.update()
for obj,row in zip(added,heads):
    assert (obj.matrix_world.translation-origin(*row[1:5])).length<.00001
    assert not obj.get('node_id')
print('FE84 screws:', len(added), 'objects,',len(meshes),'meshes,',
      sum(len(obj.data.loop_triangles) for obj in added),'triangles. No new materials or images.')

