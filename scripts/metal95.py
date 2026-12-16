from pathlib import Path
import numpy as np
from PIL import Image
out=Path('outputs')
al,co=[np.array(Image.open(out/f'FE_panel_v089_{k}.png').convert('RGB')) for k in ('ALBD','COMP')]
area=np.s_[20:4076,3976:4080]
a=al[area];c=co[area]
# sharpen the transition from intact paint to bare metal, preserve recesses
x=np.clip((c[:,:,2].astype(float)/255-.34)/.36,0,1)
x=x*x*(3-2*x)
bare=(a.astype(float)-175)*.61+[144,151,154]
a[:]=np.round(np.clip(a*(1-x[:,:,None])+bare*x[:,:,None],0,255))
c[:,:,1]=np.rint(c[:,:,1]*(1-x)+np.clip(c[:,:,1]*.70,34,65)*x)
c[:,:,2]=np.rint(255*x)
# RC-39 battery overlay plates. Work in physical panel coordinates.
for left,right,lo,hi,tint in [(-459.545,-411.053,-313.92,-273.838,[-10,-14,-9]),(-379.85,-330.35,-314.63,-273.73,[-8,-11,-7])]:
 def px(y):return 23+3920/840*(7.4+3.072*(y+585.84))
 def py(z):return 23+4050/1152*(10+3.072*(43.36-z))
 box=np.s_[int(py(hi))-28:int(py(lo))+28,int(px(left))-28:int(px(right))+28]
 y,x=np.mgrid[box]
 dist=np.minimum(np.minimum(x+.5-px(left),px(right)-x-.5)/(px(1)-px(0)),np.minimum(y+.5-py(hi),py(lo)-y-.5)/(py(0)-py(1)))
 a=al[box];c=co[box]
 paint=np.clip((172-a[:,:,0].astype(float))/52,0,1)
 face=np.clip(2+dist*5,0,1)
 seam=np.exp(-((dist+.27)/.32)**2)
 lip=np.exp(-((dist-.16)/.18)**2)
 delta=face[:,:,None]*tint+(lip*17-seam*16)[:,:,None]
 a[:]=np.rint((a+paint[:,:,None]*delta).clip(0,255))
 c[:,:,1]=np.rint((c[:,:,1]+paint*(face*16-27*lip+seam*9)).clip(0,255))
 c[:,:,0]=np.rint(c[:,:,0]*(1-.30*seam))
for k,t in [('ALBD',al),('COMP',co)]:
 Image.fromarray(t).save(out/f'FE_panel_v095_{k}.png')
wear=np.array(Image.open('work/FE91_WEAR.png').convert('RGB'))
wear[:,:,2]=255
Image.fromarray(wear).save(out/'FE_controls_v095_COMP.png')
