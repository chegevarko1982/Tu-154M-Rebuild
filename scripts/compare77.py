from PIL import Image,ImageDraw,ImageFont
b=Image.new('RGB',(1160,1390),'#101b21')
def text(x,y,t,z=22):
 ImageDraw.Draw(b).text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',z),fill='#bfeee4')
for j,(v,t) in enumerate([('76_before','До  /  v075'),('77_after','После  /  v077')]):
 x=14+j*658
 text(x,12,t)
 b.paste(Image.open(f'work/fe{v}_battery.png'),(x,50))
 b.paste(Image.open(f'work/fe{v}_detail.png'),(14+j*572,518))
text(487,12,'Референс')
b.paste(Image.open('references/switches/ra85663-battery-detail.png').resize((171,260)),(487,128))
text(15,978,'Тумблеры 36 и 27 В  /  v077')
b.paste(Image.open('work/fe77_after_dc.png'),(15,1020))
b.save('outputs/FE_toggle_v077.jpg',quality=97,subsampling=0)
b.thumbnail((740,915));b.save('work/thumb77.jpg',quality=94)
