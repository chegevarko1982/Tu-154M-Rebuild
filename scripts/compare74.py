from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
def board(w,h):return Image.new('RGB',(w,h),'#101b21')
def label(x,y,t,z=22):
 ImageDraw.Draw(b).text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',z),fill='#bfeee4')
def put(f,x,y):b.paste(Image.open('work/'+f+'.png'),(x,y))
def save(f):b.save('outputs/FE_'+f+'_v074.jpg',quality=97,subsampling=0)
b=board(960,912)
for j,(i,t) in enumerate(zip([1684,1686,1688,1690,1704,1726,1728,1730],['115 В  ·  Напряжение','115 В  ·  Фазы напряжения','115 В  ·  Ток генераторов','115 В  ·  Фазы тока','36 В  ·  Напряжение','27 В  ·  Напряжение','27 В  ·  Ток левой сети','27 В  ·  Ток правой сети'])):
 x=16+472*(j%2);y=10+224*(j//2)
 label(x,y,t);put('index74_'+str(i),x,y+36)
save('selector_wear')
b=board(1120,1560)
for j,(f,t) in enumerate([('top73','RA-85663  /  115 В'),('fe73_before_ac','До  /  v072'),('fe74_after_ac','После  /  v074'),('fe74_after_dc','36 и 27 В  /  v074')]):
 y=[12,316,682,1048][j];label(22,y,t)
 a=Image.open('work/'+f+'.png');b.paste(a,((1120-a.width)//2,y+36))
b=b.crop((0,0,1120,1560))
save('selectors')
b=board(1170,1030)
for j,(f,t) in enumerate([('fe73_before','До  /  v072'),('fe74_after','После  /  v074')]):
 label(12+j*579,12,t);put(f+'_detail',12+j*579,54)
label(12,510,'RA-85663  /  36 и 27 В')
put('bot73',110,546)
save('selector_detail')
