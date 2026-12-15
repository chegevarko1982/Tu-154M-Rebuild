from PIL import Image,ImageDraw,ImageFont
def board(w,h):return Image.new('RGB',(w,h),'#101b21')
def label(x,y,t,col='#bfeee4'):
 ImageDraw.Draw(b).text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',26),fill=col)
def put(f,x,y):b.paste(Image.open('work/'+f+'.png'),(x,y))
def save(f):b.save('outputs/FE_'+f+'_v072.jpg',quality=96,subsampling=0)
b=board(1350,800)
label(20,15,'До   /   70°   /   пересечение','#ff8a75')
label(694,15,'После   /   65°   /   зазор около 0,8 мм')
put('emergency_side_70',10,66);put('fe72_clear',680,66)
save('guard')
b=board(1480,1140)
for i,f in enumerate(['fe70_before','fe72_after']):
 x=12+736*i
 label(x,10,['v069    /    исходные детали','v072    /    тумблеры и крышки'][i])
 put(f+'_gen',x,54);put(f+'_pair',x+80,310)
label(18,778,'RA-85663    /    фрагмент электропанели')
put('d70',238,815)
save('switches')
b=board(1560,1010)
for i,f in enumerate(['fe70_before','fe72_after']):
 x=12+776*i
 label(x,10,['v069    /    контрольное положение','v072    /    контрольное положение'][i])
 put(f+'_full',x,54)
save('panel')
b.thumbnail((930,650));b.save('work/compare72.jpg',quality=91)
