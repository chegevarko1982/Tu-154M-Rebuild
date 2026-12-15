"""SLM-61 visible assembly, dimensions in mm. Run on v065."""
from pathlib import Path
import bpy,math,numpy as np
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v065'
barrels=[s.objects[f'GEN{j} • Barrel'] for j in range(1,4)]
original=barrels[0].data
assert original.users==3 and original.materials[0].users==1
panel=-.076394
origin=barrels[0].matrix_world.translation.x
# Flange, recessed neck, knurled collar, smooth cap, narrow worn lip.
profile=[(-.3,7.5),(1.72,7.5),(2.08,7.25),(2.08,6.32),(2.62,6.32),(2.62,6.85),(2.92,7.12),(7.72,7.12),(8.05,6.85),(8.05,6.22),(8.8,6.22),(8.8,6.82),(9.05,7),(17.65,7),(17.93,6.92),(19.08,6.19),(19.23,6.0),(19.23,5.75),(19.08,5.63),(18.45,5.63)]
n=48
verts=[(panel-origin+x*.001,r*.001*math.cos(j*math.tau/n),r*.001*math.sin(j*math.tau/n)) for x,r in profile for j in range(n)]
faces=[]
for k in range(len(profile)-1):
 for j in range(n):
  a=k*n+j;b=k*n+(j+1)%n;faces.append((a,b,b+n,a+n))
mesh=bpy.data.meshes.new('GEN • SLM-61')
mesh.from_pydata(verts,[],faces);mesh.update();assert not mesh.validate()
for mat in original.materials:mesh.materials.append(mat)
uv=mesh.uv_layers.new(name='TEXCOORD_0')
for p in mesh.polygons:
 k,j=divmod(p.index,n)
 p.material_index=int(k in (15,16,17));p.use_smooth=k not in (2,4,8,10,16)
 u=j*12/n
 for li,(a,b) in zip(p.loop_indices,[(0,0),(1,0),(1,1),(0,1)]):
  uv.data[li].uv=(u+a*12/n,.125+b*.75) if k==6 else (j/n+a/n,.015+.05*(k+b)/20)
# A single packed tangent normal texture for all three collars. Flat margins for the smooth cap.
y,x=np.mgrid[:128,:128]/128
h=np.minimum(np.abs(np.sin(math.pi*(x*4+y*4))),np.abs(np.sin(math.pi*(x*4-y*4))))**.48
h*=np.clip(np.minimum(y-.125,.875-y)*70,0,1)
gy,gx=np.gradient(h)
normal=np.stack((-gx*2.7,-gy*4.4,np.ones_like(h)),axis=-1)
normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
img=bpy.data.images.new('SLM61_Knurl_N',128,128,alpha=False)
img.colorspace_settings.name='Non-Color'
img.pixels.foreach_set(np.dstack((normal*.5+.5,np.ones_like(h))).astype('f').ravel())
img.update();img.pack()
nt=mesh.materials[0].node_tree;pr=nt.nodes['Principled BSDF']
pr.inputs['Roughness'].default_value=.315
tex=nt.nodes.new('ShaderNodeTexImage');tex.image=img;tex.location=(-700,-350)
nm=nt.nodes.new('ShaderNodeNormalMap');nm.location=(-350,-350)
nt.links.new(tex.outputs['Color'],nm.inputs['Color']);nt.links.new(nm.outputs['Normal'],pr.inputs['Normal'])
for o,i in zip(barrels,(2264,2263,2262)):
 assert abs(o.matrix_world.translation.x-origin)<.000001
 o.data=mesh
 lens=d[i];inv=lens.matrix_world.inverted()
 center=o.matrix_world.translation.copy()
 for v in lens.data.vertices:
  p=lens.matrix_world@v.co;delta=p-center
  r=math.hypot(delta.y,delta.z)*1000
  z=23.55-4.98*(r/5.1)**2
  p.x=panel+z*.001
  p.y=center.y+delta.y*1.193
  p.z=center.z+delta.z*1.193
  v.co=inv@p
 lens.data.update()
bpy.context.view_layer.update()
dest=Path.cwd()/'outputs/Tu154M_FE_v067.blend'
assert not dest.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
