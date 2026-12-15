"""Preserve original angle and value of each mark. Rebuild only the six requested dials."""
from pathlib import Path
from PIL import Image
from scipy import ndimage as ndi
import numpy as np, pymupdf as fitz,re
out=Path('outputs')
atlas=Image.open(out/'FE_scales60.png').convert('RGB')
proof=Image.new('RGB',(1220,244))
glyph={
'0':'M0 -5 C0 -14 14 -14 14 -5 V5 C14 14 0 14 0 5 Z',
'1':'M7 -12 V12',
'2':'M0 -7 C2 -15 14 -14 14 -6 C14 1 1 3 0 12 H14',
'3':'M0 -8 C2 -15 13 -13 13 -6 Q13 -1 6 -1 C17 -1 16 12 7 12 Q2 12 0 8',
'4':'M9 -12 L0 4 H15 M11 -3 V12',
'5':'M13 -12 H1 L.5 -1 C6 -5 14 -3 14 5 C14 14 3 14 0 8',
'6':'M12 -12 Q0 -3 0 5 C0 14 14 14 14 5 C14 -3 4 -4 1 2',
'9':'M2 12 Q14 3 14 -5 C14 -14 0 -14 0 -5 C0 3 10 4 13 -2',
'A':'M-1 12 L6 -12 H10 L15 12 M2 4 H13',
'x':'M1 -6 L13 6 M13 -6 L1 6'}
# Centre and scale in the donor tile, y positive downward.
layout={
0:[('35',68,167,.96),('40',122,51,.93),('45',172,167,.96),('x10',121,183,.412)],
1:[('0',55,167,.54),('5',59,124,.95),('10',92,61,.96),('15',179,167,.96),('x10',121,181,.412)],
2:[('0',59,165,.86),('15',51,121,.86),('30',105,51,.84),('45',174,165,.86)],
4:[('0',49,128,1.27),('1',69,69,1.27),('2',139,55,1.22),('3',189,88,1.23),('4',185,170,1.2),('Ax100',121,187,.68)],
5:[('0',61,164,.96),('6',57,114,.93),('9',89,62,.93),('12',145,62,.93),('15',180,164,.93),('x10',120,48,.35)]}
def typeset(chars,x,y,k):
 widths=[6 if c=='1' else 14 for c in chars]
 pos=-(sum(widths)+7*(len(chars)-1))/2
 for c,w in zip(chars,widths):
  dx=x+k*(pos+w/2-7)
  svg.append(f'<path d="{glyph[c]}" transform="translate({dx:.3f} {y}) scale({k})" fill="none" stroke="#efe9d4" stroke-width="{4.45 if c!="x" else 4.1}" stroke-linejoin="round" stroke-linecap="round"/>')
  pos+=w+7
for idx,j in enumerate(layout):
 x,y=(j%4)*512,(j//4)*512
 im=Image.open(out/'V115_v052.png').convert('RGB') if j==5 else atlas.crop((x,y,x+512,y+512))
 size=im.width
 svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 244 244">','<rect width="244" height="244" fill="#191a1b"/>']
 a=np.array(im.convert('L'));Y,X=(np.mgrid[:size,:size]+.5)*244/size-122
 marks=[]
 if j==5:
  for w,t in re.findall(r'width="([.0-9]+)" height="[.0-9]+" fill="#e6e2d6" transform="translate\([^)]+\) rotate\(([^)]+)\)',(out/'V115_v052.svg').read_text()):
   marks.append((float(t),1 if float(w)>4 else 0))
 else:
  labels,n=ndi.label(a>122,np.ones((3,3)))
  for i in range(1,n+1):
   mask=labels==i
   xx=X[mask];yy=Y[mask]
   if np.hypot(xx,yy).mean()<91:continue
   angle=np.degrees(np.arctan2(xx.mean(),-yy.mean()))
   area=mask.sum()*(244/size)**2
   marks.append((angle,3 if area>180 else 2 if area>122 else 1 if area>65 else 0))
 marks.sort()
 assert len(marks)=={0:21,1:24,2:32,4:23,5:22}[j],(j,len(marks))
 print(j,len(marks),[k for k,(t,h) in enumerate(marks) if h==3])
 for t,h in marks:
  cx,cy=(122.42128,122.09467) if j==5 else (122,122)
  svg.append(f'<g fill="#e6dfc7" transform="translate({cx} {cy}) rotate({t:.5f})">')
  if h==3:
   svg.append('<path d="M-6.3 -111 L6.3 -111 L1.2 -94 Q0 -92.5 -1.2 -94 Z"/>')
  else:
   w,l=[(3.2,15),(5.4,20.8),(7.7,22.0)][h]
   if j==4:w=3.85
   svg.append(f'<rect x="{-w/2}" y="-110.5" width="{w}" height="{l}" rx=".8"/>')
  svg.append('</g>')
 for args in layout[j]:typeset(*args)
 # Reuse the donor low contrast stamps, not serials from the reference photographs.
 original=(out/('V115_v052.svg' if j==5 else 'FE_scales58.svg')).read_text(encoding='utf8')
 if j!=5:original=original.split('<g id="dial'+str([1674,1678,1702,1720,1722][j])+'"')[1].split('<g id=')[0]
 svg[2:2]=[line for line in original.splitlines() if any(c in line for c in ['#202020','#222222','#242424'])]
 if j==5:svg.extend(original.splitlines()[-3:-1])
 svg.append('</svg>')
 src='\n'.join(svg)
 (out/(['Hz115','A115','V36','','A27','V115'][j]+'_v061.svg')).write_text(src)
 doc=fitz.open(stream=src.encode(),filetype='svg');pg=doc[0]
 pix=pg.get_pixmap(matrix=fitz.Matrix(2048/pg.rect.width,2048/pg.rect.height),alpha=False)
 tile=Image.frombytes('RGB',(pix.width,pix.height),pix.samples).resize((size,size),Image.Resampling.LANCZOS)
 if j==5:
  tile.paste(im.crop((0,0,155,155)),(0,0))
  tile.save(out/'V115_v061.png')
 else:atlas.paste(tile,(x,y))
 proof.paste(tile.resize((244,244),Image.Resampling.LANCZOS),(244*idx,0))
proof.save('work/scales61.png')
atlas.save(out/'FE_scales61.png')

