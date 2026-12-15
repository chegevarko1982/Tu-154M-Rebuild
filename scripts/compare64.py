from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
w=Path('work')
def compare(name,rows):
 board=Image.new('RGB',(1980,3900),'#101b21')
 draw=ImageDraw.Draw(board)
 def label(x,y,t,size=30):
  draw.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size),fill='#bfeee4')
 label(20,14,'Ту-154М    /    Сигнализаторы генераторов',40)
 label(20,77,'До    /    v0.6.3')
 label(1010,77,'После    /    v0.6.4')
 y=138
 for key,title in rows:
  label(20,y,title,28)
  for j,side in enumerate(['before','after']):
   im=Image.open(w/f'gen64_{side}_{key}.png')
   board.paste(im,(20+j*980+(960-im.width)//2,y+44))
  y+=im.height+65
 board=board.crop((0,0,2220,y))
 board.save(f'outputs/FE_{name}_v064_AB.jpg',quality=97,subsampling=0)
 board.thumbnail((1080,1350));board.save(w/f'{name}64.jpg',quality=94)
compare('GEN',[('day','Дневной свет'),('seat','С кресла бортинженера'),('single','Включена только лампа 1    /    Имитация в Blender'),('night','Включены все три    /    Имитация в Blender')])
compare('GEN_detail',[('detail','Лампа 1    /    Дневной свет'),('edge','Косой свет'),('lit','Имитация свечения в Blender')])
import numpy as np
for i,key in enumerate(['single','only2263','only2262']):
 a=np.asarray(Image.open(w/f'gen64_after_{key}.png'),float)
 red=[round(a[90:112,x-12:x+12,0].mean(),2) for x in [125,464,811]]
 print(i+1,red)
 assert np.argmax(red)==i and red[i]>max(v for j,v in enumerate(red) if i!=j)*2

