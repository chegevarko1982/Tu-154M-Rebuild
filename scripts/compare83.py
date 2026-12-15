from PIL import Image,ImageDraw,ImageFont
b=Image.new('RGB',(1108,1274),'#101b21')
def text(x,y,t):
 ImageDraw.Draw(b).text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',23),fill='#bfeee4')
for j,(v,t) in enumerate([('82_before','v079'),('83_after','v083')]):
 y=8+j*353
 text(14,y,t+'     •     Генераторы 1, 2, 3     /     Вид с кресла в Blender')
 b.paste(Image.open(f'work/fe{v}_seat.png').crop((0,0,1080,308)),(14,y+35))
 x=14+j*545
 text(x,720,['v082    /    Выступающий шарнир','v083    /    Утопленный шарнир'][j])
 b.paste(Image.open(f'work/fe{82+j}_after_hinge.png'),(x+18,764))
b.save('outputs/FE_guard_v083.jpg',quality=97,subsampling=0)
b.crop((0,708,1108,1250)).save('outputs/FE_hinge_v083.jpg',quality=97,subsampling=0)
b.thumbnail((740,870));b.save('work/thumb83.jpg',quality=95)
