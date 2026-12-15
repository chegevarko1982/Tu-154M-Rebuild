from PIL import Image,ImageDraw,ImageFont
b=Image.new('RGB',(1108,1296),'#101b21')
def text(x,y,t):
 ImageDraw.Draw(b).text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',23),fill='#bfeee4')
for j,(v,t) in enumerate([('before','До  /  v079'),('after','После  /  v081')]):
 y=8+j*353
 text(14,y,t+'     •     Генераторы 1, 2, 3     /     Вид с кресла в Blender')
 b.paste(Image.open(f'work/fe81_{v}_seat.png').crop((0,0,1080,308)),(14,y+35))
 x=14+j*545
 text(x,720,t+'     •     Посадка тумблера')
 b.paste(Image.open(f'work/fe81_{v}_hinge.png'),(x+18,764))
text(14,1250,'Ту-154М    /    Электропанель                                           RC-39    •    Blender 5.3')
b.save('outputs/FE_guard_v081.jpg',quality=97,subsampling=0)
b.thumbnail((740,870));b.save('work/thumb81.jpg',quality=95)
