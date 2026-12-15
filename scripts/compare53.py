from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
w=Path('work');out=Path('outputs')
def font(s,b=False):return ImageFont.truetype('C:/Windows/Fonts/arial'+('bd' if b else '')+'.ttf',s)
c=Image.new('RGB',(1752,3400),'#101b21');d=ImageDraw.Draw(c)
d.text((24,16),'Ту-154М    /    Вольтметр сети 115 В',font=font(43,True),fill='white')
d.text((1728,30),'БОРТИНЖЕНЕР    •    BLENDER',anchor='ra',font=font(24),fill='#95c1c2')
for j,t in enumerate(['До    /    v0.5.2    •    чистое стекло','После    /    v0.5.3    •    следы эксплуатации']):
 d.text((24+864*j,87),t,font=font(30,True),fill='#9de6d7')
y=145
for row,(k,title) in enumerate([('DetailVolt','Вид спереди'),('DetailRake','Косой свет'),('SideVolt','Вид под углом'),('SeatVolt','С места бортинженера    /    средний из трёх приборов'),('DetailVoltNight','Имитация ночной подсветки в Blender')]):
 d.text((24,y),title,font=font(24),fill='#d1dce0')
 for j,s in enumerate(['3','4']):
  im=Image.open(w/(k+s+'.png')).convert('RGB')
  c.paste(im,(24+j*864+(840-im.width)//2,y+39))
 y+=im.height+64
 if row==0:c.crop((0,0,1752,y)).save(w/'V115_pair53.jpg',quality=97,subsampling=0)
c=c.crop((0,0,1752,y))
c.save(out/'Tu154M_V115_v053_AB.jpg',quality=97,subsampling=0)
c.thumbnail((980,1600));c.save(w/'review53.jpg',quality=95)
