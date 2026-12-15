from pathlib import Path
import json,collections,re
root=Path('E:/TU-154 Project')
p=root/'Tu154M-fs-RC-39-MSFS/project/PackageSources/SimObjects/Airplanes/TU154M_2024/common/model/x0_TU154M_2024_interior.gltf'
g=json.loads(p.read_bytes())
m=g['materials'];n=g['nodes'];ms=g['meshes']
import numpy as np
buf=(p.parent/g['buffers'][0]['uri']).read_bytes()
def acc(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];dt=np.dtype({5126:'f4',5123:'u2',5122:'f2',5120:'i1',5121:'u1',5125:'u4'}[a['componentType']]);k={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
 return np.ndarray((a['count'],k),dt,buf,v.get('byteOffset',0)+a.get('byteOffset',0),(v.get('byteStride',k*dt.itemsize),dt.itemsize))
from functools import lru_cache
par={j:i for i,x in enumerate(n) for j in x.get('children',[])}
def local(x):
 if 'matrix' in x:return np.array(x['matrix']).reshape(4,4).T
 a,b,c,w=x.get('rotation',[0,0,0,1]);t=np.eye(4);t[:3,3]=x.get('translation',0);t[:3,:3]=np.array([[1-2*(b*b+c*c),2*(a*b-w*c),2*(a*c+w*b)],[2*(a*b+w*c),1-2*(a*a+c*c),2*(b*c-w*a)],[2*(a*c-w*b),2*(b*c+w*a),1-2*(a*a+b*b)]])*x.get('scale',1);return t
@lru_cache(None)
def world(i):return (world(par[i]) if i in par else np.eye(4))@local(n[i])
def group(i):return re.split('_[ma][0-9]',n[i]['name'])[0]
def geo(i):
 for q in ms[n[i]['mesh']]['primitives']:
  v=acc(q['attributes']['POSITION']);t=world(i);yield q,v@t[:3,:3].T+t[:3,3]
ctr=world(1676)[:3,3]
def nearV(j):
 q,v=next(geo(j));v=(v-ctr)*1000;f=acc(q['indices']).reshape(-1,3).astype(int);sel=(np.linalg.norm(v[:,1:],axis=1)<24)&(np.abs(v[:,0])<25)
 return q,v,f,sel
from PIL import Image
q,v,f,s=nearV(2122);u=acc(q['attributes']['TEXCOORD_0']).astype(float)*4096;ids=np.unique(f[311:335])
A=np.linalg.lstsq(np.c_[v[ids,1:],np.ones(len(ids))],u[ids],rcond=None)[0]
import pymupdf as fitz,contourpy
from scipy import ndimage as ndi
out=Path('outputs');c=A[2];C=np.asarray(Image.open(p.parent/g['images'][g['textures'][18]['source']]['uri']).convert('L'))[1622:1866,1914:2158].astype(float)
sx,sy=c-[1914,1622]
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 244 244">','<rect width="244" height="244" fill="#1e1e1e"/>']
def path(d,w=3.9):
 svg.append(f'<path d="{d}" fill="none" stroke="#e6e2d6" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>')
t=np.arange(-135,135,.02);r=np.arange(93,109,.25)[:,None];a=np.deg2rad(t)
y=ndi.map_coordinates(C,[sy-.5-r*np.cos(a),sx-.5+r*np.sin(a)],order=1).mean(0)
ticks=[]
for ii in ndi.find_objects(ndi.label(y>99)[0]):
 w=ii[0];ang=np.average(t[w],weights=y[w]);major=np.ptp(t[w])>2.5
 ticks.append(ang);svg.append(f'<rect x="{-2.52 if major else -1.3}" y="-110.3" width="{5.04 if major else 2.6}" height="{20.8 if major else 16.0}" fill="#e6e2d6" transform="translate({sx:.5f} {sy:.5f}) rotate({ang:.5f})"/>')
assert len(ticks)==22
path('M54 159 Q54 152 61 152 Q68 152 68 159 L68 169 Q68 176 61 176 Q54 176 54 169 Z')
path('M63 102 Q51 111 51 119 C51 128 64 128 64 119 C64 111 54 111 52 116')
path('M84 74 Q95 65 95 57 C95 48 82 48 82 57 C82 65 93 65 94 59')
path('M135 50 V74 M143 56 C143 47 156 47 156 56 C156 61 146 67 143 74 H156')
path('M169.5 152 V176 M191 152 H178 V163 C181 160 191 160 191 168 V170 C191 178 179 178 178 172')
path('M111 46 L115 52 M115 46 L111 52 M119 44 V52 M123 46 Q123 43 125.5 43 Q128 43 128 46 V49 Q128 52 125.5 52 Q123 52 123 49 Z',1.45)
# Trace only the subdued data stamp from the donor, without guessing its text.
stamp=ndi.gaussian_filter(C[177:232,94:157],.62)
cg=contourpy.contour_generator(z=stamp)
for level,col in [(26.8,'#202020'),(29.3,'#222222'),(31.3,'#242424')]:
 d=''
 for line in cg.lines(level):
  if len(line)<5 or np.linalg.norm(line[0]-line[-1])>.1:continue
  d+='M'+' L'.join(f'{x+94.5:.2f} {y+177.5:.2f}' for x,y in line)+'Z '
 if d:svg.append(f'<path d="{d}" fill="{col}" fill-rule="evenodd"/>')
svg.append('<rect width="37" height="37" fill="#1e1e1e"/>')
path('M12.7 11.6 L18.5 25.4 L24.3 11.6',2.45)
svg.append('</svg>');svg='\n'.join(svg)
(out/'V115_v052.svg').write_text(svg,encoding='utf-8')
doc=fitz.open(stream=svg.encode(),filetype='svg');pg=doc[0];pix=pg.get_pixmap(matrix=fitz.Matrix(2048/pg.rect.width,2048/pg.rect.height),alpha=False)
img=Image.frombytes('RGB',(pix.width,pix.height),pix.samples).resize((1024,1024),Image.Resampling.LANCZOS);img.save(out/'V115_v052.png')
print(np.round(ticks,2))

