"""Lay out unretouched Cycles views made by render88 with matched camera/lighting."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
out=Path('outputs')
def load(tag,v='finished'):
 return Image.open(f'work/fe84_{v}_{tag}.png').convert('RGB')
def save(im,stem):
 im.save(out/(stem+'.jpg'),quality=97,subsampling=0)
 copy=im.copy()
 copy.thumbnail((940,980),Image.Resampling.LANCZOS)
 copy.save('work/'+stem+'_proof.jpg',quality=94,subsampling=0)
def board(w,h):
 return Image.new('RGB',(w,h),'#101a1d')
def label(im,x,y,t,h=21,bold=False,muted=False):
 f=ImageFont.truetype('C:/Windows/Fonts/'+('arialbd' if bold else 'arial')+'.ttf',h)
 ImageDraw.Draw(im).text((x,y),t,font=f,fill=('#9fbbc0' if muted else '#e6f4f3'))
def grid(name,rows,cols):
 pictures=[]
 for title,tag,rect in rows:
  line=[load(tag,v) for v,_ in cols]
  if rect:line=[im.crop(rect) for im in line]
  pictures.append((title,line))
 width=max(sum(i.width for i in line)+12*(len(line)-1) for _,line in pictures)
 height=sum(line[0].height+51 for _,line in pictures)
 im=board(width+40,height+96)
 x=20
 for v,t in cols:
  label(im,x,17,t,24,True)
  x+=(width+12)//len(cols)
 y=45
 for title,line in pictures:
  label(im,20,y+8,title,19,muted=True)
  x=20
  for pic in line:
   if pic.width!=(width+12)//len(cols)-12:
    # Centre both shorter close-ups inside the same column boundaries.
    g=(width+12)//len(cols)-12
    im.paste(pic,(x+(g-pic.width)//2,y+39));x+=g+12
   else:
    im.paste(pic,(x,y+39));x+=pic.width+12
  y+=line[0].height+51
 label(im,20,y+4,'Ту-154М     /     Электропанель бортинженера     •     Blender Cycles     /     Одинаковые камера и свет',18,muted=True)
 save(im,name)
cols=[('previous','v083    /    Исходный атлас RC-39'),('finished','v088    /    Отдельный атлас 4К')]
save(load('panel'),'FE_panel_v088')
grid('FE_panel_v088_AB',[('Вид с места бортинженера','seat',(148,62,783,1040))],cols)
if 'front' in sys.argv:sys.exit()
grid('FE_detail_v088',[('АКБ   /   Полировка и следы рук у рычагов','contact',None),
 ('ПТС-250   /   Оси, опоры петель и крепёж','hinge',(0,0,774,568))],cols)
im=board(1440,1768)
label(im,20,16,'Ту-154М    /    Электропанель     •     v088',26,True)
label(im,20,62,'Галетные переключатели и износ эмали по дуге поворота',20,muted=True)
im.paste(load('switch'),(20,96))
label(im,20,559,'Потёртый металл шлица',20,muted=True)
label(im,692,559,'Защитные крышки в открытом положении',20,muted=True)
im.paste(load('screw'),(20,593))
im.paste(load('open').crop((35,36,763,517)),(692,593))
label(im,20,1090,'Профиль гравировки при освещении с противоположных сторон',20,muted=True)
for j,side in enumerate(['left','right']):
 im.paste(load(side).resize((696,198),Image.Resampling.LANCZOS),(20+708*j,1123))
im.paste(load('base').crop((40,72,970,487)),(20,1333))
im.paste(load('av').crop((80,98,538,513)),(962,1333))
save(load('base'),'FE_patina_v088')
save(im,'FE_hardware_v088')
save(load('warm'),'FE_warm_v088')

grid('FE_satin_v088',[('Скользящий свет   /   Следы касаний у тумблеров АКБ','rub',None),
 ('Скользящий свет   /   Протёртая дуга у переключателя напряжения','arc',None)],cols)
grid('FE_engraving_v088',[('Свет слева','left',None),('Свет справа','right',None)],[('before',cols[0][1]),cols[1]])

