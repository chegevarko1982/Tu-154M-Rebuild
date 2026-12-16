"""SLM-61 worn black caps. Four columns of 512 x 168 texels, padded at both ends."""
import numpy as np
from PIL import Image
rng=np.random.default_rng(615663)
maps={k:np.zeros((1024,2048,3),np.uint8) for k in ('ALBD','COMP','NORM_DX')}
y,x=np.mgrid[:168,:512]+.5
u=(x-8)/496;ang=2*np.pi*u
for i in range(21):
 def wave():
  return sum(np.cos(ang*k+rng.uniform(0,6.283)) for k in (1,2,3,7,9,14))*.44
 grain=rng.normal(size=x.shape)
 w=wave()+.15*grain
 # Dark finish polished through to metal in interrupted arcs along the rolled lip.
 lip=np.clip((1.06+rng.uniform(-.35,.4)+w*.84-.23*abs(y-148))*2.2,0,1)
 shoulder=np.clip((wave()*.71-.20-.37*abs(y-140)+.14*grain)*2.8,0,1)
 wear=np.maximum(lip,shoulder)
 for j in (20,32,70,89):
  wear=np.maximum(wear,np.clip((wave()*.72-.63-.42*abs(y-j)+.18*grain)*1.6,0,1))
 knurl=np.clip(np.minimum(y-32,70-y)/2,0,1)
 a=48*u; b=(y-32)*5/38
 h=np.minimum(abs(np.sin(np.pi*(a+b))),abs(np.sin(np.pi*(a-b))))**.6*knurl
 wear=np.maximum(wear,knurl*np.clip((h-.85+wave()*.095+grain*.045)*3,0,.84))
 gy,gx=np.gradient(h-.19*wear+.010*grain)
 normal=np.stack([-gx*1.72,-gy*1.55,np.ones_like(h)],axis=-1)
 normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
 base=31+grain*1.55+wave()*1.28+knurl*(h-1)*7+rng.uniform(-2,2)
 col=np.stack([base-2,base,base+3],axis=2)
 al=col+(np.array([171,169,161])-col)*wear[:,:,None]
 co=np.stack([np.full_like(base,255),84+knurl*13+grain*3-38*wear+wave()*5,18+237*wear],axis=2)
 for tag,v in [('ALBD',al),('COMP',co),('NORM_DX',127.5+127.5*normal)]:
  m=maps[tag];x0=i%4*512;y0=i//4*168
  v[:,:8]=v[:,496:504];v[:,504:]=v[:,8:16]
  m[y0:y0+168,x0:x0+512]=np.rint(v.clip(0,255))
for k,v in maps.items():
 v[1008:]=v[1007]
 Image.fromarray(v).save('outputs/FE_caps_v095_'+k+'.png')
