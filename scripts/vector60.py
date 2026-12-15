"""Local V27 dial insert. Retain all other tiles and RC-39 tick angles."""
from PIL import Image
from scipy import ndimage as ndi
import numpy as np,pymupdf as fitz
from pathlib import Path
out=Path('outputs')
im=Image.open(out/'FE_scales58.png').convert('RGB')
box=(1536,0,2048,512)
a=np.array(im.crop(box).convert('L'))
y,x=np.mgrid[:512,:512]; labels,count=ndi.label(a>120)
angles=[]
for i in range(1,count+1):
 mask=labels==i
 if np.mean(np.hypot(x[mask]-256,y[mask]-256))>190:
  angles.append(np.degrees(np.arctan2((x[mask]-256).mean(),(256-y[mask]).mean())))
assert len(angles)==31
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 244 244">','<rect width="244" height="244" fill="#191a1b"/>']
for j,angle in enumerate(sorted(angles)):
 svg.append(f'<g fill="#e6dfc7" transform="translate(122 122) rotate({angle:.4f})">')
 if j%10==0:
  svg.append('<path d="M-6.3 -111 L6.3 -111 L1.2 -94 Q0 -92.5 -1.2 -94 Z"/>')
 else:
  w,h=(8,25) if j%5==0 else (3.85,14.5)
  svg.append(f'<rect x="{-w/2}" y="-110.5" width="{w}" height="{h}" rx=".85"/>')
 svg.append('</g>')
def stroke(d,w,c='#efe9d4'):
 svg.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>')
stroke('M47 148 C47 135 65 135 65 148 V162 C65 175 47 175 47 162 Z',6.3)
stroke('M73 53 V85',6.5)
stroke('M160 55 C164 43 183 47 179 59 C177 67 161 69 160 81 H180',6.2)
stroke('M172 150 C176 139 192 144 189 154 Q188 159 181 160 C196 159 192 181 180 177 Q174 176 172 171',6.1)
stroke('M95 179 L101 193 L107 179 M113 183 L120 190 M120 183 L113 190 M127 179 V193 M134 184 C134 177 144 177 144 184 V189 C144 196 134 196 134 189 Z',3.3)
# Retain model designation, never copy a specific serial number.
stroke('M161 200 V190 H165 C169 190 169 195 165 195 H161 H165 C170 195 170 200 165 200 Z M171 196 H175 M179 190 V200',1.25,'#232426')
svg.append('</svg>')
src='\n'.join(svg)
(out/'V27_v060.svg').write_text(src)
doc=fitz.open(stream=src.encode(),filetype='svg');pg=doc[0]
pix=pg.get_pixmap(matrix=fitz.Matrix(2048/pg.rect.width,2048/pg.rect.height),alpha=False)
tile=Image.frombytes('RGB',(pix.width,pix.height),pix.samples).resize((512,512),Image.Resampling.LANCZOS)
im.paste(tile,box)
im.save(out/'FE_scales60.png')
tile.save('work/tile60.png')

