from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
w=Path('work')
for v,title in [(56,'115 В'),(57,'36 В и 27 В')]:
 board=Image.new('RGB',(1848,2100),'#101b21')
 draw=ImageDraw.Draw(board)
 def label(x,y,t,size=28):
  draw.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size),fill='#bfeee4')
 label(16,12,'Ту-154М    /    Электропанель    /    '+title,36)
 label(16,67,'До    /    v0.5.'+str(v-51))
 label(932,67,'После    /    v0.5.'+str(v-50))
 y=115
 for key,name in [('day','Дневной свет'),('seat','С кресла бортинженера, увеличенный фрагмент'),('edge','Косой свет'),('night','Имитация ночной подсветки в Blender')]:
  label(16,y,name,24)
  for j,side in enumerate(['before','after']):
   im=Image.open(w/f'fe{v}_{side}_{key}.png')
   board.paste(im,(16+j*916+(900-im.width)//2,y+38))
  y+=im.height+54
 board=board.crop((0,0,1848,y))
 board.save(f'outputs/FE_panel_v0{v}_AB.jpg',quality=97,subsampling=0)
 board.thumbnail((860,1024));board.save(w/f'review{v}.jpg',quality=94)
