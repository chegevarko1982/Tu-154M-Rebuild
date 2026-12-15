from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
w=Path('work')
def compare(name,rows):
 board=Image.new('RGB',(2220,3900),'#101b21')
 draw=ImageDraw.Draw(board)
 def label(x,y,t,size=30):
  draw.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size),fill='#bfeee4')
 label(20,14,'Ту-154М    /    Стрелки электропанели',40)
 label(20,77,'До    /    v0.6.2')
 label(1120,77,'После    /    v0.6.3')
 y=138
 for key,title in rows:
  label(20,y,title,28)
  for j,side in enumerate(['before','after']):
   im=Image.open(w/f'fe63_{side}_{key}.png')
   board.paste(im,(20+j*1100+(1080-im.width)//2,y+44))
  y+=im.height+65
 board=board.crop((0,0,2220,y))
 board.save(f'outputs/FE_{name}_v063_AB.jpg',quality=97,subsampling=0)
 board.thumbnail((1080,1350));board.save(w/f'{name}63.jpg',quality=94)
compare('arrows',[('test','115 В    /    Контрольный поворот в Blender'),('dc','27 В    /    Контрольный поворот в Blender'),('edge','36 В    /    Косой свет')])
compare('poses',[('top','115 В    /    Сохранённое положение'),('low','36 и 27 В    /    Сохранённое положение'),('seat','С кресла бортинженера    /    Контрольный поворот'),('night','Имитация ночной подсветки в Blender    /    Контрольный поворот')])
