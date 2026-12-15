from pathlib import Path
exec(Path('scripts/render72.py').read_text(encoding='utf-8-sig').split('\npose()')[0].replace('fe72_', 'fe77_'))
r.threads_mode='AUTO';s.cycles.samples=8
pose()
shot('battery',-369.24,-302,40,460,450,.19)
if mode!='trial':
 shot('detail',-463,-126,49,560,432,.64)
 shot('dc',-455,-284,282,1130,325,.18)
 shot('ac',-410,-124,160,770,250,.1)
 pose(True)
 shot('open',-516,-285,99,560,383,.5)
