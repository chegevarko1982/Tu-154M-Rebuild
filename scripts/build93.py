from pathlib import Path
import bpy,sys,json,numpy as np
from mathutils import Vector
s=bpy.context.scene
d={o.get('node_id'):o for o in s.objects}
ids=[1676,1674,1678,1702,1720,1722,1724]
shell=d[2392];drill=s.objects['FE76 • Drilled panel']
def heads(i):return [s.objects[('V115' if i==1676 else 'FE'+str(i))+f' • Screw {k}']for k in range(1,5)]
def loc(o):return np.array(o.matrix_world.translation)*1000

import math,bmesh
assert Path(bpy.data.filepath).stem=='Tu154M_FE_v092'
trial=sys.argv[-1]=='trial'
target=Path('work/test93.blend' if trial else 'outputs/Tu154M_FE_v093.blend')
assert trial or not target.exists()
profile=[(0,2.8,.29),(.34,2.8,.29),(.70,2.71,.29),(1.04,2.42,.29),(1.34,1.94,.29),(1.54,1.35,.315),(1.64,.77,.353)]
src=Path('scripts/dial52.py').read_text(encoding='utf-8-sig')
block=src[src.index('V=[];F=[];flat=set()'):src.index('paint=bpy.data.materials.new')]
block=block[:block.index('in [(0,3.09')]+ 'in profile:'+block[block.index('\n  a=math.asin(slot/r)'):]
exec(block.replace('6.18 mm','5.60 mm'),globals())
s=bpy.context.scene
key='FE84_Panel'
uv=Path('scripts/build84.py').read_text(encoding='utf-8-sig').split('def tile_uv')[1].split('def instrument_heads')[0]
exec('def tile_uv'+uv.replace('(49,99)','(73,147)').replace('==102','==150'))
for i in ids[:1] if trial else ids:
 for obj in heads(i):
  old=obj.data
  obj.data=mesh.copy()
  obj.data.materials.append(old.materials[0])
  tile_uv(obj.data,obj['FE84_tile'],2.8,1.64,True)
bpy.ops.wm.save_as_mainfile(filepath=str(target.resolve()),compress=True)

