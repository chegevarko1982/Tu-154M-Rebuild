from PIL import Image,ImageDraw,ImageFont
b=Image.new('RGB',(1160,1270),'#101b21')
def text(x,y,t):
 ImageDraw.Draw(b).text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',24),fill='#bfeee4')
for j,(v,t) in enumerate([('before','До  /  v074'),('after','После  /  v075')]):
 x=14+j*572
 text(x,12,t)
 b.paste(Image.open(f'work/fe75_{v}_detail.png'),(x,52))
text(14,504,'RA-85663  /  тумблеры электропанели')
b.paste(Image.open('work/d70.png'),(78,548))
text(14,886,'v075  /  нижний ряд RC-39')
b.paste(Image.open('work/fe75_after_dc.png'),(15,928))
b.save('outputs/FE_toggle_v075.jpg',quality=96,subsampling=0)
b.thumbnail((670,740));b.save('work/thumb75.jpg',quality=93)
