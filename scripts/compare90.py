"""Matched light bench views, v089 and v090. No corrections to rendering."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from pathlib import Path
def read(v,t):
 return Image.open(f'work/fe84_{v}90_{t}.png').convert('RGB')
def save(b,stem):
 b.save('outputs/FE_'+stem+'_v090.jpg',quality=97,subsampling=0)
 b.thumbnail((1110,1050),Image.Resampling.LANCZOS)
 b.save('work/'+stem+'90.jpg',quality=95,subsampling=0)
def line(b,x,y,t,h=24):
 ImageDraw.Draw(b).text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if h>24 else 'arial.ttf'),h),fill='#d3ece6')
def get(v,t):
 if t=='pair':
  b=Image.new('RGB',(1136,352),'#101c20')
  for j,n in enumerate(['inv','bus']):b.paste(read(v,n).crop((0,35,560,387)),(j*576,0))
  return b
 im=read(v,t)
 if t=='seat':return im.crop((142,59,790,1033))
 return im
def board(stem,items,cols,width):
 h=sum(get(cols[0][0],cols[0][1]+k).height+64 for k,_ in items)+110
 b=Image.new('RGB',(2*width+64,h),'#101c20')
 for col,(_,_,title) in enumerate(cols):line(b,24+col*(width+16),17,title,30)
 y=62
 for k,title in items:
  line(b,24,y+3,title)
  for col,(v,p,_) in enumerate(cols):
   pic=get(v,p+k)
   b.paste(pic,(24+col*(width+16)+(width-pic.width)//2,y+45))
  y+=pic.height+64
 line(b,24,y+1,'Ту-154М    /    Электропанель    •    Контрольное включение в Blender Cycles    •    Одинаковая экспозиция',20)
 save(b,stem)
compare=[('old','','v089    /    До'),('new','','v090    /    После')]
board('SLM61',[('litac','РАП, ВСУ и шины НПК'),('litgen','Генераторы № 1–3'),('litdc','Сети 27 В и аккумуляторы'),('pair','Аварийный преобразователь 115 В и соединение сетей')],compare,1270)
board('SLM61_seat',[('seat','С места бортинженера    /    Включена 21 лампа')],compare,648)
test=[('ac','РАП, ВСУ и шины НПК'),('gen','Генераторы № 1–3'),('dc','Нижняя часть электропанели')]
board('SLM61_day',test,[('new','off','v090    /    Выключены'),('new','day','v090    /    Включены')],1270)
board('SLM61_dim',test,[('new','lit','v090    /    Яркость 0,6'),('new','dim','v090    /    Яркость 0,125')],1270)
board('SLM61_switch',[('side','Генератор № 2 под углом'),('split','Выборочное включение шести сигнализаторов')],compare,1270)
for k,_ in test:
 a=np.array(read('old','off'+k),float);b=np.array(read('new','off'+k),float)
 print('off RGB delta',k,np.mean(abs(a-b)),np.max(abs(a-b)))
 assert np.mean(abs(a-b))<1
save(read('new','litdc'),'SLM61_battery')
save(read('new','seat'),'SLM61_view')

