from pathlib import Path
exec(Path('scripts/render72.py').read_text(encoding='utf-8-sig').split('\npose()')[0].replace('fe72_', 'fe79_'))
r.threads_mode='AUTO';s.cycles.samples=6
pose()
shot('closed',-514,-296,70,620,542,.42)
pose(True)
shot('open',-514,-281,78,620,468,.43)
if mode!='trial':
 shot('side',-511,-104,78,582,426,-.87)
 pose()
 shot('bus',-350,-205,72,540,505,-.35)
 shot('dc',-455,-284,282,1130,325,.18)
