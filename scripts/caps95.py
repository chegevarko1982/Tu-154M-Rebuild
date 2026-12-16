barrels=sorted([o for o in s.objects if o.name.startswith('SLM61 •') or o.name.endswith(' • Barrel')],key=lambda o:o.name)
assert len(barrels)==21
mat=bpy.data.materials.new('FE95 • SLM61 black enamel')
mat.use_nodes=True
nt=mat.node_tree;link=nt.links.new;bs=nt.nodes['Principled BSDF']
uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='FE95_Caps'
for tag in ('ALBD','COMP','NORM_DX'):
 tex=nt.nodes.new('ShaderNodeTexImage');tex.image=packed95('FE_caps_v095_'+tag+'.png','sRGB' if tag=='ALBD' else 'Non-Color')
 link(uv.outputs[0],tex.inputs[0])
 if tag=='ALBD':link(tex.outputs[0],bs.inputs['Base Color'])
 elif tag=='COMP':
  split=nt.nodes.new('ShaderNodeSeparateXYZ');link(tex.outputs[0],split.inputs[0])
  link(split.outputs[1],bs.inputs['Roughness']);link(split.outputs[2],bs.inputs['Metallic'])
 else:
  split=nt.nodes.new('ShaderNodeSeparateXYZ');link(tex.outputs[0],split.inputs[0])
  inv=nt.nodes.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1;link(split.outputs[1],inv.inputs[1])
  rgb=nt.nodes.new('ShaderNodeCombineXYZ')
  for j in range(3):link(split.outputs[j] if j!=1 else inv.outputs[0],rgb.inputs[j])
  nm=nt.nodes.new('ShaderNodeNormalMap');nm.uv_map=uv.uv_map
  link(rgb.outputs[0],nm.inputs['Color']);link(nm.outputs[0],bs.inputs['Normal'])
profile=[7,19,23,26,27,29,32,70,73,76,80,85,89,136,140,144,148,151,154,161]
for idx,o in enumerate(barrels):
 if o.data.users>1:o.data=o.data.copy()
 m=o.data;n=48 if o.name.startswith('GEN') else 32
 layers=profile if n==48 else [profile[k] for k in (0,1,2,3,5,6,7,8,9,10,12,13,15,16,17,19)]
 if n==32 and len(m.vertices)==17*32:layers.insert(6,62)
 assert len(m.vertices)==n*len(layers)
 m.materials.clear();m.materials.append(mat)
 lay=m.uv_layers.new(name=uv.uv_map)
 for p in m.polygons:
  p.material_index=0
  for k in p.loop_indices:
   a,b=divmod(m.loops[k].vertex_index,n)
   if p.index%n==n-1 and b==0:b=n
   lay.data[k].uv=((512*(idx%4)+8+496*b/n)/2048,1-(168*(idx//4)+layers[a])/1024)
