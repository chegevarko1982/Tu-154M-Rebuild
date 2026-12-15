from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
import numpy as np
w=Path('work')
board=Image.new('RGB',(1350,1170),'#101b21')
draw=ImageDraw.Draw(board)
def label(x,y,t,size=25):
 draw.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size),fill='#bfeee4')
label(24,16,'Ту-154М    /    Сигнализаторы генераторов',36)
for j,t in enumerate(['Фото','До    /    v0.6.4','После    /    v0.6.5']):label(24+440*j,82,t)
refs=[('ref65_16.jpg',(804,1642,1104,1742)),('ref65_20.jpg',(131,222,286,258))]
for k,title in enumerate(['Выключены    ·    RA-85663','Включены    ·    IMG_2513','Форма свечения    ·    снимок пользователя']):
 y=135+k*340;label(24,y,title,23)
 if k==0:im=Image.open(w/'ref65_16.jpg').crop((800,1640,1300,1810))
 if k==1:im=Image.open(w/'ref65_20.jpg').crop((124,218,285,281))
 if k==2:im=Image.open('references/lighting/generator-rectifier-lamps-lit.png').crop((37,30,260,116))
 def place(j,im):
  ratio=min(415/im.width,275/im.height)
  im=im.resize((round(im.width*ratio),round(im.height*ratio)),Image.Resampling.LANCZOS)
  board.paste(im,(24+j*440+(415-im.width)//2,y+39+(275-im.height)//2))
 place(0,im)
 for j,version in enumerate([64,65],1):
  key=['day','active','lit'][k]
  im=Image.open(w/f'gen{version}_after_{key}.png') if k!=1 or j!=1 else None
  if k==1 and j==1:im=Image.open(w/'gen65_before_active.png')
  if k<2:im=im.crop((50,10,891,215))
  place(j,im)
board.save('outputs/FE_GEN_reference_v065.jpg',quality=97,subsampling=0)
board.thumbnail((960,980));board.save(w/'review65.jpg',quality=95)
for i,key in enumerate(['single','only2263','only2262']):
 a=np.asarray(Image.open(w/f'gen65_after_{key}.png'),float)
 red=[float(a[90:112,x-12:x+12,0].mean()) for x in [125,464,811]]
 print(i+1,np.round(red,1))
 assert np.argmax(red)==i and red[i]>max(v for j,v in enumerate(red) if i!=j)*2


