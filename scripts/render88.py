from pathlib import Path
src=Path('scripts/render84.py').read_text(encoding='utf-8-sig')
exec(src.split("shot('gen'")[0])
# In the subset the unposed neighbouring hydraulic cap intrudes into the field.
# Exclude only in the two matching views, never save a render session.
d[2152].hide_render=True
s.cycles.samples=10
if mode!='preview':
 exec(src[src.index("shot('gen'"):])
 cam.data.type='PERSP'
if mode=='previous':
 shot('hinge',-514,-296,86,774,590,.42)
 shot('contact',-439,-305,99,866,454,.31)
 shot('switch',-451,-54,234,1400,446,.25)
else:
 shot('hinge',-514,-296,86,774,590,.42)
 shot('contact',-439,-305,99,866,454,.31)
 shot('av',-501,-108,97,742,564,.17)
if mode not in ('previous','preview'):
 shot('switch',-451,-54,234,1400,446,.25)
 shot('base',-411,-122,85,1010,530,-.18)
 exec(Path('scripts/light84.py').read_text(encoding='utf-8-sig').split('s.cycles.samples=10')[1].split('light=bpy.')[0])
 pose(True)
 shot('open',-514,-281,81,795,546,.43)
 pose()
 exec("light=bpy."+Path('scripts/light84.py').read_text(encoding='utf-8-sig').split('light=bpy.')[1])

