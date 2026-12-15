"""Run after extract58.py. Trace only the original RC-39 markings."""
from pathlib import Path
import json,numpy as np,contourpy,pymupdf as fitz
from scipy import ndimage as ndi
from PIL import Image
out=Path('outputs')
im=Image.open('work/cockpit_eng_gauges_M_RUS.png').convert('L')
data=json.load(open('work/dials58.json'))
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="1024" viewBox="0 0 976 488">','<rect width="976" height="488" fill="#1e1e1e"/>']
for j,(key,(_,M)) in enumerate(list(data.items())[:5]):
 x,y=map(round,M[2])
 C=np.array(im.crop((x-122,y-122,x+122,y+122)),float)
 Y,X=np.mgrid[:244,:244]+.5
 R=np.hypot(X-122,Y-122)
 svg.append(f'<g id="dial{key}" transform="translate({244*(j%4)} {244*(j//4)})">')
 # Subpixel contours of original numeral outlines, tick marks and multipliers.
 mask=(R<113)&(R>10)
 src=np.where(mask,C,24)
 field=ndi.zoom(src,3,order=3,grid_mode=True,mode='nearest')
 contours=contourpy.contour_generator(z=field).lines(122)
 paths=[]
 for line in contours:
  if len(line)<10:continue
  assert np.allclose(line[0],line[-1])
  line=(line[:-1]+.5)/3
  line=ndi.gaussian_filter1d(line,1.35,axis=0,mode='wrap')
  # Preserve triangular markers, fit isolated straight ticks to oriented rectangles.
  center=line.mean(0)
  if np.linalg.norm(center-122)>92:
   basis=np.linalg.svd(line-center,full_matrices=False)[2]
   local=(line-center)@basis.T
   a,b=local.min(0);c,d=local.max(0)
   if (c-a)>1.9*(d-b):
    line=np.array([[a,b],[a,d],[c,d],[c,b]])@basis+center
  if len(line)>20:line=line[::2]
  paths.append('M'+' '.join(f'{a:.2f},{b:.2f}' for a,b in line)+'Z')
 svg.append('<path fill="#e6e2d6" fill-rule="evenodd" d="'+' '.join(paths)+'"/>')
 # Retain low-contrast factory stamps without interpreting the lettering.
 stamp=ndi.gaussian_filter(np.where((C<50)&(R<110)&(Y>172),C,24),.55)
 for level,col in [(28,'#202020'),(31,'#222222'),(34,'#242424')]:
  parts=[]
  for line in contourpy.contour_generator(z=stamp).lines(level):
   if len(line)>6 and np.allclose(line[0],line[-1]):
    parts.append('M'+' '.join(f'{a+.5:.1f},{b+.5:.1f}' for a,b in line)+'Z')
  if parts:svg.append(f'<path fill="{col}" fill-rule="evenodd" d="'+' '.join(parts)+'"/>')
 if j<2:
  # Source multiplier has merged strokes at atlas resolution. Match V115 lettering.
  svg.append(f'<g transform="translate(111 {177 if j==0 else 175})"><rect x="-2" y="-2" width="24" height="16" fill="#1e1e1e"/><path d="M1 4 L5 10 M5 4 L1 10 M8 1 V11 M12 4 Q12 1 15 1 Q18 1 18 4 V8 Q18 11 15 11 Q12 11 12 8 Z" fill="none" stroke="#e6e2d6" stroke-width="1.65" stroke-linecap="round"/></g>')
 svg.append('</g>')
svg.append('</svg>')
source='\n'.join(svg)
(out/'FE_scales58.svg').write_text(source)
doc=fitz.open(stream=source.encode(),filetype='svg')
p=doc[0];pix=p.get_pixmap(matrix=fitz.Matrix(4096/p.rect.width,2048/p.rect.height),alpha=False)
atlas=Image.frombytes('RGB',(pix.width,pix.height),pix.samples).resize((2048,1024),Image.Resampling.LANCZOS)
atlas.save(out/'FE_scales58.png')
preview=Image.new('RGB',(1220,244))
for j in range(5):
 x,y=j%4*512,j//4*512
 tile=atlas.crop((x,y,x+512,y+512)).resize((244,244),Image.Resampling.LANCZOS)
 preview.paste(tile,(j*244,0))
 cx,cy=map(round,list(data.values())[j][1][2]);ref=np.array(im.crop((cx-122,cy-122,cx+122,cy+122)))>122
 test=np.array(tile.convert('L'))>122
 print(j,'ink IoU',round((ref&test).sum()/(ref|test).sum(),3))
preview.save('work/trace58.png')
