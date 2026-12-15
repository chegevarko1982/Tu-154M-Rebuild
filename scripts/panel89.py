from pathlib import Path
import cv2 as cv,numpy as np,json
out=Path('outputs')
def load(tag):return cv.imread(str(out/f'FE_panel_v088_{tag}.png'))
def save(tag,a):assert cv.imwrite(str(out/f'FE_panel_v089_{tag}.png'),a,[cv.IMWRITE_PNG_COMPRESSION,2])
a=load('ALBD');c=load('COMP')
mask=cv.imread('work/FE_panel_v088_mask.png',0)
rng=np.random.default_rng(8566389)
seats=json.loads(Path('work/seats89.json').read_text())
assert len(seats)==82
for k,x,y,r in seats:
 sx=3920/840;sy=4050/1152
 w=(r+4)*3.072
 roi=np.s_[max(0,int(23+(y-w)*sy)):int(24+(y+w)*sy),max(0,int(23+(x-w)*sx)):min(3943,int(24+(x+w)*sx))]
 b,g,red=cv.split(c[roi])
 v,u=np.mgrid[roi].astype('f')
 gap=np.hypot(((u-23)/sx-x)/3.072,((v-23)/sy-y)/3.072)-r
 ao=np.exp(-np.maximum(gap,0)/(.55 if r<6 else .91))*np.clip(1.7+gap,0,1)
 red=(red*(1-.225*ao)).round().astype('B')
 c[roi]=cv.merge([b,g,red])
# Subtle, irregular ageing inside the cuts, without erasing fine strokes.
noise=cv.resize(rng.standard_normal((650,650),dtype='f'),(4096,4096),interpolation=cv.INTER_CUBIC)
tint=np.clip(.019+.022*noise+.013*rng.standard_normal(mask.shape,dtype='f'),0,.085)*mask/255
for j,col in enumerate((1.28,1,.85)):a[:,:,j]=np.rint(a[:,:,j]*(1-col*tint)).astype('B')
save('COMP',c);save('ALBD',a)

