import bpy
print('ENGINE',bpy.context.scene.render.engine)
for s in bpy.data.screens:
 for a in s.areas:
  if a.type=='VIEW_3D':
   v=a.spaces.active;h=v.shading;print(s.name,h.type,h.light,h.color_type,v.region_3d.view_distance,v.clip_start)
for ob in bpy.context.scene.objects:
 if ob.name.startswith('V115') or ob.get('node_id') in (2122,1676):
  print(ob.name,ob.display_type,ob.hide_viewport,ob.hide_get(),[(m.name,m.node_tree.nodes.active.name if m.node_tree and m.node_tree.nodes.active else '-') for m in ob.data.materials])
for m in bpy.data.materials:
 if m.name.startswith('V115'):print(m.name,[(n.name,n.image.name if n.type=='TEX_IMAGE' and n.image else '-') for n in m.node_tree.nodes if n.type=='TEX_IMAGE'],m.surface_render_method)
