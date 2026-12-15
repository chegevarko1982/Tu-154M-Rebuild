from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
w=Path('work')
board=Image.new('RGB',(1340,2300),'#101b21')
draw=ImageDraw.Draw(board)
def label(x,y,t,size=23):
 draw.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size),fill='#bfeee4')
label(20,14,'Ту-154М    /    Вольтметр сети 27 В',34)
label(20,68,'До    /    v0.5.9')
label(680,68,'После    /    v0.6.0')
y=115
for key,title in [('day','Дневной свет'),('edge','Косой свет'),('seat','С кресла бортинженера, увеличенный фрагмент'),('night','Имитация ночной подсветки в Blender')]:
 label(20,y,title)
 for j,side in enumerate(['before','after']):
  im=Image.open(w/f'v27_{side}_{key}.png')
  board.paste(im,(20+j*660+(640-im.width)//2,y+36))
 y+=im.height+54
 if key=='day': board.crop((0,0,1340,y)).save(w/'V27_pair60.jpg',quality=97,subsampling=0)
board=board.crop((0,0,1340,y))
board.save('outputs/FE_V27_v060_AB.jpg',quality=97,subsampling=0)
board.thumbnail((830,1340));board.save(w/'review60.jpg',quality=95)
