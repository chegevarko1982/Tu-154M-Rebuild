"""Local lamp atlas. Smooth RC-39 emission in linear colour, preserving mean red intensity per lens."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
out=Path('outputs');w=Path('work')
n=128
y,x=np.mgrid[:n,:n]+.5;r=np.hypot(x-64,y-64)/60
atlas=np.zeros((256,256,3))
# Unlit red filter: the reflection is produced by the renderer.
atlas[:128,:128]=np.array([.037,.0036,.0031])*(1-.64*np.minimum(r,1)**2)[:,:,None]
im=Image.open(w/'cockpit_eng_lamps_M_RUS_LIT.png').convert('RGB')
for j,(u,v) in enumerate([(.845965,.971244),(.83699,.472048),(.837096,.528615)],1):
 cx=round(u*4096);cy=round((1-v)*4096)
 raw=np.array(im.crop((cx-102,cy-102,cx+102,cy+102)).resize((n,n),Image.Resampling.LANCZOS))/255.
 linear=np.where(raw<.04045,raw/12.92,((raw+.055)/1.055)**2.4)
 mask=r<.995
 src=linear*mask[:,:,None]
 diffused=gaussian_filter(src,(17,17,0),mode='constant')
 radial=np.maximum(0,1.08-r**2)[:,:,None]
 result=.48*diffused+.52*radial*src[mask].mean(0)
 result*=src[mask].sum(0)/result[mask].sum(0)
 result*=np.array([1.,.34,.20]) # attenuate green and blue in the red filter
 assert result.max()<1
 print(j,src[mask].mean(0),result[mask].mean(0))
 a,b=j%2*128,j//2*128
 atlas[b:b+n,a:a+n]=result
srgb=np.where(atlas<=.0031308,12.92*atlas,1.055*atlas**(1/2.4)-.055)
Image.fromarray(np.uint8(np.clip(srgb*255+.5,0,255))).save(out/'FE_gen64.png')
