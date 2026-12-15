from pathlib import Path
exec(Path('scripts/render72.py').read_text(encoding='utf-8-sig').split('\npose()')[0].replace('fe72_', 'fe75_'))
r.threads_mode='AUTO';s.cycles.samples=6
pose()
shot('detail',-463,-126,49,560,432,.64)
pose(True)
shot('end',-463,-117,44,480,368,.13)
if mode!='trial':
 pose()
 shot('gen',-411,-120,160,784,248,.10)
 shot('dc',-455,-284,282,1130,325,.18)
 shot('top',-392,5,121,640,302,.14)
 pose(True)
 shot('open',-516,-285,99,560,383,.5)
