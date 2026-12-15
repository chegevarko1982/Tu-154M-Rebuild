"""Same lens, pose, exposure and lighting across both columns. No image corrections."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
def load(v,t):
 return Image.open(f'work/fe84_{v}89_{t}.png').convert('RGB')
def write(b,k):
 b.save('outputs/FE_'+k+'_v089.jpg',quality=97,subsampling=0)
 b.thumbnail((1040,1080),Image.Resampling.LANCZOS)
 b.save('work/'+k+'89.jpg',quality=94,subsampling=0)
def sheet(k,rows):
 def get(v,t):
  a=load(v,t)
  if t=='seat':a=a.crop((160,69,875,1157))
  return a
 def text(x,y,t,size=21):
  ImageDraw.Draw(b).text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf' if size>21 else 'C:/Windows/Fonts/arial.ttf',size),fill='#c9e6de')
 pics=[(name,get('pre',t),get('post',t)) for t,name in rows]
 W=max(a.width for _,a,_ in pics)
 b=Image.new('RGB',(2*W+54,sum(a.height+55 for _,a,_ in pics)+84),'#101a1d')
 text(20,14,'Ту-154М    /    v088',26)
 text(W+34,14,'Электропанель    /    v089',26)
 y=45
 for title,a,z in pics:
  assert a.size==z.size
  text(20,y+4,title)
  for j,im in enumerate([a,z]): b.paste(im,(20+(W-im.width)//2+j*(W+14),y+38))
  y+=a.height+55
 text(20,y,'Blender Cycles    •    Одинаковые свет, камера и экспозиция',18)
 write(b,k)
sheet('controls',[('resin','Галетный переключатель    /    Полированное ребро и фактура бакелита'),('metal','Тумблеры генераторов    /    Потёртости рычагов и защитной скобы')])
sheet('optics',[('glass','Приборы    /    Следы протирки на стекле'),('lamp','СЛМ-61    /    Светофильтры и обоймы'),('inner','ПТС-250    /    Внутренние поверхности защитных крышек')])
sheet('light',[('rake','Косой свет    /    Рукоятка'),('rail','Косой свет    /    Скоба'),('night','Имитация тёплого ночного освещения в Blender')])
sheet('seat',[('seat','Вид с места бортинженера')])
write(load('post','seat'),'view')

sheet('lamps',[('lit','Генераторы    /    Имитация включённых ламп в Blender'),('bat','Сети 27 В    /    Имитация включённых ламп в Blender')])
