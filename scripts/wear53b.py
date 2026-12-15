import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
rng=np.random.default_rng(539)
n=1024
y,x=np.mgrid[:n,:n].astype('f')
x=(x+.5-n/2)*34.06/n;y=(n/2-.5-y)*34.06/n
def noise(s):
 a=gaussian_filter(rng.normal(size=x.shape).astype('f'),s)
 return a/a.std()
clip=lambda a:np.clip(a,0,1)
u=.88*(x-13.2)+.475*(y-3.1)
v=-.475*(x-13.2)+.88*(y-3.1)
r=np.hypot((u-1.6)+.28*np.sin(.8*v)+.027*noise(10),.69*(v+2.9)+.09*np.sin(1.7*u))
phase=2*np.pi*(r/.445+.13*np.sin(2.5*r)+.08*noise(24))
ridge=clip(.43+.61*np.cos(phase)+.12*noise(2))
m=clip(1.24-((u/4.7)**2+(v/5.35)**2)+.14*noise(23))*clip(.58+.27*noise(16)+.12*noise(2)) 
a=m*(.042+.125*ridge)*clip((r-1.35)*1.6)
for cx,cy,L,t,b,w in [(-8,-6,6,.73,.027,.028),(-9,-6.2,3.8,.78,.024,.021),(2,-11,5.6,-.26,.025,.024),(-6,4.7,3.4,-.54,-.055,.019)]:
 p=(x-cx)*np.cos(t)+(y-cy)*np.sin(t);q=-(x-cx)*np.sin(t)+(y-cy)*np.cos(t)
 a+=.43*np.exp(-.5*((q-b*p*p)/w)**2)*clip((1-(2*p/L)**2)*2)*clip(.73+.14*noise(3))
Image.fromarray(np.uint8(255*clip(a[::-1,::-1]))).save('work/V115_wear53.png')
