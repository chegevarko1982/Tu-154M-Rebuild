def packed95(name,space):
 im=bpy.data.images.load(str(Path.cwd()/'outputs'/name))
 im.colorspace_settings.name=space;im.pack();return im
mat=bpy.data.materials['V115 • Enamel']
nt=mat.node_tree;link=nt.links.new;bs=nt.nodes['Principled BSDF']
uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='FE95_Rim'
for tag in ('ALBD','COMP'):
 tex=nt.nodes.new('ShaderNodeTexImage');tex.image=packed95('FE_rims_v095_'+tag+'.png','sRGB' if tag=='ALBD' else 'Non-Color')
 link(uv.outputs[0],tex.inputs[0])
 if tag=='ALBD':link(tex.outputs[0],bs.inputs['Base Color'])
 else:
  split=nt.nodes.new('ShaderNodeSeparateXYZ');link(tex.outputs[0],split.inputs[0])
  link(split.outputs[1],bs.inputs['Roughness']);link(split.outputs[2],bs.inputs['Metallic'])
rims=[o for o in s.objects if o.type=='MESH' and mat.name in o.data.materials]
assert len(rims)==7
for idx,o in enumerate(rims):
 if o.data.users>1:o.data=o.data.copy()
 m=o.data;n=len(m.vertices)//11;layer=m.uv_layers.new(name='FE95_Rim')
 for p in m.polygons:
  for k in p.loop_indices:
   a,b=divmod(m.loops[k].vertex_index,n)
   if p.index%n==n-1 and b==0:b=n
   layer.data[k].uv=(b/n,1-(idx*64+3+5.7*a)/512)
for o in [o for o in s.objects if o.type=='MESH' and o.name.endswith(' • Glass') and any(m.name in ['V115 • Glass','FE • Clear optical glass']for m in o.data.materials)]:
 m=o.data;assert len(m.vertices)==97 and m.users==1
 verts=[v.co.copy() for v in m.vertices]
 U={m.loops[k].vertex_index:np.array(u.uv[:]) for k,u in enumerate(m.uv_layers['FE89_Wear'].data)}
 faces=[]
 for j in range(96):
  p=verts[j].copy();p*=.982;p.x=.00348;verts.append(p)
  k=(j+1)%96
  faces.extend([(j,k,k+97,j+97),(96,97+j,97+k)])
 verts[96].x=.00348
 mesh=bpy.data.meshes.new('FE95 '+o.name);mesh.from_pydata(verts,[],faces);mesh.update()
 mesh.materials.append(m.materials[0])
 layer=mesh.uv_layers.new(name='FE89_Wear')
 for j,l in enumerate(mesh.loops):
  k=l.vertex_index;layer.data[j].uv=U[k] if k<=96 else U[96]+.982*(U[k-97]-U[96])
 o.data=mesh
for k in ['V115 • Glass','FE • Clear optical glass']:
 nt=bpy.data.materials[k].node_tree;link=nt.links.new
 glossy=next(n for n in nt.nodes if n.type=='BSDF_GLOSSY')
 f=nt.nodes.new('ShaderNodeFresnel');f.inputs['IOR'].default_value=1.52
 mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.052,.065,.071,1);mix.inputs[2].default_value=(.54,.6,.62,1)
 link(f.outputs[0],mix.inputs[0]);link(mix.outputs[0],glossy.inputs['Color'])
