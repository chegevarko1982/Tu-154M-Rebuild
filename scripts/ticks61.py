"""Independently measure tick centres on the rasterized donor and output textures."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from pathlib import Path
import sys
out=Path('outputs')
version=sys.argv[1] if len(sys.argv)>1 else '061'
def read(j,after):
 if j==5:
  im=Image.open(out/('V115_v'+(version if after else '052')+'.png'))
  cx,cy=122.42128,122.09467
 else:
  x,y=j%4*512,j//4*512
  im=Image.open(out/('FE_scales'+(version[1:] if after else '60')+'.png')).crop((x,y,x+512,y+512))
  cx,cy=122,122
 t=np.arange(-130,130,.01);a=np.deg2rad(t)
 r=np.arange(98,108,.25)[:,None]
 level=ndi.map_coordinates(np.asarray(im.convert('L'),float),[(cy-r*np.cos(a))*im.height/244-.5,(cx+r*np.sin(a))*im.width/244-.5],order=1).mean(0)
 return np.array([np.average(t[k],weights=level[k]-25) for k, in ndi.find_objects(ndi.label(level>116)[0])])
for j,count in [(0,21),(1,24),(2,32),(4,23),(5,22)]:
 a,b=read(j,False),read(j,True)
 assert len(a)==len(b)==count,(j,a,b)
 error=abs(a-b).max()
 print(j,len(a),'max centre error in degrees',round(error,4))
 assert error<.2

