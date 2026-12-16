from pathlib import Path
import numpy as np
from PIL import Image
rng=np.random.default_rng(85663)
y,x=np.mgrid[:512,:2048]
grain=rng.normal(size=x.shape)
z=y%64
cut=np.zeros(x.shape)
for j in range(7):
 for k in range(11+j%4):
  u=rng.integers(30,2018);v=rng.choice([17,22,25,32,36])+rng.uniform(-1,1)
  a=rng.uniform(3,27);b=rng.uniform(.65,2.1)
  t=(x[:64]-u)/a
  f=(1-t*t-((z[:64]-v-.5*t)/b)**2+.36*grain[64*j:64*(j+1)])
  m=cut[64*j:64*(j+1)]
  np.maximum(m,np.clip(f*2,0,1)*rng.uniform(.48,1.35),out=m)
cut=cut.clip(0,1)
edge=np.exp(-((z-23)/8)**2)
c=30+1.65*grain+edge*(4+grain*1.5)
r=np.stack([c,c+2,c+4],axis=2)
al=r+(np.array([139,144,146])-r)*cut[:,:,None]
co=np.stack([np.full_like(c,255),105-17*edge-34*cut+grain*3,8+246*cut],axis=2)
for k,arr in [('ALBD',al),('COMP',co)]:
 Image.fromarray(arr.clip(0,255).astype('uint8')).save('outputs/FE_rims_v095_'+k+'.png')
