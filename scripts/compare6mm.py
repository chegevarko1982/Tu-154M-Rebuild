from PIL import Image,ImageDraw,ImageFont
b=Image.new('RGB',(1160,520),'#101b21')
def text(x,y,t,z=22):
 ImageDraw.Draw(b).text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',z),fill='#bfeee4')
for j,(v,t) in enumerate([('after','Ø5 мм   /   v078'),('six','Ø6 мм   /   проба')]):
 x=14+j*658
 text(x,12,t)
 b.paste(Image.open(f'work/fe78_{v}_battery.png'),(x,50))
text(487,12,'Референс')
b.paste(Image.open('references/switches/ra85663-battery-detail.png').resize((171,260)),(487,128))
b.save('outputs/FE_toggle_5_6mm.jpg',quality=97,subsampling=0)
