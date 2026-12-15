from PIL import Image
import numpy as np,sys,json
from pathlib import Path
import cv2 as cv
# Large clear patches matched between the RC-39 layout and RA-85663.
# Pairs of approximate patch centres, in ref84 crop pixels and panel design coordinates.
points=[(242,83,194,55),(685,61,512,32),(95,308,46,229),(527,312,371,227),(1009,295,752,213),(1082,483,801,362),(610,480,418,356),(1054,600,779,450),(457,609,312,463),(1064,805,759,599),(165,778,48,571),(577,945,376,702),(1095,980,792,720),(280,987,87,742),(1140,1264,791,945)]
def colors(file,ref=False):
 im=np.array(Image.open(file).convert('RGB'))
 h,w,_=im.shape
 pts=[]
 for a,b,x,y in points:
  if ref:cx,cy=a,b
  else:cx,cy=round(w/2+(x-421)/3.072*w/284),round(h/2+(y-579)/3.072*w/284)
  rad=13 if ref else round(13*w/1330)
  p=im[cy-rad:cy+rad,cx-rad:cx+rad].reshape(-1,3)
  pts.append(np.median(p,axis=0))
 return np.array(pts)
def lab(pts):return cv.cvtColor((pts/255).astype('f')[None,:,:],cv.COLOR_RGB2LAB)[0]
if __name__=='__main__':
 a=colors('work/ref84.png',True)
 data={'photo':a.tolist()}
 for key in sys.argv[1:]:
  b=colors('work/fe84_'+key+'_panel.png')
  data[key]=b.tolist()
  print(key,'photo/render',np.median(a,0),np.median(b,0),'Lab',np.round(np.median(lab(a),0),1),np.round(np.median(lab(b),0),1),'median patch distance',np.round(np.median(np.linalg.norm(lab(a)-lab(b),axis=1)),2))
 if len(sys.argv)>1:print(np.c_[a,b].round().astype(int))
 Path('work/colors84.json').write_text(json.dumps(data))

