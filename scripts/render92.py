from pathlib import Path
exec(Path('scripts/render84.py').read_text(encoding='utf-8-sig').split("shot('gen'")[0].replace('fe84_', 'fe92_'))
cam.data.type='PERSP'
shot('detail',-497.8,3,61,610,530,.41)
if mode!='trial':
 shot('dc',-431,-166.8,166,960,356,.09)
 shot('ac',-497,3,163,960,354,.14)
 shot('single',-546,-107,62,440,417,.24)
 exec("if True:\n"+Path('scripts/render84.py').read_text(encoding='utf-8-sig').split("1330,1800)\n")[1].split(" shot('top'")[0].replace("fe84_","fe92_"))

