"""Verify the stored texture set and check UV island margins against original faces."""
from pathlib import Path
import cv2 as cv
import numpy as np
from xml.etree import ElementTree as ET
import shapely as sh
tag=Path('outputs/FE_panel_v088')
for ext in ['.svg','_covers.svg']:
 r=ET.parse(str(tag)+ext).getroot()
 assert not any(e.tag.endswith(('text','image')) for e in r.iter())
 print(ext,sum(e.tag.endswith('path') for e in r.iter()),'paths')
def read(kind):
 a=cv.imread(str(tag)+'_'+kind+'.png',cv.IMREAD_UNCHANGED)
 assert a.shape==(4096,4096,3) and a.dtype==np.uint8
 return a[:,:,::-1]
a=read('ALBD');comp=read('COMP');normal=read('NORM_DX')
def area(x,y,w,h):
 return np.s_[round(23+y*4050/1152):round(23+(y+h)*4050/1152),round(23+x*3920/840):round(23+(x+w)*3920/840)]
clear=area(770,316,44,55)
touch=area(433,1075,18,14)
for name,roi in [('dry',clear),('handled',touch)]:
 print(name,'median RGB',np.median(a[roi],axis=(0,1)),'roughness',round(np.median(comp[roi][:,:,1])/255,4))
assert np.median(comp[touch][:,:,1])<np.median(comp[clear][:,:,1])
assert np.max(comp[:,:3943,2])==0 and np.max(comp[:,3976:4080,2])>235
assert np.min(normal[:,:,2])>127
norm=normal[::3,::3].astype('f')/127.5-1
assert np.abs(np.linalg.norm(norm,axis=2)-1).max()<.007
# The engraved rim slopes towards each letter centre. Inspect opposing
# edges of the top title against the independently rasterized vector paths.
mask=cv.imread('work/FE_panel_v088_mask.png',0)
t=area(297,20,196,25)
for i in [0,1]:
 g=cv.Sobel(mask[t],cv.CV_32F,int(i==0),int(i==1))
 slope=normal[t][:,:,i].astype('f')-127.5
 f=abs(g)>640
 assert f.sum()>500 and (np.sign(g[f])==np.sign(slope[f])).mean()>.995
print('PASS normal length, DX engraving direction, metal masks')
v=np.load('work/panel84.npz')['v'][552:652]
sheet=sh.union_all(sh.polygons((v[:,:,1:]-[-585.84,43.36])*[3.072,-3.072]+[7.4,10.]))
gap=min(sheet.distance(sh.box(x-20,y-39,x+20,y+39)) for x,y in [(129,471),(329,655),(477,655),(633,655)])*4050/1152
assert gap>48
print('PASS covers and sheet, minimum separation >=',round(gap,2),'px')

