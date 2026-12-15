from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
w=Path('work');out=Path('outputs')
def font(s,b=False):return ImageFont.truetype('C:/Windows/Fonts/arial'+('bd' if b else '')+'.ttf',s)

c=Image.new('RGB',(1740,3000),'#101b21');d=ImageDraw.Draw(c)
d.text((24,16),'Ту-154М    /    Крепёж вольтметра 115 В',font=font(41,True),fill='white')
for j,t in enumerate(['До    /    v0.5.3','После    /    v0.5.4']):
 d.text((24+864*j,78),t,font=font(30,True),fill='#9de6d7')
y=135
for row,(k,title) in enumerate([('Screw','Верхний левый винт    /    дневной свет'),('Grazing','Косой свет'),('DetailVolt','Вольтметр'),('SeatVolt','С места бортинженера    /    средний прибор'),('DetailVoltNight','Имитация ночной подсветки в Blender')]):
 d.text((24,y),title,font=font(25),fill='#d1dce0')
 for j,s in enumerate(('34' if row<2 else '45')):
  im=Image.open(w/(k+s+'.png')).convert('RGB')
  c.paste(im,(24+j*864+(840-im.width)//2,y+39))
 y+=im.height+64
c=c.crop((0,0,1740,y));c.save(out/'Tu154M_V115_v054_AB.jpg',quality=98,subsampling=0)
c.thumbnail((850,1500));c.save(w/'review54.jpg',quality=96)
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
w=Path('work');out=Path('outputs')
def font(s,b=False):return ImageFont.truetype('C:/Windows/Fonts/arial'+('bd' if b else '')+'.ttf',s)

c=Image.new('RGB',(888,434),'#101b21');d=ImageDraw.Draw(c)
for i,s in enumerate('34'):
 d.text((24+i*444,14),['До   /   v0.5.3','После   /   v0.5.4'][i],font=font(24,True),fill='#9de6d7')
 c.paste(Image.open(w/('Screw'+s+'.png')).crop((64,12,492,378)),(8+444*i,56))
c.save(w/'V115_pair54.png')
