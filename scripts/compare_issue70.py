from PIL import Image,ImageFont,ImageDraw
b=Image.new('RGB',(1350,800),'#101b21')
for j,(a,t,c) in enumerate([(60,'60°   /   зазор есть','#76dfbe'),(70,'70°   /   касание корпуса','#ff7864')]):
 x=10+j*670
 ImageDraw.Draw(b).text((x+12,12),t,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',30),fill=c)
 b.paste(Image.open(f'work/emergency_side_{a}.png'),(x,68))
b.save('outputs/FE_115V_cap_contact.jpg',quality=96,subsampling=0)
