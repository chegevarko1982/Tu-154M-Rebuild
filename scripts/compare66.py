from PIL import Image,ImageDraw,ImageFont
def board(w,h):
    return Image.new('RGB',(w,h),'#101b21')
def label(im,x,y,s,size=25):
    ImageDraw.Draw(im).text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size),fill='#bfeee4')
def frame(v,k):
    return Image.open(f'work/gen66_{v}_{k}.png').convert('RGB')
out='outputs/FE_GEN_v066_'
im=board(1860,1930)
for i,v in enumerate('AB'):
    x=20+i*920
    label(im,x,20,['A    /    Ø13,2 мм','B    /    Ø21 мм'][i],34)
    y=75
    for k,t in zip(['day','detail','seat','lit'],['Спереди','Корпус и линза','С места бортинженера','Имитация свечения']):
        a=frame(v,k)
        label(im,x,y,t)
        im.paste(a,(x+(900-a.width)//2,y+40))
        y+=a.height+60
im.crop((0,0,1860,y)).save(out+'AB.jpg',quality=96,subsampling=0)
im.thumbnail((1040,1100))
im.save('work/compare66.jpg',quality=94)
ref=board(900,946)
for i,(a,t) in enumerate([(Image.open('work/refgen16.png').crop((135,118,745,300)),'Фото RA-85663    /    около 27 % шага'),(frame('A','day').crop((20,32,880,289)),'A    /    Ø13,2 мм    /    26–27 % шага'),(frame('B','day').crop((20,32,880,289)),'B    /    Ø21 мм    /    41–43 % шага')]):
    label(ref,20,12+309*i,t)
    ref.paste(a.resize((860,257),Image.Resampling.LANCZOS),(20,51+309*i))
ref.save(out+'reference.jpg',quality=96,subsampling=0)
