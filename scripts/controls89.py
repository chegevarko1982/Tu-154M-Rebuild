"""One linear RGB detail atlas for the electrical panel. R exposed finish,
G perceptual roughness, B relief. UV islands use inset gutters for filtering."""
import cv2 as cv,numpy as np
from pathlib import Path
rng=np.random.default_rng(856631589)
img=np.zeros((2048,2048,3),np.uint8)
def fields(w,h):
 global x,y,dust,fine,mid,haze
 y,x=np.mgrid[:h,:w].astype('f')
 x=(x-12)/(w-24);y=(y-12)/(h-24)
 def noise(d):
  return cv.resize(rng.standard_normal((max(2,h//d),max(2,w//d)),dtype='f'),(w,h),interpolation=cv.INTER_CUBIC)
 dust=noise(1);fine=noise(3);mid=noise(12);haze=noise(53)
def put(u,v,wear,rough,relief):
 a=np.stack([wear,rough,relief],axis=2)
 img[v:v+len(x),u:u+x.shape[1]]=np.clip(a*255+.5,0,255).astype('uint8')
def clip(a):return np.clip(a,0,1)
def marks(n,ang=0):
 a=np.zeros_like(x)
 for _ in range(n):
  t=rng.uniform(-.63,.63)+ang
  p=rng.uniform([0,0],[a.shape[1],a.shape[0]])
  q=p+rng.uniform(3,34)*np.array([np.cos(t),np.sin(t)])
  cv.line(a,tuple(p.astype(int)),tuple(q.astype(int)),rng.uniform(.26,.9),1)
 return cv.GaussianBlur(a,(3,3),.52)
for j in range(8):
 fields(512,512)
 # Unfolded tapered grip. Sidewall -> thumb ridge -> sidewall.
 flank=np.exp(-((abs(x-.5)-.271)/.071)**2)
 crown=np.exp(-((x-.5)/.22)**2)
 edge=np.exp(-((y-.06)/.067)**2)+np.exp(-((y-.91)/.054)**2)
 rub=clip((flank*.87+crown*.56+.24*edge)*(.8+.24*haze+.21*mid+.12*fine))
 sc=marks(145,1.56)
 fleck=clip((.67*flank+.28*edge+.23*fine+.15*mid+.14*dust+.12*haze-.97)*3)
 put(512*(j%4),512*(j//4),.065+.22*rub+.77*fleck+.33*sc+.022*fine,
     .407-.16*rub-.062*crown+.025*mid+.026*fine+.025*dust+.066*sc+.11*fleck,
     .5+.036*dust+.027*fine-.18*fleck-.16*sc)
 fields(256,256)
 r=np.hypot(x-.5,y-.5)*2
 edge=np.exp(-((r-.966)/.048)**2)
 wear=clip(edge*(.19+.23*mid+.11*fine)+.03*dust)
 put(256*j,1024,wear,.373-.074*edge+.025*haze+.027*fine+.027*dust,.5+.033*dust-.08*wear)
# Shafts and two different polished ends, round push pivots and lamp bodies.
for j in range(4):
 fields(512,256)
 sc=marks(116)
 if j<2:
  rim=clip((x-.72)*3.2)*clip(.81+.22*mid+.22*haze+.14*dust)
  wear=clip(.015+.025*dust+.012*fine+.093*rim+.29*sc+.56*clip((rim+.22*fine+.24*mid-1.11)*4))
  put(512*j,1280,wear,.372-.083*rim-.048*wear+.018*mid+.021*dust+.026*fine,.5+.041*dust+.026*fine-.18*sc)
 else:
  r=np.hypot(x-.5,y-.5)*2
  brush=np.sin((r+.005*mid)*152)
  put(512*j,1280,.12+.07*fine+.41*sc,.151+.017*mid+.021*dust+.012*brush+.12*sc,.5+.022*dust+.012*brush-.12*sc)
fields(2048,128)
# Front arc of the oxide rail, less contact around bends and rear supports.
pressure=sum(np.exp(-((x-c)/w)**2) for c,w in [(.236,.052),(.49,.073),(.725,.067)])
exposed=clip(pressure*np.exp(-((y-.5)/.26)**2)*(.7+.11*haze+.083*mid+.077*fine))
sc=marks(243)
wear=clip(.027+.014*haze+.014*mid+.011*fine+.012*dust+.24*exposed**2+.19*sc)
put(0,1536,wear,.412-.105*exposed-.094*wear+.028*fine+.02*dust+.015*haze,.5+.045*dust+.018*fine-.095*sc)
for j in range(4):
 fields(384,384)
 # Optical glass. Broken wiping arcs near the perimeter affect only reflections.
 r=np.hypot(x-.5,y-.5)*2
 rim=clip((r-.76)*4)
 track=np.hypot(x-rng.random(),y+1)
 streak=np.sin(track*370+.5*mid)*clip(.52+.3*haze+.25*mid)
 grain=clip((dust-2.16)*2)
 sc=marks(34,.6)
 put(j*384,1664,0*x,.203+.044*rim+.015*mid+.013*streak+.157*grain+.084*sc,.5+.012*dust+.06*grain-.045*sc)
fields(512,384)
# Recesses of covers and metalwork.
sc=marks(115,1.57)
w=clip(.09+.082*mid+.075*haze+.05*fine+.42*sc)
put(1536,1664,w,.424-.17*w+.043*mid+.036*fine+.035*dust,.5+.036*dust-.13*sc)
assert cv.imwrite('outputs/FE_controls_v089.png',img[:,:,::-1])

