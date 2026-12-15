"""Preserve three original angular lobes. Tune optical diffusion against IMG_2513."""
import numpy as np
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter
out=Path('outputs')
im=Image.open('work/cockpit_eng_lamps_M_RUS_LIT.png').convert('RGB')
y,x=(np.mgrid[:128,:128]+.5-64)/60
r=np.hypot(x,y);phi=np.arctan2(y,x)
a=np.zeros((256,256,3))
a[:128,:128]=np.array([.015,.00135,.0028])*(1-.63*np.minimum(r,1)**2)[:,:,None]
for j,(u,v) in enumerate([(.845965,.971244),(.83699,.472048),(.837096,.528615)],1):
 cx=round(u*4096);cy=round((1-v)*4096)
 src=np.array(im.crop((cx-102,cy-102,cx+102,cy+102)).resize((128,128)),float)[:,:,0]/255.
 src[r>1]=0
 axis=np.angle((src*(r>.35)*np.exp(3j*phi)).sum())/3
 print(j,'first lobe degrees',round(np.degrees(axis),1))
 core=np.zeros_like(r);bloom=core.copy()
 for k in range(3):
  t=axis+k*2*np.pi/3
  d=(x-.46*np.cos(t))**2+(y-.46*np.sin(t))**2
  along=x*np.cos(t)+y*np.sin(t)
  across=y*np.cos(t)-x*np.sin(t)
  shape=((along-.44)/.252)**2+(across/np.clip(.22+.39*(along-.44),.085,.30))**2
  core+=1/(1+shape**3.4)
  bloom+=np.exp(-d/.106)
 f=gaussian_filter(src,3.8)
 red=.001+.038*np.maximum(0,1-r*r)+.19*bloom+.075*f+.69*core
 green=.0001+.0007*bloom+.44*core**2.5
 blue=.0005+.009*f+.515*core**2.15
 patch=np.stack((red,green,blue),axis=-1)*[0,1,.85,.96][j]
 a[(j//2)*128:(j//2+1)*128,(j%2)*128:(j%2+1)*128]=patch
rgb=np.where(a<.0031308,12.92*a,1.055*a**(1/2.4)-.055)
Image.fromarray(np.uint8(np.clip(rgb*255+.5,0,255))).save(out/'FE_gen65.png')
