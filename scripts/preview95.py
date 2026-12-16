"""Build v095 in a private staging directory. Never run the v090/v094 writers in a live tree."""
from pathlib import Path
import tempfile,subprocess,sys,shutil,json
root=Path.cwd()
out=root/'outputs'
version=96 if '--v096' in sys.argv else 95
dest=out/f'zzzz-tu154m-fe-preview-v0{version}'
assert not dest.exists()
stage=Path(tempfile.mkdtemp(prefix='stage95_',dir=root/'work'))
print(stage,flush=True)
for path in ('scripts','work','outputs'):(stage/path).mkdir()
for f in ('build','extract91','package91','texture91','repack94','verify94','checkguards95'):
 shutil.copy2(root/'scripts'/(f+'.py'),stage/'scripts')
for f in ('FE91_DAY.png','FE91_INDEX.png'):
 shutil.copy2(root/'work'/f,stage/'work')
for f in ['FE_panel_v088_NORM_DX.png','FE_SLM61_v090_LIT.png','FE_SLM61_v090.json','FE_scales62.png','V115_v061.png']:
 shutil.copy2(out/f,stage/'outputs')
for f in out.glob('FE_*_v095_*.png'):shutil.copy2(f,stage/'outputs')
(stage/'work/v095.stage').touch()
def run(*args):
 subprocess.run(args,cwd=stage,check=True)
run('C:/Program Files/Blender Foundation/Blender 5.3/blender.exe','-b',out/f'Tu154M_FE_v0{version}.blend','--disable-autoexec','--python-exit-code','1','-P','scripts/extract91.py')
run(sys.executable,'scripts/checkguards95.py','work/fe91.json')
for k in ('texture91','package91','repack94','verify94'):
 run(sys.executable,'scripts/'+k+'.py')
pkg=stage/'outputs/zzzz-tu154m-fe-preview-v094'
manifest=pkg/'manifest.json'
doc=json.loads(manifest.read_bytes())
doc.update(title=f'Tu-154M FE v0{version} electrical panel preview',package_version=f'0.9.{version%10}')
manifest.write_text(json.dumps(doc,indent=2),encoding='utf8')
shutil.copytree(pkg,dest)
print('Verified stage copied to',dest,flush=True)
