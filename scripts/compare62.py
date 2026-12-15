from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
w=Path('work')
def compare(name,rows):
 board=Image.new('RGB',(2220,3900),'#101b21')
 draw=ImageDraw.Draw(board)
 def label(x,y,t,size=30):
  draw.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size),fill='#bfeee4')
 label(20,14,'Ту-154М    /    Приборы электропанели',40)
 label(20,77,'До    /    v0.6.0')
 label(1120,77,'После    /    v0.6.2')
 y=138
 for key,title in rows:
  label(20,y,title,28)
  for j,side in enumerate(['before','after']):
   version=61 if j==0 and key!='edge' else 62
   im=Image.open(w/f'fe{version}_{side}_{key}.png')
   board.paste(im,(20+j*1100+(1080-im.width)//2,y+44))
  y+=im.height+65
 board=board.crop((0,0,2220,y))
 board.save(f'outputs/FE_{name}_v062_AB.jpg',quality=97,subsampling=0)
 board.thumbnail((1080,1350));board.save(w/f'{name}62.jpg',quality=94)
compare('panel',[('115','115 В    /    Частотомер, вольтметр и амперметр'),('low','36 и 27 В    /    Вольтметры и амперметры')])
compare('light',[('seat','С кресла бортинженера, увеличенный фрагмент'),('edge','Амперметр сети 115 В    /    Косой свет'),('night','Имитация ночной подсветки в Blender')])

