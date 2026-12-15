from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
def render(v,k):
 return Image.open(f'work/fe68_{v}_{k}.png')
def label(x,y,t):
 ImageDraw.Draw(b).text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',23),fill='#bfeee4')
b=Image.new('RGB',(1540,1010),'#101b21')
for j,v in enumerate(['base','after']):
 x=20+760*j
 label(x,15,['v067    /    до','v069    /    после'][j])
 b.paste(render(v,'panel'),(x,60))
b.save('outputs/FE_lamps_v069_AB.jpg',quality=96,subsampling=0)
b=Image.new('RGB',(1060,955),'#101b21')
ref=Image.open(next(Path('references').glob('Engineers*85663*.jpg')))
for j,v in enumerate(['before','after']):
 x=20+520*j
 label(x,14,['v067    /    НПК','v069    /    НПК'][j])
 b.paste(render(v,'npk').crop((0,35,500,255)),(x,54))
label(20,295,'RA-85663    /    фрагмент фотографии')
b.paste(ref.crop((450,2290,1450,2560)),(30,339))
label(20,624,'v069    /    нижний ряд RC-39')
b.paste(render('after','dc').crop((0,85,1150,395)).resize((1000,270)),(30,665))
b=b.crop((0,0,1060,955))
b.save('outputs/FE_lamps_v069_detail.jpg',quality=96,subsampling=0)
render('after','test').save('outputs/FE_lamps_v069_test.png')

