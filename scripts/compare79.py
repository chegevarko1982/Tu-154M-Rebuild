from PIL import Image,ImageDraw,ImageFont
b=Image.new('RGB',(1280,1190),'#101b21')
for j,(v,t) in enumerate([('before','До  /  v078'),('after','После  /  v079')]):
 x=14+j*632
 ImageDraw.Draw(b).text((x,12),t,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',26),fill='#bfeee4')
 for name,y,box in [('open',58,(0,65,620,347)),('closed',355,(0,125,620,542)),('side',790,(0,0,582,385))]:
  b.paste(Image.open(f'work/fe79_{v}_{name}.png').crop(box),(x+(620-box[2])//2,y))
b.save('outputs/FE_caps_v079.jpg',quality=97,subsampling=0)
b.thumbnail((850,800));b.save('work/thumb79.jpg',quality=94)
