from pathlib import Path
import bpy,math,sys
s=bpy.context.scene
def six(i):
 o=s.objects[f'FE70 • {i} lever']
 m=o.data.copy();o.data=m
 for k,(x,r) in enumerate([(2.42,3),(3.10,3),(18.68,3),(19.828,2.772),(20.801,2.121),(21.452,1.148),(21.68,.22)]):
  for j in range(24):
   a=math.tau*j/24
   m.vertices[k*24+j].co=(x*.001,r*math.cos(a)*.001,r*math.sin(a)*.001)
 m.update()
six(1744)
exec(Path('scripts/render78.py').read_text(encoding='utf-8-sig').split("if mode!='trial'")[0])
