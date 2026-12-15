from color84 import *
from skimage.color import deltaE_ciede2000 as de,rgb2lab
from PIL import ImageDraw, ImageFont
pal={'6033':'478A84','6027':'81C0BB','6034':'7FB0B2','5018':'21888F'}
a=colors('work/ref84.png',True);ar=rgb2lab(a/255)
names=['before','final',*pal.keys()]+sys.argv[1:]
def compare(t):
 d=de(ar,rgb2lab(t/255))
 return round(float(np.median(d)),2)
def rgb(key):
 return np.array([int(pal[key][k:k+2],16) for k in (0,2,4)])
med=lambda p:np.uint8(np.median(p,axis=0)).tolist()
print('RA raw median',med(a))
results={}
for key in pal:
 t=rgb(key)
 results[key]={'hex':pal[key],'swatch_DE00':compare(np.broadcast_to(t,a.shape))}
 print(key,results[key])
for key in names:
 f=Path('work/fe84_'+key+'_panel.png')
 if f.is_file():
  b=colors(f)
  results.setdefault(key,{}).update({'render_DE00':compare(b),'median_sRGB':med(b)})
  print(key,results[key])
Path('work/palette84.json').write_text(json.dumps(results,indent=2))
if all('render_DE00' in results[k] for k in pal):
 card=Image.new('RGB',(1490,737),'#0c191e')
 dr=ImageDraw.Draw(card)
 def label(x,y,t,k,cl='#e0eeeb'):
  dr.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',k),fill=cl)
 label(22,17,'Ту-154М    /    Сравнение четырёх вариантов эмали',29)
 label(22,62,'Одинаковые свет, камера и экспозиция в Blender.   Медиана ΔE00 по 15 участкам фото RA-85663.   Меньше — ближе к фото.',20,'#9cc0bf')
 for j,key in enumerate(pal):
  x=21+j*366
  label(x,112,'RAL '+key,25)
  label(x+177,117,'#'+pal[key],19,'#9cc0bf')
  dr.rectangle((x,155,x+351,201),fill='#'+pal[key])
  img=Image.open('work/fe84_'+key+'_panel.png').crop((17,13,648,873)).resize((352,480),Image.Resampling.LANCZOS)
  card.paste(img,(x,204))
  label(x,698,'Рендер   ΔE00   %.1f'%results[key]['render_DE00'],20)
 card.save('outputs/FE_Enamel_RAL.jpg',quality=96,subsampling=0)

